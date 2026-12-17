"""HTTP adapter around the existing V3 engine. Original source records remain intact."""
import json
import math
import re
import sys
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from loan_platform.catalogue import CATEGORIES, category_records, coverage, recover_sources
from loan_platform.category_engine import apply_personal_conditions, evaluate_rules
from loan_platform.profile_fields import fields_for
from loan_platform.banks import bank_directory, RBI_SOURCE
from loan_platform.ranking import rank_results
from loan_platform.approval_model import ResearchApplication,model_info,predict
from loan_platform.synthetic_approval import SyntheticApplication,registry,predict_synthetic
from loan_platform.document_checklists import checklists
from loan_platform.approval_probability import ApprovalApplication,model_info as approval_info,predict as approval_predict

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import eligibility_engine_v3 as engine

app = FastAPI(title="Loan processing service", docs_url="/docs")
Category = Literal["personal", "home", "education", "vehicle", "gold"]
DISCLAIMER = "Published-criteria screening only; this is not loan approval. Rates and costs are estimates."


class Profile(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)
    age: int | None = Field(None, ge=0, le=100)
    monthly_income: float | None = Field(None, ge=0, le=1e9)
    employment_type: Literal["corporate", "government", "salaried", "self_employed"] | None = None
    total_work_experience_months: int | None = Field(None, ge=0, le=1000)
    current_employer_experience_months: int | None = Field(None, ge=0, le=1000)
    credit_score: int | None = Field(None, ge=300, le=900)
    axis_customer: bool | None = None
    kotak_salary_account: bool | None = None
    business_experience_months: int | None = Field(None, ge=0, le=1000)
    resident_indian: bool | None = None
    indian_national: bool | None = None
    admission_secured: bool | None = None
    co_borrower_available: bool | None = None
    steady_income: bool | None = None
    vehicle_type: Literal["new_car", "used_car", "two_wheeler"] | None = None
    loan_amount: float = Field(gt=0, le=1e9)
    loan_tenure_months: int = Field(ge=1, le=600)


class Evaluation(BaseModel):
    model_config = ConfigDict(extra="forbid")
    profile: Profile
    category: Category = "personal"
    product_ids: list[str] | None = Field(None, min_length=1, max_length=50)
    priority: Literal['compatibility','interest_rate','monthly_emi','processing_fee','processing_time','approval_probability'] = 'compatibility'


class Emi(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)
    principal: float = Field(gt=0, le=1e9)
    annual_rate: float = Field(ge=0, le=100)
    months: int = Field(ge=1, le=600)


class ProductComparison(BaseModel):
    model_config=ConfigDict(extra='forbid')
    category:Category='personal'
    product_ids:list[str]=Field(min_length=2,max_length=6)


@app.post('/compare-products')
def compare_products(body:ProductComparison):
    if len(set(body.product_ids))!=len(body.product_ids):raise HTTPException(400,'Choose distinct products')
    catalogue={p['id']:p for p in products()}
    if any(key not in catalogue for key in body.product_ids):raise HTTPException(404,'Unknown product')
    selected=[catalogue[key] for key in body.product_ids]
    if any(p['category']!=body.category for p in selected):raise HTTPException(400,'Choose products from the same loan category')
    return dict(category=body.category,mode='published_terms',profile_required=False,products=selected)


def display_record(value):
    """Keep long scraped navigation out of mobile rendering; full records stay on disk."""
    if isinstance(value, dict):
        return {k: display_record(v) for k, v in value.items() if k not in ("raw_evidence", "evidence")}
    if isinstance(value, list):
        return [display_record(v) for v in value]
    return value[:800] + "… [full evidence retained in the source file]" if isinstance(value, str) and len(value) > 800 else value


def products():
    records = []
    files = sorted((ROOT / "data" / "normalized").glob("*_personal_loan_normalized_v2.json"))
    for file in files:
        name = file.name
        raw = json.loads((ROOT / "data" / "normalized" / name).read_text(encoding="utf-8"))
        adapted = engine.adapt_loan(raw)
        product_id = name.removesuffix("_personal_loan_normalized_v2.json")
        review_notes = []
        if product_id in ('icici_bank', 'kotak_mahindra_bank'):
            credit = adapted.setdefault('eligibility', {}).setdefault('credit_score', {})
            credit['preferred'] = credit.get('minimum')
            credit['minimum'] = None
            review_notes.append('Saved source wording describes the credit score as preferred/good, not an unconditional minimum. The legacy normalized threshold is not used as a rejection rule.')
        if name.startswith("state_bank_of_india"):
            evidence_file = ROOT / "data" / "processed" / "sbi" / "sbi_personal_loan.json"
            if evidence_file.exists():
                evidence = json.loads(evidence_file.read_text(encoding="utf-8")).get("interest_rate", {})
                if "starting from" in str(evidence.get("original_text", "")).lower():
                    adapted["interest_rate"]["rate_type"] = "starting_rate"
                    adapted["interest_rate"]["evidence"] = evidence
        records.append({"id": product_id,
                        "lender": raw["lender"], "product_name": raw["product_name"],
                        "category": "personal", "terms": display_record(adapted),
                        "sources": recover_sources(raw, product_id),
                        "evaluation_available": raw.get("data_quality", {}).get("status") != "insufficient_source_evidence",
                        "data_status": raw.get("data_quality", {}).get("status", "historical_snapshot"),
                        "source_file": "data/normalized/" + name,
                        "review_notes": review_notes,
                        "validation": raw.get("validation", raw.get("data_quality", {})), "raw": display_record(raw)})
    for raw in category_records():
        adapted = engine.adapt_product_schema(raw)
        supported = raw['category'] != 'personal' or any(rule['operator'] != 'confirmation' for rule in raw['rules'])
        supported = supported and raw['product'].get('screening_available', True)
        records.append(dict(id=raw['id'], lender=raw['lender'], product_name=raw['product_name'], category=raw['category'],
                            terms=adapted, sources=raw['sources'], validation={'status': 'partial_published_criteria', 'warnings': raw['notes']},
                            evaluation_available=supported, data_status='partial_published_criteria' if supported else 'insufficient_eligibility_evidence', source_file=f"data/catalogue/{raw['id']}.json", raw=raw))
    return sorted(records, key=lambda p:(p['category'],p['lender'].casefold(),not p['evaluation_available'],p['product_name']))


def emi(principal, annual_rate, months):
    r = annual_rate / 1200
    payment = principal / months if r == 0 else principal * r / (-math.expm1(-months * math.log1p(r)))
    total = payment * months
    return {"monthly_emi": round(payment, 2), "total_repayment": round(total, 2),
            "total_interest": round(total - principal, 2), "principal": principal,
            "annual_rate": annual_rate, "months": months, "estimate": True}


def evaluate(profile, product):
    user = profile.model_dump(exclude_none=True)
    loan = product["terms"]
    reviewed_record = product['raw'].get('schema_version') == 'category-v1'
    result = evaluate_rules(user, product['raw']) if reviewed_record else engine.evaluate_bank(user, loan)
    # V3's CLI omits unpublished criteria; the API explicitly reports them.
    checks = result["checks"]
    if product['category'] == 'personal' and not reviewed_record:
        apply_personal_conditions(user, product, checks)
    if product["id"] == "state_bank_of_india":
        source_conditions = json.dumps(product["raw"].get("eligibility", {})).lower()
        if profile.employment_type == "government" and profile.age is not None and profile.age > 60 and "case-to-case" in source_conditions:
            for check in checks:
                if check["name"] == "Age":
                    check.update(status="UNKNOWN", explanation="The source allows case-by-case consideration for government/defence employees above 60. Lender confirmation is required.")
        amount_wording = json.dumps(product["raw"].get("product", {}).get("loan_amount", {})).lower()
        if "30-times" in amount_wording or "emi/nmi" in amount_wording:
            checks.append({"name": "Published amount conditions", "status": "UNKNOWN",
                           "explanation": "The source also limits borrowing by EMI/NMI and 30-times net monthly income. Net-income and existing-obligation assessment requires lender confirmation; the headline maximum is not unconditional."})
    names = ("Age", "Monthly Income", "Employment", "Loan Amount", "Total Work Experience",
             "Current Employer Experience", "Credit Score", "Loan Tenure") if product['category'] == 'personal' else ("Loan Amount", "Loan Tenure")
    for name in names:
        if not any(c["name"] == name for c in checks):
            checks.append({"name": name, "status": "UNKNOWN", "explanation": "No usable published rule is available."})
    tenure = loan.get("tenure", {})
    if tenure.get("conflict"):
        for check in checks:
            if check["name"] == "Loan Tenure":
                check.update(status="UNKNOWN", explanation="Published tenure ranges conflict. Confirm the applicable range with the lender.")
    checks.append({"name": "Lender decision", "status": "INFO",
                   "explanation": "This screens the available published criteria. Final underwriting and remaining source conditions require lender confirmation."})
    states = {c["status"] for c in checks}
    result["overall_status"] = (engine.NOT_ELIGIBLE if "FAIL" in states else
                                 engine.CONDITIONAL if "UNKNOWN" in states else engine.ELIGIBLE)
    if not product['evaluation_available']:
        result['overall_status'] = engine.INSUFFICIENT_DATA
    result.update(product_id=product["id"], sources=product["sources"], disclaimer=DISCLAIMER,
                  terms=loan, validation=product["validation"], category=product['category'],
                  evaluation_available=product['evaluation_available'])
    rate = loan.get("interest_rate", {}).get("starting_rate")
    if rate is None:
        rate = loan.get("interest_rate", {}).get("min")
    repayment = product['raw'].get('repayment_type', 'emi')
    result['repayment_type'] = repayment
    result['published_product'] = product['raw'].get('product', {}) if product['category'] != 'personal' else None
    result["cost"] = emi(profile.loan_amount, rate, profile.loan_tenure_months) if rate is not None and repayment == 'emi' and product['evaluation_available'] else None
    fee = product["raw"].get("product", product["raw"]).get("processing_fee", {})
    fee_cap = fee.get("maximum_amount", fee.get("max"))
    if fee.get('fixed_amount') is not None:
        fee_cap = fee['fixed_amount']
    if fee.get("percentage") is not None:
        fee_cap = profile.loan_amount * fee["percentage"] / 100
        minimum = fee.get("minimum_amount", fee.get("min"))
        if minimum is None:
            evidence = re.search(r"minimum\s*[^\d]{0,12}([\d,]+)", str(fee.get("original_text", "")), re.I)
            minimum = float(evidence.group(1).replace(",", "")) if evidence else None
        if minimum is not None:
            fee_cap = max(fee_cap, minimum)
        maximum = fee.get("maximum_amount", fee.get("max"))
        if maximum is not None:
            fee_cap = min(fee_cap, maximum)
    # Caps and "up to" percentages are bounds, never an exact quoted fee.
    result["processing_fee"] = {"published": fee, "estimate": None, "published_fee_cap_scenario": fee_cap,
                                "note": "Published fee conditions, waivers and taxes apply. Exact fee and total borrowing cost are unknown."}
    result["repayment_plus_fee_cap_excluding_taxes"] = (round(result["cost"]["total_repayment"] + fee_cap, 2)
                                                        if result["cost"] and fee_cap is not None else None)
    result["assumptions"] = ["EMI uses the published starting/minimum rate, not a personalized offer.",
                             "Processing fees, GST and other charges are excluded from repayment estimates.",
                             "Source records are historical snapshots, not live verified offers."]
    result["unknown_count"] = sum(c["status"] == "UNKNOWN" for c in checks)
    result["reasons"] = [c["explanation"] for c in checks if c["status"] in ("FAIL", "UNKNOWN")]
    return result


@app.get("/health")
def health():
    return {"status": "ok", "products": len(products())}


@app.get("/products")
def get_products(employment_type: Literal["corporate", "government", "salaried", "self_employed"] | None = None, category: Category | None = None):
    records = products()
    if category:
        records = [p for p in records if p['category'] == category]
    if employment_type:
        def compatible(product):
            if product['category'] != 'personal':
                return True
            if product['raw'].get('schema_version') == 'category-v1':
                checks = evaluate_rules({'employment_type':employment_type},product['raw'])['checks']
                return not any(c.get('field')=='employment_type' and c['status']=='FAIL' for c in checks)
            return engine.check_employment({"employment_type":employment_type}, product['terms'])[0] != engine.FAIL
        records = [p for p in records if compatible(p)]
    return records


@app.get('/categories')
def get_categories():
    return coverage(products())


@app.get('/lenders')
def get_lenders():
    report = ROOT/'data'/'refresh_reports'/'personal_collection_latest.json'
    attempts = json.loads(report.read_text(encoding='utf-8')) if report.exists() else []
    banks = bank_directory(products(), attempts)
    return dict(scope='RBI-listed public and private sector banks; other bank classes are outside this coverage target',
                directory_source=RBI_SOURCE, directory_checked_on='2026-11-16', total_banks=len(banks),
                represented_banks=sum(b['product_count']>0 for b in banks),
                evaluable_banks=sum(b['evaluation_count']>0 for b in banks), banks=banks)


@app.get('/profile-fields')
def get_profile_fields(category: Category = 'personal'):
    return fields_for(category, products())


@app.get('/documents')
def get_documents(category:Category,product_id:str|None=None):
    if product_id:
        product=next((p for p in products() if p['id']==product_id),None)
        if not product:raise HTTPException(404,'Unknown product')
        if product['category']!=category:raise HTTPException(400,'Product/category mismatch')
    return checklists(category,product_id,catalogue=products())


@app.post("/emi")
def calculate(body: Emi):
    return emi(body.principal, body.annual_rate, body.months)


@app.get('/approval-research/model')
def approval_model_info():
    return model_info()


@app.get('/approval-lab/models')
def synthetic_models():return registry()


@app.get('/approval-probability/model')
def approval_probability_model():return approval_info()


@app.post('/approval-probability/predict')
def approval_probability_predict(body:ApprovalApplication):
    try:return approval_predict(body)
    except (ValueError,OSError,KeyError) as exc:raise HTTPException(400,str(exc))


@app.post('/approval-lab/predict')
def synthetic_prediction(body:SyntheticApplication):
    try:return predict_synthetic(body)
    except FileNotFoundError:raise HTTPException(503,'Synthetic model unavailable')
    except (ValueError,KeyError):raise HTTPException(400,'Invalid model inputs or unavailable model')


@app.post('/approval-research/predict')
def approval_research_predict(body:ResearchApplication):
    try:return predict(body)
    except (OSError,ValueError):raise HTTPException(503,'Research model unavailable')


@app.post("/evaluate")
def evaluate_all(body: Evaluation):
    available = products()
    ids = {p["id"] for p in available}
    if body.product_ids and not set(body.product_ids) <= ids:
        raise HTTPException(404, "Unknown product ID")
    if body.product_ids and any(p['category'] != body.category for p in available if p['id'] in body.product_ids):
        raise HTTPException(400, 'Compare products within the same loan category')
    results = [evaluate(body.profile, p) for p in available if p['category'] == body.category and
               (p['id'] in body.product_ids if body.product_ids else p['evaluation_available'])]
    return rank_results(results,body.priority)
