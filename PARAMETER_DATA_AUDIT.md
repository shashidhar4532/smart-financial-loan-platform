# Non-personal loan parameter audit

Updated 17 November 2026 IST. Coverage expansion previously left every numeric interest-rate field blank; most processing fees were not collected. This update imports checked pricing and replaces raw empty-object displays with readable mobile summaries. Personal loan data is unchanged.

| Category | Products | Numeric rate collected | Fee evidence collected |
|---|---:|---:|---:|
| home | 9 | 3 | 2 |
| education | 9 | 3 | 2 |
| vehicle | 12 | 8 | 7 |
| gold | 8 | 2 | 4 |

## Remaining work and distinctions

22 of 38 non-personal products still lack a resolved numeric rate, and 23 lack imported fee evidence. These are collection gaps or source ambiguity, not proof that a lender does not publish the term. The mobile UI explicitly labels uncollected fields. Do not claim every parameter is complete.

HDFC home publishes conflicting ranges on one page; both are shown in the conditions and no rate is selected for EMI. Canara Swarna has a benchmark formula and inconsistent older schedule; no numeric benchmark-derived quote is invented. Indian Bank jewel bullet pricing does not supply the EMI variant rate. Conditional slabs and campaign waivers remain visible instead of being flattened into an exact fee. Education moratorium, bullet and unspecified schedules still do not use immediate EMI.

## Collected parameters by product

| Product | Rate status | Fee status |
|---|---|---|
| Axis Bank Education Loan | not_collected | not_collected |
| Baroda Gyan (study in India) | published | published |
| Canara IBA Model Education Loan | not_collected | not_collected |
| HDFC Bank Education Loan (Indian education) | not_collected | not_collected |
| ICICI Bank Education Loan | not_collected | not_collected |
| IB Education Loan IBA (regular higher education) | published | published |
| PNB Saraswati (study in India) | not_collected | not_collected |
| SBI Student Loan Scheme | not_collected | not_collected |
| Union Special Education Loan (premier abroad, Category A) | published | not_collected |
| Canara Swarna Loan (bullet) | benchmark_only | published |
| HDFC Bank Gold Loan (variant to be confirmed) | published | published |
| ICICI Bank Gold Loan | not_collected | not_collected |
| Indian Bank Retail Jewel Loan (bullet) | published | not_collected |
| Indian Bank Retail Jewel Loan (emi) | not_collected | not_collected |
| PNB Digital Gold Loan (retail bullet) | not_collected | published |
| PNB Digital Gold Loan (retail emi) | not_collected | published |
| SBI Personal Gold Loan (EMI variant) | not_collected | not_collected |
| Axis Bank Home Loan | not_collected | not_collected |
| Baroda Home Loan | published | not_collected |
| Canara Housing Loan | not_collected | published |
| HDFC Bank Home Loan (resident offering) | conflicting | not_collected |
| ICICI Bank Home Loan | not_collected | not_collected |
| IB General Home Loan (purchase/construction) | published | published |
| PNB Housing Loan for Public (purchase/construction) | not_collected | not_collected |
| SBI YONO Home Loan | not_collected | not_collected |
| Union Home | published | not_collected |
| Axis Bank New Car Loan | published | published |
| Baroda Car Loan (new car, fixed rate) | published | published |
| Canara Vehicle (new four-wheeler) | not_collected | published |
| Canara Vehicle (pre-owned four-wheeler) | not_collected | published |
| ICICI Bank Car Loan | not_collected | not_collected |
| IB Vehicle Loan (new car) | published | published |
| IB Vehicle Loan (new two-wheeler) | published | published |
| IB Vehicle Loan (used car) | published | published |
| SBI New Car Loan | not_collected | not_collected |
| Union Miles (new non-electric four-wheeler) | published | not_collected |
| Union Miles (new non-electric two-wheeler) | published | not_collected |
| Union Miles (used non-electric four-wheeler) | published | not_collected |

## Provenance and validation

Reviewed mappings: `loan_platform/category_pricing.py`. Supplementary Indian Bank rates/fees and Union Bank rate PDF are hash-checked, linked to each affected product and refreshed by the existing multi-category collector. Primary product-page pricing is matched against explicit reviewed evidence. Changed expected prices fail closed, preserving active records.

API fixed-fee cost scenarios now include fixed processing fees. All costs remain estimates at published starting/minimum rates, excluding taxes and other charges. No loan approval or personalized quote is implied.

Validation: 58 Python, 12 backend and 3 mobile API tests passed (73 total); TypeScript passed. Mobile list/detail/comparison now show published ranges, amount/tenure bounds, fees, conditions and clear missing-data labels. Android JS export passed; no APK generated.
