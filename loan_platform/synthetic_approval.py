"""Inference for two separate synthetic datasets. No Indian lender applicability."""
import json
import math
from pathlib import Path
from typing import Literal
from pydantic import BaseModel,ConfigDict
from loan_platform.approval_model import sigmoid

ROOT=Path(__file__).resolve().parents[1]
SPECS={
 'taweilo':dict(file='loan_data.csv',title='Loan Approval Classification — 45k',currency='dataset_units',
   source='https://www.kaggle.com/datasets/taweilo/loan-approval-classification-data',
   numeric={'annual_income':'person_income','loan_amount':'loan_amnt','credit_score':'credit_score','employment_years':'person_emp_exp','credit_history_years':'cb_person_cred_hist_length'},
   categorical={'loan_purpose':'loan_intent','home_ownership':'person_home_ownership'},flag='previous_loan_defaults_on_file',metadata='taweilo_metadata.json'),
 'us_ca':dict(file='Loan_Approval_US_CA_DATASET.csv',title='Synthetic US/Canada — 50k',currency='USD',
   source='https://www.kaggle.com/datasets/parthpatel2130/realistic-loan-approval-dataset-us-and-canada',
   numeric={'annual_income':'annual_income','loan_amount':'loan_amount','credit_score':'credit_score','employment_years':'years_employed','credit_history_years':'credit_history_years',
            'savings_assets':'savings_assets','current_debt':'current_debt','delinquencies':'delinquencies_last_2yrs','derogatory_marks':'derogatory_marks'},
   categorical={'loan_purpose':'loan_intent','occupation':'occupation_status','product_type':'product_type'},flag='defaults_on_file',metadata='parthpatel2130_metadata.json')}


class SyntheticApplication(BaseModel):
    model_config=ConfigDict(extra='forbid',allow_inf_nan=False)
    dataset_id:Literal['taweilo','us_ca']
    acknowledge_synthetic:Literal[True]
    currency:Literal['dataset_units','USD']
    values:dict


def model_path(dataset_id):return ROOT/'data/models'/f'approval_synthetic_{dataset_id}.json'


def load(dataset_id):
    if dataset_id not in SPECS:raise ValueError('Unknown dataset')
    artifact=json.loads(model_path(dataset_id).read_text(encoding='utf8'))
    if artifact.get('schema_version')!='synthetic-approval-v1' or artifact.get('status')!='experimental':raise ValueError('Model unavailable')
    return artifact


def registry():
    models=[]
    for key,spec in SPECS.items():
        try:
            model=load(key)
            example=json.loads((ROOT/'data/approval_research'/key/'verification.json').read_text(encoding='utf8'))[0]['application']['values']
            models.append({k:model[k] for k in ('dataset_id','title','currency','fields','evaluation','limitations','source','synthetic','model_id')}|dict(available=True,example=example))
        except (OSError,ValueError):models.append(dict(dataset_id=key,title=spec['title'],available=False))
    return models


def vector(values,model):
    features={}
    for field in model['fields']:
        name=field['name'];value=values[name]
        if field['type']=='number':features[name]=float(value)
        elif field['type']=='boolean':features[name]=int(value)
        else:
            for option in field['options']:features[name+'='+option]=int(value==option)
    features['loan_to_income']=values['loan_amount']/values['annual_income']
    if 'current_debt' in values:features['debt_to_income']=values['current_debt']/values['annual_income']
    return [math.log1p(features[name]) if name in model['log_features'] else features[name] for name in model['features']]


def predict_synthetic(body:SyntheticApplication):
    model=load(body.dataset_id)
    if body.currency!=model['currency']:raise ValueError('Use the dataset currency; INR conversion is not supported')
    return predict_values(body.values,model)


def predict_values(values,model):
    fields={f['name']:f for f in model['fields']}
    if set(values)!=set(fields):raise ValueError('Provide exactly the fields in this model contract')
    outside=[]
    for name,field in fields.items():
        value=values[name]
        if field['type']=='number':
            if isinstance(value,bool) or not isinstance(value,(int,float)) or not math.isfinite(value):raise ValueError('Invalid numeric input')
            if name in ('annual_income','loan_amount') and value<=0:raise ValueError('Amounts must be positive')
            if value<field['min'] or value>field['max']:outside.append(name)
        elif field['type']=='boolean':
            if not isinstance(value,bool):raise ValueError('Provide explicit boolean answers')
        elif value not in field['options']:raise ValueError('Unknown category: '+name)
    for name,bounds in model.get('derived_ranges',{}).items():
        value=values['loan_amount' if name=='loan_to_income' else 'current_debt']/values['annual_income']
        if not bounds[0]<=value<=bounds[1]:outside.append(name)
    result=dict(dataset_id=model['dataset_id'],model_id=model['model_id'],synthetic=True,applicable_to_indian_banks=False,
                status='out_of_training_range' if outside else 'experimental',approval_probability=None,out_of_range_fields=outside,factors=[])
    if outside:return result
    x=vector(values,model);contributions=[(v-model['mean'][i])/model['scale'][i]*model['coefficients'][i] for i,v in enumerate(x)]
    score=(model['intercept']+sum(contributions))*model['calibration_coefficient']+model['calibration_intercept']
    result['approval_probability']=round(sigmoid(score),6)
    factors=[]
    for name,value in zip(model['features'],contributions):
        adjusted=value*model['calibration_coefficient']
        if '=' in name and values[name.split('=',1)[0]]!=name.split('=',1)[1]:continue
        factors.append(dict(feature=name.split('=',1)[0],direction='raises' if adjusted>0 else 'lowers' if adjusted<0 else 'neutral',contribution=round(adjusted,5)))
    result['factors']=sorted(factors,key=lambda f:abs(f['contribution']),reverse=True)[:5]
    return result
