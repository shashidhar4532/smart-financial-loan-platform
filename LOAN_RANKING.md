# User-priority loan ranking

Implemented 17 November 2026 IST.

The eligibility, comparison and recommendation APIs accept `priority`:

- `compatibility`: published eligibility groups, fewer unknown criteria, then estimated repayment excluding fees.
- `interest_rate`: lowest published starting/minimum rate within each eligibility group.
- `monthly_emi`: lowest estimated EMI for the submitted amount and tenure.
- `processing_fee`: lowest published fee scenario, excluding GST and other charges; actual waivers and conditions remain unresolved.
- `processing_time`: reserved for comparable verified timing data; currently explicitly falls back to compatibility.
- `approval_probability`: reserved for an applicable validated model; currently explicitly falls back to compatibility, with a null probability.

Unknown metrics sort after known metrics within each eligibility group. Cheap but incompatible products never outrank compatible ones. Deterministic tie breaking uses product ID. No weighted approval score or random percentage is generated. Response fields include requested/effective priority, metric value, availability, fallback reason and ranking explanation. Chat uses the same backend contract.

Mobile eligibility/recommendation/comparison forms include the priority selector in English, Hindi and Kannada. Results display the actual backend ranking explanation. Selecting a new priority clears stale results; submit again to apply it.

## Initial model research (historical note; superseded by the update below)

The user authorized a public dataset for an experimental model. No dataset has been downloaded, no model has been trained, and no approval prediction accuracy is claimed. Official HMDA data was researched because it provides real mortgage application actions (originated, approved-but-not-accepted, denied). It concerns US mortgages and cannot supply valid lender-specific probabilities for Indian personal, home, education, vehicle or gold products. A future research model must retain that scope boundary. Do not map foreign or synthetic approval probabilities onto Indian lenders.

References: https://ffiec.cfpb.gov/documentation/api/data-browser/ and https://ffiec.cfpb.gov/documentation/publications/loan-level-datasets/lar-data-fields

Validation: four Python ranking tests cover unknown prices, incompatible products, zero fees, explicit unavailable-model/time fallbacks and API priority validation. Backend priority validation/forwarding test passes. Relevant Python suites (47 tests), backend (13 tests) and mobile TypeScript pass; live LAN requests verify interest/fee sorting and unavailable probability/time fallbacks. No APK generated.


## Trained research model update (17 November 2026)

A historical US mortgage model has now been downloaded, trained, calibrated, evaluated and integrated into a separate app screen. HMDA was blocked; the documented public loanapp dataset from the Wooldridge maintainer was used. Details and real evaluation: APPROVAL_MODEL.md. The model is not applicable to Indian loan products; the ranking fallback remains intentional.
