# Loan approval probability - single 45k model with INR input

The mobile page is now called Loan approval probability. Home and eligibility link to it as Check approval probability. The app presents only the 45k model; the US/Canada selector and historical mortgage link were removed from this page. Older artifacts and research endpoints remain on disk for reproducibility and compatibility, not in the app flow.

The acknowledgement switch, long scope cards and synthetic test-results panel were removed. A single short label remains: Experimental estimate - trained on synthetic data. Removing this last indication would misrepresent the model, even in a private project. No approval percentage is claimed to be a validated Indian lender probability or used to override deterministic eligibility.

## INR implementation

The author metadata for the 45k file does not establish a currency. The old model included absolute income/amount, so relabelling those inputs as INR or assuming an exchange rate would be invalid. A new model was actually trained using the same 45k source, excluding absolute money features and retaining loan amount / annual income as its only monetary feature. Common scaling of both amounts leaves predictions unchanged.

The new form accepts monthly income and loan amount in rupees. Python multiplies monthly income by 12 and computes the dimensionless loan/income ratio. There is no currency conversion and the original CSV has not been modified or represented as Indian data. Absolute income level has no independent effect in this model. This makes INR inputs mathematically consistent but does not establish applicability or probability calibration for Indian banks. Synthetic labels and limited loan-purpose coverage remain limitations.

The form supports INR grouping separators and a rupee preview. Backend requires INR, strict complete fields, finite positive money, explicit booleans and known categorical values. Unsupported credit/profile/ratio ranges abstain rather than invent a percentage. Model influence factors refer to model associations, not bank underwriting rules.

## Actual training

Source: [Ta-wei Lo 45k dataset](https://www.kaggle.com/datasets/taweilo/loan-approval-classification-data). Original rows:45000; used:44993; excluded:7. Regularized logistic regression and a separately fitted sigmoid calibrator. Identical modeled profiles, including the dimensionless ratio rather than absolute money, remain in one grouped fit/calibration/test partition. Protected/demographic fields and offered interest are excluded. No temporal, external Indian-bank or fairness validation is claimed.

Holdout ROC-AUC: 0.929902. Brier score: 0.089205. Balanced accuracy: 0.78469. These are synthetic holdout metrics; they are retained in artifacts rather than shown in the product UI.

Artifacts: `data/models/approval_synthetic_taweilo_inr.json`, `data/approval_research/taweilo_inr/audit.json` and `verification.json`. Runtime uses JSON math and retains model/source hashes. It does not save financial inputs or retrain on them.

Reproduce: `python -c "from loan_platform.train_synthetic_approval import train; train('taweilo',currency_invariant=True)"`.

API: GET `/api/approval-probability/model`, POST `/api/approval-probability/predict`. The public form contract uses monthly_income; the model internally uses annual_income. No dataset selector or acknowledgement property is needed by these new endpoints.

## Loan search

Loan search now displays matching products as the user types, with loan-category navigation suggestions. With a complete amount/tenure profile, matching products are passed to the shared deterministic recommendation API; the first three ranked results are shown. Without enough profile data, suggestions are labelled products and the user can open personalized recommendations to provide details. No personalized recommendation or approval probability is fabricated from a search string. Existing lender/rate/amount/tenure/employment filters are behind More filters; details and comparison remain available. Stale category/search/profile responses are ignored.

Validation:31 Python model/service/ranking tests,19 backend tests and17 mobile tests passed; TypeScript and Android JS export passed. Currency-scale invariance, real holdout prediction parity, input validation and old model compatibility were checked. Physical phone interaction remains to be inspected. No APK generated.


## 2026-11-17 correction - inverse trends and credit support

The initial INR model had a negative learned credit-score coefficient (-0.4454) and a positive loan/income coefficient (+0.8696). Thus raising credit or income could lower its output. These checks were missed before exposing that model. Its score bound was the fit split's observed418-784, which also rejected800/850/900, although751 itself was accepted.

Retrained as `taweilo-ratio-inr-monotone-v2` on the same cleaned44993 rows. SciPy L-BFGS-B maximizes constrained regularized logistic likelihood with credit_score >=0, loan_to_income <=0 and previous_defaults <=0 coefficients. A separately fitted sigmoid calibrator also has nonnegative slope. No coefficients or output probabilities were flipped after fitting. Other original research models and bank eligibility rules are unchanged. The old INR artifact is backed up under data/history/models/.

The fitted credit and loan/income coefficients are BOTH ZERO. This is a material model limitation: changing those inputs now produces a flat estimate, not evidence of a learned improvement. The result UI explicitly says so. Do not represent this correction as realistic Indian-bank approval prediction. Suitable actual lender outcome data would be needed to establish useful credit/income effects and bank-specific probabilities.

The interface accepts the standard300-900 credit-input range (reference: https://www.cibil.com/faq/credit-score-and-loan-basics). The model still has only418-784 training support. Inputs outside that learned range are bounded to its nearest edge and reported explicitly in `input_adjustments`; the UI explains the mapping. The original submitted profile is not mutated. Scores800/850/900 are accepted, but no learned improvement above784 is claimed. Other training-domain guards, including loan/income-ratio support, remain.

The result contains `limited_feature_effects` to disclose the zero coefficients. Scientific/technical method reference: https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.minimize.html . These monotonic constraints are project modelling assumptions, not invented bank eligibility criteria.

New actual holdout AUC: 0.8949253141628131; Brier: 0.10776638805304523; balanced accuracy: 0.7345590932025206. Unconstrained comparator AUC: 0.929902291647262. The synthetic holdout fit deteriorated under the domain constraints; this tradeoff is retained in the audit, not concealed.

Verification:36 Python model/service/ranking tests and19 backend tests passed; TypeScript and Android JS export passed. Added credit sweeps300-900 including751/785/800/850/900, income and amount direction tests across multiple profiles, explicit edge mapping checks and holdout math parity. Restarted Python/Express and checked live LAN predictions. NoAPK.


## 2026-11-17 - Housing ownership removed

Renting versus owning was another unsupported synthetic association. It has been removed from the INR model, feature matrix, grouped splitting and mobile form instead of forcing an arbitrary home-ownership bonus. The model was actually retrained as taweilo-ratio-inr-monotone-v3. Old API requests containing valid home_ownership values are accepted for compatibility, but the field is explicitly ignored and listed in ignored_inputs; RENT/OWN/MORTGAGE/OTHER yield identical predictions for an otherwise identical person. Original research artifacts retain their own feature contracts.

The earlier credit/income monotonic constraints and the explicit credit-score boundary mapping remain. No housing eligibility criteria were added to the real bank engine. Model probabilities remain experimental synthetic-label estimates, not validated bank approvals.

New actual holdout AUC: 0.8587284513640935; Brier:0.11811052427950379; balanced accuracy:0.6801753845786056. Feature removal worsens synthetic holdout fit; the audit preserves this tradeoff.


## 2026-11-17 - Experience direction correction

The v3 fit still had an employment_years coefficient of -0.1909; increasing work experience could lower the synthetic estimate. Credit-history length was positive, but also lacked an explicit direction constraint. Both were missed in the earlier trend coverage.

Retrained the same source as taweilo-ratio-inr-monotone-v4. Added nonnegative coefficients for employment_years and credit_history_years, retaining nonnegative credit score, nonpositive loan/income ratio and nonpositive previous defaults. Calibration remains constrained nonnegative. These are explicit project modelling assumptions, not claimed lender rules. Runtime refuses artifacts with a missing/wrong direction or negative experience coefficient.

Both experience coefficients fitted to zero. Higher experience can therefore leave the estimate unchanged, but cannot lower it with all other inputs fixed. The UI now lists the actual zero-effect inputs rather than mentioning only credit/income. No artificial experience bonus was added. Housing remains excluded. The old v3 artifact is retained in data/history/models.

Actual new synthetic holdout AUC:0.8557246432016964; Brier:0.11839124902891168; balanced accuracy:0.7122124166284909.

Verification:44 Python model/comparison/service/ranking tests passed, including full integer-range sweeps of both experience fields across loan purposes/default histories, checks for every numeric direction, default-history ordering and rejection of corrupted negative-experience artifacts. TypeScript and Android JS export passed. Python service reloaded and live API sweeps checked. No APK.
