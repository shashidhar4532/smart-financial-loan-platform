"""Product-specific pricing enrichment from hash-checked official schedules.

Only reviewed evidence populates values. Calculator controls and unrelated
variants never supply a missing price. Failed checks preserve the active record.
"""
import hashlib
import json
import re
from loan_platform.collect_personal import ROOT

PRICING_SOURCES=[
 ('indian_rates','Indian Bank','Retail lending rates','https://indianbank.bank.in/en/interest-rates-on-personal-segment-loan-products'),
 ('indian_fees','Indian Bank','Retail lending fees','https://indianbank.bank.in/en/processing-fee-on-personal-segment-loan-products'),
 ('union_rates','Union Bank of India','Retail lending rates','https://www.unionbankofindia.bank.in/pdf/retail_roi.pdf'),
]


def rate(low,high,kind='floating'):
    return dict(starting_rate=low,maximum_rate=high,rate_type=kind,quote_type='published_range',personalized=False)


def enrich(record,evidence):
    product=record['product'];key=record['id'];facts=[]
    def add(section,pattern,values,source=None,note=None):
        facts.append((section,pattern,values,source,note))
    if key=='axis_bank_vehicle':
        add('interest_rate',r'Effective ROI Range \(per annum\) 8\.85% - 11\.70%',rate(8.85,11.70,'fixed'))
        add('processing_fee',r'Processing Fee Upto 2% of the loan amount \+ GST',dict(percentage=2,fee_type='up_to',taxes_excluded=True))
    if key=='bank_of_baroda_vehicle':
        add('interest_rate',r'Fixed Rate:.{0,140}New Car Effective Rate of Interest From 8\.50% to 11\.20%',rate(8.5,11.2,'fixed'),note='Fixed new-car table; the lower digital-loan banner is a different offer. Insurance-linked concessions are conditional.')
        add('processing_fee',r'Loan amount upto Rs 10 lacs . Rs\. 1500/- \+ GST Loan amount above Rs 10 lacs . Rs\. 2000/- \+ GST',dict(fee_type='conditional'),note='Standard fee: ₹1,500 up to ₹10 lakh; ₹2,000 above. Direct-channel, government and Yoddha concessions differ. GST extra.')
    if key=='bank_of_baroda_home':
        add('interest_rate',r'Floating Rate:.{0,260}Effective Rate of Interest From 7\.40% to 9\.15%',rate(7.4,9.15),note='Non-staff floating-rate table; credit score, amount and insurance-related premium affect the quote. Fixed-rate zero placeholders are not valid rates.')
    if key=='bank_of_baroda_education':
        add('interest_rate',r'Baroda Gyan Conditions Study in India Upto Rs\.7\.50 Lakh.{0,100}10\.15% Above Rs 7\.50 lakh.{0,100}10\.05%',rate(10.05,10.15),note='Standard floating table: 10.15% up to ₹7.5 lakh, 10.05% above. Concessions and risk premium are conditional; Yoddha rate excluded.')
        add('processing_fee',r'Unified Processing Charges- Up to Rs\.7\.50 Lakh :NIL Above Rs\.7\.50 Lakh: 1\.00% of Loan amount maximum Rs\. 10,000',dict(fee_type='conditional'),note='Up to ₹7.5 lakh: nil; above: 1%, capped at ₹10,000. Property/legal, portal and tax charges may be additional.')
    if key=='hdfc_bank_gold':
        add('interest_rate',r'Minimum of 9\.10%\* p\.a\. to a maximum of 24%\* p\.a\.',rate(9.1,24,'not_specified'),note='Published range across gold options; actual variant and quote require confirmation. No EMI is inferred for an unspecified schedule.')
        add('processing_fee',r'Loan processing charge \(processing fee\) Maximum 1% of Disbursal Amount',dict(percentage=1,fee_type='up_to',taxes_excluded=True),note='Published maximum before taxes; promotional nil-fee headline is conditional. Valuation and other charges are additional.')
    if key=='hdfc_home':
        add('interest_rate',r'effective interest rates between 8% and 13\.45%',dict(status='conflicting',rate_type='floating'),note='The same page also publishes 8.10%–13.55% in its special-rate table. Both are retained; no single starting rate or EMI is chosen from the conflicting statements.')
        add('interest_rate',r'For All Loans\* Policy Repo Rate \+ 2\.60% to 8\.05%= 8\.10% to 13\.55%',dict(status='conflicting',rate_type='floating'),note='Conflicting published ranges on this page: 8%–13.45% in prose and 8.10%–13.55% in the table. Applicable current pricing requires lender confirmation.')
    if key=='canara_gold':
        add('processing_fee',r'Swarna loan 0\.30% of the Loan amount with a minimum of Rs\.250\.00 and maximum of Rs\.3000\.00',dict(percentage=.3,minimum_amount=250,maximum_amount=3000,fee_type='published_schedule',taxes_excluded=True))
        add('interest_rate',r'RLLR \+ 1\.10% w\.e\.f\., 02\.10\.2026',dict(rate_type='floating',benchmark_formula='RLLR + 1.10%',status='benchmark_only'),note='Product page publishes a spread; a separate older rate page differs. Numeric rate is unresolved pending a consistent current benchmark/schedule.')
    if key=='canara_home':
        add('processing_fee',r'fee of 0\.50% \(Min Rs\.1500/-\+GST and Max\. Rs\.10,000/-\+GST\)',dict(percentage=.5,minimum_amount=1500,maximum_amount=10000,fee_type='standard_before_waiver',taxes_excluded=True),note='Standard schedule. Page advertises a festival waiver from 1 October to 31 December 2026; confirm applicability. This is not an exact payable fee.')
    if key=='canara_vehicle_new_car':
        add('loan_amount',r'No upper limit in Vehicle loan quantum\.',dict(limit_type='capacity_based'),note='No fixed headline ceiling for new vehicles; sanctioned amount remains subject to income, repayment capacity, margin and valuation.')
    if key=='union_vehicle_new_car':
        add('loan_amount',r'New 4-wheeler - No ceiling',dict(limit_type='capacity_based'),note='No fixed published ceiling; amount depends on income, deductions and vehicle cost.')
    if key=='canara_education':
        add('loan_amount',r'Loan Quantum Need-based finance',dict(limit_type='need_based'),note='Eligible course expenses and applicable margin/security determine the amount; this is not unlimited guaranteed funding.')
    if key.startswith('canara_vehicle_'):
        add('processing_fee',r'Processing charges 0\.25% on the loan amount with a minimum of Rs\.1000/-\+GST and maximum of Rs\.5000/-\+GST',dict(percentage=.25,minimum_amount=1000,maximum_amount=5000,fee_type='standard_before_waiver',taxes_excluded=True),note='Standard schedule before the conditional festival waiver advertised for 1 October–31 December 2026. GST extra.')
    if key.startswith('pnb_gold_'):
        add('processing_fee',r'0\.30% of loan amount \+ GST or Rs\. 500 \+ GST, whichever is higher',dict(percentage=.3,minimum_amount=500,fee_type='published_schedule',taxes_excluded=True),note='Retail fee, not the agricultural fee grid. Appraisal and tax charges are additional.')
    indian_rates={
      'indian_home':(r'IB Home Loan, IB Home Loan \(NRI\) 7\.35% to 8\.80%',7.35,8.8),
      'indian_education':(r'Education Loan 7\.30% to 10\.40%',7.3,10.4),
      'indian_vehicle_new_car':(r'IB Vehicle Loan 7\.75% to 9\.10%',7.75,9.1),
      'indian_vehicle_used_car':(r'IB Vehicle Loan for Purchase of User Car \$ 9\.80% to 11\.90%',9.8,11.9),
      'indian_vehicle_two_wheeler':(r'Vehicle Loan for Purchase of 2 Wheeler 9\.15% to 10\.65%',9.15,10.65),
      'indian_gold_bullet':(r'Term Loan with Bullet Repayment \(3M, 6M, 12M\) 9\.35%',9.35,9.35),
    }
    if key in indian_rates:
        pattern,low,high=indian_rates[key];add('interest_rate',pattern,rate(low,high),'indian_rates','Floating schedule snapshot; borrower-specific quote and applicable concessions require confirmation.')
    indian_fees={
      'indian_vehicle_new_car':(r'IB Vehicle Loan \(Car\) Rs\.1200 \+ GST',dict(fixed_amount=1200)),
      'indian_vehicle_two_wheeler':(r'IB Vehicle Loan \(2 Wheeler\) 1% on the loan amount',dict(percentage=1)),
      'indian_vehicle_used_car':(r'IB Vehicle Loan \(Used Car\) 1% on the loan amount \(max. ₹10000\)',dict(percentage=1,maximum_amount=10000)),
      'indian_home':(r'Loan amount up to Rs\.25\.00 lakh: 1500 \+ GST Loan amount above Rs\.25\.00 lakh up to Rs\.75\.00 lakh: 2500 \+ GST Loan amount above Rs\.75\.00 lakh: Rs\.5000 \+ GST',dict(fee_type='conditional')),
      'indian_education':(r'IB Educational Loan . Study In India & Studies Abroad Upto ₹10 lakhs: Nil Above ₹10 lakhs: 0\.15% max\. ₹3000\.00',dict(fee_type='conditional')),
    }
    if key in indian_fees:
        pattern,values=indian_fees[key];add('processing_fee',pattern,dict(fee_type='published_schedule',taxes_excluded=True)|values,'indian_fees','Amount-specific slabs and applicable concessions apply; GST extra. See published evidence below.')
    if key=='union_home':
        add('interest_rate',r'1\.1\. UNION HOME / AWAS/.{0,1300}600 to 649 EBLR \+ 1\.35% = 9\.60%',rate(7.4,9.6),'union_rates','Floating general-home table. Rates vary by credit score, employment and ownership. CRE, Smart Save and fixed-rate variants excluded.')
    if key=='union_education':
        add('interest_rate',r'Rate of Interest for Cat .A. Institute.{0,500}9\.50%.{0,200}8\.75%.{0,160}8\.50%',rate(8.5,9.5),'union_rates','Category A only: 9.50% unsecured up to ₹40 lakh; 8.75% for 50–<100% collateral; 8.50% for ≥100% collateral, subject to the scheme.')
    union_rates={
      'union_vehicle_new_car':(r'New 4 -Wheeler 825 & above EBLR . 0\.40% = 7\. 85%.{0,1100}below 650 EBLR \+ 2\.00% = 10\. 25%',7.85,10.25),
      'union_vehicle_two_wheeler':(r'New 2 -Wheeler 700 & above EBLR \+ 3\.10% = 11 \.35% below 700 EBLR \+ 3\.20% = 11 \.45%',11.35,11.45),
      'union_vehicle_used_car':(r'Old 4 - Wheeler \(Not older than 3 years\) 700 & above EBLR \+ 3\.60% = 11 \.85% below 700 EBLR \+ 3\.70% = 11\.95%',11.85,11.95),
    }
    if key in union_rates:
        pattern,low,high=union_rates[key];add('interest_rate',pattern,rate(low,high),'union_rates','Non-electric Union Miles floating-rate grid; score and employment determine actual pricing. Rate rows do not override the separate eligibility criteria.')
    for section,pattern,values,source_id,note in facts:
        source=evidence
        if source_id:
            spec=next(s for s in PRICING_SOURCES if s[0]==source_id)
            source=json.loads((ROOT/'data/raw/multi_category'/f'{source_id}.json').read_text(encoding='utf8'))
            path=(ROOT/source['source_file']).resolve()
            if not path.is_relative_to(ROOT/'data/raw/multi_category') or source['url']!=spec[3] or source['lender']!=record['lender'] or hashlib.sha256(path.read_bytes()).hexdigest()!=source['sha256']:
                raise ValueError('Pricing source identity/hash mismatch')
        match=re.search(pattern,source['text'],re.I)
        if not match:raise ValueError('Pricing evidence changed: '+key+' / '+section)
        provenance={k:v for k,v in source.items() if k in ('url','final_url','retrieved_at_utc','source_file','sha256','fetch_method')}
        provenance['verification_status']='published_facts_checked'
        if not any(s['url']==provenance['url'] for s in record['sources']):record['sources'].append(provenance)
        index=next(i for i,s in enumerate(record['sources']) if s['url']==provenance['url'])
        product[section].update(values|dict(status='published' if values.get('status') is None else values['status'],original_text=match.group(0),source_index=index))
        if note:product[section]['conditions']=note
    for section in ('loan_amount','interest_rate','tenure','processing_fee'):
        values=product[section]
        if not values.get('status'):
            available=any(isinstance(v,(int,float)) for v in values.values())
            values['status']='partially_collected' if available else 'not_collected'
            values['missing_reason']='Not yet established from the reviewed official sources; confirm with lender.'
    return record
