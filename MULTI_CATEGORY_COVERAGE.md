# Multi-bank loan category coverage

Updated 17 November 2026 (IST). Official evidence was retrieved on 16 November UTC.

The catalogue now contains 68 records. Personal loans are unchanged. The second expansion adds 16 records from Canara, Indian Bank and Union Bank; Union Home is information-only and excluded from recommendations. This is partial published-criteria screening, not complete underwriting or every bank/product.

| Category | Product | Repayment | Official source |
|---|---|---|---|
| education | Axis Bank Education Loan | deferred_emi | [Product page](https://www.axis.bank.in/loans/education-loan) |
| education | Baroda Gyan (study in India) | deferred_emi | [Product page](https://bankofbaroda.bank.in/loans/education-loan/baroda-gyan) |
| education | Canara IBA Model Education Loan | deferred_emi | [Product page](https://www.canarabank.bank.in/iba-model-education-loan-scheme) |
| education | HDFC Bank Education Loan (Indian education) | deferred_emi | [Product page](https://www.hdfc.bank.in/education-loan) |
| education | IB Education Loan IBA (regular higher education) | deferred_emi | [Product page](https://indianbank.bank.in/en/ib-education-loan-iba) |
| education | PNB Saraswati (study in India) | deferred_emi | [Product page](https://pnb.bank.in/pnbsaraswatiloan.html) |
| education | Union Special Education Loan (premier abroad, Category A) | deferred_emi | [Product page](https://www.unionbankofindia.bank.in/en/details/special-union-education-loan-schemes-for-premier-institute-abroad-studies) |
| gold | Canara Swarna Loan (bullet) | bullet | [Product page](https://www.canarabank.bank.in/web/guest/swarna-loan) |
| gold | HDFC Bank Gold Loan (variant to be confirmed) | unknown | [Product page](https://www.hdfc.bank.in/gold-loan) |
| gold | Indian Bank Retail Jewel Loan (bullet) | bullet | [Product page](https://indianbank.bank.in/en/jewel-loan1) |
| gold | Indian Bank Retail Jewel Loan (emi) | emi | [Product page](https://indianbank.bank.in/en/jewel-loan1) |
| gold | PNB Digital Gold Loan (retail bullet) | bullet | [Product page](https://pnb.bank.in/DigitalGoldLoan.html) |
| gold | PNB Digital Gold Loan (retail emi) | emi | [Product page](https://pnb.bank.in/DigitalGoldLoan.html) |
| home | Axis Bank Home Loan | emi | [Product page](https://www.axis.bank.in/loans/home-loan) |
| home | Baroda Home Loan | emi | [Product page](https://bankofbaroda.bank.in/loans/home-loan/baroda-home-loan) |
| home | Canara Housing Loan | emi | [Product page](https://www.canarabank.bank.in/pages/housing-loan) |
| home | HDFC Bank Home Loan (resident offering) | emi | [Product page](https://homeloans.hdfc.bank.in/ps/home-loans-in-india) |
| home | IB General Home Loan (purchase/construction) | emi | [Product page](https://indianbank.bank.in/en/ib-home-loan) |
| home | PNB Housing Loan for Public (purchase/construction) | emi | [Product page](https://www.pnb.bank.in/housingloanforpublic.html) |
| home | Union Home | emi | [Product page](https://www.unionbankofindia.bank.in/en/details/union-home) |
| vehicle | Axis Bank New Car Loan | emi | [Product page](https://www.axis.bank.in/loans/car-loan) |
| vehicle | Baroda Car Loan (new car, fixed rate) | emi | [Product page](https://bankofbaroda.bank.in/loans/vehicle-loan/baroda-car-loan) |
| vehicle | Canara Vehicle (new four-wheeler) | emi | [Product page](https://www.canarabank.bank.in/canara-vehicle) |
| vehicle | Canara Vehicle (pre-owned four-wheeler) | emi | [Product page](https://www.canarabank.bank.in/canara-vehicle) |
| vehicle | IB Vehicle Loan (new car) | emi | [Product page](https://indianbank.bank.in/en/ib-vehicle-loan) |
| vehicle | IB Vehicle Loan (new two-wheeler) | emi | [Product page](https://indianbank.bank.in/en/ib-vehicle-loan) |
| vehicle | IB Vehicle Loan (used car) | emi | [Product page](https://indianbank.bank.in/en/ib-vehicle-loan) |
| vehicle | Union Miles (new non-electric four-wheeler) | emi | [Product page](https://www.unionbankofindia.bank.in/en/details/union-vehicle) |
| vehicle | Union Miles (new non-electric two-wheeler) | emi | [Product page](https://www.unionbankofindia.bank.in/en/details/union-vehicle) |
| vehicle | Union Miles (used non-electric four-wheeler) | emi | [Product page](https://www.unionbankofindia.bank.in/en/details/union-vehicle) |

## Limitations preserved

- Rates and fees are now populated for a subset of these additions; see [PARAMETER_DATA_AUDIT.md](PARAMETER_DATA_AUDIT.md) for exact coverage and unresolved gaps. No numeric rate is inferred from calculators, benchmark spreads, expired promotions or malformed zero-rate cells.
- HDFC car is not activated: the headline eight-year tenure is EV-specific, and the displayed promotional offer expired on 31 October 2026. This is not evidence the bank stopped offering car loans.
- Axis education has different tenures across variants. HDFC home has differing age statements. Both retain unresolved criteria rather than a universal hard cutoff.
- Baroda Gyan has amount-dependent 120/180 installment limits. The overall 180 ceiling is screened, but the applicable lower limit remains conditional.
- PNB gold retail EMI and bullet are separate products. Canara Swarna is bullet repayment. Unspecified gold variants and education moratorium schedules do not receive immediate-EMI cost estimates.
- Category eligibility and recommendations share the existing Python service. Minor student ages are accepted by API validation; product rules determine applicable age requirements. Co-applicant answers are supported in forms and guided chat.
- Vehicle coverage now includes selected new-car, used-car and two-wheeler products. Variant-specific table columns and tenure/amount limits are kept separate. Union Miles non-electric products do not establish Green Miles EV eligibility.

## Refresh and verification

```powershell
python -m loan_platform.collect_multi_category --probe
python -m loan_platform.collect_multi_category --from-saved
python -m unittest loan_platform.test_service loan_platform.test_expansion loan_platform.test_personal_coverage loan_platform.test_refresh loan_platform.test_multi_category
cd backend
npm run import:data
```

The source registry is `loan_platform/multi_category_sources.py`; reviewed extraction rules are in `loan_platform/multi_category_rules.py`. Evidence bytes and SHA256 metadata are retained under `data/raw/multi_category/`. Refresh failures preserve active records and are reported in `data/refresh_reports/multi_category_latest.json`. No access restriction or TLS validation was bypassed.

Validation: 53 Python tests, 12 backend tests and 3 mobile API tests passed; TypeScript and Android JavaScript/Hermes export passed. LAN API health reports 68 products, and Expo remains running. No APK was generated.

## Second expansion (17 November 2026 IST)

Canara: housing, IBA education, new four-wheeler and pre-owned four-wheeler. Indian Bank: general home, regular IBA education, three vehicle variants, retail jewel EMI and bullet. Union Bank: information-only home, Category A premier-abroad postgraduate education, and three non-electric Union Miles variants. Student credit score is not used as the co-borrower score for education. Vehicle credit-score questions are supplied by the shared field contract.

Federal Bank home, education and gold retrieval returned access challenges; no records were fabricated and no restriction was bypassed. The Union Swarna Shakti retail page returned too little product evidence, so it was not activated. Rates/fees are still unknown for these new records pending a separate product-specific pricing review.

Live verification: all four category recommendation endpoints returned HTTP 200 through the LAN Express API; Python reported 68 records. The controlled importer added 16 MongoDB records. Expo remained running. No APK was generated.

## Parameter enrichment update

The earlier pricing limitations above describe the initial collection stage. Current coverage: 16 non-personal records have numeric rates; 15 have fee evidence. Read PARAMETER_DATA_AUDIT.md before treating a blank as unpublished. Numeric rates remain unresolved for 22 records. Mobile displays were replaced with readable terms and explicit missing-data labels.
