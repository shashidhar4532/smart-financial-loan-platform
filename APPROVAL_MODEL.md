# Experimental loan approval model

Implemented 17 November 2026 IST. This is an actual trained research model, not a hand-written probability score. It does **not** predict approval by Indian banks and is not used to rank the Indian loan catalogue.

## Open it on Android

Reload Expo Go. On Home, open **Try synthetic approval models**, then select **Open historical mortgage model** at the bottom. The same link appears after selecting Approval probability in Check Eligibility/Recommendations. Choose **Load a public dataset example**, review the scope acknowledgement, then submit. English, Hindi and Kannada UI text is included. Amounts on this research screen are explicitly USD, not INR; your regular loan profile is not automatically converted or submitted here.

The screen shows an experimental estimate, six model associations and held-out evaluation. Associations are relative to the training mean, not causal explanations or lender criteria. Inputs outside any training feature range receive no probability. Range checks do not establish that every combination within those marginal ranges is representative. No profile storage or user-data training is implemented.

## Dataset and provenance

- Public `loanapp` dataset from the maintainer of the Wooldridge teaching-data package: [dataset documentation](https://justinmshea.github.io/wooldridge/reference/loanapp.html).
- Original attribution: Hunter and Walker (1996), *The Cultural Affinity Hypothesis and Mortgage Lending Decisions*. The package documentation connects the data to the Boston Federal Reserve mortgage-lending study.
- Source file, retrieval time, URL and SHA256: `data/approval_research/source.json`; original public data: `loanapp.RData`.
- The current HMDA API request returned HTTP 403 and was not bypassed. A Boston College HTTPS request also failed TLS negotiation; certificate checks were not disabled. The public maintainer's dataset was downloaded normally instead.
- Original rows: 1989; retained: 1981; excluded: 8 (invalid/non-finite ratios or unsupported loan-term/range values). Raw source includes an extreme missing-value sentinel in loan term; it was not treated as a real term.
- The label is 1 when action is 1 (originated) or 2 (approved but not accepted); action 3 is denied. The supplied approve column was checked against action codes. This is an approval-label experiment, not a repayment/default classifier.
- The historical US teaching sample is old and selective. It is not a current Indian lender application dataset. The 1,989 count is an observation count, not a claim that the observations are from the year 1989.

## Training and evaluation

Features: loan / applicant annual income, loan / property purchase price, repayment months, self-employment, bankruptcy record and the dataset's clean-credit-history indicator. Loan amounts/income and price units were checked against the supplied loan-to-price variable. No age, race, sex, marital status, geography, lender identity, action, reject, PMI approval or review-count feature is used. Historical outcomes can still encode discrimination; protected-feature exclusion is not a fairness audit.

Identical financial-feature vectors are grouped so they cannot appear across different splits. Seeds 42 and 43 create training 1189, separate sigmoid-calibration 396, and held-out test 396 applications. Scaling and base logistic regression fit only the training split; calibration fits only its separate split. The test set is not used to choose hyperparameters or the calibration method. This is a grouped random holdout, not temporal, external or lender-specific validation.

| Held-out metric | Model | Constant training-prevalence baseline |
|---|---:|---:|
| ROC-AUC | 0.690 | 0.500 |
| Brier score (lower is better) | 0.1020 | 0.1104 |
| Log loss (lower is better) | 0.3565 | 0.3794 |
| Accuracy | 88.4% | 87.4% |
| Balanced accuracy | 56.6% | 50.0% |

At the 0.5 threshold, the model detects only **7 of 50 denials (14%)** and misses 43. High overall accuracy largely reflects the approval-heavy sample. Calibration does not establish reliable individual probabilities: uncalibrated held-out Brier was 0.1005, slightly better than the calibrated score. Calibration-bin counts/observed rates are retained in `evaluation.json`. No confidence interval, fairness performance, modern-population accuracy or bank-specific accuracy is claimed.

Artifact: `data/models/approval_research.json`. Its scaler, coefficients and calibration parameters are transparent JSON. Runtime inference uses Python standard library plus existing validation, without loading pickle/joblib or requiring training libraries. Ten held-out examples verify JSON inference against scikit-learn probabilities. `model_dataset.csv` retains only the six financial features, label and split for audit.

## Reproduce

```powershell
python -m pip install -r loan_platform/requirements-training.txt
python -m loan_platform.collect_approval_data
python -m loan_platform.train_approval_model
python -m unittest loan_platform.test_approval_model
```

Collector checks the reviewed source hash and refuses silent replacement if the public source changes. Training also verifies the source hash. Failed evaluation does not make a model available for inference. Training does not run automatically on API startup. Existing Indian eligibility rules and source records are preserved.

API: GET `/api/approval-research/model`; POST `/api/approval-research/predict`. Prediction requires market `US_historical_Boston`, category `home`, currency `USD`, explicit scope acknowledgement and all financial fields. India, INR, other categories, lender IDs and unknown inputs are rejected. Indian approval-probability sorting still explicitly falls back to compatibility because no applicable Indian model exists.

Validation: 70 Python tests, 15 backend tests, 12 mobile tests, TypeScript and Android JavaScript export passed. Live LAN model information and sample prediction returned HTTP 200; the existing API still reports 68 products and Expo is running. No APK generated.


The newer, separately trained user-downloaded synthetic models are documented in SYNTHETIC_APPROVAL_MODELS.md. The historical model described here is preserved.
