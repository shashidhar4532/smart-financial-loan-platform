"""Single 45k experimental model; INR interface without assuming dataset currency."""
import json
from typing import Literal
from pydantic import BaseModel,ConfigDict
from loan_platform.synthetic_approval import ROOT,predict_values


class ApprovalApplication(BaseModel):
    model_config=ConfigDict(extra='forbid',allow_inf_nan=False)
    currency:Literal['INR']='INR'
    values:dict


def load_model():
    model=json.loads((ROOT/'data/models/approval_synthetic_taweilo_inr.json').read_text(encoding='utf8'))
    if model.get('status')!='experimental' or model.get('model_id')!='taweilo-ratio-inr-monotone-v4' or not model.get('currency_invariant'):
        raise ValueError('Approval model unavailable')
    if model.get('calibration_coefficient',-1)<0:raise ValueError('Invalid monotonic calibration')
    for feature,direction in {'credit_score':1,'loan_to_income':-1,'previous_defaults':-1,'employment_years':1,'credit_history_years':1}.items():
        if model.get('monotonic_constraints',{}).get(feature)!=direction or model['coefficients'][model['features'].index(feature)]*direction<0:
            raise ValueError('Invalid monotonic model')
    return model


def model_info():
    try:
        model=load_model();fields=[]
        for field in model['fields']:
            field=dict(field)
            if field['name']=='annual_income':field.update(name='monthly_income',min=field['min']/12,max=field['max']/12)
            if field['name']=='credit_score':field.update(min=300,max=900,training_min=field['min'],training_max=field['max'])
            fields.append(field)
        return dict(available=True,title='Loan approval probability',currency='INR',synthetic=True,experimental=True,
                    model_id=model['model_id'],source_rows=model['evaluation']['original_rows'],fields=fields,
                    example=dict(monthly_income=50000,loan_amount=200000,credit_score=700,employment_years=5,
                                 credit_history_years=8,previous_defaults=False,loan_purpose='PERSONAL'))
    except (OSError,ValueError,KeyError):return dict(available=False,title='Loan approval probability')


def predict(body:ApprovalApplication):
    values=dict(body.values)
    # Backward-compatible requests may still contain this old form field. It is
    # explicitly ignored, never used as a positive or negative approval signal.
    housing=values.pop('home_ownership',None)
    if housing is not None and housing not in ('RENT','OWN','MORTGAGE','OTHER'):raise ValueError('Unknown housing option')
    if 'annual_income' in values or 'monthly_income' not in values:raise ValueError('Provide monthly income in INR')
    income=values.pop('monthly_income')
    if isinstance(income,bool) or not isinstance(income,(float,int)):raise ValueError('Invalid monthly income')
    values['annual_income']=income*12
    model=load_model();adjustments=[]
    credit=values.get('credit_score')
    if isinstance(credit,(int,float)) and not isinstance(credit,bool) and 300<=credit<=900:
        field=next(field for field in model['fields'] if field['name']=='credit_score')
        bounded=min(field['max'],max(field['min'],credit))
        if bounded!=credit:
            adjustments.append(dict(field='credit_score',provided=credit,model_value=bounded,training_min=field['min'],training_max=field['max']))
            values['credit_score']=bounded
    result=predict_values(values,model);result['currency']='INR';result['input_adjustments']=adjustments
    if housing is not None:result['ignored_inputs']=['home_ownership']
    result['limited_feature_effects']=[name for name in ('credit_score','loan_to_income','employment_years','credit_history_years') if abs(model['coefficients'][model['features'].index(name)])<1e-10]
    result['out_of_range_fields']=['monthly_income' if name=='annual_income' else name for name in result['out_of_range_fields']]
    return result
