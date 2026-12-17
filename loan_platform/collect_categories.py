"""Collect official SBI/ICICI pages; normalize only explicitly checked published statements.

No numeric rate is inferred from unrelated calculators or navigation. Failed evidence
checks retain the previous record. Run: python -m loan_platform.collect_categories
"""
import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path
import requests
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
SPECS = [
    {"category": "home", "id": "sbi_yono_home", "name": "SBI YONO Home Loan", "path": "yono/home-loan", "repayment": "emi",
     "rules": [("age", "min", 18, "Age", r"Min\s*Age\s*:\s*18\s*years"),
               ("age", "max", 70, "Age", r"Max\.?\s*Age\s*:\s*70\s*years"),
               ("loan_tenure_months", "max", 360, "Loan Tenure", r"Loan\s*Tenure\s*:\s*up\s*to\s*30\s*years"),
               ("resident_indian", "equals", True, "Resident Indian", r"Resident\s*Status\s*:\s*For\s*Resident\s*Indian\s*only")],
     "notes": ["Property title, valuation, repayment capacity and final age-at-maturity applicability require lender confirmation.", "No numeric interest rate or unconditional amount limit was established from this product page."]},
    {"category": "education", "id": "sbi_student_education", "name": "SBI Student Loan Scheme", "path": "personal-banking/loans/education-loans/student-loan-scheme", "repayment": "deferred_emi",
     "rules": [("indian_national", "equals", True, "Indian nationality", r"term\s*loan\s*granted\s*to\s*Indian\s*Nationals"),
               ("admission_secured", "equals", True, "Admission secured", r"where\s*admission\s*has\s*been\s*secured"),
               ("loan_tenure_months", "max", 180, "Loan Tenure", r"Loan\s*to\s*be\s*repaid\s*in\s*15\s*years\s*after\s*the\s*commencement\s*of\s*repayment")],
     "notes": ["Amount limits depend on course, institution and study location; do not treat one limit as universal.", "Course eligibility, co-borrower, margin and collateral requirements need lender confirmation.", "Repayment starts after study and the repayment holiday. Accrued interest may be capitalized, so an immediate-EMI calculation is not a total-cost estimate."]},
    {"category": "vehicle", "id": "sbi_new_car_vehicle", "name": "SBI New Car Loan", "path": "personal-banking/loans/auto-loans/sbi-new-car-loan-scheme", "repayment": "emi",
     "rules": [("age", "min", 21, "Age", r"individual\s*aged\s*21\s*to\s*70\s*years"),
               ("age", "max", 70, "Age", r"individual\s*aged\s*21\s*to\s*70\s*years"),
               ("loan_tenure_months", "max", 84, "Loan Tenure", r"Repayment\s*Tenure\s*\(\s*7\s*years\s*\)"),
               ("vehicle_type", "equals", "new_car", "Vehicle type", r"SBI\s*New\s*Car\s*Loan")],
     "notes": ["Published income and borrowing limits vary by employment/income category and co-applicant; a single salary threshold is not applied.", "Vehicle quotation, hypothecation, income evidence and financing percentage require lender assessment.", "Flexi-pay schedules require a separate calculation and are not assumed by the standard EMI calculator."]},
    {"category": "gold", "id": "sbi_gold_emi", "name": "SBI Personal Gold Loan (EMI variant)", "path": "personal-banking/loans/gold-loan/personal-gold-loans", "repayment": "emi",
     "rules": [("age", "min", 18, "Age", r"Age\s*:\s*18\s*years\s*and\s*above"),
               ("steady_income", "equals", True, "Steady source of income", r"with\s*Steady\s*source\s*of\s*income"),
               ("loan_tenure_months", "max", 36, "Loan Tenure", r"Gold\s*Loan\s*\(EMI\s*based\)\s*:\s*36\s*months")],
     "notes": ["Only the EMI variant is represented here. Bullet and overdraft variants are different products.", "Eligible gold, purity, valuation and the applicable margin require lender confirmation.", "Income evidence and processing charges depend on amount and applicable terms; no universal waiver is assumed."]},
]

# A second lender enables comparisons within each new category. Only facts
# directly established by the specified official page are machine-evaluated.
SPECS += [
    {"category": "home", "id": "icici_home", "lender": "ICICI Bank", "name": "ICICI Bank Home Loan", "path": "https://www.icici.bank.in/personal-banking/loans/home-loan/eligibility-calculator", "repayment": "emi",
     "rules": [("loan_tenure_months", "max", 360, "Loan Tenure", r"Up\s*to\s*30\s*years\s*\(subject\s*to\s*eligibility\s*conditions\)"),
               ("employment_type", "confirmation", None, "Employment-specific criteria", r"Salaried\s*and\s*self-employed\s*individuals")],
     "notes": ["Published age and income thresholds differ for salaried and self-employed applicants; full applicability requires lender confirmation.", "The published credit score is ideal guidance, not a hard minimum. Property valuation, margin and security require assessment."]},
    {"category": "education", "id": "icici_education", "lender": "ICICI Bank", "name": "ICICI Bank Education Loan", "path": "https://www.icici.bank.in/personal-banking/loans/education-loan", "repayment": "deferred_emi",
     "rules": [("indian_national", "equals", True, "Indian nationality", r"Any\s*Indian\s*citizen\s*who\s*has\s*secured\s*confirmed\s*admission"),
               ("admission_secured", "equals", True, "Admission secured", r"secured\s*confirmed\s*admission\s*to\s*a\s*recognised\s*institution"),
               ("loan_tenure_months", "max", 180, "Loan Tenure", r"repayment\s*tenure\s*of\s*up\s*to\s*15\s*years")],
     "notes": ["Amount, rates, security and co-applicant requirements vary by course, institution and profile.", "Moratorium interest and capitalization must be established before a total-cost estimate is possible."]},
    {"category": "vehicle", "id": "icici_car_vehicle", "lender": "ICICI Bank", "name": "ICICI Bank Car Loan", "path": "https://www.icici.bank.in/personal-banking/loans/car-loan/faqs", "repayment": "emi",
     "rules": [("loan_tenure_months", "max", 84, "Loan Tenure", r"Tenure\s*:\s*up\s*to\s*7\s*years\s*\(84\s*months\)"),
               ("loan_amount", "min", 100000, "Loan Amount", r"Minimum\s*loan\s*amount\s*:\s*[^\d]{0,4}1\s*lakh")],
     "notes": ["New, used, refinance and top-up products have different conditions. Vehicle variant and borrower-specific eligibility require confirmation.", "Financing of the on-road price is subject to eligibility; a headline percentage is not a guaranteed sanction."]},
    {"category": "gold", "id": "icici_gold", "lender": "ICICI Bank", "name": "ICICI Bank Gold Loan", "path": "https://www.icici.bank.in/personal-banking/loans/gold-loan", "repayment": "unknown",
     "rules": [("age", "confirmation", None, "Age", r"Any\s*individual\s*above\s*the\s*age\s*of\s*18\s*[-\u2013]\s*85\s*can\s*avail\s*of\s*a\s*Gold\s*Loan")],
     "notes": ["The page's age wording is ambiguous at the endpoints and is not converted into a hard pass/fail boundary.", "Gold appraisal, ownership, eligible margin and repayment variant require confirmation. EMI is not assumed for an unspecified repayment variant."]},
]


def collect():
    outcomes = []
    session = requests.Session()
    session.headers['User-Agent'] = 'SmartLoanAcademicProject/1.0 (public product data; manual refresh)'
    for spec in SPECS:
        url = spec['path'] if spec['path'].startswith('https://') else 'https://sbi.bank.in/web/' + spec['path']
        try:
            response = session.get(url, timeout=35)
            response.raise_for_status()
            soup = BeautifulSoup(response.text, 'html.parser')
            for element in soup(['script', 'style', 'nav', 'header', 'footer']):
                element.decompose()
            text = re.sub(r'\s+', ' ', soup.get_text(' ', strip=True))
            rules = []
            for field, operator, value, label, pattern in spec['rules']:
                match = re.search(pattern, text, re.I)
                if not match:
                    raise ValueError(f'Expected published evidence missing: {label} / {field}')
                rules.append(dict(field=field, operator=operator, value=value, label=label, source_index=0, evidence=match.group(0)))
            timestamp = datetime.now(timezone.utc).isoformat()
            evidence_dir = ROOT / 'data' / 'raw' / 'categories'
            evidence_dir.mkdir(parents=True, exist_ok=True)
            evidence_file = evidence_dir / f'{spec["id"]}_{datetime.now(timezone.utc):%Y%m%dT%H%M%S}.html'
            evidence_file.write_text(response.text, encoding='utf-8')
            product = {"loan_amount": {"min": None, "max": None}, "interest_rate": {"starting_rate": None, "maximum_rate": None, "rate_type": "unknown"},
                       "tenure": {"min_months": None, "max_months": next((r['value'] for r in rules if r['field'] == 'loan_tenure_months'), None)},
                       "processing_fee": {"percentage": None, "fixed_amount": None, "maximum_amount": None}}
            for rule in rules:
                if rule['field']=='loan_amount' and rule['operator'] in ('min','max'):
                    product['loan_amount'][rule['operator']]=rule['value']
            record = dict(schema_version='category-v1', id=spec['id'], category=spec['category'], lender=spec.get('lender','State Bank of India'),
                          product_name=spec['name'], repayment_type=spec['repayment'], product=product, rules=rules,
                          sources=[dict(url=url, final_url=response.url, retrieved_at_utc=timestamp,
                                        verification_status='published_facts_checked', source_file=str(evidence_file.relative_to(ROOT)).replace('\\','/'),
                                        sha256=hashlib.sha256(response.content).hexdigest())], notes=spec['notes'])
            from loan_platform.catalogue import CategoryRecord
            CategoryRecord.model_validate(record)
            destination = ROOT / 'data' / 'catalogue'
            destination.mkdir(parents=True, exist_ok=True)
            target = destination / f'{spec["id"]}.json'
            if target.exists():
                history = ROOT / 'data' / 'history' / datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
                history.mkdir(parents=True, exist_ok=True)
                (history / target.name).write_bytes(target.read_bytes())
            pending = target.with_suffix('.pending')
            pending.write_text(json.dumps(record, indent=2, ensure_ascii=False), encoding='utf-8')
            pending.replace(target)
            outcomes.append(dict(id=spec['id'], success=True, rules=len(rules)))
        except (requests.RequestException, ValueError, OSError) as exc:
            outcomes.append(dict(id=spec['id'], success=False, error=str(exc), previous_record_preserved=True))
    destination = ROOT / 'data' / 'refresh_reports'
    destination.mkdir(parents=True, exist_ok=True)
    (destination / 'category_collection_latest.json').write_text(json.dumps(outcomes, indent=2), encoding='utf-8')
    print(json.dumps(outcomes, indent=2))
    return all(o['success'] for o in outcomes)


if __name__ == '__main__':
    raise SystemExit(0 if collect() else 1)
