"""Reviewed personal-loan facts. Every activated value must match its saved official page.

Unconditional fields are deliberately sparse where schemes or customer groups differ.
"""
import re

SALARIED=['corporate','government','salaried']
SELF=['self_employed']


def rule(field, operator, value, pattern, label=None, employment_types=None, exhaustive=False):
    names={'age':'Age','loan_amount':'Loan Amount','loan_tenure_months':'Loan Tenure','monthly_income':'Monthly Income',
           'credit_score':'Credit Score','employment_type':'Employment','resident_indian':'Resident Indian',
           'total_work_experience_months':'Total Work Experience','current_employer_experience_months':'Current Employer Experience'}
    return dict(field=field,operator=operator,value=value,pattern=pattern,label=label or names[field],
                employment_types=employment_types,exhaustive=exhaustive)


SPECS={
 'bank_of_maharashtra_personal':dict(
  proof=r'Maha\s*Bank\s*Personal\s*Loan',
  rules=[rule('loan_amount','max',2000000,r'maximum\s*Rs\s*20\.00\s*Lakhs'),
         rule('monthly_income','confirmation',None,r'Minimum\s*annual\s*Income\s*[^\d]{0,5}3\.00\s*Lakhs')],
  rate=(10.0,None,'starting_rate',r'Interest\s*Rate\s*Starting\s*From\s*10\.00'),
  fee=(1.0,None,None,r'Processing\s*Fee\s*1\.00\s*%'),
  notes=['Amount is also capped at 20 times gross monthly income. Annual gross-income and scheme-specific conditions need confirmation; net monthly income is not substituted for gross annual income.']),
 'central_bank_cent_personal':dict(
  proof=r'Cent\s*Personal\s*Loan',
  rules=[rule('loan_amount','max',2000000,r'Maximum\s*Rs\.\s*20\s*Lakh'),
         rule('loan_tenure_months','max',84,r'Repayment\s*period\s*84\s*Equated\s*Monthly'),
         rule('credit_score','min',700,r'Transunion\s*CIBIL\s*700'),
         rule('employment_type','in',SALARIED,r'Loan\s*to\s*be\s*sanctioned\s*to\s*all\s*permanent\s*employees\s*only',exhaustive=True)],
  fee=(1.0,None,None,r'Processing\s*charges\s*1\.00%'),
  notes=['Government/public employees need one year of service; corporate employees need three years. A salary account, gross annual income, take-home ratio and guarantee conditions apply.',
         'The 84-instalment limit is additionally constrained to multiples of 12; exact schedule applicability requires confirmation. Defence fee waivers are conditional.']),
 'indian_bank_salary':dict(
  proof=r'Salary\s*Loan\s*[^A-Za-z]*IB\s*Clean\s*Loan',
  rules=[rule('age','min',21,r'Minimum\s*Entry\s*Age\s*21\s*years'),
         rule('loan_tenure_months','max',84,r'Repayment\s*tenor\s*:\s*Max\s*84\s*months'),
         rule('total_work_experience_months','min',24,r'minimum\s*service/\s*experience\s*of\s*2\s*years',employment_types=SALARIED)],
  notes=['This record is the salary term-loan variant, not the overdraft. Amount caps differ by salary/check-off arrangement; there is no universal INR 50-lakh cap.',
         'Take-home pay, employer eligibility and closure before superannuation require confirmation.']),
 'indian_overseas_clean':dict(
  display_name='IOB Personal Loan (salaried FAQ scheme)',
  proof=r'FAQs\s*on\s*Personal\s*Loan',
  rules=[rule('age','min',21,r'Minimum\s*age\s*is\s*21\s*years'),
         rule('age','max_at_maturity',60,r'Age\s*of\s*the\s*borrower\s*plus\s*repayment\s*period\s*should\s*not\s*exceed\s*retirement\s*age\s*or\s*60\s*years'),
         rule('loan_tenure_months','max',84,r'maximum\s*Repayment\s*allowed\s*under\s*personal\s*loan\s*is\s*84\s*months'),
         rule('credit_score','min',600,r'minimum\s*CIBIL\s*score\s*of\s*600\s*and\s*above')],
  notes=['Borrowing limits differ by employer and account group (A/B/C), salary multiples and guarantee requirements. Retirement earlier than 60 can further restrict tenure.',
         'The current FAQ differs from older Clean Loan material; terms here are scoped to the retrieved FAQ and require lender confirmation.']),
 'union_personal_private':dict(
  proof=r'Union\s*Personal\s*Scheme\s*for\s*Salaried',
  rules=[rule('age','min',18,r'Minimum\s*[^\d]{0,5}18\s*years'),
         rule('loan_tenure_months','max',60,r'maximum\s*repayment\s*period\s*will\s*be\s*five\s*years\s*\(60\s*months\)'),
         rule('employment_type','in',['corporate','salaried'],r'No,\s*only\s*salaried\s*employees',exhaustive=True)],
  notes=['This is specifically the non-government salaried scheme. Generic salaried input still needs employer-category confirmation.',
         'Amount depends on tie-up scheme, borrowing history and repayment record. Maximum age is linked to retirement; no fixed retirement age is invented.']),
 'pnb_swaagat_personal':dict(
  proof=r'New\s*To\s*Bank\s*Personal\s*Loan',
  rules=[rule('loan_amount','min',25000,r'Minimum\s*Loan\s*upto\s*Rs\.\s*25,000'),
         rule('loan_amount','max',1000000,r'Maximum\s*Loan\s*upto\s*Rs\.\s*(?:Rs\.\s*)?10\s*Lakhs'),
         rule('age','confirmation',None,r'Minimum\s*Age\s*above\s*21\s*Years\s*and\s*upto\s*60\s*Years'),
         rule('loan_tenure_months','confirmation',None,r'Flexible\s*Repayment\s*Tenure\s*upto\s*72\s*months')],
  notes=['The source also says "72 years" in its repayment paragraph, conflicting with "72 months". Neither value is silently selected.',
         'New-to-bank salaried customers with an account at another bank are the target group. Account eligibility and exact age boundary need confirmation.']),
 'punjab_sind_personal':dict(
  proof=r'PSB\s*Personal\s*Loan',
  rules=[rule('age','min',21,r'Minimum\s*Entry\s*Age\s*:\s*21\s*years'),
         rule('loan_tenure_months','max',84,r'Maximum\s*repayment\s*period\s*would\s*be\s*84\s*months'),
         rule('loan_amount','max',2000000,r'Max\s*20\.00\s*Lakh')],
  notes=['Employer, salary-account history, pensioner status and guarantee conditions vary. Source minimum-amount wording and retirement-linked limits require confirmation.']),
 'canara_ready_cash':dict(
  proof=r'Canara\s*Ready\s*Cash',
  rules=[rule('loan_amount','min',50000,r'Minimum\s*Rs\.\s*50000\s*to\s*Maximum\s*upto\s*Rs\.10\.00\s*Lakh'),
         rule('loan_amount','max',1000000,r'Minimum\s*Rs\.\s*50000\s*to\s*Maximum\s*upto\s*Rs\.10\.00\s*Lakh'),
         rule('loan_tenure_months','min',12,r'Minimum\s*12\s*Months\s*to\s*Maximum\s*60\s*Months'),
         rule('loan_tenure_months','max',60,r'Minimum\s*12\s*Months\s*to\s*Maximum\s*60\s*Months'),
         rule('age','min',21,r'Minimum\s*entry\s*age\s*21\s*years'),
         rule('age','max',55,r'Maximum\s*entry\s*Age\s*55\s*years'),
         rule('credit_score','min',700,r'CIC\s*Score\s*:\s*700\s*&\s*above')],
  fee=(0.5,500,2500,r'0\.50%\s*of\s*the\s*loan\s*amount\s*with\s*a\s*minimum\s*of\s*Rs\s*500/-\s*and\s*maximum\s*of\s*Rs\s*2500'),
  notes=['Existing salaried Canara customers only, subject to account and offer eligibility. The source requires salary credit of INR 50,000 monthly and an additional post-EMI take-home test; general income alone cannot establish those conditions.']),
 'federal_digital_personal':dict(
  proof=r'Digital\s*Personal\s*Loans',
  rules=[rule('age','min',21,r'age\s*limit\s*of\s*21\s*years\s*to\s*55\s*years'),
         rule('age','max',55,r'age\s*limit\s*of\s*21\s*years\s*to\s*55\s*years'),
         rule('loan_amount','min',50000,r'Minimum\s*Loan\s*Amount\s*[^\d]{0,5}Rs\.\s*50000'),
         rule('loan_amount','max',500000,r'Maximum\s*Loan\s*Amount\s*[^\d]{0,5}Rs\.\s*500000'),
         rule('loan_tenure_months','min',12,r'Loan\s*tenure\s*ranges\s*from\s*12\s*months\s*to\s*60\s*months'),
         rule('loan_tenure_months','max',60,r'Loan\s*tenure\s*ranges\s*from\s*12\s*months\s*to\s*60\s*months'),
         rule('employment_type','in',SALARIED,r'extended\s*to\s*Salaried\s*individuals')],
  rate=(11.99,17.49,'published_range',r'Interest\s*Rate\s*ranges\s*from\s*11\.99%\s*to\s*17\.49%'),
  fee=(2.0,None,None,r'Processing\s*Fee\s*collected\s*is\s*2%'),
  notes=['This digital product has different limits from other Federal personal-loan schemes. Income, liabilities and internal credit assessment remain conditional.']),
 'indusind_personal':dict(
  proof=r'Personal\s*Loan\s*Eligibility\s*Criteria',
  rules=[rule('age','min',21,r'Minimum\s*age\s*of\s*21\s*years',employment_types=SALARIED),
         rule('age','max_at_maturity',60,r'Maximum\s*age\s*at\s*loan\s*maturity\s*of\s*60\s*years',employment_types=SALARIED),
         rule('monthly_income','min',25000,r'Minimum\s*net\s*monthly\s*income\s*of\s*[^\d]{0,3}25,000',employment_types=SALARIED),
         rule('total_work_experience_months','min',24,r'At\s*least\s*two\s*years\s*of\s*total\s*work\s*experience',employment_types=SALARIED),
         rule('current_employer_experience_months','min',12,r'one\s*year\s*with\s*the\s*current\s*organisation',employment_types=SALARIED),
         rule('loan_tenure_months','confirmation',None,r'12\s*to\s*84\s*months\s*\(up\s*to\s*48\s*months\s*for\s*online\s*personal\s*loan\)')],
  rate=(10.49,None,'starting_rate',r'Interest\s*Rates\s*:\s*Starting\s*from\s*10\.49%'),
  notes=['Online and branch personal-loan limits differ; no universal amount/tenure range is asserted. The numeric salary rules are specifically scoped to salaried applicants in the online journey.',
         'Self-employed professional/business criteria, residence requirements, retirement and applicable processing fees require separate confirmation.']),
 'idfc_firstmoney_personal':dict(
  proof=r'FIRSTmoney',
  rules=[rule('age','min',21,r'Your\s*age\s*should\s*be\s*between\s*21\s*to\s*60\s*years'),
         rule('age','max',60,r'Your\s*age\s*should\s*be\s*between\s*21\s*to\s*60\s*years'),
         rule('loan_amount','min',50000,r'minimum\s*loan\s*amount\s*offered\s*is\s*[^\d]{0,3}50,000'),
         rule('loan_amount','max',1500000,r'maximum\s*loan\s*amount\s*offered\s*is\s*[^\d]{0,3}15\s*lakhs'),
         rule('credit_score','confirmation',None,r'CIBIL\s*Score\s*:\s*You\s*should\s*have\s*a\s*CIBIL\s*Score\s*of\s*710\s*or\s*above')],
  notes=['The same page contains different credit-score statements by borrower group, including repeated salaried wording. The applicable threshold is conditional rather than an unconditional 710 minimum.',
         'Offer availability, income assessment and the exact repayment/rate offer must be confirmed. A five-year offer validity is not treated as the loan tenure.']),
 'rbl_personal':dict(
  display_name='RBL Bank Pre-Qualified Personal Loan',
  proof=r'Pre-qualified\s*personal\s*loan',
  rules=[rule('loan_amount','min',30000,r'Loan\s*amount\s*from\s*INR\s*30,000\s*to\s*INR\s*7,00,000'),
         rule('loan_amount','max',700000,r'Loan\s*amount\s*from\s*INR\s*30,000\s*to\s*INR\s*7,00,000'),
         rule('loan_tenure_months','min',12,r'repayment\s*tenure\s*from\s*12\s*to\s*36\s*months'),
         rule('loan_tenure_months','max',36,r'repayment\s*tenure\s*from\s*12\s*to\s*36\s*months'),
         rule('age','min',25,r'between\s*25\s*years\s*to\s*55\s*years'),
         rule('age','max',55,r'between\s*25\s*years\s*to\s*55\s*years'),
         rule('resident_indian','equals',True,r'Only\s*for\s*indian\s*resident\s*customers')],
  notes=['Existing RBL savings/corporate-salary customers with a pre-qualified offer only; account ownership alone does not establish an offer.',
         'The page mentions an 18% rate, but it is not labelled as a minimum or personalized offer. No minimum-rate cost ranking is derived from that statement.']),
 'bandhan_personal':dict(
  proof=r'Personal\s*Loan',
  rules=[rule('loan_amount','min',50000,r'Loan\s*amount\s*[^\d]{0,5}50,000\s*[^\d]{0,5}25,00,000'),
         rule('loan_amount','max',2500000,r'Loan\s*amount\s*[^\d]{0,5}50,000\s*[^\d]{0,5}25,00,000'),
         rule('loan_tenure_months','max',60,r'repayment\s*tenure\s*[^\d]{0,5}up\s*to\s*60\s*months'),
         rule('age','min',21,r'for\s*salaried\s*individuals\s*-\s*21\s*years',employment_types=SALARIED),
         rule('age','min',23,r'for\s*self-employed\s*-\s*23\s*years',employment_types=SELF),
         rule('age','max_at_maturity',60,r'60\s*years\s*for\s*salaried',employment_types=SALARIED),
         rule('age','max_at_maturity',65,r'65\s*years\s*for\s*self-employed',employment_types=SELF)],
  notes=['Starting rates differ for tenures up to three years versus longer tenures; there is no universal minimum-rate assumption in this record.',
         'Monthly transaction-history and income-documentation requirements differ by borrower type and need lender confirmation.']),
 'csb_personal':dict(
  proof=r'CSB\s*Bank\s*Personal\s*loans',
  rules=[rule('loan_amount','min',75000,r'Minimum\s*Rs\.\s*75,000'),
         rule('age','min',23,r'Individuals\s*between\s*23\s*and\s*60\s*years\s*of\s*age',employment_types=SALARIED),
         rule('age','max',60,r'Individuals\s*between\s*23\s*and\s*60\s*years\s*of\s*age',employment_types=SALARIED),
         rule('monthly_income','min',15000,r'minimum\s*of\s*15,000\s*net\s*income\s*per\s*month',employment_types=SALARIED),
         rule('total_work_experience_months','min',24,r'job\s*for\s*at\s*least\s*2\s*years',employment_types=SALARIED),
         rule('current_employer_experience_months','min',12,r'minimum\s*of\s*1\s*year\s*with\s*the\s*current\s*employer',employment_types=SALARIED)],
  notes=['Published amount caps vary by company/customer category. The stated product tenure and calculator options are not identical; no calculator range is treated as a contractual tenure or interest range.',
         'Employer approval and scheme-specific eligibility require confirmation.']),
 'kvb_unsecured_personal':dict(
  proof=r'Personal\s*Loan\s*\(\s*Unsecured\s*\)',
  rules=[rule('loan_amount','min',50000,r'Minimum\s*Rs\.\s*0\.50\s*Lakhs'),
         rule('loan_amount','max',1000000,r'Maximum\s*Rs\.\s*10\s*Lakhs'),
         rule('loan_tenure_months','max',60,r'Repayment\s*under\s*EMI\s*up\s*to\s*60\s*months')],
  fee=(3.0,None,None,r'Processing\s*Charges\s*3\.00%\s*of\s*the\s*loan\s*requested\s*amount'),
  notes=['This is the unsecured variant, not KVB corporate or secured personal loans. Salary proof, credit-life policy and post-instalment take-home requirements need confirmation.']),
 'tmb_personal':dict(
  proof=r'TMB\s*Personal\s*Loan',
  rules=[rule('age','min',21,r'Between\s*21\s*and\s*54\s*years',employment_types=SALARIED),
         rule('age','confirmation',None,r'age\s*should\s*be\s*below\s*54\s*years',employment_types=SALARIED),
         rule('loan_tenure_months','max',60,r'Maximum\s*Repayment\s*Tenure\s*Up\s*to\s*60\s*EMIs')],
  notes=['The page gives both "between 21 and 54" and "below 54"; the exact upper-age boundary is not silently chosen.',
         'Salary-based income and employer rules apply. Loans above INR 5 lakh require property collateral; that threshold is not misrepresented as the overall maximum loan amount.',
         'The page includes several benchmark and product-rate tables; no unrelated benchmark rate is treated as a personal-loan starting rate.']),
}

SPECS.update({
 'jk_personal_consumption':dict(
  proof=r'Personal\s*Consumption\s*Loan\s*Scheme\s*For\s*Employees',
  rules=[rule('loan_amount','min',50000,r'Minimum\s*:\s*Rs\.\s*50000\.00'),
         rule('loan_tenure_months','max',120,r'maximum\s*repayment\s*period\s*shall\s*be\s*120\s*months'),
         rule('employment_type','in',SALARIED,r'Permanent\s*Employees\s*of\s*Government')],
  fee=(0.0,0,0,r'PROCESSING\s*CHARGES\s*NIL'),
  notes=['Employee scheme only. Amount multiples/caps, salary-account requirements and employer approvals differ between government and corporate borrowers; no single maximum is asserted.',
         'The loan must close by retirement. Third-party guarantees apply to some groups. A benchmark spread is not converted into a personalized numeric rate.']),
 'idbi_personal':dict(
  display_name='IDBI Personal Loan (existing-customer FAQ scheme)',
  proof=r'Personal\s*Loan\s*Queries-\s*IDBI\s*Bank',
  rules=[rule('loan_amount','min',25000,r'Minimum\s*:\s*Rs\.\s*25,000'),
         rule('loan_amount','max',500000,r'Maximum\s*:\s*Rs\.\s*5,00,000'),
         rule('loan_tenure_months','confirmation',None,r'Salary\s*account\s*holders\s*:\s*12-36\s*Months'),
         rule('employment_type','in',SALARIED,r'Salaried\s*class\s*individuals\s*having\s*Savings\s*bank\s*account')],
  notes=['This FAQ describes an existing-customer product with banking-history, net-adjusted-income and fixed-obligation tests.',
         'Repayment ranges differ for salary-credit and other savings accounts. Neither one is silently selected. The FAQ refers applicants to the branch for the rate and includes old site-maintenance notices; current applicability requires confirmation.']),
 'uco_cash_personal':dict(
  proof=r'UCO\s*Cash', scope=(r'Personal\s*Loan\s*UCO\s*Cash',r'UCO\s*Pensioner\s*Loan'),
  rules=[rule('loan_amount','max',1000000,r'maximum\s*10\.00\s*Lacs'),
         rule('loan_tenure_months','max',60,r'Repayment\s*Maximum\s*in\s*60\s*monthly\s*instalments'),
         rule('current_employer_experience_months','min',24,r'minimum\s*2\s*years\s*of\s*service\s*in\s*the\s*same\s*organization',employment_types=SALARIED)],
  fee=(1.0,750,None,r'Processing\s*Charge\s*1%\s*of\s*loan\s*amount\s*\(minimum\s*Rs\.750'),
  notes=['Permanent/confirmed employees with a UCO salary account only. The amount is also constrained by a gross-income multiple and a post-EMI take-home ratio.',
         'The source expresses interest as UCO Float Rate plus a spread. No benchmark or neighboring pensioner/shopper product rate is substituted for this scheme.']),
 'south_indian_onescore_personal':dict(
  proof=r'SIB-ONESCORE\s*PERSONAL\s*LOAN',
  rules=[rule('age','min',21,r'Minimum\s*-21\s*years'),rule('age','max',56,r'Maximum-\s*56\s*years'),
         rule('loan_amount','min',50000,r'Loan\s*amount\s*Rs\s*50000'),
         rule('loan_amount','max',500000,r'Rs\s*5,00,000'),
         rule('loan_tenure_months','min',6,r'Minimum-\s*6\s*months'),
         rule('loan_tenure_months','max',48,r'Maximum-\s*48\s*months')],
  fee=(1.0,None,None,r'Processing\s*Fee\s*1%\s*of\s*Loan\s*amount'),
  notes=['This is specifically the SIB-OneScore partner-channel product, not every South Indian Bank personal-loan scheme.',
         'Channel/offer eligibility, income and internal credit criteria require confirmation. The product summary does not establish an interest rate.']),
 'nainital_sahyog_personal':dict(
  proof=r'Naini\s*Sahyog\s*\(Personal\s*Loan\)',
  rules=[rule('age','min',21,r'Minimum\s*Age\s*:\s*21\s*Years'),
         rule('age','max',65,r'Maximum\s*Age\s*:\s*65Years\s*for\s*Salaried',employment_types=SALARIED),
         rule('age','max',70,r'70Years\s*for\s*others',employment_types=SELF),
         rule('loan_amount','max',2500000,r'Up\s*to\s*Rs\.\s*25\s*Lakh'),
         rule('loan_tenure_months','max',84,r'Repayment\s*Period\s*of\s*07Years\s*for\s*term\s*loan')],
  fee=(0.25,1000,5000,r'0\.25%\s*of\s*the\s*sanctioned\s*limit,\s*subject\s*to\s*minimum\s*Rs\.1000/-\s*and\s*maximum\s*Rs\.5000'),
  notes=['This record covers the term-loan variant, not the reducing overdraft. Employment/professional eligibility and whether an age limit applies at entry or maturity require confirmation.',
         'Rates depend on NRLLR, score group and fixed/floating choice; a spread alone is not an offered numeric rate.']),
 'city_union_pqpl_personal':dict(
  proof=r'Pre-Qualified\s*Personal\s*Loan',
  rules=[rule('age','min',23,r'minimum\s*age\s*is\s*23\s*and\s*the\s*maximum\s*age\s*is\s*60\s*years'),
         rule('age','max',60,r'minimum\s*age\s*is\s*23\s*and\s*the\s*maximum\s*age\s*is\s*60\s*years'),
         rule('credit_score','min',731,r'minimum\s*CIBIL\s*score\s*required\s*should\s*be\s*731'),
         rule('loan_amount','min',100000,r'minimum\s*of\s*Rs\.\s*1,00,000\s*to\s*a\s*maximum\s*of\s*Rs\.\s*10,00,000'),
         rule('loan_amount','max',1000000,r'minimum\s*of\s*Rs\.\s*1,00,000\s*to\s*a\s*maximum\s*of\s*Rs\.\s*10,00,000'),
         rule('loan_tenure_months','min',12,r'minimum\s*of\s*12\s*months\s*to\s*a\s*maximum\s*of\s*48\s*months'),
         rule('loan_tenure_months','max',48,r'minimum\s*of\s*12\s*months\s*to\s*a\s*maximum\s*of\s*48\s*months')],
  rate=(11.0,16.0,'published_range',r'ROI\s*is\s*determined\s*based\s*on\s*Bureau\s*Score\s*and\s*may\s*vary\s*from\s*11%\s*to\s*16%'),
  fee=(1.0,None,None,r'processing\s*fee\s*of\s*1%\s*plus\s*GST'),
  notes=['This is a pre-qualified offer for eligible existing salaried customers. Account/offer status must be confirmed; satisfying numeric fields does not establish an invitation.',
         'Bureau, NeSL and stamp-duty charges are additional, so repayment plus a processing-fee scenario is not the all-in borrowing cost.']),
 'dhanlaxmi_dhanam_personal':dict(
  proof=r'Dhanam\s*Personal\s*Loan',scope=(r'f\.\s*Dhanam\s*Personal\s*Loan\s*Rating',r'g\.\s*Bill\s*discounting'),
  rules=[rule('loan_amount','confirmation',None,r'Dhanam\s*Personal\s*Loan')],
  notes=['The official pricing PDF confirms a Dhanam Personal Loan rate grid by internal rating and tenure, but does not establish the borrower eligibility or amount limits.',
         'This information-only record is excluded from automated eligibility and recommendations. No minimum across rating buckets is presented as a personalized starting rate.']),
})


def build_record(evidence):
    product_id=evidence['id']
    if product_id not in SPECS:
        raise ValueError('No reviewed extraction rules for this product; evidence saved for review')
    spec=SPECS[product_id];text=evidence['text']
    if not re.search(spec['proof'],text,re.I):
        raise ValueError('Product identity not established (possible redirect or unrelated page)')
    if spec.get('scope'):
        sections=list(re.finditer(spec['scope'][0],text,re.I))
        if not sections:raise ValueError('Product-specific evidence section missing')
        text=text[sections[-1].start():]
        end=re.search(spec['scope'][1],text,re.I)
        if not end:raise ValueError('Product-specific evidence section boundary missing')
        text=text[:end.start()]
    rules=[]
    for definition in spec['rules']:
        match=re.search(definition['pattern'],text,re.I)
        if not match:
            raise ValueError(f"Published evidence missing for {definition['field']}: {definition['pattern']}")
        rules.append({k:v for k,v in definition.items() if k!='pattern'}|dict(evidence=match.group(0),source_index=0))
    amount={'min':None,'max':None};tenure={'min_months':None,'max_months':None}
    for definition in rules:
        if definition['field']=='loan_amount' and definition['operator'] in ('min','max'):
            amount[definition['operator']]=definition['value']
        if definition['field']=='loan_tenure_months' and definition['operator'] in ('min','max'):
            tenure[definition['operator']+'_months']=definition['value']
    rate={'starting_rate':None,'maximum_rate':None,'rate_type':'unknown'}
    if spec.get('rate'):
        minimum,maximum,kind,pattern=spec['rate'];match=re.search(pattern,text,re.I)
        if not match:raise ValueError('Published rate evidence changed; previous record retained')
        rate.update(starting_rate=minimum,maximum_rate=maximum,rate_type=kind,original_text=match.group(0))
    fee={'percentage':None,'minimum_amount':None,'maximum_amount':None}
    if spec.get('fee'):
        percentage,minimum,maximum,pattern=spec['fee'];match=re.search(pattern,text,re.I)
        if not match:raise ValueError('Published fee evidence changed; previous record retained')
        fee.update(percentage=percentage,minimum_amount=minimum,maximum_amount=maximum,original_text=match.group(0))
    return dict(schema_version='category-v1',id=product_id,category='personal',lender=evidence['lender'],product_name=spec.get('display_name',evidence['product_name']),
                repayment_type='emi',product={'loan_amount':amount,'tenure':tenure,'interest_rate':rate,'processing_fee':fee},rules=rules,
                sources=[{k:v for k,v in evidence.items() if k in ('url','final_url','retrieved_at_utc','source_file','sha256','fetch_method','restored_from_prior_fetched_snapshot')}|
                         {'verification_status':'published_facts_checked'}],
                notes=spec['notes']+['Published product limits are not guaranteed offers. Final amount, rate, fees, internal credit assessment and underwriting require lender confirmation.'])
