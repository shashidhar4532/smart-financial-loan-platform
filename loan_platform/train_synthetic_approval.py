"""Audit and train the user-provided synthetic CSVs independently."""
import hashlib
import json
from datetime import datetime,timezone
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GroupShuffleSplit
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import roc_auc_score,brier_score_loss,log_loss,balanced_accuracy_score,confusion_matrix
from loan_platform.synthetic_approval import ROOT,SPECS,model_path,vector


def constrained_logistic(matrix,labels,bounds,regularization=1.0):
    """Fit sign-constrained logistic likelihood, not post-hoc coefficient flipping."""
    from scipy.optimize import minimize
    from scipy.special import expit
    matrix=np.asarray(matrix);labels=np.asarray(labels)
    def objective(parameters):
        score=matrix@parameters[:-1]+parameters[-1]
        error=expit(score)-labels
        loss=np.logaddexp(0,score).sum()-labels@score+regularization*(parameters[:-1]@parameters[:-1])/2
        gradient=np.r_[matrix.T@error+regularization*parameters[:-1],error.sum()]
        return loss,gradient
    result=minimize(objective,np.zeros(matrix.shape[1]+1),jac=True,method='L-BFGS-B',bounds=bounds+[(None,None)],
                    options={'maxiter':2500,'ftol':1e-12,'gtol':1e-7})
    if not result.success:raise ValueError('Constrained training did not converge: '+str(result.message))
    return result.x[:-1],float(result.x[-1])


def train(key,currency_invariant=False):
    if currency_invariant and key!='taweilo':raise ValueError('The INR interface uses only the reviewed 45k dataset')
    spec=SPECS[key];path=ROOT/'data/raw/user_datasets'/spec['file'];raw=pd.read_csv(path)
    required=set(spec['numeric'].values())|set(spec['categorical'].values())|{spec['flag'],'loan_status'}
    if not required.issubset(raw.columns):raise ValueError('Missing dataset columns')
    if raw.loan_status.isna().any() or not raw.loan_status.isin([0,1]).all():raise ValueError('Unknown approval labels')
    x=pd.DataFrame({name:pd.to_numeric(raw[column],errors='coerce') for name,column in spec['numeric'].items()})
    for name,column in spec['categorical'].items():x[name]=raw[column].astype('string').str.strip()
    x['previous_defaults']=raw[spec['flag']].map({'Yes':True,'No':False}) if key=='taweilo' else raw[spec['flag']].map({1:True,0:False})
    valid=x.notna().all(axis=1)
    for name in spec['numeric']:valid &=np.isfinite(x[name])&(x[name]>=0)
    valid &=(x.annual_income>0)&(x.loan_amount>0)&x.credit_score.between(300,850)
    age=pd.to_numeric(raw['person_age' if key=='taweilo' else 'age'],errors='coerce')
    # Age is used only for source-quality checks, never as a model feature.
    valid &=age.between(18,100)&(x.employment_years<=age)&(x.credit_history_years<=age)
    x=x.loc[valid].reset_index(drop=True);y=raw.loc[valid,'loan_status'].astype(int).reset_index(drop=True)
    if currency_invariant:x=x.drop(columns=['home_ownership'])
    grouped=x.drop(columns=['annual_income','loan_amount']).assign(loan_to_income=x.loan_amount/x.annual_income) if currency_invariant else x
    groups=pd.util.hash_pandas_object(grouped,index=False).to_numpy()
    remaining,test=next(GroupShuffleSplit(n_splits=1,test_size=.2,random_state=42).split(x,y,groups))
    fit,cal=next(GroupShuffleSplit(n_splits=1,test_size=.25,random_state=43).split(x.iloc[remaining],y.iloc[remaining],groups[remaining]));fit,cal=remaining[fit],remaining[cal]
    for indices in (fit,cal,test):
        counts=y.iloc[indices].value_counts()
        if len(counts)!=2 or counts.min()<20:raise ValueError('Insufficient labels for evaluation')
    fields=[]
    for name in spec['numeric']:fields.append(dict(name=name,type='number',min=float(x.iloc[fit][name].min()),max=float(x.iloc[fit][name].max())))
    if currency_invariant:
        for field in fields:
            if field['name'] in ('annual_income','loan_amount'):field.update(min=1e-6,max=1e12,bounds_type='positive_input_guard_not_training_range')
    fields.append(dict(name='previous_defaults',type='boolean'))
    for name in spec['categorical']:
        if name in x:fields.append(dict(name=name,type='choice',options=sorted(x.iloc[fit][name].unique().tolist())))
    features=[]
    for field in fields:features.extend([field['name']+'='+option for option in field['options']] if field['type']=='choice' else [field['name']])
    features+=['loan_to_income']+(['debt_to_income'] if key=='us_ca' else [])
    if currency_invariant:features=[name for name in features if name not in ('annual_income','loan_amount')]
    model=dict(schema_version='synthetic-approval-v1',dataset_id=key,title=spec['title'],currency=spec['currency'],synthetic=True,
               model_id='synthetic-'+key+'-logistic-sigmoid-v1',fields=fields,features=features,
               log_features=[name for name in ('annual_income','loan_amount','savings_assets','current_debt') if name in spec['numeric']])
    if currency_invariant:model.update(title='Loan approval probability',currency='INR',model_id='taweilo-ratio-inr-monotone-v4',log_features=[],currency_invariant=True,
        monotonic_constraints={'credit_score':1,'loan_to_income':-1,'previous_defaults':-1,'employment_years':1,'credit_history_years':1},
        constraint_scope='Project modelling assumptions, not published lender criteria or proof of Indian-market calibration')
    rows=x.to_dict('records');matrix=np.array([vector(row,model) for row in rows])
    model['derived_ranges']={name:[float((x.iloc[fit][numerator]/x.iloc[fit].annual_income).min()),float((x.iloc[fit][numerator]/x.iloc[fit].annual_income).max())]
                             for name,numerator in [('loan_to_income','loan_amount')]+([('debt_to_income','current_debt')] if key=='us_ca' else [])}
    scaler=StandardScaler().fit(matrix[fit]);classifier=LogisticRegression(C=1,max_iter=2500,random_state=42).fit(scaler.transform(matrix[fit]),y.iloc[fit])
    calibrator=LogisticRegression(C=1e6,max_iter=1000).fit(classifier.decision_function(scaler.transform(matrix[cal])).reshape(-1,1),y.iloc[cal])
    unconstrained_p=calibrator.predict_proba(classifier.decision_function(scaler.transform(matrix[test])).reshape(-1,1))[:,1]
    if currency_invariant:
        bounds=[(0,None) if model['monotonic_constraints'].get(name)==1 else (None,0) if model['monotonic_constraints'].get(name)==-1 else (None,None) for name in model['features']]
        coefficients,intercept=constrained_logistic(scaler.transform(matrix[fit]),y.iloc[fit],bounds)
        classifier.coef_=coefficients.reshape(1,-1);classifier.intercept_=np.array([intercept])
        slope,offset=constrained_logistic(classifier.decision_function(scaler.transform(matrix[cal])).reshape(-1,1),y.iloc[cal],[(0,None)],regularization=1e-6)
        calibrator.coef_=slope.reshape(1,-1);calibrator.intercept_=np.array([offset])
    p=calibrator.predict_proba(classifier.decision_function(scaler.transform(matrix[test])).reshape(-1,1))[:,1]
    baseline=np.full(len(test),float(y.iloc[fit].mean()))
    def metrics(values):return dict(roc_auc=float(roc_auc_score(y.iloc[test],values)),brier_score=float(brier_score_loss(y.iloc[test],values)),log_loss=float(log_loss(y.iloc[test],values)),
                                    balanced_accuracy=float(balanced_accuracy_score(y.iloc[test],values>=.5)),confusion_matrix=confusion_matrix(y.iloc[test],values>=.5,labels=[0,1]).tolist())
    metadata_path=path.parent/spec['metadata'];metadata=json.loads(metadata_path.read_text(encoding='utf8'))
    if '1 = approved' not in metadata['description'] and key=='taweilo':raise ValueError('Verify the author approval-label definition')
    report=dict(original_rows=len(raw),used_rows=len(x),excluded_rows=int((~valid).sum()),original_missing=int(raw.isna().sum().sum()),original_duplicates=int(raw.duplicated().sum()),
                labels={str(k):int(v) for k,v in y.value_counts().items()},split=dict(training=len(fit),calibration=len(cal),test=len(test),method='Grouped 60/20/20 random split; identical feature profiles stay in one partition; seeds 42/43'),
                heldout=metrics(p),baseline=metrics(baseline),group_overlap=bool(set(groups[fit])&set(groups[test]) or set(groups[fit])&set(groups[cal]) or set(groups[cal])&set(groups[test])),
                default_flag_outcomes=pd.crosstab(x.previous_defaults,y).to_dict(),raw_credit_score_means=raw.groupby('loan_status').credit_score.mean().to_dict(),
                excluded_inputs=['age','gender','education','customer_id','interest_rate','provided debt/payment/loan ratios'],
                source_license=metadata.get('licenseName'),calibration_bins=[])
    if currency_invariant:report['unconstrained_comparator']=metrics(unconstrained_p)
    if currency_invariant:report['excluded_inputs'].append('home_ownership (removed synthetic housing association)')
    for start in np.arange(0,1,.1):
        mask=(p>=start)&(p<start+.1)
        if mask.any():report['calibration_bins'].append(dict(lower=round(float(start),1),count=int(mask.sum()),mean_probability=float(p[mask].mean()),observed_approval=float(y.iloc[test].to_numpy()[mask].mean())))
    model.update(status='experimental',trained_at_utc=datetime.now(timezone.utc).isoformat(),mean=scaler.mean_.tolist(),scale=scaler.scale_.tolist(),coefficients=classifier.coef_[0].tolist(),intercept=float(classifier.intercept_[0]),
                 calibration_coefficient=float(calibrator.coef_[0][0]),calibration_intercept=float(calibrator.intercept_[0]),evaluation=report,
                 source=dict(url=spec['source'],file=str(path.relative_to(ROOT)).replace('\\','/'),sha256=hashlib.sha256(path.read_bytes()).hexdigest(),metadata_sha256=hashlib.sha256(metadata_path.read_bytes()).hexdigest()),
                 limitations=['Synthetic generator labels, not real bank outcomes.','No applicability to Indian lenders, secured home loans, vehicle loans or gold loans.','Loan purpose is not a distinct bank product type.',
                              'Random synthetic holdouts do not establish external calibration, fairness or real-world approval accuracy.','Pre-generated synthetic neighbours may cross partitions even though identical feature profiles do not.'])
    if currency_invariant:model['limitations']+=['Only loan/annual-income ratio represents money. Common currency scaling leaves the prediction unchanged; this does not establish Indian-market calibration.']
    if report['group_overlap'] or report['heldout']['roc_auc']<=.6 or report['heldout']['brier_score']>=report['baseline']['brier_score']:model['status']='evaluation_failed'
    output_key='taweilo_inr' if currency_invariant else key
    dest=ROOT/'data/approval_research'/output_key;dest.mkdir(parents=True,exist_ok=True)
    examples=[]
    for position,index in enumerate(test):
        row=rows[index]
        if any(not f['min']<=row[f['name']]<=f['max'] for f in fields if f['type']=='number'):continue
        if any(not bounds[0]<=row['loan_amount' if name=='loan_to_income' else 'current_debt']/row['annual_income']<=bounds[1] for name,bounds in model['derived_ranges'].items()):continue
        examples.append(dict(application=dict(dataset_id=key,currency=model['currency'],acknowledge_synthetic=True,values=row),expected_probability=float(p[position])))
        if len(examples)==10:break
    (dest/'verification.json').write_text(json.dumps(examples,indent=2),encoding='utf8')
    (dest/'audit.json').write_text(json.dumps(report,indent=2,allow_nan=False),encoding='utf8')
    target=model_path(output_key);pending=target.with_suffix('.pending');pending.write_text(json.dumps(model,indent=2,allow_nan=False),encoding='utf8');pending.replace(target)
    print(json.dumps(dict(dataset=key,status=model['status'],rows=len(x),excluded=report['excluded_rows'],heldout=report['heldout'],baseline=report['baseline']),indent=2),flush=True)


if __name__=='__main__':
    for key in SPECS:train(key)
