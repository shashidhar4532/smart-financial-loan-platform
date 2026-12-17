# Catalogue expansion — 16 November 2026

## Current coverage

| Category | Records | Banks | Evaluation limits |
|---|---:|---|---|
| Personal | 7 | SBI, HDFC, Axis, ICICI, Kotak, Bank of Baroda, Canara | Six can be screened. Canara has insufficient saved source evidence and is excluded from recommendations. |
| Home | 2 | SBI, ICICI | Partial published criteria; pricing, property assessment and some conditional rules remain unresolved. |
| Education | 2 | SBI, ICICI | Nationality, admission and repayment-term checks; institution, margin, co-borrower, security and moratorium costs require further work. |
| Vehicle | 2 | SBI, ICICI | Published age/term/product-scope checks where available; borrower-specific income, financing and vehicle assessment remain conditional. |
| Gold | 2 | SBI, ICICI | SBI EMI variant and ICICI product with unestablished repayment variant. Gold valuation and security remain unresolved; ICICI age wording is treated as ambiguous. |

This is **15 source-backed records across seven banks and five categories**, not all seven banks in every category. The remaining bank/category combinations have not been populated with invented products or criteria. New-category numeric rates and fees have deliberately not been inferred from unrelated calculator values or banners. Product cost estimates remain unavailable until pricing and repayment assumptions can be supported.

## Implementation

- `loan_platform/catalogue.py`: discovers existing normalized personal-loan records, recovers original source URLs/timestamps from processed data, validates reviewed category records and reports coverage.
- `loan_platform/category_engine.py`: category-specific published-rule checks, separate from the legacy personal engine, and conservative corrections for conditional personal-loan rules.
- `loan_platform/profile_fields.py`: shared form/chat field definitions. Category questions come from supported rules; optional questions can be skipped.
- `loan_platform/collect_categories.py`: checks expected statements on eight official product pages, saves dated raw evidence and source hashes, writes validated records to `data/catalogue/`, and preserves previous records on retrieval/evidence failure. It archives previous versions before replacement.
- The mobile app reads category counts, supports category filtering and category-specific forms/chat, and clears comparison selection when changing category. Cross-category comparison requests are rejected by Python.
- MongoDB import stores category-indexed products and the correct rule representation, retaining previous snapshots.
- Long scraped navigation is bounded in mobile responses. Full original normalized files remain untouched on disk, referenced by `source_file`.

## Personal-loan review corrections

- Axis: INR 15,000 minimum applies to existing customers; INR 25,000 to non-customers. Unknown customer status cannot automatically pass the lower threshold. The age limit is evaluated at maturity.
- ICICI: self-employed age/business-experience rules are separated from salaried rules. Conflicting source statements for salaried age/income remain conditional where applicable. Preferred credit-score guidance is not a hard rejection threshold.
- Kotak: conflicting age statements remain UNKNOWN. The INR 20,000 income statement is associated with a Kotak salary account. “Generally good” credit-score language is not a hard minimum.
- Bank of Baroda: employment-dependent age and continuous-service conditions are not flattened into unconditional rules.
- Canara: visible as insufficient evidence; no false approval, rejection or recommendation.

These corrections live in the platform adapter; existing scraper, normalizer, eligibility CLI scripts and their original JSON are preserved.

## Source pages collected

- [SBI YONO Home Loan](https://sbi.bank.in/web/yono/home-loan)
- [SBI Student Loan](https://sbi.bank.in/web/personal-banking/loans/education-loans/student-loan-scheme)
- [SBI New Car Loan](https://sbi.bank.in/web/personal-banking/loans/auto-loans/sbi-new-car-loan-scheme)
- [SBI Personal Gold Loan](https://sbi.bank.in/web/personal-banking/loans/gold-loan/personal-gold-loans)
- [ICICI Home Loan eligibility](https://www.icici.bank.in/personal-banking/loans/home-loan/eligibility-calculator)
- [ICICI Education Loan](https://www.icici.bank.in/personal-banking/loans/education-loan)
- [ICICI Car Loan FAQs](https://www.icici.bank.in/personal-banking/loans/car-loan/faqs)
- [ICICI Gold Loan](https://www.icici.bank.in/personal-banking/loans/gold-loan)

Source URL, retrieval timestamp, evidence wording, hash and local evidence path are stored in the category records. A successful retrieval is not independent verification or a personalized lender offer. Existing personal-loan snapshots remain historical.

## Verified

- 28 Python tests passed, including original SBI/HDFC behavior, seven-lender conditions, all category flows, category isolation and deferred-repayment protection.
- 10 backend tests passed.
- 3 Android request-helper tests passed.
- TypeScript passed; Android Hermes bundle export succeeded.
- Live Express → Python guided-chat flows completed in all five categories.
- MongoDB controlled import completed for all 15 records.
- The running Expo development server served the updated Android bundle using the LAN API address.
- No APK generated. Phone-side validation of these new screens is still needed.

## Commands

```powershell
# New category sources; inspect data/refresh_reports/category_collection_latest.json afterwards.
python -m loan_platform.collect_categories

# Python regression checks.
python -m unittest loan_platform.test_service loan_platform.test_expansion loan_platform.test_refresh -v

# Import after reviewing new records; Python service must be running.
cd backend
npm run import:data
```

The existing `loan_platform.refresh` worker remains the legacy SBI/HDFC pipeline; it does not silently refresh every new lender. Missing scraper implementations for other banks still need to be supplied or built and tested against permitted official pages.

Next coverage work is adding source-backed records for Axis, HDFC, Kotak, Bank of Baroda and Canara in the four new categories, improving Canara personal-loan extraction, and implementing the remaining conditional collateral, course, employment, rate and fee rules. Do not equate the present partial screening with complete underwriting or all-bank coverage.
