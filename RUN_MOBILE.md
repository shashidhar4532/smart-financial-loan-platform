# Smart Loans mobile application

The original scraper, normalizers, eligibility engines and all lender JSON files are preserved. `loan_platform/service.py` imports `eligibility_engine_v3.py`; JavaScript contains no duplicate eligibility engine.

## Start locally

From this project root in three terminals:

```powershell
python -m pip install -r loan_platform/requirements.txt
python -m uvicorn loan_platform.service:app --host 127.0.0.1 --port 8000
```

```powershell
cd backend
npm ci
npm start
```

```powershell
cd mobile
npm ci
npx expo start
```

For a physical Android phone, copy `mobile/.env.example` to `mobile/.env` and set `EXPO_PUBLIC_API_URL` to `http://YOUR_COMPUTER_LAN_IP:3000/api`. The phone and computer must share a network. Restart Metro after changing this variable. The default Android emulator address is `http://10.0.2.2:3000/api`. Keep Python bound to loopback; only Express needs LAN access. Hosted deployments must use HTTPS.

Current coverage (16 November 2026): 30 personal-loan records across 29 of the 33 RBI-listed public/private banks in the target registry; 28 banks support partial published-criteria screening. Dhanlaxmi is information-only, and Bank of India, Karnataka Bank, YES BANK and DCB remain pending verification. The original generic Canara extraction stays insufficient, but Canara Ready Cash is now available. The catalogue now has 68 records: home 9, education 9, vehicle 12 and gold 8, alongside 30 personal records. See [MULTI_CATEGORY_COVERAGE.md](MULTI_CATEGORY_COVERAGE.md) for the new products and category-specific limitations. See [PERSONAL_BANK_COVERAGE.md](PERSONAL_BANK_COVERAGE.md) for the full bank list, product scope and gaps. This is not complete underwriting or every product offered by every bank.

## Verification

```powershell
python -m unittest loan_platform.test_service loan_platform.test_expansion loan_platform.test_personal_coverage loan_platform.test_refresh loan_platform.test_multi_category loan_platform.test_category_pricing -v
cd backend
npm test
cd ../mobile
npm run typecheck
npx expo install --check
npm run export:android
```

`GET http://localhost:3000/api/health` checks the Python dependency too. Python's API documentation is at `http://127.0.0.1:8000/docs`.

## Android APK

`mobile/eas.json` includes an internal APK profile and a production AAB profile. A JavaScript export is not an APK.

For Expo cloud builds, connect your Expo account/project and configure a reachable HTTPS API URL before building:

```powershell
cd mobile
npx eas-cli login
npx eas-cli build:configure
npx eas-cli build --platform android --profile preview
```

EAS requires account access, network connectivity, and signing credentials. Local Windows builds require Android Studio, Android SDK, a supported JDK and an emulator or connected device. `npx expo run:android` generates and builds the native development app. No successful APK build or on-device test is implied by configuration files.

Speech output uses `expo-speech`. Speech recognition uses `expo-speech-recognition` and requires a custom native build, microphone permission, and a device speech service supporting the selected language. Expo Go displays an explicit unsupported message. Text entry remains available. Android voice availability and Hindi/Kannada voices depend on device services and installed languages.

## MongoDB

Local mode works without MongoDB. To import, create `backend/.env` from its example, set `MONGODB_URI`, start Python, then run:

```powershell
cd backend
npm run import:data
```

Import is explicit, hashes records, skips identical imports, and saves the previous record in `ProductSnapshot` when content changes. Products include rules, original normalized records, provenance, validation metadata and import timestamps. Set `DATA_MODE=mongo` to serve imported catalogue records. The Python engine still owns decisions using the workspace normalized files and reviewed data/catalogue records. The API rejects evaluation with HTTP 409 when imported MongoDB data differs from those files; re-import after every refresh. Financial profiles and chat histories are never stored in MongoDB.

## Refresh

```powershell
# Stage collection and normalization, retain existing snapshots on failure:
python -m loan_platform.refresh --fetch
# Repeat every 24 hours in a foreground worker:
python -m loan_platform.refresh --fetch --interval-hours 24
```

The worker stages legacy scripts in a temporary directory, reports errors, checks basic pricing/provenance, retains changed records in `data/history/`, and writes `data/refresh_reports/`. It does not bypass access restrictions. It is deliberately separate from public HTTP routes. Review reports and changed records before importing into MongoDB. The legacy HDFC normalizer expects `data/processed/hdfc_personal_loan_v2.json`, which is missing in the supplied workspace; the nested processed HDFC file is already normalized and is not silently substituted. A successful future scraper run produces a raw page dataset in the nested folder; the worker bridges that real raw output into the legacy normalizer path only after checking its shape. Existing HDFC normalized records remain usable when refresh fails. Refresh validation is structural, not independent lender verification.

## Financial interpretation and limits

The adapter returns PASS / FAIL / UNKNOWN / INFO checks and applies FAIL before UNKNOWN to the overall result. Unpublished criteria remain visible as UNKNOWN. HDFC's two tenure ranges and provenance remain unchanged; the mobile API conservatively returns UNKNOWN for conflicting tenure. SBI tenure remains unpublished, not invented. HDFC's ideal credit score is not a hard minimum. Remaining lender conditions require confirmation.

EMI is calculated server-side using a stable amortization formula, including zero interest. Published starting rates are illustrative assumptions. Fees, fee waivers, GST and additional charges are preserved as source wording, not fabricated exact amounts. The API also returns published fee-cap scenarios and repayment plus that fee-cap scenario, explicitly excluding taxes and other charges. Exact total borrowing cost remains unknown. Ranking is explicit: known incompatibility, number of unresolved checks, then illustrative repayment excluding fees. It does not establish the best personalized offer.

The chatbot is a functional guided conversation returning structured fields to the same `/evaluate` service. It accepts numeric amounts including lakh/crore/k notation, uses employment choice buttons, and asks experience questions only for salaried categories. It does not yet perform general free-form financial question answering. An optional OpenAI-compatible provider can generate the introductory greeting using server-only `AI_CHAT_URL`, `AI_MODEL`, and `AI_API_KEY`; it receives no financial profile and cannot modify decisions, costs or rankings. Without credentials, the guided flow is fully rule-based. Core navigation/forms/messages support English, Hindi and Kannada; original source terms and detailed engine evidence remain in their source language. No machine-learning training is claimed.

Source records are historical snapshots and are labelled as such. Existing normalized SBI fee fields omit the source minimum in one field; the full fee wording remains visible. No exact all-in borrowing cost or universal waiver is asserted. A full production review, device accessibility testing, translation review, signed Android deployment and on-device voice verification remain separate validation steps. Local MongoDB import, catalogue retrieval and comparison requests were verified successfully.


## Verified on 14 November 2026

- Python: 15 tests passed (eligibility, edge cases, fee scenarios, age exception, refresh preservation).
- Express: 8 tests passed (validation, catalogue, shared engine routing, errors, chat).
- TypeScript: `npm run typecheck` passed.
- Expo SDK 55: `npx expo install --check` passed.
- Android: `npm run export:android` produced the Hermes bundle and metadata in `mobile/dist/`. A first attempt hit a temporary Windows EBUSY file lock; the retry succeeded.
- Live Express ? Python requests passed in local mode and with a MongoDB-backed catalogue.
- Controlled import created SBI and HDFC product records in local `smart_loans` MongoDB.
- Original Python scripts and normalized source JSON were not overwritten.
- No APK was compiled: Android SDK/ADB/Gradle are absent, and cloud building was deferred at the user's request. No phone/emulator UI or microphone test was performed.

Implementation references: [Expo manual Router installation](https://docs.expo.dev/router/installation/), [Expo SDK 55 reference](https://docs.expo.dev/versions/v55.0.0/), [speech recognition module documentation](https://github.com/jamsch/expo-speech-recognition).


## Personal coverage validation ? 16 November 2026

42 Python tests, 11 backend tests and 3 mobile request-helper tests passed. TypeScript passed. The live API served 30 personal-loan records and processed comparisons for all 28 screenable records; four other categories retained two products each. The 38-record catalogue was imported into local MongoDB with prior snapshots preserved. See PERSONAL_BANK_COVERAGE.md for source and collection limitations.

Android Hermes bundle export passed after retrying a temporary Windows EBUSY file lock. This did not generate an APK.

A further regression check passed for keeping source-browser profiles outside Metro's mobile watcher. Expo was restarted after moving the generated cache out of the mobile project. Future browser collection uses the system temporary directory.

Parameter completeness and remaining collection gaps: [PARAMETER_DATA_AUDIT.md](PARAMETER_DATA_AUDIT.md).


## Loan-type dropdown and multilingual voice chat (17 November 2026)

Check Eligibility and Recommendations now have a loan-type dropdown at the top. Choose Personal, Home, Education, Vehicle or Gold; the shared field contract supplies the appropriate form. Comparison keeps its selected category to avoid comparing products from different categories.

Open Loan assistant from the bottom tab. Select English, Kannada or Hindi inside the chat, then select the loan type. Prompts, standard messages and choice labels follow the selected language. Type answers, use choice buttons, or dictate using the phone keyboard microphone. Common English/Hindi/Kannada amount words and Devanagari/Kannada digits are parsed into the same backend fields. Unrecognized answers require correction rather than being guessed. This remains a guided assistant using the shared deterministic eligibility/recommendation engine.

“Listen to response” reads the current question or result summary. “Read questions aloud” enables automatic playback. Install the corresponding Android text-to-speech voice if it is missing. Voice availability and permission/network errors are shown without crashing the chat.

Expo Go supports spoken output through expo-speech. The installed expo-speech-recognition library requires a native development build for the in-app microphone; this change does not create a development build or APK. In Expo Go, use the keyboard microphone for speech-to-text where the keyboard supports the selected language. Native recognition is configured for en-IN, kn-IN and hi-IN, uses microphone permission handling, and still requires testing on a physical development build.

Validation: 12 mobile tests and TypeScript pass. API chat requests succeed for all three language codes. Physical-device microphone/language-pack behavior was not verified by automated tests. No APK generated.


## Trained experimental approval model

Home now links to **Try experimental approval model (US research)**. It uses real public historical mortgage data, with scope acknowledgement, out-of-range abstention and visible evaluation. Read [APPROVAL_MODEL.md](APPROVAL_MODEL.md) before presenting its predictions. It does not supply Indian bank probabilities. No APK was generated.


## User-downloaded datasets integrated

Home now opens **Try synthetic approval models**, with separate 45k/50k model selections; the historical mortgage model remains linked inside it. Read [SYNTHETIC_APPROVAL_MODELS.md](SYNTHETIC_APPROVAL_MODELS.md) for audit, real evaluation, units and limitations. Models are educational synthetic simulations and do not assign probabilities to Indian banks. No APK generated.


## Customer-care chat layout

Loan Assistant now uses conversation bubbles, real request-time typing feedback, quick service actions and suggested replies, plus a fixed message composer above the app tabs. It is labelled automated support. Language, loan category, automatic speech and restarting are under **Options**; **Voice controls** opens spoken-output/input controls beside the composer. Existing Expo Go/development-build speech limits still apply.

Try “I need a personal loan”, “What documents do I need?”, “Will I get approved?”, “help”, or “EMI”. Supported Hindi/Kannada loan/support phrases use the same internal categories and profile fields. The assistant asks one shared-backend question at a time; numeric, choice and boolean replies use the existing validated parser. Unsupported messages receive guidance rather than invented answers. Completed screening opens through the Results button in the conversation; individual bank details remain available there. This is a guided automated assistant with support intents, not a live customer-care agent or an unrestricted generative chatbot.

Chat history stays in memory. Retry preserves the failed structured request, and stale replies after category changes are ignored. Sixteen mobile tests, TypeScript and Android JS export were checked; physical phone keyboard/voice interaction still requires user verification. No APK generated.

## Loan-specific document checklists

Loan Assistant no longer shows the “How can you help?” shortcut. “Required documents” calls the API for the selected loan category; explicit requests such as “documents for an education loan” use that category. Choose a lender in the reply to see its published checklist in English, Hindi or Kannada, with conditions and an official source link.

Nine reviewed checklists (53 document entries) currently cover personal (SBI/HDFC), home (Canara/Indian Bank), education (Canara/Indian Bank), vehicle (Canara/Indian Bank), and gold (HDFC). These are lender-specific examples, not coverage of every catalogue bank. Missing product-specific checklists stay unavailable. SBI existing-customer KYC exceptions and HDFC paperless/salary-slip conditions are preserved.

The separate controlled records are in `data/document_checklists/`. Rebuild from reviewed saved official source evidence with `python -m loan_platform.document_checklists`; failed validation preserves existing records and reports in `data/refresh_reports/documents_latest.json`. This does not change eligibility rules or require a MongoDB catalogue import. New sources require review and an explicit evidence mapping.

Validation: 83 Python tests, 18 backend tests and 17 mobile tests passed; TypeScript and Android JavaScript export passed. No APK generated. Physical phone interaction remains to be checked after reloading Expo.


## 2026-11-17 ? Expanded chatbot document coverage

Removed the ?Will I get approved?? quick action. Required documents now has 20 official-source checklists (117 entries) across seven banks: personal4, home4, education5, vehicle4, gold3. See DOCUMENT_CHECKLISTS.md for coverage, evidence and conditional requirements. Source-backed records remain separate from deterministic eligibility and MongoDB catalogue data. Typed approval questions still receive the existing non-guarantee support response. Validation: Python document/service22, mobile chat/parser10, TypeScript passed. No APK.

## 2026-11-17 - Document selector covers the entire existing catalogue

Required documents now offers a searchable bank-and-product selector for all 68 products (30 personal, 9 home, 9 education, 12 vehicle, 8 gold). Fifty reviewed official-source checklists supply 277 document entries linked to 56 exact products. The remaining 12 are explicitly not verified and show official source links; they never inherit another product's requirements. All9 education products have published guidance. Published excerpts are not complete sanction/disbursement lists. See DOCUMENT_CHECKLISTS.md and data/refresh_reports/document_coverage.json for the product audit. New products appear automatically as unverified until mappings are reviewed.

Source mappings in loan_platform/document_catalogue.py reuse reviewed raw evidence and add fresh bank document pages/PDFs. Three old source hash mismatches were resolved by fetching fresh official copies for documentation only; catalogue rules and pricing remain unchanged. PNB multi-category checklists are section-scoped. Digital/KYC/conditional notes and document labels support English/Hindi/Kannada.

Validation: 26 Python document/service tests, 18 backend tests, 17 mobile tests, TypeScript and Android JavaScript export passed. API is restarted for the new mappings. Expo remains running; reload the app to fetch updated document replies. No APK generated.

## 2026-11-17 - Thirty-day source and catalogue updater

Added loan_platform.monthly_refresh (plan/status/force/30-day due check), staged official-source retrieval, reviewed parser/normalizer reuse, atomic updates, history, error reports and an OS process lock. Manifest covers all68 products and100 configured source URLs including pricing and documents. First live run:95 sources succeeded/5 failed;63 products and48 checklists refreshed;5 products and2 checklists preserved for review. Next eligible refresh17December2026.98 Python regression tests passed after activation; live API retained68 products. See MONTHLY_REFRESH.md.

Windows installer and hidden runner are provided (Install-MonthlyRefresh.ps1, Run-MonthlyRefresh.ps1). The task was immediately queryable after registration but disappeared in later independent checks; automatic scheduling is NOT confirmed active. Run the installer once in a normal user PowerShell terminal and verify --status shows registered:true. Daily11AM/login triggers check the due date; bank collection only runs every30days. Current local-data mode needs no server restart. NoAPK.

## 2026-11-17 - Simple Home dashboard

Home now places a two-column tools grid near the top: EMI calculator, eligibility, loan assistant, comparison, recommendations and the existing experimental approval lab. Aggregate highlights come from the categories API (currently29 distinct banks,5 categories,68 products); category cards show only their names. Opening a category shows its distinct bank count and horizontally scrollable bank names. Removed per-category bank lists/counts from Home and the large personal-bank target/pending coverage panel from Loans. Search/filter/detail/comparison routes remain available on Loans. English/Hindi/Kannada labels retained. TypeScript and Android JS export passed; live highlights and Expo health verified. Physical device layout still needs user inspection. NoAPK.


## 2026-11-17 - INR approval probability and loan search suggestions

Single45k model page renamed Loan approval probability; Home/eligibility actions say Check approval probability. US/Canada selector, old mortgage link, acknowledgement and metric panels removed. A short experimental/synthetic label remains. Newly trained ratio-only monetary model accepts monthly income/loan amount in INR without inventing source currency or exchange rates. Original datasets/artifacts/endpoints preserved. See INR_APPROVAL_PROBABILITY.md for actual evaluation and limitations. Loan search now suggests matching products immediately and calls shared recommendations when a profile has amount/tenure; otherwise a personalize action collects details. Filters are collapsible.31 Python/19 backend/17 mobile tests,TypeScript and Android JS export passed. NoAPK.


## 2026-11-17 - Corrected approval model direction and score bounds

Previous INR model learned inverse credit/income effects and rejected scores above784(training bound). Retrained constrained logistic+nonnegative calibration as taweilo-ratio-inr-monotone-v2. Higher credit/income can no longer reduce estimates. IMPORTANT: constrained fit sets both effects to zero, so improvements can leave the percentage unchanged; this limitation is visible in results. Public score input300-900 is accepted; values outside learned418-784 use explicitly disclosed edge mapping. No fabricated uplift or claimed Indian-bank calibration. Source/bank eligibility unchanged. See INR_APPROVAL_PROBABILITY.md for method, lower synthetic holdout metrics and limitations.36 Python/19 backend tests,TypeScript/Android JS export passed; live API checked. NoAPK.


## 2026-11-17 - Profile-free comparison and removal of synthetic housing bias

Compare now selects2-6 products and displays published terms side by side, without user data or eligibility evaluation. POST /api/compare-products and matching Python route validate exact same-category IDs and preserve order; no personal profile accepted. Information-only products may be selected on Loans. Old eligibility comparison deep link redirects to /compare. See PRODUCT_COMPARISON.md. INR probability model retrained as monotone-v3 excluding housing entirely; form no longer asks rent/own, legacy housing inputs explicitly ignored. Real bank rules untouched. See INR_APPROVAL_PROBABILITY.md for actual lower evaluation metrics and limitations.41 Python/20 backend/17 mobile tests,TypeScript/Android JS export passed. NoAPK.


## 2026-11-17 - Experience monotonicity audit

Reproduced negative employment-experience effect in v3(-0.1909). Retrained v4 with explicit nonnegative work-experience and credit-history coefficients; existing credit, income-ratio and default constraints retained. Both experience effects fit to zero, so increases may leave the estimate flat but cannot lower it. Result UI lists actual zero-effect fields. Runtime checks all5 directional constraints.44 Python tests,TypeScript/Android JS export passed. Python API reloaded and live sweeps verified. See INR_APPROVAL_PROBABILITY.md. NoAPK.

## 2026-11-17 - College-demo APK preparation, Expo Free plan

User chose same-Wi-Fi demo and Expo Free cloud build. Installed Expo55-compatible expo-build-properties and AsyncStorage. Added college-demo APK profile with local API default, explicit demo-only Android HTTP allowance and production HTTPS check in app.config.js. Settings > Demo server can test/save/reset a persistent laptop API address; financial profiles remain in memory. Start-Demo.ps1 starts/reuses Python/Express, detects LAN IP and checks health. Build-DemoApk.ps1 uses the selected EAS profile after account/project link. .easignore excludes environment files, logs, caches, local native output and datasets outside mobile/. See COLLEGE_DEMO_APK.md.25 mobile tests,TypeScript,Android JS export,Expo dependency check and native manifest introspection passed. Expo browser/device account sign-in is pending; no APK produced yet. Never ask for passwords or enable paid upgrades.


## College-demo cloud build submitted

Expo device sign-in completed as clgid2k27. Created/linked @clgid2k27/smart-financial-loans, projectId4adeec47-cf0e-4312-b164-d550d271b606, written to mobile/app.json. Initial DNS failure was retried successfully using IPv4 preference. Generated remote Android keystore and uploaded134KB mobile-only archive. Submitted internal college-demo APK build a6edc575-bcbb-4d3c-9f05-3670de5ad4a1; currentlyIN_QUEUE on Expo. No paid upgrade, APK success or on-device test claimed. Build URL https://expo.dev/accounts/clgid2k27/projects/smart-financial-loans/builds/a6edc575-bcbb-4d3c-9f05-3670de5ad4a1 . Metadata saved to artifacts/college-demo-build.json. Continue monitoring this build before submitting another.
