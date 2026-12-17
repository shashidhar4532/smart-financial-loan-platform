"""Category evaluation is separate from the legacy personal-loan engine."""

def evaluate_rules(user, record):
    checks = []
    for rule in record['rules']:
        value = user.get(rule['field'])
        employment = rule.get('employment_types')
        if employment and user.get('employment_type') is not None and user['employment_type'] not in employment:
            continue
        if rule['operator'] == 'confirmation' or value is None or (employment and user.get('employment_type') is None):
            status = 'UNKNOWN'
        elif rule['operator'] == 'min':
            status = 'PASS' if value >= rule['value'] else 'FAIL'
        elif rule['operator'] == 'max':
            status = 'PASS' if value <= rule['value'] else 'FAIL'
        elif rule['operator'] == 'max_at_maturity':
            status = 'UNKNOWN' if user.get('loan_tenure_months') is None else 'PASS' if value + user['loan_tenure_months'] / 12 <= rule['value'] else 'FAIL'
        elif rule['operator'] == 'in':
            status = 'PASS' if value in rule['value'] else 'FAIL' if rule.get('exhaustive') else 'UNKNOWN'
        else:
            status = 'PASS' if value == rule['value'] else 'FAIL'
        explanation = ('User information or lender confirmation required. ' if status == 'UNKNOWN' else '') + rule['evidence']
        existing = next((c for c in checks if c['name'] == rule['label']), None)
        if existing:
            states = {existing['status'], status}
            existing['status'] = 'FAIL' if 'FAIL' in states else 'UNKNOWN' if 'UNKNOWN' in states else 'PASS'
            existing['explanation'] += ' ' + explanation
        else:
            checks.append(dict(name=rule['label'], status=status, field=rule['field'], explanation=explanation,
                               source=record['sources'][rule['source_index']]))
    # A term match never establishes unassessed security, margin or course suitability.
    for index, note in enumerate(record['notes']):
        checks.append(dict(name=f'Category conditions {index + 1}', status='UNKNOWN', explanation=note))
    return dict(lender=record['lender'], product_name=record['product_name'], checks=checks,
                warnings=record['notes'], financials={'available': False,
                'reason': 'No supported rate and full repayment schedule have been established.'})


def apply_personal_conditions(user, product, checks):
    """Correct conditional rules that legacy flat fields cannot represent.

    These statements are retained in each existing record's eligibility_notes.
    No numeric threshold is inferred from unrelated page text.
    """
    product_id = product['id']
    employment = user.get('employment_type')
    income = user.get('monthly_income')
    age = user.get('age')
    tenure = user.get('loan_tenure_months')

    def replace(name, status, explanation):
        for check in checks:
            if check['name'] == name:
                check.update(status=status, explanation=explanation)
                return
        checks.append(dict(name=name, status=status, explanation=explanation))

    if product_id == 'axis_bank':
        customer = user.get('axis_customer')
        if employment == 'self_employed':
            replace('Monthly Income', 'UNKNOWN', 'The saved income criteria concern salaried applicants; a self-employed threshold was not established.')
        elif income is None:
            replace('Monthly Income', 'UNKNOWN', 'Provide monthly net income and Axis customer status.')
        elif customer is None and income >= 15000 and income < 25000:
            replace('Monthly Income', 'UNKNOWN', 'The published minimum is INR 15,000 for Axis customers and INR 25,000 for non-customers. Customer status is needed.')
        else:
            minimum = 15000 if customer is True else 25000
            replace('Monthly Income', 'PASS' if income >= minimum else 'FAIL', f'Published income minimum for the applicable customer status is INR {minimum:,}.')
        if age is not None and tenure is not None:
            replace('Age', 'PASS' if age >= 21 and age + tenure / 12 <= 60 else 'FAIL', 'The published minimum age is 21 and maximum age is 60 at loan maturity; requested tenure is included.')
    elif product_id == 'icici_bank':
        if employment == 'self_employed':
            if age is not None:
                replace('Age', 'PASS' if age >= 23 and age + tenure / 12 <= 65 else 'FAIL', 'Self-employed source: minimum age 23, maximum age 65 at the end of tenure.')
            replace('Monthly Income', 'UNKNOWN', 'The INR 30,000 monthly salary criterion is not applied to self-employed applicants; income records require lender assessment.')
            experience = user.get('total_work_experience_months')
            business = user.get('business_experience_months')
            replace('Total Work Experience', 'UNKNOWN' if experience is None else 'PASS' if experience >= 36 else 'FAIL', 'Self-employed source states at least three years of total experience.')
            replace('Current Business Experience', 'UNKNOWN' if business is None else 'PASS' if business >= 24 else 'FAIL', 'Self-employed source states at least two years in the current business.')
        elif employment is None:
            for name in ('Age', 'Monthly Income', 'Total Work Experience'):
                replace(name, 'UNKNOWN', 'The published criteria differ for salaried and self-employed applicants; employment type is required.')
        else:
            replace('Age', 'UNKNOWN', 'Saved ICICI sources contain different salaried minimum-age statements (18 and 20). Applicable source context requires confirmation.')
            if income is not None and 20000 <= income < 30000:
                replace('Monthly Income', 'UNKNOWN', 'Saved sources include different income statements (INR 20,000 and INR 30,000) in different contexts; the applicable product scope requires confirmation.')
    elif product_id == 'kotak_mahindra_bank':
        replace('Age', 'UNKNOWN', 'The source contains conflicting age ranges of 21–60 and 21–80*. Confirm which applies.')
        if user.get('kotak_salary_account') is not True or employment == 'self_employed':
            replace('Monthly Income', 'UNKNOWN', 'The INR 20,000 source threshold is associated with a Kotak salary-account holder; it is not a general threshold for all applicants.')
    elif product_id == 'bank_of_baroda':
        replace('Age', 'UNKNOWN', 'Published age limits differ by employment category; the flattened minimum cannot establish the full applicable rule.')
        replace('Total Work Experience', 'UNKNOWN', 'The source describes continuous service or time in business, not an unconditional total-work-experience threshold. Confirm the applicable evidence with the lender.')
    if product_id in ('icici_bank', 'kotak_mahindra_bank'):
        replace('Credit Score', 'UNKNOWN', 'The source describes the score as preferred/good, not an unconditional hard minimum. Internal credit assessment requires lender confirmation.')
    for index, note in enumerate(product['raw'].get('eligibility_notes', [])):
        checks.append(dict(name=f'Published condition {index + 1}', status='INFO', explanation=note))
