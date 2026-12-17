"""Train a historical US mortgage research model; never an Indian-bank model."""
import hashlib
import json
from datetime import datetime,timezone
from pathlib import Path
import numpy as np
import pandas as pd
import pyreadr
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GroupShuffleSplit
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import roc_auc_score,brier_score_loss,log_loss,accuracy_score,balanced_accuracy_score,confusion_matrix

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data/approval_research'
MODEL=ROOT/'data/models/approval_research.json'
FEATURES=['loan_to_annual_income','loan_to_price','term_months','self_employed','bankruptcy_record','credit_history_clean']


def train():
    source=json.loads((DATA/'source.json').read_text(encoding='utf8'))
    raw=DATA/source['file']
    if hashlib.sha256(raw.read_bytes()).hexdigest()!=source['sha256']:raise ValueError('Source hash mismatch')
    frame=pyreadr.read_r(str(raw))['loanapp']
    if not frame.action.isin([1,2,3]).all() or not ((frame.action.isin([1,2])).astype(int)==frame.approve).all():
        raise ValueError('Approval label does not agree with documented action codes')
    x=pd.DataFrame(dict(loan_to_annual_income=frame.loanamt/frame.appinc,loan_to_price=frame.loanamt/frame.price,
                        term_months=frame.term,self_employed=frame['self'],bankruptcy_record=frame.pubrec,credit_history_clean=frame.chist))
    valid=np.isfinite(x).all(axis=1)&(x.loan_to_annual_income>0)&(x.loan_to_annual_income<=50)&(x.loan_to_price>0)&(x.loan_to_price<=2)&x.term_months.between(6,600)
    for field in FEATURES[3:]:valid &=x[field].isin([0,1])
    # Check that the documented price unit agrees with the source's derived ratio.
    if not np.allclose(x.loc[valid,'loan_to_price'],frame.loc[valid,'loanprc'],atol=.00001):raise ValueError('Property-price units do not agree with loanprc')
    x=x.loc[valid].reset_index(drop=True);y=frame.loc[valid,'approve'].astype(int).reset_index(drop=True)
    groups=pd.util.hash_pandas_object(x,index=False).to_numpy()
    remaining,test=next(GroupShuffleSplit(n_splits=1,test_size=.2,random_state=42).split(x,y,groups))
    fit,cal=next(GroupShuffleSplit(n_splits=1,test_size=.25,random_state=43).split(x.iloc[remaining],y.iloc[remaining],groups[remaining]))
    fit,cal=remaining[fit],remaining[cal]
    for indices in (fit,cal,test):
        counts=y.iloc[indices].value_counts()
        if len(counts)!=2 or counts.min()<20:raise ValueError('Too few labels in a split for meaningful evaluation')
    assert not(set(groups[fit])&set(groups[cal]) or set(groups[fit])&set(groups[test]) or set(groups[cal])&set(groups[test]))
    scaler=StandardScaler().fit(x.iloc[fit]);base=LogisticRegression(C=1,max_iter=2000,random_state=42).fit(scaler.transform(x.iloc[fit]),y.iloc[fit])
    calibrator=LogisticRegression(C=1e6,max_iter=2000).fit(base.decision_function(scaler.transform(x.iloc[cal])).reshape(-1,1),y.iloc[cal])
    predicted=calibrator.predict_proba(base.decision_function(scaler.transform(x.iloc[test])).reshape(-1,1))[:,1]
    baseline=np.full(len(test),float(y.iloc[fit].mean()))
    def metrics(p):
        return dict(roc_auc=float(roc_auc_score(y.iloc[test],p)),brier_score=float(brier_score_loss(y.iloc[test],p)),
                    log_loss=float(log_loss(y.iloc[test],p)),accuracy=float(accuracy_score(y.iloc[test],p>=.5)),
                    balanced_accuracy=float(balanced_accuracy_score(y.iloc[test],p>=.5)),confusion_matrix=confusion_matrix(y.iloc[test],p>=.5,labels=[0,1]).tolist())
    report=dict(source=source,documentation_url='https://justinmshea.github.io/wooldridge/reference/loanapp.html',original_rows=len(frame),used_rows=len(x),excluded_rows=int((~valid).sum()),
                split=dict(training=len(fit),calibration=len(cal),test=len(test),method='60/20/20 grouped random split; identical feature vectors cannot cross splits; seeds 42/43'),
                label_counts={str(k):int(v) for k,v in y.value_counts().items()},heldout=metrics(predicted),baseline=metrics(baseline),
                uncalibrated_brier_score=float(brier_score_loss(y.iloc[test],base.predict_proba(scaler.transform(x.iloc[test]))[:,1])),calibration_bins=[])
    for start in np.arange(0,1,.1):
        mask=(predicted>=start)&(predicted<start+.1)
        if mask.any():report['calibration_bins'].append(dict(lower=round(float(start),1),count=int(mask.sum()),mean_prediction=float(predicted[mask].mean()),observed_approval=float(y.iloc[test].to_numpy()[mask].mean())))
    usable=report['heldout']['roc_auc']>.6 and report['heldout']['brier_score']<report['baseline']['brier_score']
    artifact=dict(schema_version='approval-research-v1',model_id='loanapp-logistic-sigmoid-v1',trained_at_utc=datetime.now(timezone.utc).isoformat(),
                  status='experimental' if usable else 'evaluation_failed',market='US_historical_Boston',category='home',currency='USD',features=FEATURES,
                  scaler_mean=scaler.mean_.tolist(),scaler_scale=scaler.scale_.tolist(),coefficients=base.coef_[0].tolist(),intercept=float(base.intercept_[0]),
                  calibration_coefficient=float(calibrator.coef_[0][0]),calibration_intercept=float(calibrator.intercept_[0]),
                  feature_ranges={name:[float(x.iloc[fit][name].min()),float(x.iloc[fit][name].max())] for name in FEATURES},
                  limitations=['Historical US mortgage sample; not valid for Indian banks or other loan categories.','No external, temporal or lender-specific validation.',
                               'Historical lending outcomes may reflect discrimination; excluding protected features does not establish fairness.',
                               'Public teaching sample and complete-case filtering may not represent applicants today.','Predicts an observed approval label, not disbursement, repayment or a lender commitment.'],evaluation=report)
    MODEL.parent.mkdir(parents=True,exist_ok=True)
    pending=MODEL.with_suffix('.pending');pending.write_text(json.dumps(artifact,indent=2,allow_nan=False),encoding='utf8');pending.replace(MODEL)
    report['model_sha256']=hashlib.sha256(MODEL.read_bytes()).hexdigest()
    (DATA/'evaluation.json').write_text(json.dumps(report,indent=2,allow_nan=False),encoding='utf8')
    examples=[]
    for position,index in enumerate(test):
        row=x.iloc[index]
        if any(not artifact['feature_ranges'][name][0]<=row[name]<=artifact['feature_ranges'][name][1] for name in FEATURES):continue
        if row.term_months%1:continue
        amount=float(row.loan_to_annual_income*100000)
        examples.append(dict(application=dict(market=artifact['market'],category='home',currency='USD',acknowledge_research_scope=True,
            loan_amount=amount,annual_income=100000,property_price=amount/float(row.loan_to_price),term_months=int(row.term_months),
            self_employed=bool(row.self_employed),bankruptcy_record=bool(row.bankruptcy_record),credit_history_clean=bool(row.credit_history_clean)),expected_probability=float(predicted[position])))
        if len(examples)==10:break
    (DATA/'inference_verification.json').write_text(json.dumps(examples,indent=2),encoding='utf8')
    # Retain only training features and outcome for transparent reproduction/audit.
    x.assign(approved=y,split=['train' if i in set(fit) else 'calibration' if i in set(cal) else 'test' for i in range(len(x))]).to_csv(DATA/'model_dataset.csv',index=False)
    print(json.dumps(dict(status=artifact['status'],rows=len(x),split=report['split'],heldout=report['heldout'],baseline=report['baseline']),indent=2))


if __name__=='__main__':train()
