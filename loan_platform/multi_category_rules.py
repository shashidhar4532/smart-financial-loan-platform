"""Reviewed official product facts. Patterns fail closed when source text changes.

No calculator slider, expired offer or cross-product interest rate is a loan rule.
"""
import re
from loan_platform.catalogue import CategoryRecord


def rule(field, operator, value, pattern, label, **kwargs):
    return dict(field=field, operator=operator, value=value, pattern=pattern, label=label, **kwargs)


def tenure(months, pattern):
    return rule('loan_tenure_months', 'max', months, pattern, 'Loan Tenure')


SPECS = {
 'axis_bank_home': dict(category='home', name='Axis Bank Home Loan', repayment='emi', identity='Axis Bank Home Loans', rules=[
     tenure(360, r'Maximum tenure up to 30 Years'),
     rule('age','confirmation',None,r'over 21 years at loan initiation and under 65 years at loan closure','Age')],
     notes=['The source uses strict over-21 and under-65 wording; endpoints and employment-specific retirement limits require confirmation.', 'Property, margin, income, other liabilities and loan variant require assessment. Calculator rates are not offers.']),
 'hdfc_home': dict(category='home', name='HDFC Bank Home Loan (resident offering)', repayment='emi', identity='HDFC Bank Home Loans', rules=[
     tenure(360,r'Loan tenures of up to 30 years'),
     rule('resident_indian','equals',True,r'Nationality: Resident Indian citizens','Resident Indian'),
     rule('age','confirmation',None,r'Applicants between 18 and 70 years at loan maturity','Age')],
     notes=['Age wording differs from the separate eligibility calculator (21–65); no universal age boundary is imposed.', 'Income, property valuation, margin, disbursement schedule and fixed/floating/hybrid variant require lender confirmation.']),
 'bank_of_baroda_home': dict(category='home',name='Baroda Home Loan',repayment='emi',identity='Baroda Home Loan',rules=[
     rule('age','min',21,r'Minimum Age: Applicant:- 21 Years','Age'),tenure(360,r'Loan Tenure: up to 30 years'),
     rule('age','confirmation',None,r'Maximum Age: 70 years','Maximum age applicability')],
     notes=['Record is for the primary applicant; the co-applicant minimum is 18.', 'Maximum amount varies by city. Employment history, income deductions, property and maximum-age applicability require assessment.', 'Published fixed-rate cells contain 0.00% and fee percentages appear malformed; neither is interpreted as a free loan or a reliable fee. Construction moratorium and agricultural repayment variants require separate calculations.']),
 'pnb_home': dict(category='home',name='PNB Housing Loan for Public (purchase/construction)',repayment='emi',identity='Housing Loan',rules=[
     tenure(360,r'Loan for Others: Max\.? 30 years inclusive of moratorium period')],
     notes=['Purchase/construction scope only. Repairs/renovation have a separate 15-year maximum and are not included.', 'Property purpose, age, income, margin, security and any moratorium require lender assessment; 30 years includes moratorium.']),
 'axis_bank_education': dict(category='education',name='Axis Bank Education Loan',repayment='deferred_emi',identity='Education Loan',rules=[
     rule('loan_tenure_months','confirmation',None,r'Loan tenure up to 15 years','Loan Tenure')],
     notes=['Page includes Prime variants up to 15 years and income-based/working-professional variants up to 10; a universal maximum is not imposed.', 'Institution, study location, course, admission, co-applicant, security and moratorium determine applicability. Accrued moratorium interest prevents a standard immediate-EMI total-cost estimate.']),
 'hdfc_bank_education': dict(category='education',name='HDFC Bank Education Loan (Indian education)',repayment='deferred_emi',identity='Educational Loan for Indian Education',rules=[
     rule('age','min',16,r'Age: Between 16 and 35 years','Age'),
     rule('age','max',35,r'Age: Between 16 and 35 years','Age'),
     rule('admission_secured','equals',True,r'Admission secured via Entrance Test or Merit','Admission secured'),
     rule('co_borrower_available','equals',True,r'Co-applicant required for all full-time courses','Co-applicant available'),
     tenure(180,r'Loan repayment tenor up-to 15 years')],
     notes=['Indian-education product only; eligible course, nationality/residency and co-applicant income require confirmation. Overseas offerings are not inferred.', 'Moratorium is course period plus one year or six months after employment, whichever earlier, or bank-stipulated terms. Capitalized interest is not estimated.']),
 'bank_of_baroda_education': dict(category='education',name='Baroda Gyan (study in India)',repayment='deferred_emi',identity='Baroda Gyan',rules=[
     rule('admission_secured','equals',True,r'should have secured confirmed admission for a higher education Course in India only','Admission secured'),
     tenure(180,r'Loans above RS\. 7\.50 Lakhs : Moratorium Period \+Maximum -180- installments')],
     notes=['India courses only. Up to ₹7.5 lakh the repayment maximum is 120 installments; above that it is 180. Amount-specific tenure remains conditional.', 'Medical/aviation and other courses have different amount limits. Parent co-obligation, collateral, nationality status, course recognition and margin require confirmation.', 'Interest during repayment holiday is added to principal; immediate EMI is not a valid total-cost estimate.']),
 'pnb_education': dict(category='education',name='PNB Saraswati (study in India)',repayment='deferred_emi',identity='Education Loan Scheme - PNB Saraswati',rules=[
     rule('resident_indian','equals',True,r'Should be a resident Indian','Resident Indian'),
     rule('admission_secured','equals',True,r'Should have secured admission to a higher education course','Admission secured'),
     tenure(180,r'Repayment \(Maximum\) Maximum upto 15 years')],
     notes=['Study in recognized Indian institutions after HSC; entrance/merit and management-quota exceptions require confirmation.', 'Parent/guardian joint borrowing, margin and collateral depend on amount. Course plus one year moratorium and accrued interest are not modeled as immediate EMI.']),
 'axis_bank_vehicle': dict(category='vehicle',name='Axis Bank New Car Loan',repayment='emi',identity='New Car Loan',rules=[
     rule('vehicle_type','equals','new_car',r"Axis Bank.s New Car Loan facility",'Vehicle type'),
     rule('loan_amount','min',100000,r'Loan Amount ₹1 lakh onward','Loan Amount'),
     tenure(84,r'Maximum Tenure Up to 7 years')],
     notes=['New-car variant only; used cars and refinance have different terms. The calculator slider extends to eight years but the product maximum is seven.', 'Age limits depend on employment and age at maturity; annual-income thresholds depend on approved model. These are not replaced with a universal salary threshold. Dealer, valuation and credit assessment remain unresolved.']),
 'bank_of_baroda_vehicle': dict(category='vehicle',name='Baroda Car Loan (new car, fixed rate)',repayment='emi',identity='Baroda Car Loan',rules=[
     rule('vehicle_type','equals','new_car',r'For purchase of new passenger cars','Vehicle type'),
     rule('age','min',21,r'Minimum: Borrower-21 years','Age'),
     rule('age','max_at_maturity',70,r'Age of the applicant/co-applicant/guarantor \+ repayment period should not exceed 70 years','Age at maturity'),
     tenure(84,r'Repayment Period Maximum 84 Months'),
     rule('loan_tenure_months','min',37,r'Minimum period 37 months \(In case of Fixed ROI Car Loan\)','Loan Tenure')],
     notes=['Fixed-rate new-car scope; floating-rate minimum tenure is not inferred.', 'Debt deductions vary by income and employment. Margin, credit-score cutoff (not numerically published here), vehicle valuation, insurance and security require confirmation.']),
 'hdfc_bank_gold': dict(category='gold',name='HDFC Bank Gold Loan (variant to be confirmed)',repayment='unknown',identity='Gold Loan',rules=[
     rule('loan_tenure_months','confirmation',None,r'Tenure: Gold Loans available for tenure ranging from 6 to 42 months','Loan Tenure')],
     notes=['Page mixes interest-only, bullet, EMI and overdraft options. The 6–42 month headline is not assigned to every variant; repayment and tenure require confirmation.', 'Gold ownership, purity, valuation, margin and borrower eligibility require assessment. No EMI is estimated for an unspecified variant.']),
 'canara_gold': dict(category='gold',name='Canara Swarna Loan (bullet)',repayment='bullet',identity='Swarna Loan',rules=[
     rule('loan_amount','min',5000,r'Minimum Amount - Rs\. 5000','Loan Amount'),
     rule('loan_amount','max',5000000,r'Maximum amount - Rs\. 50 Lakh','Loan Amount'),
     tenure(12,r'Loan to be repaid within 12 months from the date of sanction as bullet payment along with interest')],
     notes=['₹50 lakh is aggregate exposure across four Swarna schemes, not an additional limit for each scheme.', 'Gold ownership, appraisal, existing Swarna exposure and applicable charges require confirmation. Principal and interest are due as bullet repayment; monthly EMI is not shown.']),
}

for variant,repayment,months,pattern in [('emi','emi',36,r'EMI- Maximum 36 months'),('bullet','bullet',12,r'Demand loan of maximum 12 months \(Bullet\)')]:
    SPECS['pnb_gold_'+variant]=dict(evidence_id='pnb_gold',category='gold',name='PNB Digital Gold Loan (retail '+variant+')',repayment=repayment,identity='Digital Gold Loan',rules=[
        rule('resident_indian','equals',True,r'A individual person resident of India','Resident Indian'),
        rule('loan_amount','min',25000,r'Minimum Rs 25,000/- and Maximum Rs 25,00,000/- per borrower','Loan Amount'),
        rule('loan_amount','max',2500000,r'Minimum Rs 25,000/- and Maximum Rs 25,00,000/- per borrower','Loan Amount'),tenure(months,pattern)],
        notes=['Retail/non-agricultural variant only; agriculture limits and overdraft terms are separate.', 'Gold ownership, appraisal, margin, existing exposure and charges require confirmation. Benchmark-linked rate is not converted to a numeric rate without a verified benchmark.'])


from loan_platform.additional_category_rules import register
register(SPECS,rule,tenure)


def build_record(product_id,evidence):
    spec=SPECS[product_id];text=evidence['text']
    if not re.search(spec['identity'],text,re.I):
        raise ValueError('Expected product identity missing')
    if spec.get('scope'):
        start,end=spec['scope']
        match=re.search(start,text,re.I)
        if not match:raise ValueError('Expected product scope missing')
        rest=text[match.end():]
        stop=re.search(end,rest,re.I)
        text=text[match.start():match.end()]+(rest[:stop.start()] if stop else rest)
    rules=[]
    for definition in spec['rules']:
        item=dict(definition);pattern=item.pop('pattern');match=re.search(pattern,text,re.I)
        if not match:raise ValueError('Published evidence changed: '+item['label'])
        rules.append(item|dict(source_index=0,evidence=match.group(0)))
    product=dict(loan_amount=dict(min=None,max=None),interest_rate=dict(starting_rate=None,maximum_rate=None,rate_type='unknown'),
                 tenure=dict(min_months=None,max_months=None),processing_fee=dict(percentage=None,fixed_amount=None,maximum_amount=None))
    if spec.get('information_only'):
        product['screening_available']=False
    for item in rules:
        if item['operator'] in ('min','max'):
            if item['field']=='loan_amount':product['loan_amount'][item['operator']]=item['value']
            if item['field']=='loan_tenure_months':product['tenure'][item['operator']+'_months']=item['value']
    source={k:v for k,v in evidence.items() if k in ('url','final_url','retrieved_at_utc','source_file','sha256','fetch_method')}
    source['verification_status']='published_facts_checked'
    record=dict(schema_version='category-v1',id=product_id,category=spec['category'],lender=evidence['lender'],
        product_name=spec['name'],repayment_type=spec['repayment'],sources=[source],product=product,rules=rules,notes=spec['notes'])
    from loan_platform.category_pricing import enrich
    return CategoryRecord.model_validate(enrich(record,evidence)).model_dump()
