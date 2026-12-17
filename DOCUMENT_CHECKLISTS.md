# Required-document coverage for the existing catalogue

The chatbot document selector includes every existing product, grouped by the selected loan category. Search by lender or product name. Each product shows only its own linked, reviewed official-source guidance. No requirements are inherited solely because a lender offers another loan.

| Category | Catalogue products | Published guidance | Not yet verified |
| --- | ---: | ---: | ---: |
| Personal | 30 | 21 | 9 |
| Home | 9 | 8 | 1 |
| Education | 9 | 9 | 0 |
| Vehicle | 12 | 11 | 1 |
| Gold | 8 | 7 | 1 |

All 68 products are selectable; 56 have source-backed published excerpts and 12 have no verified exact-product checklist. Published excerpts are not a complete sanction/disbursement checklist. Unverified products show a clear message and their official source link, with no substituted document list.

## What was added

Reviewed guidance now includes all nine education products, eight home products, eleven vehicle products, seven gold products and twenty-one personal products. Existing digital-only, pre-approved, employer, KYC, collateral and overseas-study conditions remain explicit. Shared PNB source pages are scoped to their own loan sections so personal, housing, education and gold requirements cannot bleed into one another.

English, Hindi and Kannada labels and condition notes are available. Source URLs and retrieval dates appear in replies. Raw HTML/PDF hashes and matched evidence remain in controlled records under `data/document_checklists/`. Saved sources were reused; three historical category files had hash mismatches and were replaced for this feature with freshly retrieved official evidence. Original catalogue and eligibility data were not changed.

## Remaining evidence gaps

The rows marked Not verified below require an official checklist for the exact product or a bank confirmation. A checklist for a different scheme (for example CSB Salary Plus versus the catalogue CSB Personal Loan), a generic KYC page, documentation fees or an application field alone is not treated as that product's requirements. Some official links returned 404; others did not publish a checklist. These gaps are visible, not represented as zero required documents.

## Validation and maintenance

Run `python -m loan_platform.document_checklists` to validate and activate the reviewed mappings. Mapping modules: `document_checklists.py`, `document_expansion.py`, `document_catalogue.py`. Source files must remain under `data/raw/`, match the pinned URL and SHA-256, and contain all reviewed patterns. Collection failures preserve prior records. The mobile/API computes selector coverage from the current catalogue, so new products automatically appear as unverified until reviewed.

Validation: 26 Python document/service tests, 18 backend tests, 17 mobile tests and TypeScript checks passed. Android JS export and live API are checked after updating the running service. No APK generated.

## Product-by-product audit

| Category | Bank | Product | Document coverage |
| --- | --- | --- | --- |
| Personal | Axis Bank | Axis Bank Personal Loan | Published excerpts |
| Personal | Bandhan Bank | Bandhan Bank Personal Loan | Published excerpts |
| Personal | Bank of Baroda | Bank of Baroda Personal Loan | Published excerpts |
| Personal | Bank of Maharashtra | Maha Bank Personal Loan | Published excerpts |
| Personal | Canara Bank | Canara Ready Cash | Published excerpts |
| Personal | Canara Bank | PERSONAL LOANS | Published excerpts |
| Personal | City Union Bank | CUB Pre-Qualified Unsecured Personal Loan | Published excerpts |
| Personal | Federal Bank | Federal Bank Digital Personal Loan | Published excerpts |
| Personal | HDFC Bank | HDFC Bank Personal Loan | Published excerpts |
| Personal | ICICI Bank | ICICI Bank Personal Loan | Published excerpts |
| Personal | IDBI Bank | IDBI Personal Loan (existing-customer FAQ scheme) | Published excerpts |
| Personal | IDFC FIRST Bank | FIRSTmoney Personal Loan | Published excerpts |
| Personal | Indian Bank | Salary Loan - IB Clean Loan to Salaried Class | Published excerpts |
| Personal | Indian Overseas Bank | IOB Personal Loan (salaried FAQ scheme) | Published excerpts |
| Personal | IndusInd Bank | IndusInd Bank Personal Loan | Published excerpts |
| Personal | Karur Vysya Bank | KVB Personal Loan (Unsecured) | Published excerpts |
| Personal | Kotak Mahindra Bank | Kotak Mahindra Bank Personal Loan | Published excerpts |
| Personal | RBL Bank | RBL Bank Pre-Qualified Personal Loan | Published excerpts |
| Personal | State Bank of India | SBI Personal Loan | Published excerpts |
| Personal | UCO Bank | UCO Cash Personal Loan | Published excerpts |
| Personal | Union Bank of India | Union Personal - Salaried Individuals other than Government Employees | Published excerpts |
| Personal | CSB Bank | CSB Personal Loan | Not verified |
| Personal | Central Bank of India | Cent Personal Loan | Not verified |
| Personal | Dhanlaxmi Bank | Dhanam Personal Loan | Not verified |
| Personal | Jammu & Kashmir Bank | J&K Bank Personal Consumption Loan (Employees) | Not verified |
| Personal | Nainital Bank | Naini Sahyog Personal Term Loan | Not verified |
| Personal | Punjab & Sind Bank | PSB Personal Loan | Not verified |
| Personal | Punjab National Bank | PNB Swaagat - New to Bank Personal Loan | Not verified |
| Personal | South Indian Bank | SIB-OneScore Personal Loan | Not verified |
| Personal | Tamilnad Mercantile Bank | TMB Personal Loan | Not verified |
| Home | Axis Bank | Axis Bank Home Loan | Published excerpts |
| Home | Bank of Baroda | Baroda Home Loan | Published excerpts |
| Home | Canara Bank | Canara Housing Loan | Published excerpts |
| Home | HDFC Bank | HDFC Bank Home Loan (resident offering) | Published excerpts |
| Home | ICICI Bank | ICICI Bank Home Loan | Published excerpts |
| Home | Indian Bank | IB General Home Loan (purchase/construction) | Published excerpts |
| Home | Punjab National Bank | PNB Housing Loan for Public (purchase/construction) | Published excerpts |
| Home | Union Bank of India | Union Home | Published excerpts |
| Home | State Bank of India | SBI YONO Home Loan | Not verified |
| Education | Axis Bank | Axis Bank Education Loan | Published excerpts |
| Education | Bank of Baroda | Baroda Gyan (study in India) | Published excerpts |
| Education | Canara Bank | Canara IBA Model Education Loan | Published excerpts |
| Education | HDFC Bank | HDFC Bank Education Loan (Indian education) | Published excerpts |
| Education | ICICI Bank | ICICI Bank Education Loan | Published excerpts |
| Education | Indian Bank | IB Education Loan IBA (regular higher education) | Published excerpts |
| Education | Punjab National Bank | PNB Saraswati (study in India) | Published excerpts |
| Education | State Bank of India | SBI Student Loan Scheme | Published excerpts |
| Education | Union Bank of India | Union Special Education Loan (premier abroad, Category A) | Published excerpts |
| Vehicle | Axis Bank | Axis Bank New Car Loan | Published excerpts |
| Vehicle | Bank of Baroda | Baroda Car Loan (new car, fixed rate) | Published excerpts |
| Vehicle | Canara Bank | Canara Vehicle (new four-wheeler) | Published excerpts |
| Vehicle | Canara Bank | Canara Vehicle (pre-owned four-wheeler) | Published excerpts |
| Vehicle | ICICI Bank | ICICI Bank Car Loan | Published excerpts |
| Vehicle | Indian Bank | IB Vehicle Loan (new car) | Published excerpts |
| Vehicle | Indian Bank | IB Vehicle Loan (new two-wheeler) | Published excerpts |
| Vehicle | Indian Bank | IB Vehicle Loan (used car) | Published excerpts |
| Vehicle | State Bank of India | SBI New Car Loan | Published excerpts |
| Vehicle | Union Bank of India | Union Miles (new non-electric four-wheeler) | Published excerpts |
| Vehicle | Union Bank of India | Union Miles (used non-electric four-wheeler) | Published excerpts |
| Vehicle | Union Bank of India | Union Miles (new non-electric two-wheeler) | Not verified |
| Gold | HDFC Bank | HDFC Bank Gold Loan (variant to be confirmed) | Published excerpts |
| Gold | ICICI Bank | ICICI Bank Gold Loan | Published excerpts |
| Gold | Indian Bank | Indian Bank Retail Jewel Loan (bullet) | Published excerpts |
| Gold | Indian Bank | Indian Bank Retail Jewel Loan (emi) | Published excerpts |
| Gold | Punjab National Bank | PNB Digital Gold Loan (retail bullet) | Published excerpts |
| Gold | Punjab National Bank | PNB Digital Gold Loan (retail emi) | Published excerpts |
| Gold | State Bank of India | SBI Personal Gold Loan (EMI variant) | Published excerpts |
| Gold | Canara Bank | Canara Swarna Loan (bullet) | Not verified |
