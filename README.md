# Smart Financial Loan Comparison and Recommendation Platform

Android college project for loan exploration, published-term comparison,
published-criteria eligibility, repayment estimates, and explainable recommendations.
The current catalogue has 68 products across 29 unique banks and five categories:
personal, home, education, vehicle, and gold. Field completeness varies by product.

## Architecture and features

- Mobile: React Native, Expo SDK 55, TypeScript, Expo Router.
- API: Node.js/Express with schema validation and security middleware.
- Financial service: Python/FastAPI reusing the existing eligibility foundation.
- Catalogue: local JSON by default; optional MongoDB/Mongoose import and snapshots.
- Guided English, Hindi, and Kannada assistant using shared financial services.
- Native speech recognition and text-to-speech, subject to device support.
- Profile-free comparison of 2-6 same-category products and an EMI calculator.
- Evidence-linked product details and exact-product required-document guidance.
- Separate experimental approval research and an evidence-preserving refresh worker.

## Install and run

Requirements: Python 3.12, Node.js/npm, and an Android phone for a device demo.
Install dependencies from the project root:

```powershell
python -m pip install -r loan_platform/requirements.txt
cd backend
npm.cmd ci
cd ../mobile
npm.cmd ci
cd ..
```

Create mobile/.env from mobile/.env.example. Create backend/.env from its example
when configuring Express or MongoDB. Actual environment files are ignored.

On the development laptop, double-click **Start-All-Servers.cmd** to start Python,
Express, and Expo and check readiness. Start-Demo.ps1 detects the current LAN IP.
On another computer, select your installed Python explicitly if necessary:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\Start-Demo.ps1 -Expo -PythonPath "C:\path\to\python.exe"
```

For the installed demo APK, connect the laptop and phone to the same Wi-Fi.
In **Settings > Demo server**, test and save http://LAPTOP_LAN_IP:3000/api.
Keep the laptop awake. The installed APK needs the backend, while Expo Go
also needs Metro. In-app speech recognition requires a native build.

See [RUN_MOBILE.md](RUN_MOBILE.md) for manual startup and verification and
[COLLEGE_DEMO_APK.md](COLLEGE_DEMO_APK.md) for Android configuration.
Dependencies, APKs, private environment files, and signing keys are not committed.

## Data and research models

Reviewed catalogue records, normalized records, saved models, and source evidence
are included. Runtime staging and duplicate monthly history are ignored.
Lender materials remain attributable to their sources. Collection must respect
access restrictions and must not bypass CAPTCHA.

Original dataset CSVs are excluded. Obtain them from the publishers linked in
[SYNTHETIC_APPROVAL_MODELS.md](SYNTHETIC_APPROVAL_MODELS.md), place the originals
under data/raw/user_datasets/, and follow the training documentation when retraining.
Author metadata and saved artifacts are included; normal inference does not require
training CSVs. Training dependencies are separate from service dependencies.

The active INR approval model is experimental and uses synthetic labels. It is not
validated for Indian bank approval and does not assign bank-specific probabilities.
Some constrained coefficients are zero, so changing certain inputs can leave its
output unchanged. See [INR_APPROVAL_PROBABILITY.md](INR_APPROVAL_PROBABILITY.md).

## MongoDB and refresh

Local mode is the default. MongoDB requires a configured URI, controlled import,
and DATA_MODE=mongo. Profiles and chats are not saved by default. Refer to
[RUN_MOBILE.md](RUN_MOBILE.md).

The thirty-day worker preserves verified records on collection/validation failure.
Windows scheduled-task activation requires separate verification; script presence
does not establish that scheduling is active. See [MONTHLY_REFRESH.md](MONTHLY_REFRESH.md).

## Documentation

- [Category coverage](MULTI_CATEGORY_COVERAGE.md)
- [Ranking](LOAN_RANKING.md)
- [Product comparison](PRODUCT_COMPARISON.md)
- [Document guidance](DOCUMENT_CHECKLISTS.md)
- [Parameter completeness](PARAMETER_DATA_AUDIT.md)
- [Reports, diagrams, and presentation sources](reports/)

Original SBI/HDFC scripts and normalizers remain in the project root.
PASS/FAIL/UNKNOWN/INFO semantics preserve missing and conflicting evidence.
Published-criteria matches and starting-rate estimates are decision support;
underwriting and sanction remain bank responsibilities.
