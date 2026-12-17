# User-downloaded synthetic approval models

Implemented 17 November 2026 IST. Both original CSVs remain unchanged. They are trained and evaluated independently; the datasets were not merged.

## Use in the app

Reload Expo Go, open Home, and tap **Try synthetic approval models**. The default selection is the second dataset discussed with the user (`loan_data.csv`, Ta-wei Lo). Choose either dataset, load its synthetic example or fill every model field, acknowledge the synthetic-data scope, and submit. The page shows a simulated approval estimate, model associations and synthetic holdout metrics. English, Hindi and Kannada interface text is included.

The prior historical US mortgage model is still available through **Open historical mortgage model** at the bottom. No original lender rules or bank catalogue data were changed.

## Actual test results

| Dataset | Original rows | Used rows | Excluded | Test rows | ROC-AUC | Brier | Baseline Brier | Balanced accuracy |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Loan Approval Classification — 45k | 45000 | 44993 | 7 | 8999 | 0.934 | 0.0851 | 0.1697 | 79.4% |
| Synthetic US/Canada — 50k | 50000 | 50000 | 0 | 10000 | 0.952 | 0.0873 | 0.2475 | 87.4% |

Both authors describe synthetic data. These results measure imitation of synthetic labels, not real Indian loan approval accuracy or externally validated probabilities. Neither dataset contains lender IDs or represents all five supported app categories.

## Sources and audits

- `data/raw/user_datasets/loan_data.csv`: [Ta-wei Lo, Loan Approval Classification Dataset](https://www.kaggle.com/datasets/taweilo/loan-approval-classification-data), 45,000 rows and 14 columns. Author documents label 1=approved, 0=rejected. The data was enlarged using SMOTENC. Seven impossible age/work-history rows were excluded. Credit-score averages are almost equal across labels; a strong model on this generator is not evidence of realistic credit scoring.
- `data/raw/user_datasets/Loan_Approval_US_CA_DATASET.csv`: [Parth Patel, Realistic Loan Approval Dataset US & Canada](https://www.kaggle.com/datasets/parthpatel2130/realistic-loan-approval-dataset-us-and-canada), 50,000 rows and 20 columns. Products are personal loan, credit card and line of credit. Education and home improvement are purposes, not separate secured education/home products.
- Author metadata is preserved beside each CSV. File and metadata SHA256 values are included in the JSON artifacts. Model-specific audit/evaluation and scikit-learn verification examples are under `data/approval_research/taweilo/` and `data/approval_research/us_ca/`.
- In both actual files, no recorded previous-default applicant has a positive label. This is a synthetic-data pattern; it was not added as a rule to the real bank eligibility engine.
- Ta-wei metadata lists Apache 2.0. Parth Patel metadata lists CC BY-NC 4.0, while its description says CC BY 4.0; preserve that licensing discrepancy and clarify with the author before redistribution/commercial use. This integration is a local educational experiment.

## Features, units and leakage controls

- Gender, age, education and customer ID are excluded from model inputs. Age is used only to reject invalid source rows. Excluding protected fields does not establish fairness.
- Offered interest and provided ratio columns are excluded. Loan/income and debt/income ratios are recomputed from application inputs; debt/income here means debt balance / annual income, not monthly debt service / income.
- Ta-wei model uses annual income, requested amount, credit score, work experience, credit history, previous defaults, loan purpose and housing ownership. Currency is not established in its author description; the form explicitly requires original dataset units, not INR.
- US/Canada model uses the corresponding financial fields plus assets, debt balance, delinquencies, adverse marks, occupation and dataset product type. Its description specifies USD. There is no automatic INR conversion.
- Neither dataset supplies repayment tenure. The simulator does not invent a tenure feature. No score should be described as bank-specific or category-specific for vehicle/gold/home lending.
- Models are regularized logistic regression with one-hot categorical features, training-only scaling and selected log monetary transforms. A separate calibration subset fits a sigmoid calibrator.
- Grouped random train/calibration/test splits are approximately 60/20/20; identical modeled profiles cannot cross partitions. No test labels fit the classifier or calibrator. Synthetic neighbours generated before splitting may still cross splits, so holdout results can be optimistic. No external, temporal or fairness validation is claimed.
- Missing/unknown input fields, unrecognized categories and wrong currency are rejected. Raw-feature and derived-ratio training ranges cause abstention when exceeded; marginal range checks do not validate every possible feature combination.
- Synthetic scores do not override PASS/FAIL/UNKNOWN bank checks. Indian lender probability ranking retains its explicit compatibility fallback. A model with no lender features cannot validly rank SBI vs HDFC approval chances.

## Reproduce

```powershell
python -m pip install -r loan_platform/requirements-training.txt
python -m loan_platform.train_synthetic_approval
python -m unittest loan_platform.test_synthetic_approval
```

Training artifacts: `data/models/approval_synthetic_taweilo.json` and `data/models/approval_synthetic_us_ca.json`. Runtime inference is transparent JSON math, without pickle execution or importing training libraries. New application inputs are processed in memory and are not saved or used for training.

Endpoints: GET `/api/approval-lab/models`, POST `/api/approval-lab/predict`. The model registry supplies its exact field contract, currency, choices, bounds, audit, metrics and a synthetic held-out example. Prediction requires dataset selection and explicit synthetic acknowledgement. Unsupported bank IDs or Indian currency are not accepted.

Validation: 77 Python tests, 17 backend tests and 12 mobile tests passed (106 total). TypeScript and Android JavaScript export passed. Live LAN predictions succeeded for both models; the main API still reports 68 catalogue products and Expo remains running. No APK generated.


## 2026-11-17 - INR approval probability and loan search suggestions

Single45k model page renamed Loan approval probability; Home/eligibility actions say Check approval probability. US/Canada selector, old mortgage link, acknowledgement and metric panels removed. A short experimental/synthetic label remains. Newly trained ratio-only monetary model accepts monthly income/loan amount in INR without inventing source currency or exchange rates. Original datasets/artifacts/endpoints preserved. See INR_APPROVAL_PROBABILITY.md for actual evaluation and limitations. Loan search now suggests matching products immediately and calls shared recommendations when a profile has amount/tenure; otherwise a personalize action collects details. Filters are collapsible.31 Python/19 backend/17 mobile tests,TypeScript and Android JS export passed. NoAPK.
