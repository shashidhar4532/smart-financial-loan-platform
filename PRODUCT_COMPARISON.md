# Published loan comparison

Open Compare loans, choose a category, then tick 2-6 products. The comparison appears automatically, with no personal-profile, income, age or credit-score form. Selections made on Loans also open directly in this view. The old eligibility?mode=compare deep link redirects here.

The horizontally scrollable product columns show lender, product, repayment type, published interest information, amount limits, tenure, fees, source links and freshness. Open product details for published requirements. Unknown/conditional terms are retained. Information-only products can be selected; inability to assess eligibility does not prevent comparing published terms.

No eligibility decision is made, and no products are excluded based on a profile. No personalized approval percentage, guaranteed rate or EMI is fabricated. EMI needs an amount, rate and tenure, so it remains available through the separate calculator rather than forcing profile inputs into comparison.

POST /api/compare-products accepts only category and 2-6 distinct product_ids, reads the active local/Mongo catalogue, preserves selection order, and rejects unknown IDs or mixed categories. The matching Python endpoint is /compare-products. Responses declare profile_required:false and mode:published_terms. Existing profile-based APIs remain for compatibility, but the mobile comparison no longer uses them.

Validation:41 Python model/comparison/service/ranking tests,20 backend tests and17 mobile tests passed. TypeScript and Android JavaScript export passed. Tests cover all five categories, incomplete products, duplicate/missing IDs, profile rejection and absence of eligibility calls. Housing invariance was checked for RENT/OWN/MORTGAGE/OTHER. Physical phone layout still requires user inspection. No APK generated.
