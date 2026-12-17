"""Generate the review deck from inspected project evidence; no app changes."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / '.report-tools'))
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE

OUT = ROOT / 'reports' / 'Smart_Financial_Loan_Review.pptx'
r = Presentation()
r.slide_width, r.slide_height = Inches(13.333), Inches(7.5)
NAVY='102447'; BLUE='245BDE'; TEAL='007F86'; INK='26354C'; MUTED='62718A'; BG='F3F6FC'
def box(s,x,y,w,h,color):
    q=s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    q.fill.solid(); q.fill.fore_color.rgb=RGBColor.from_string(color); q.line.fill.background()
    return q
def text(s,x,y,w,h,value,size=22,color=INK,bold=False):
    t=s.shapes.add_textbox(Inches(x),Inches(y),Inches(w),Inches(h)).text_frame
    t.word_wrap=True
    for i,line in enumerate(value.split('\n')):
        p=t.paragraphs[0] if i==0 else t.add_paragraph(); p.text=line
        p.font.name='Aptos'; p.font.size=Pt(size); p.font.bold=bold; p.font.color.rgb=RGBColor.from_string(color)
        p.space_after=Pt(13)
    return t
def slide(title,section='PROJECT REVIEW',note=''):
    s=r.slides.add_slide(r.slide_layouts[6]); s.background.fill.solid(); s.background.fill.fore_color.rgb=RGBColor.from_string(BG)
    text(s,.55,.25,12,.35,section,11,BLUE,True)
    text(s,.55,.83,12.1,1.4 if '\n' in title else .85,title,29 if '\n' in title else 31,NAVY,True)
    text(s,.6,7.08,11,.25,'SMART LOANS  |  Major project phase III  |  20 November 2026',10,MUTED)
    text(s,12.05,7.05,.7,.3,f'{len(r.slides):02}',11,MUTED)
    if note:s.notes_slide.notes_text_frame.text=note
    return s
def cards(title,items,note='',section='PROJECT REVIEW'):
    s=slide(title,section,note); n=len(items); gap=.22; w=(12.1-gap*(n-1))/n
    for i,(head,body) in enumerate(items):
        x=.6+i*(w+gap); box(s,x,1.95,w,4.65,'FFFFFF')
        text(s,x+.22,2.2,w-.44,.9,head,22,BLUE,True)
        tf=text(s,x+.22,3.12,w-.44,3.2,body,18)
        for paragraph in tf.paragraphs: paragraph.space_after=Pt(8)
    return s
def bullets(title,lines,note='',section='PROJECT REVIEW'):
    s=slide(title,section,note); box(s,.6,1.95,12.1,4.65,'FFFFFF')
    text(s,.95,2.22,11.4,4.15,'\n'.join('\u2022 '+v for v in lines),22)
    return s

s=slide('Smart Financial Loan Comparison\nand Recommendation Platform','MAJOR PROJECT | PHASE III REVIEW')
text(s,.65,2.25,8,1.1,'An Android decision-support application\nfor comparing loans and understanding eligibility',25,MUTED)
text(s,.65,4.0,8,2.1,'Presented by\nHemanth R  (1SI23AD015)     Shashidhar  (1SI23AD045)\nTanush  (1SI23AD059)          Vinod  (1SI23AD062)',20,INK)
box(s,9.25,2.3,3.3,3.7,BLUE)
text(s,9.55,2.65,2.7,3,'29 banks\n5 loan categories\n68 products',27,'FFFFFF',True)
s.notes_slide.notes_text_frame.text='Names and student IDs retained from the supplied major_phase2 (1)7th.pptx. Institution and guide details were not supplied and have not been invented.'

bullets('Abstract',[
 'Combines official lender information with category-specific profile collection.',
 'Evaluates published criteria and explains matches, failures and unknowns.',
 'Offers product comparison, EMI estimates and preference-based ranking.',
 'Provides English, Hindi and Kannada conversational assistance.',
 'Includes a separate experimental approval model; it does not predict bank-specific sanction.'
], 'Evidence: RUN_MOBILE.md; mobile/app; loan_platform/service.py; INR_APPROVAL_PROBABILITY.md.')
cards('Introduction and problem statement',[
 ('Fragmented information','Rates, fees, tenure and documents are spread across many lender pages.'),
 ('Different requirements','Income, employment, collateral and course requirements vary by product.'),
 ('Uncertain decisions','Starting rates and published eligibility do not establish a personalized offer.')
])
bullets('Objectives',[
 'Build a usable Android application with a simple financial dashboard.',
 'Support personal, home, education, vehicle and gold loan exploration.',
 'Provide explainable eligibility checks and user-priority recommendations.',
 'Compare published products without requiring personal information.',
 'Keep source evidence, missing information and model limitations traceable.'
])
cards('Related work and design implications',[
 ('Probability calibration','Niculescu-Mizil & Caruana (2005) study prediction quality and calibration.\nProject implication: evaluate probability quality separately from classification.'),
 ('Learned recommendations','Cheng et al. (2016) combine memorization and generalization.\nProject implication: learned ranking needs interaction data; the current app uses explainable rules.')
], 'Related work, not a claim that these papers implement Indian loan underwriting. References: https://icml.cc/Conferences/2005/proceedings/papers/079_GoodProbabilities_NiculescuMizilCaruana.pdf ; https://research.google/pubs/wide-deep-learning-for-recommender-systems/ .', 'LITERATURE SURVEY')
cards('Proposed system',[
 ('Explore and compare','Browse lender products, inspect source terms and compare 2-6 loans within one category.'),
 ('Understand fit','Submit relevant details; inspect bank requirements alongside profile values and explanations.'),
 ('Choose priorities','Sort by compatibility, published interest, estimated EMI or available fee scenarios.')
], 'Evidence: PRODUCT_COMPARISON.md; LOAN_RANKING.md; mobile/app/compare.tsx.')
s=slide('System architecture','SYSTEM DESIGN','Evidence: backend/src/app.js; loan_platform/service.py; backend/src/db.js; mobile/src/api.ts. MongoDB is optional; local catalogue mode remains functional.')
for x,title,body in [( .65,'Android app','React Native + Expo\nTypeScript + Router'),(4.65,'Express API','Validation + security\nREST orchestration'),(8.65,'Python service','Eligibility + EMI\nRanking + model inference')]:
    box(s,x,2.1,3.7,1.75,'FFFFFF'); text(s,x+.18,2.25,3.34,.45,title,22,BLUE,True);text(s,x+.18,2.85,3.34,.85,body,18)
text(s,4.34,2.6,.35,.6,'>',24,TEAL,True);text(s,8.34,2.6,.35,.6,'>',24,TEAL,True)
box(s,1.0,4.5,5.4,1.65,NAVY);text(s,1.25,4.75,4.9,1.2,'Official lender sources\nCollection > normalization > reviewed catalogue',19,'FFFFFF')
box(s,6.8,4.5,5.4,1.65,NAVY);text(s,7.05,4.75,4.9,1.2,'Storage and evidence\nLocal JSON / optional MongoDB + snapshots',19,'FFFFFF')
cards('Technology stack',[
 ('Mobile','React Native 0.83\nExpo SDK 55\nTypeScript + Expo Router\nAsyncStorage for demo API URL'),
 ('Backend and data','Node.js + Express\nPython + FastAPI\nMongoDB + Mongoose\nJSON catalogue / model artifacts'),
 ('Speech and modelling','expo-speech\nexpo-speech-recognition\nConstrained logistic regression\nSeparate sigmoid calibration')
], 'Versions: mobile/package.json. Native speech recognition requires a native build; Expo Go does not provide the installed recognition module.')
s=slide('Current loan coverage','DATA COLLECTION','Evidence: MULTI_CATEGORY_COVERAGE.md; DOCUMENT_CHECKLISTS.md; current project catalogue. 29 unique banks across categories, not 29 in every category.')
rows=[('Personal','30'),('Home','9'),('Education','9'),('Vehicle','12'),('Gold','8')]
for i,(label,num) in enumerate(rows):
    y=1.95+i*.83; text(s,.8,y,2,.5,label,22,NAVY,True); box(s,3,y,7.8*int(num)/30,.48,BLUE);text(s,11.25,y,1,.5,num,22,BLUE,True)
text(s,.8,6.35,11.5,.4,'68 products across 29 unique banks; terms and rule completeness vary by product.',17,MUTED)
bullets('Data collection and normalization',[
 'Collect official HTML/PDF lender sources and retain retrieval evidence.',
 'Normalize amount, rate type, tenure, fees and published requirements.',
 'Keep starting rates, ranges and conditional offers distinct.',
 'Preserve conflicting or missing values rather than inventing replacements.',
 'Retain previous verified records when a collection or validation step fails.'
], 'Evidence: loan_platform/collect_categories.py; category_pricing.py; monthly_refresh.py; original normalizers.')
cards('Published-criteria eligibility engine',[
 ('Criterion states','PASS: requirement satisfied\nFAIL: explicit mismatch\nUNKNOWN: unresolved evidence\nINFO: contextual condition'),
 ('Overall decision','Any applicable FAIL: not eligible under published criteria.\nOtherwise UNKNOWN: conditional.\nOtherwise: criteria match.'),
 ('Result explanation','Potential matches retain conditional labels.\nTap a product for the submitted value, lender rule, source and reason.')
], 'Evidence: eligibility_engine_v3.py; loan_platform/category_engine.py; mobile/src results components. A published-criteria match is not bank approval.')
cards('Preserving important lender conditions',[
 ('Tenure conflict','HDFC evidence includes conflicting tenure ranges; uncertainty is preserved rather than choosing a range arbitrarily.'),
 ('Missing rules','Missing SBI employment or tenure evidence does not become automatic rejection.'),
 ('Credit language','An ideal or preferred score is not interpreted as a hard minimum unless the lender explicitly states one.')
], 'Evidence: continuity document; current eligibility adapter and tests. Historical source conditions must not be presented as fresh bank offers.')
bullets('Explainable recommendations and sorting',[
 'Compatibility considers known mismatches and unresolved criteria.',
 'Interest, EMI and fee sorting operate within eligibility groups.',
 'Unavailable metrics sort after available information.',
 'Ranking responses identify the effective priority and assumptions.',
 'Approval-probability and processing-time sorting currently fall back to compatibility.'
], 'Evidence: loan_platform/ranking.py; LOAN_RANKING.md. The separate synthetic model is not used to assign probabilities to Indian bank products.')
cards('EMI calculator and published-product comparison',[
 ('EMI calculation','EMI = P r (1+r)^n / ((1+r)^n - 1)\nr = annual rate / 1200\nn = repayment months\nZero interest: EMI = P / n.'),
 ('Cost interpretation','Displays EMI, interest and repayment estimates.\nStarting-rate assumptions are explicit; fee scenarios exclude unknown charges.'),
 ('Product comparison','Select 2-6 same-category loans.\nCompare published rate, amount, tenure, fees and sources.\nNo personal profile required.')
], 'Evidence: PRODUCT_COMPARISON.md; Python EMI implementation; /api/compare-products. Comparison itself does not fabricate personalized EMI.')
cards('Multilingual conversational assistant',[
 ('Support experience','Customer-care style message bubbles, service shortcuts, quick replies and retry states.'),
 ('Shared decision engine','Collects category-specific details and calls the same backend used by forms.\nNo separate chatbot eligibility rules.'),
 ('Languages and voice','English, Hindi and Kannada.\nText-to-speech and native-build recognition.\nDevice voices and permissions affect availability.')
], 'Evidence: mobile/src/supportChat.ts; chatAnswers.ts; Voice.tsx; RUN_MOBILE.md. Guided support is implemented; unrestricted AI financial advice is not claimed.')
cards('Loan-specific required documents',[
 ('Selection coverage','All 68 products are selectable.\nSearch and category selection identify the exact lender/product.'),
 ('Evidence coverage','56 products have source-backed published excerpts.\n12 remain unverified.\n50 reviewed checklists contain 277 entries.'),
 ('Conditions preserved','KYC, employment, collateral and course-specific conditions stay visible.\nNo checklist is silently copied from another scheme.')
], 'Evidence: DOCUMENT_CHECKLISTS.md; data/refresh_reports/document_coverage.json. Published excerpts are not complete sanction/disbursement checklists.')
bullets('Experimental approval probability: methodology',[
 'Public Taweilo synthetic dataset: 45,000 rows; 44,993 used after cleaning.',
 'Loan amount / annual income is the monetary feature; INR input is accepted.',
 'Identical modeled profiles stay within one fit/calibration/test partition.',
 'Constrained logistic fit and nonnegative sigmoid calibration control direction.',
 'Housing ownership is excluded; predictions remain separate from bank eligibility.'
], 'Evidence: data/models/approval_synthetic_taweilo_inr.json; INR_APPROVAL_PROBABILITY.md; training source. Source: https://www.kaggle.com/datasets/taweilo/loan-approval-classification-data .')
cards('Model results and observed limitations',[
 ('Held-out evaluation','Current monotone-v4\nROC-AUC: 0.8557\nBrier score: 0.1184\nBalanced accuracy: 71.22%'),
 ('Flat effects','Credit score, loan/income and both experience coefficients fitted to zero.\nImproving them may leave the estimate unchanged.'),
 ('Scope boundary','Synthetic-label evaluation only.\nNo validated Indian-bank probability, bank-specific model or causal effect is claimed.')
], 'Current metrics verified against the monotone-v4 model artifact and INR_APPROVAL_PROBABILITY.md. Balanced accuracy is not ordinary accuracy. Monotonic constraints are modelling assumptions, not lender criteria.')
cards('Database, privacy and API security',[
 ('Storage design','Products, provenance and historical snapshots.\nControlled MongoDB import.\nLocal development mode remains available.'),
 ('API protections','Request schema validation, error handling, CORS, security headers and rate limiting.'),
 ('Privacy','Profiles and chat stay in memory by default.\nOnly the demo API URL is persisted on device.\nProvider credentials stay server-side.')
], 'Evidence: backend/src/app.js; backend/src/db.js; mobile/src/api.ts; RUN_MOBILE.md. This is implementation scope, not an independent security audit.')
bullets('30-day data refresh pipeline',[
 'Monthly worker covers product, pricing and document-source dependencies.',
 'Deduplicates sources, stages collection and validates before activation.',
 'Uses source timestamps, hashes, history, locking and failure reports.',
 'First documented run: 95 source successes and 5 failures; all 68 products retained.',
 'Windows scheduled-task persistence remains unresolved; user-terminal activation is required.'
], 'Evidence: MONTHLY_REFRESH.md and continuity update. First run: 63 product updates/5 preserved, 48 document updates/2 preserved. Do not claim the Windows task is currently active.')
cards('Testing and verification',[
 ('Financial and data tests','Criterion boundaries, simultaneous failures, missing evidence, conflicting tenure and data preservation.\nModel trend sweeps and inference parity.'),
 ('API and mobile checks','Validation and retrieval, product comparison, shared engine routing, chat parsing and endpoint persistence.\nTypeScript and Android bundle checks.'),
 ('Validation boundaries','Latest documented targeted suites: 44 Python and 25 mobile tests at different milestones.\nPhysical-device voice and final UI checks remain necessary.')
], 'Historical checks from INR_APPROVAL_PROBABILITY.md and COLLEGE_DEMO_APK.md; not a fresh comprehensive test run for this presentation. Test suite counts refer to different stages and are not summed.')
cards('Android packaging and college-demo deployment',[
 ('APK completed','Expo cloud build finished.\nAndroid package:\ncom.smartfinancial.loans\nAPK size: approximately 82.7 MB.'),
 ('Demo network','Python on port 8000.\nExpress on port 3000.\nPhone and laptop share Wi-Fi.\nInstalled APK needs the API, not Metro.'),
 ('Editable connection','Settings > Demo server\nEnter laptop LAN API address.\nTest and save connection.\nDemo profile permits local HTTP.')
], 'Verified: artifacts/college-demo-watch.json status FINISHED; local APK exists at artifacts/SmartLoans-college-demo-a6edc575.apk, 82,748,972 bytes. Build completion does not establish a physical-device acceptance test.')
cards('Limitations and future enhancements',[
 ('Data completeness','Expand exact-product rate, fee and eligibility evidence.\nResolve ambiguous source terms and verify remaining document gaps.'),
 ('Prediction research','Obtain consented real Indian lender outcomes.\nEvaluate calibration, subgroup performance, temporal stability and useful feature effects.'),
 ('Deployment quality','Activate and monitor scheduling.\nComplete device and translation review.\nMove to a hosted HTTPS backend for wider access.')
])
bullets('Conclusion',[
 'Implemented an Android loan exploration and decision-support platform.',
 'Integrated 68 products across five categories with traceable source evidence.',
 'Connected eligibility, ranking, costs and multilingual assistance to shared services.',
 'Completed a cloud APK build for a laptop-backed college demonstration.',
 'Real underwriting outcomes and broader source verification remain future work.'
])
s=slide('References and project evidence','REFERENCES')
refs=[
 'Niculescu-Mizil & Caruana (2005). Predicting Good Probabilities with Supervised Learning.',
 'https://icml.cc/Conferences/2005/proceedings/papers/079_GoodProbabilities_NiculescuMizilCaruana.pdf',
 'Cheng et al. (2016). Wide & Deep Learning for Recommender Systems.',
 'https://research.google/pubs/wide-deep-learning-for-recommender-systems/',
 'Taweilo. Loan Approval Classification Data (public synthetic dataset).',
 'https://www.kaggle.com/datasets/taweilo/loan-approval-classification-data',
 'Project evidence: RUN_MOBILE.md; PRODUCT_COMPARISON.md; DOCUMENT_CHECKLISTS.md;',
 'LOAN_RANKING.md; INR_APPROVAL_PROBABILITY.md; MONTHLY_REFRESH.md;',
 'mobile/package.json; current model artifact; artifacts/college-demo-watch.json.'
]
text(s,.7,1.95,12,4.7,'\n'.join(refs),16)
s.notes_slide.notes_text_frame.text='The supplied demo was used for the overall review sequence and presenter identities. Vague or unverifiable demo literature entries were not reproduced. Repository documentation and actual files support implementation claims. No new app test execution is asserted.'
s=slide('Thank you','QUESTIONS & DISCUSSION')
text(s,.7,2.35,11.8,1.5,'Explore. Compare. Understand.',38,BLUE,True)
text(s,.7,4.2,11.6,1.5,'Demo flow\nHome > Choose loan type > Check eligibility > Inspect match details\nCompare products > Calculate EMI > Ask the multilingual assistant',23,INK)
OUT.parent.mkdir(exist_ok=True)
r.save(OUT)
print(f'Created {OUT} ({len(r.slides)} slides)')

# Verify package readability and shape bounds before handing over the deck.
check=Presentation(OUT)
issues=[]
for idx,s in enumerate(check.slides,1):
    for sh in s.shapes:
        if sh.left<0 or sh.top<0 or sh.left+sh.width>check.slide_width+10 or sh.top+sh.height>check.slide_height+10:
            issues.append((idx,sh.name))
if issues: raise RuntimeError(f'Out-of-bounds shapes: {issues}')
print('Validation passed: package reopens, all shapes within slide bounds.')
