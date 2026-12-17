"""Second reviewed expansion: Canara, Indian Bank and Union Bank.

Register product-scoped facts, never treating a table column for one variant as
the limit for another. Unknown price/security conditions remain explicit.
"""


def register(specs,rule,tenure):
    specs.update({
      'canara_home':dict(category='home',name='Canara Housing Loan',repayment='emi',identity='Housing Loan',rules=[
          tenure(360,r'Repayment Tenure Upto 30 years'),
          rule('age','confirmation',None,r'Entry age of the borrower shall be less than 60 years.+?earning legal heirs only','Age and joint-borrower conditions')],
          notes=['Age 60 and above requires an earning spouse or legal heir as joint borrower. Liability must be cleared before age 75; strict age endpoints and joint income require confirmation.', 'Service history, ITR evidence, property purpose, margin and valuation require assessment. The stated 30-year ceiling does not guarantee every property purpose has that tenure.']),
      'indian_home':dict(category='home',name='IB General Home Loan (purchase/construction)',repayment='emi',identity='IB Home Loan',rules=[
          rule('age','min',18,r'Entry Age 18 years','Age'),tenure(360,r'General Home Loan: Maximum 30 years')],
          notes=['General home purchase/construction only; repairs/renovation, commercial real estate and balance transfer have different schedules or remaining-tenure constraints.', 'Income deductions, employment/business history, property title, margin and any construction holiday require assessment. Tenure includes the holiday period.']),
      'union_home':dict(category='home',name='Union Home',repayment='emi',identity='Union Home',information_only=True,rules=[
          rule('age','confirmation',None,r'Other important factors include your age, co-applicants. income, margin offered by you','Borrower eligibility')],
          notes=['Official page confirms the product, but numeric age, amount and tenure boundaries were not established from its accessible text. Screening is limited to unresolved lender conditions.', 'Income, repayment capacity, occupation, credit history, property title and margin require assessment. No calculator range is treated as an offer.']),
      'canara_education':dict(category='education',name='Canara IBA Model Education Loan',repayment='deferred_emi',identity='IBA Model Education Loan',rules=[
          rule('indian_national','equals',True,r'Student should be an Indian National','Indian nationality'),
          tenure(180,r'maximum of 15 years excluding the moratorium period')],
          notes=['NRI students holding a valid Indian passport are included. Approved institution, course, admission, security, co-applicant and margin require confirmation.', 'Repayment tenure excludes course period plus one year moratorium. Accrued moratorium interest is not represented by immediate EMI.']),
      'indian_education':dict(category='education',name='IB Education Loan IBA (regular higher education)',repayment='deferred_emi',identity='Education Loan',rules=[
          tenure(180,r'Education Loan \(Study in India, Abroad\): Upto 180 EMIs')],
          notes=['Regular higher-education scope only; executive/part-time management has a different 120-EMI schedule with no holiday and is excluded.', 'Admission may include conditional overseas offers; it is not converted into a universal admission-confirmed rejection rule. Nationality/residency exceptions, recognized course, co-borrower, margin and security require assessment.', 'EMIs start after the course and applicable holiday. Accrued interest and capitalization remain unknown.']),
      'union_education':dict(category='education',name='Union Special Education Loan (premier abroad, Category A)',repayment='deferred_emi',identity=r'Special Education Loan Scheme for Abroad Study Category [\u2018\x27]A[\u2019\x27]',
          scope=(r'Special Education Loan Scheme for Abroad Study Category [\u2018\x27]A[\u2019\x27]',r'Special Education Loan Scheme for Abroad Study Category'),rules=[
          rule('indian_national','equals',True,r'The student should be an Indian National','Indian nationality'),
          rule('admission_secured','equals',True,r'Secured admission in full time Post Graduate Courses','Admission secured'),
          rule('co_borrower_available','equals',True,r'Either of the parents or spouse to be made co-applicant / guarantor','Co-applicant available'),
          rule('loan_amount','min',750000,r'Minimum : Rs\.7\.50 Lakhs','Loan Amount'),
          rule('loan_amount','max',15000000,r'Maximum : Rs\.150\.00 Lakhs','Loan Amount'),
          tenure(180,r'180 months /15 years \(After moratorium period\)')],
          notes=['Category A premier overseas full-time postgraduate program only; the named university/course must appear on the lender list. Category B/C terms are not used.', 'Co-borrower/guarantor credit history, margin, collateral and accrued course-plus-one-year interest require lender assessment. Student credit score is not substituted for the co-borrower score.']),
    })
    table=r'Maximum Repayment Period 84 months 48 months 72 months'
    amounts=r'Quantum of Loan Upto Rs\. 5 crores Upto Rs\.10 lakhs Upto Rs\.3 crore'
    for suffix,vehicle,months,amount,title in [
        ('new_car','new_car',84,50000000,'new car'),
        ('two_wheeler','two_wheeler',48,1000000,'new two-wheeler'),
        ('used_car','used_car',72,30000000,'used car')]:
        specs['indian_vehicle_'+suffix]=dict(evidence_id='indian_vehicle',category='vehicle',name='IB Vehicle Loan ('+title+')',repayment='emi',identity='IB Vehicle Loan',rules=[
            rule('vehicle_type','equals',vehicle,r'Comparison of Vehicle Loan Features . New Car, New Two Wheeler and Used Car','Vehicle type'),
            tenure(months,table),rule('loan_amount','max',amount,amounts,'Loan Amount')],
            notes=['Variant selected from its own comparison-table column; other vehicle columns do not set its limits.', 'Gross salary, net salary, pension and annual ITR thresholds differ by vehicle and occupation; a universal monthly-income threshold is not imposed. Applicable income definition, debt deductions, margin, vehicle age/valuation and documents need confirmation.'])
    for suffix,vehicle,months,title,pattern in [
        ('new_car','new_car',84,'new four-wheeler',r'Maximum period: 84 months for new vehicles'),
        ('used_car','used_car',60,'pre-owned four-wheeler',r'60 months for Preowned vehicles')]:
        specs['canara_vehicle_'+suffix]=dict(evidence_id='canara_vehicle',category='vehicle',name='Canara Vehicle ('+title+')',repayment='emi',identity='Canara Vehicle',rules=[
            rule('vehicle_type','equals',vehicle,r'brand new four wheeler' if vehicle=='new_car' else r'Purchase of Pre-Owned 4-Wheeler','Vehicle type'),tenure(months,pattern)],
            notes=['Pre-owned cars must be no more than three years old; useful remaining life can shorten tenure. Ownership/vehicle-age evidence requires confirmation.', 'Income, credit history, employment, valuation and financing margin require assessment. New-vehicle terms do not establish two-wheeler eligibility. Published pre-owned margin descriptions differ and remain conditional.'])
    for suffix,vehicle,amount,title,pattern in [
        ('new_car','new_car',None,'new non-electric four-wheeler',r'Purchase of New 4-Wheeler'),
        ('used_car','used_car',2000000,'used non-electric four-wheeler',r'Old 4-wheelers \(not older than 3 years\) - Rs\.20 Lakhs'),
        ('two_wheeler','two_wheeler',1000000,'new non-electric two-wheeler',r'New 2-wheeler - Rs\.10 Lakhs')]:
        rules=[rule('vehicle_type','equals',vehicle,pattern,'Vehicle type'),
               rule('credit_score','min',700,r'a minimum CIBIL score of 700 is required','Credit score')]
        if amount:rules.append(rule('loan_amount','max',amount,pattern,'Loan Amount'))
        specs['union_vehicle_'+suffix]=dict(evidence_id='union_vehicle',category='vehicle',name='Union Miles ('+title+')',repayment='emi',identity='Union Miles',rules=rules,
            notes=['Non-electric Union Miles scope. Electric/hybrid Green Miles is a different scheme. Pre-owned cars must not be older than three years; exact vehicle evidence needs confirmation.', 'Numeric repayment tenure was not established from accessible product text. Income, deductions, vehicle valuation, margin and actual rate require lender assessment. A good credit score alone does not establish eligibility.'])
    for suffix,repayment,months,pattern in [('bullet','bullet',12,r'Bullet Repayment Maximum Tenor: 12 months'),('emi','emi',35,r'EMI Repayment Maximum Tenor upto 35 months')]:
        specs['indian_gold_'+suffix]=dict(evidence_id='indian_gold',category='gold',name='Indian Bank Retail Jewel Loan ('+suffix+')',repayment=repayment,identity='Jewel Loan',rules=[
            rule('age','min',21,r'Entry Age . Minimum 21 years','Age'),
            rule('age','max_at_maturity',70,r'Exit Age . Maximum 70 years','Age at maturity'),tenure(months,pattern)],
            notes=['Retail jewel-loan variant only. Aggregate exposure across agriculture, retail and MSME and multiple accounts requires confirmation; the cross-column exposure table is not converted into a universal new-loan limit.', 'Gold ownership, purity, appraisal, margin and repayment capacity require assessment. Income declaration/proof rules vary by amount and repayment type. Bullet schedules do not use monthly EMI.'])
