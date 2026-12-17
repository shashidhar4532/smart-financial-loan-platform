"""Reviewed lender-specific documentation; separate from eligibility decisions."""
import hashlib
import json
import re
from pathlib import Path
from datetime import datetime,timezone

ROOT=Path(__file__).resolve().parents[1]
LABELS={
 'pan':['PAN card','पैन कार्ड','ಪ್ಯಾನ್ ಕಾರ್ಡ್'],
 'identity':['One accepted identity proof','एक स्वीकार्य पहचान प्रमाण','ಒಂದು ಸ್ವೀಕಾರಾರ್ಹ ಗುರುತಿನ ದಾಖಲೆ'],
 'address':['One accepted address proof','एक स्वीकार्य पता प्रमाण','ಒಂದು ಸ್ವೀಕಾರಾರ್ಹ ವಿಳಾಸದ ದಾಖಲೆ'],
 'pan_form60':['PAN card or Form 60, as applicable','पैन कार्ड या फॉर्म 60, जहाँ लागू हो','ಪ್ಯಾನ್ ಕಾರ್ಡ್ ಅಥವಾ ಫಾರ್ಮ್ 60, ಅನ್ವಯಿಸಿದಂತೆ'],
 'application':['Completed application and photographs','भरा हुआ आवेदन और फ़ोटो','ಪೂರ್ಣ ಅರ್ಜಿ ಮತ್ತು ಛಾಯಾಚಿತ್ರಗಳು'],
 'salary6':['Last 6 months’ salary slips','पिछले 6 महीनों की वेतन पर्चियाँ','ಕಳೆದ 6 ತಿಂಗಳ ವೇತನ ಚೀಟಿಗಳು'],
 'salary3':['Latest 3 salary slips','नवीनतम 3 वेतन पर्चियाँ','ಇತ್ತೀಚಿನ 3 ವೇತನ ಚೀಟಿಗಳು'],
 'salary2':['Latest 2 salary slips','नवीनतम 2 वेतन पर्चियाँ','ಇತ್ತೀಚಿನ 2 ವೇತನ ಚೀಟಿಗಳು'],
 'salary_bank6':['Salary-account statement for 6 months','6 महीनों का वेतन खाते का विवरण','6 ತಿಂಗಳ ವೇತನ ಖಾತೆಯ ವಿವರ'],
 'bank6':['Last 6 months’ bank statements','पिछले 6 महीनों का बैंक विवरण','ಕಳೆದ 6 ತಿಂಗಳ ಬ್ಯಾಂಕ್ ವಿವರ'],
 'employment':['Employer ID / service or employment evidence','नियोक्ता पहचान / सेवा या रोजगार प्रमाण','ಉದ್ಯೋಗದಾತರ ಗುರುತು / ಸೇವೆ ಅಥವಾ ಉದ್ಯೋಗದ ದಾಖಲೆ'],
 'itr_form16':['Latest ITR / Form 16, where applicable','नवीनतम आयकर रिटर्न / फॉर्म 16, जहाँ लागू हो','ಇತ್ತೀಚಿನ ಆದಾಯ ತೆರಿಗೆ ರಿಟರ್ನ್ / ಫಾರ್ಮ್ 16, ಅನ್ವಯಿಸಿದರೆ'],
 'financials3':['Three years’ balance sheets and profit/loss accounts','3 वर्षों की बैलेंस शीट और लाभ/हानि खाते','3 ವರ್ಷಗಳ ಬ್ಯಾಲೆನ್ಸ್ ಶೀಟ್ ಮತ್ತು ಲಾಭ/ನಷ್ಟ ಖಾತೆಗಳು'],
 'itr3':['Three years’ income-tax returns','3 वर्षों के आयकर रिटर्न','3 ವರ್ಷಗಳ ಆದಾಯ ತೆರಿಗೆ ರಿಟರ್ನ್‌ಗಳು'],
 'title13':['Property title and linked documents for 13 years','13 वर्षों के संपत्ति स्वामित्व और संबंधित दस्तावेज़','13 ವರ್ಷಗಳ ಆಸ್ತಿ ಹಕ್ಕು ಮತ್ತು ಸಂಬಂಧಿತ ದಾಖಲೆಗಳು'],
 'encumbrance13':['Encumbrance certificate for 13 years','13 वर्षों का भार-मुक्ति प्रमाणपत्र','13 ವರ್ಷಗಳ ಋಣಭಾರ ಪ್ರಮಾಣಪತ್ರ'],
 'approved_plan':['Approved building / construction plan','स्वीकृत भवन / निर्माण योजना','ಅನುಮೋದಿತ ಕಟ್ಟಡ / ನಿರ್ಮಾಣ ಯೋಜನೆ'],
 'property':['Property-related documents','संपत्ति संबंधी दस्तावेज़','ಆಸ್ತಿಗೆ ಸಂಬಂಧಿಸಿದ ದಾಖಲೆಗಳು'],
 'income':['Income proof','आय प्रमाण','ಆದಾಯದ ದಾಖಲೆ'],
 'bank':['Bank statements','बैंक विवरण','ಬ್ಯಾಂಕ್ ವಿವರಗಳು'],
 'photos':['Passport-size photographs','पासपोर्ट आकार के फ़ोटो','ಪಾಸ್‌ಪೋರ್ಟ್ ಗಾತ್ರದ ಛಾಯಾಚಿತ್ರಗಳು'],
 'admission':['Admission / offer letter','प्रवेश / ऑफ़र पत्र','ಪ್ರವೇಶ / ಆಫರ್ ಪತ್ರ'],
 'academic':['Academic records / qualifying marksheets','शैक्षणिक रिकॉर्ड / योग्यता अंकपत्र','ಶೈಕ್ಷಣಿಕ ದಾಖಲೆಗಳು / ಅರ್ಹತಾ ಅಂಕಪಟ್ಟಿಗಳು'],
 'expenses':['Course fee / study-expense schedule','पाठ्यक्रम शुल्क / पढ़ाई खर्च का विवरण','ಪಠ್ಯಕ್ರಮ ಶುಲ್ಕ / ಶಿಕ್ಷಣ ವೆಚ್ಚದ ವಿವರ'],
 'co_income':['Co-applicant / guarantor income proof','सह-आवेदक / गारंटर का आय प्रमाण','ಸಹ ಅರ್ಜಿದಾರ / ಖಾತರಿದಾರರ ಆದಾಯ ದಾಖಲೆ'],
 'passport':['Passport for overseas studies','विदेश में पढ़ाई के लिए पासपोर्ट','ವಿದೇಶದ ಶಿಕ್ಷಣಕ್ಕಾಗಿ ಪಾಸ್‌ಪೋರ್ಟ್'],
 'vehicle_quote':['Quotation from an authorised vehicle dealer','अधिकृत वाहन डीलर का कोटेशन','ಅಧಿಕೃತ ವಾಹನ ಮಾರಾಟಗಾರರ ಕೊಟೇಶನ್'],
 'valuation':['Vehicle valuation report','वाहन मूल्यांकन रिपोर्ट','ವಾಹನ ಮೌಲ್ಯಮಾಪನ ವರದಿ'],
 'driving':['Copy of driving licence','ड्राइविंग लाइसेंस की प्रति','ಚಾಲನಾ ಪರವಾನಗಿಯ ಪ್ರತಿ']}

def item(key,pattern,condition='all'):return (key,pattern,condition)

SPECS={
 'docs_sbi_personal':dict(category='personal',products=['state_bank_of_india'],scope='salaried_personal',caveat='sbi_kyc',caveat_pattern=r'Existing to Bank \(ETB\) customers who are fully KYC compliant.{0,180}No need to submit fresh set of KYC documents\.',items=[
     item('pan',r'Permanent Account Number \(PAN\)'),item('salary6',r'6 months. Salary Slips','salaried'),
     item('employment',r'Documentary evidence for ascertaining the employment details.{0,180}Canteen ID','salaried'),
     item('itr_form16',r'Latest ITR/ Form 16, if applicable\.', 'if_applicable'),item('salary_bank6',r'6 months. Salary Account Statement','salaried')]),
 'docs_hdfc_personal':dict(category='personal',products=['hdfc_bank'],scope='digital_personal',items=[
     item('salary3',r'latest 3 salary slips as income proof along with your employer.s information','salaried')],
     caveat='digital_conflict',caveat_pattern=r'No documents are required for availing HDFC Bank Personal Loan'),
 'canara_home':dict(category='home',products=['canara_home'],scope='home_purpose',items=[
     item('identity',r'Proof of Identity PAN CARD/Driver.s License/Voter ID /Passport/ Aadhar Card etc\.'),
     item('address',r'Proof of Residence Driver.s License/Voter Id/Passport / Aadhar Card / Electricity Bill/Telephone Bill etc\.'),
     item('application',r'Stipulated Loan Application with 2 passport size photos.{0,65}guarantor\.'),
     item('title13',r'Title deeds of the property and link documents for the last 13 years\.','property_purpose'),
     item('encumbrance13',r'Encumbrance Certificate for past 13 years\.','property_purpose'),
     item('approved_plan',r'Copy of the approved plan for the proposed construction / extension / addition\.','construction'),
     item('salary_bank6',r'Bank statement of salary account for past 6 months\.','salaried'),
     item('financials3',r'Balance Sheet and Profit & Loss account for past three assessment years\.','self_employed'),
     item('itr3',r'ITR/ITAO filed for past three assessment years\.','self_employed')]),
 'indian_home':dict(category='home',products=['indian_home'],scope='home_purpose',items=[
     item('identity',r'Applicants generally need identity proof'),item('address',r'address proof, income proof'),item('income',r'income proof, bank statements'),
     item('bank',r'bank statements, property documents'),item('property',r'property documents, passport-size photographs','property_purpose'),item('photos',r'passport-size photographs')]),
 'canara_education':dict(category='education',products=['canara_education'],scope='education',items=[
     item('identity',r'Proof of Identity PAN CARD/Driver.s License/Voter ID /Passport/ Aadhar Card etc\.'),
     item('address',r'Proof of Residence Driver.s License/Voter Id/Passport / Aadhar Card / Electricity Bill/Telephone Bill etc\.'),
     item('admission',r'Proof of admission to the course\.'),item('expenses',r'Schedule of expenses for the course\.'),
     item('academic',r'Mark sheet of last qualifying examination\.'),item('co_income',r'Income Proof for Co-applicant/guarantor \(if any\)\.','if_applicable')]),
 'indian_education':dict(category='education',products=['indian_education'],scope='education',items=[
     item('identity',r'Proof of identity and address as per KYC norms\.'),item('address',r'Proof of identity and address as per KYC norms\.'),
     item('academic',r'Proof of academic records\.'),item('admission',r'Proof of admission offer letter or admission letter from the institution\.'),
     item('expenses',r'Statement of cost of study/ schedule of expenses\.'),item('passport',r'Passport to be mandatorily submitted in case of Studies Abroad\.','overseas'),
     item('pan',r'Permanent Account Number \(PAN\) is a mandatory document.{0,110}disbursement\.')]),
 'canara_vehicle':dict(category='vehicle',products=['canara_vehicle_new_car','canara_vehicle_used_car'],scope='vehicle',items=[
     item('application',r'Stipulated Loan Application with 2 passport size photos.{0,65}guarantor\.'),
     item('identity',r'KYC documents of applicant/Co-applicant or guarantor\.'),item('address',r'Proof of Residence \(.{0,180}others\.'),
     item('salary6',r'Latest 6 months. salary slips \(including Co-applicants\)','salaried'),
     item('itr3',r'IT Returns filed for the past three assessment years','self_employed'),
     item('vehicle_quote',r'Quotation of Vehicle from Authorized Dealer\.'),
     item('valuation',r'Valuation Report of Automobile engineer in respect of use vehicles \(if applicable\)\.','used_vehicle')]),
 'indian_vehicle':dict(category='vehicle',products=['indian_vehicle_new_car','indian_vehicle_used_car','indian_vehicle_two_wheeler'],scope='vehicle',items=[
     item('application',r'Completed Application Form with passport size photograph'),item('identity',r'Proof of Identity such as PAN Card / Voter.s ID/Passport/Driving License'),
     item('address',r'Proof of residence such as Recent Telephone Bill / Electricity Bill / Property Tax Receipt / Passport / Voter.s ID\.'),
     item('employment',r'Proof of Employment\.', 'salaried'),item('income',r'Salary Certificate','salaried'),
     item('financials3',r'Balance Sheet for the past three financial years.{0,90}Self employed','self_employed'),
     item('bank6',r'Statement of Bank Account or copy of Bank Passbook for 6 months'),item('driving',r'Copy of Driving License'),
     item('vehicle_quote',r'Quotation for Vehicle to be purchased from the authorized dealer')]),
 'hdfc_bank_gold':dict(category='gold',products=['hdfc_bank_gold'],scope='gold',items=[
     item('identity',r'Identity Proof Valid Passport Valid Driving Licence Voters. ID Card Aadhaar Card issued by UIDAI'),
     item('pan_form60',r'PAN Card or Form 60'),item('address',r'Address Proof Valid Passport Valid Driving Licence Voters. ID Card Aadhaar Card issued by UIDAI')])}


SOURCE_URLS={'docs_sbi_personal': 'https://sbi.co.in/web/personal-banking/loans/personal-loans/sbi-personal-loan', 'docs_hdfc_personal': 'https://www.hdfc.bank.in/personal-loan/documentation', 'canara_home': 'https://www.canarabank.bank.in/pages/housing-loan', 'indian_home': 'https://indianbank.bank.in/en/ib-home-loan', 'canara_education': 'https://www.canarabank.bank.in/iba-model-education-loan-scheme', 'indian_education': 'https://indianbank.bank.in/en/ib-education-loan-iba', 'canara_vehicle': 'https://www.canarabank.bank.in/canara-vehicle', 'indian_vehicle': 'https://indianbank.bank.in/en/ib-vehicle-loan', 'hdfc_bank_gold': 'https://www.hdfc.bank.in/gold-loan'}

from loan_platform.document_expansion import LABELS as EXTRA_LABELS, expanded
LABELS.update(EXTRA_LABELS)
SPECS.update(expanded(item))
SOURCE_URLS.update({'axis_bank_home': 'https://www.axis.bank.in/loans/home-loan', 'bank_of_baroda_home': 'https://bankofbaroda.bank.in/loans/home-loan/baroda-home-loan', 'bank_of_baroda_education': 'https://bankofbaroda.bank.in/loans/education-loan/baroda-gyan', 'axis_bank_education': 'https://www.axis.bank.in/loans/education-loan', 'hdfc_bank_education': 'https://www.hdfc.bank.in/education-loan', 'axis_bank_vehicle': 'https://www.axis.bank.in/loans/car-loan', 'bank_of_baroda_vehicle': 'https://bankofbaroda.bank.in/loans/vehicle-loan/baroda-car-loan', 'docs_icici_gold': 'https://www.icici.bank.in/personal-banking/loans/gold-loan/faqs', 'docs_sbi_gold': 'https://sbi.bank.in/web/personal-banking/loans/gold-loan/personal-gold-loans', 'docs_icici_personal': 'https://www.icici.bank.in/personal-banking/loans/personal-loan/documentation', 'docs_axis_personal': 'https://www.axis.bank.in/loans/personal-loan/eligibility-documentations'})

from loan_platform.document_catalogue import LABELS as CATALOGUE_LABELS, additional
LABELS.update(CATALOGUE_LABELS)
SPECS.update(additional(item))
SOURCE_URLS["docs_union_education"]="https://www.unionbankofindia.bank.in/en/details/education-loan-documents-required"
SOURCE_URLS.update({'docs_bob_personal': 'https://bankofbaroda.bank.in/loans/personal-loan/baroda-personal-loan', 'docs_kotak_personal': 'https://www.kotak.bank.in/en/get-help/personal-loan-docs.html', 'docs_canara_personal': 'https://csis.canarabank.bank.in/retail/Documents/PL%20Documents%20Required.pdf', 'docs_saved_bandhan_personal': 'https://www.bandhan.bank.in/bandhan-personal-loan', 'docs_saved_bank_of_maharashtra_personal': 'https://bankofmaharashtra.bank.in/personal-banking/loans/personal-loan', 'docs_saved_canara_ready_cash': 'https://www.canarabank.bank.in/pages/canara-ready-cash', 'docs_saved_city_union_pqpl_personal': 'https://www.cityunionbank.bank.in/pre-qualified-unsecured-personal-loan', 'docs_saved_federal_digital_personal': 'https://www.federal.bank.in/digital-personal-loans', 'docs_saved_idbi_personal': 'https://www.idbi.bank.in/faq-personal-loan.aspx', 'docs_saved_idfc_firstmoney_personal': 'https://www.idfcfirst.bank.in/personal-banking/loans/personal-loan', 'docs_saved_indian_bank_salary': 'https://indianbank.bank.in/en/salary-loan-ib-clean-loan-to-salaried-class', 'docs_saved_indusind_personal': 'https://www.indusind.bank.in/in/en/personal/loans/personal-loan.html', 'docs_saved_rbl_personal': 'https://www.rbl.bank.in/personal-banking/loans/personal-loan', 'docs_saved_union_personal_private': 'https://www.unionbankofindia.bank.in/en/details/union-personal-scheme-for-salaried-individual-other-than-government-employees', 'docs_saved_icici_education': 'https://www.icici.bank.in/personal-banking/loans/education-loan', 'docs_saved_sbi_student_education': 'https://sbi.bank.in/web/personal-banking/loans/education-loans/student-loan-scheme', 'docs_saved_sbi_new_car_vehicle': 'https://sbi.bank.in/web/personal-banking/loans/auto-loans/sbi-new-car-loan-scheme', 'docs_saved_hdfc_home': 'https://homeloans.hdfc.bank.in/ps/home-loans-in-india', 'docs_saved_indian_gold_bullet': 'https://indianbank.bank.in/en/jewel-loan1', 'docs_icici_home': 'https://www.icici.bank.in/personal-banking/loans/home-loan/documents-required', 'docs_union_home': 'https://www.unionbankofindia.bank.in/en/details/home-loan-documents-required', 'docs_union_vehicle': 'https://www.unionbankofindia.bank.in/en/details/vehicle-loan-documents-required', 'docs_icici_vehicle': 'https://www.icici.bank.in/personal-banking/loans/car-loan/documentation', 'docs_pnb_home': 'https://pnb.bank.in/checklist.html', 'docs_pnb_education': 'https://pnb.bank.in/checklist.html', 'docs_pnb_gold': 'https://pnb.bank.in/checklist.html'})

SOURCE_URLS.update({'docs_saved_kvb_unsecured_personal': 'https://www.kvb.bank.in/personal/loans/personal-loans/personal-loan-unsecured/', 'docs_iob_personal': 'https://www.iob.bank.in/en/Personal-Loans', 'docs_uco_personal': 'https://www.uco.bank.in/documents/d/guest/uco-cash-loan'})

def build(key):
    spec=SPECS[key];evidence=json.loads((ROOT/'data/raw/multi_category'/f'{spec.get("evidence_id",key)}.json').read_text(encoding='utf8'))
    path=(ROOT/evidence['source_file']).resolve()
    if evidence['url']!=SOURCE_URLS[key] or not path.is_relative_to(ROOT/'data/raw') or hashlib.sha256(path.read_bytes()).hexdigest()!=evidence['sha256']:raise ValueError('Source hash/path mismatch')
    text=evidence['text']
    if spec.get('section_pattern'):
        section=re.search(spec['section_pattern'],text,re.I|re.S)
        if not section:raise ValueError('Expected loan-category document section missing: '+key)
        text=section.group(0)
    items=[]
    caveat_match=re.search(spec['caveat_pattern'],text,re.I) if spec.get('caveat_pattern') else None
    if spec.get('caveat_pattern') and not caveat_match:raise ValueError('Published document exception changed: '+key)
    for document,pattern,condition in spec['items']:
        match=re.search(pattern,text,re.I)
        if not match:raise ValueError(f'Expected published document evidence missing: {key}/{document}')
        items.append(dict(id=document,labels=dict(zip(('en','hi','kn'),LABELS[document])),condition=condition,evidence=match.group(0)))
    return dict(id=key,category=spec['category'],lender=evidence['lender'],product_ids=spec['products'],scope=spec['scope'],caveat=spec.get('caveat'),caveat_evidence=caveat_match.group(0) if caveat_match else None,items=items,
                source={k:evidence[k] for k in ('url','retrieved_at_utc','source_file','sha256')},reviewed_at_utc=datetime.now(timezone.utc).isoformat())


def collect():
    directory=ROOT/'data/document_checklists';directory.mkdir(parents=True,exist_ok=True);outcomes=[]
    for key in SPECS:
        try:
            record=build(key);target=directory/f'{key}.json'
            if target.exists():
                previous=json.loads(target.read_text(encoding='utf8'));record['reviewed_at_utc']=previous['reviewed_at_utc']
                if record==previous:outcomes.append(dict(id=key,success=True,unchanged=True));continue
                history=ROOT/'data/history'/datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ');history.mkdir(parents=True,exist_ok=True);(history/target.name).write_bytes(target.read_bytes())
            pending=target.with_suffix('.pending');pending.write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf8');pending.replace(target)
            outcomes.append(dict(id=key,success=True,items=len(record['items'])))
        except (ValueError,KeyError,OSError) as exc:outcomes.append(dict(id=key,success=False,error=str(exc),previous_record_preserved=True))
    report=ROOT/'data/refresh_reports/documents_latest.json';report.parent.mkdir(parents=True,exist_ok=True);report.write_text(json.dumps(outcomes,indent=2),encoding='utf8')
    print(json.dumps(outcomes,indent=2));return all(o['success'] for o in outcomes)


def checklists(category,product_id=None,catalogue=None):
    records=[json.loads(path.read_text(encoding='utf8')) for path in sorted((ROOT/'data/document_checklists').glob('*.json'))]
    matches=[r for r in records if r['category']==category and (not product_id or product_id in r['product_ids'])]
    matches.sort(key=lambda r:(-len(r['items']),r['lender']))
    result=dict(category=category,product_id=product_id,checklists=matches,scope='Published lender-specific excerpts; not a universal or complete sanction checklist')
    if catalogue is not None:
        choices=[]
        for product in catalogue:
            if product['category']!=category or (product_id and product['id']!=product_id):continue
            linked=[r['id'] for r in matches if product['id'] in r['product_ids']]
            choices.append(dict(id=product['id'],lender=product['lender'],product_name=product['product_name'],checklist_ids=linked,
                                document_status='PUBLISHED_EXCERPT' if linked else 'NOT_VERIFIED',sources=product.get('sources',[])))
        result['products']=sorted(choices,key=lambda p:(not bool(p['checklist_ids']),p['lender'],p['product_name']))
    return result


if __name__=='__main__':raise SystemExit(0 if collect() else 1)
