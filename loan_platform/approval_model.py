"""Dependency-free inference using a local, transparent logistic JSON artifact."""
import json
import math
from pathlib import Path
from typing import Literal
from pydantic import BaseModel,ConfigDict,Field

PATH=Path(__file__).resolve().parents[1]/'data/models/approval_research.json'


class ResearchApplication(BaseModel):
    model_config=ConfigDict(extra='forbid',allow_inf_nan=False)
    market:Literal['US_historical_Boston']
    category:Literal['home']
    currency:Literal['USD']
    acknowledge_research_scope:Literal[True]
    loan_amount:float=Field(gt=0,le=1e8)
    annual_income:float=Field(gt=0,le=1e8)
    property_price:float=Field(gt=0,le=1e8)
    term_months:int=Field(ge=6,le=600)
    self_employed:bool
    bankruptcy_record:bool
    credit_history_clean:bool


def load_model():
    model=json.loads(PATH.read_text(encoding='utf8'))
    if model.get('schema_version')!='approval-research-v1' or model.get('status')!='experimental':raise ValueError('No usable research model')
    return model


def model_info():
    try:model=load_model()
    except (OSError,ValueError):return dict(available=False,status='unavailable',applicable_to_indian_banks=False)
    return {k:model[k] for k in ('model_id','trained_at_utc','status','market','category','currency','features','limitations','evaluation')}|dict(available=True,applicable_to_indian_banks=False)


def sigmoid(value):
    return 1/(1+math.exp(-value)) if value>=0 else math.exp(value)/(1+math.exp(value))


def predict(application:ResearchApplication):
    model=load_model()
    values=dict(loan_to_annual_income=application.loan_amount/application.annual_income,
                loan_to_price=application.loan_amount/application.property_price,term_months=application.term_months,
                self_employed=int(application.self_employed),bankruptcy_record=int(application.bankruptcy_record),credit_history_clean=int(application.credit_history_clean))
    outside=[name for name,value in values.items() if not model['feature_ranges'][name][0]<=value<=model['feature_ranges'][name][1]]
    result=dict(model_id=model['model_id'],status='out_of_training_range' if outside else 'experimental',approval_probability=None,
                applicable_to_indian_banks=False,market=model['market'],out_of_range_fields=outside,limitations=model['limitations'],factors=[])
    if outside:return result
    contributions=[]
    for index,name in enumerate(model['features']):
        standardized=(values[name]-model['scaler_mean'][index])/model['scaler_scale'][index]
        contribution=standardized*model['coefficients'][index]
        contributions.append(contribution)
        calibrated=contribution*model['calibration_coefficient']
        result['factors'].append(dict(feature=name,value=values[name],direction='raises' if calibrated>0 else 'lowers' if calibrated<0 else 'neutral',
                                     log_odds_contribution=round(calibrated,5),note='Association relative to the training mean, not a causal effect or lender rule.'))
    score=(model['intercept']+sum(contributions))*model['calibration_coefficient']+model['calibration_intercept']
    result['approval_probability']=round(sigmoid(score),6)
    return result
