# Thirty-day refresh

The program checks all 68 catalogue products, their configured product sources,
pricing schedules and reviewed document pages/PDFs (100 unique official URLs).
It contacts these sources when the 30-day due date arrives. Running it before that
date performs only a local due-date check. No API or Expo server needs to be running.

```powershell
# Check the last result, next due date and Windows task registration
python -m loan_platform.monthly_refresh --status

# Run only if 30 days have elapsed
python -m loan_platform.monthly_refresh

# Run a manual refresh now
python -m loan_platform.monthly_refresh --force
```

## Activate automatic runs on Windows

From a normal PowerShell terminal in this project folder:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\Install-MonthlyRefresh.ps1 -PythonPath "C:\Users\shash\AppData\Local\Programs\Python\Python312\python.exe"
python -m loan_platform.monthly_refresh --status
```

The installer registers a task for the current user, with no saved password or
administrator run level. It checks the due date daily at 11 AM and at login;
network collection happens only when due. Missed checks catch up when Windows is
available and the user is logged in. The laptop needs to be awake and online for
collection. It is not a cloud service. The next eligible refresh after the first
live run is 17 December 2026; actual execution is at the next available check.

Registration returned success and was immediately queryable in the agent session,
but disappeared in independent subsequent checks, including native `schtasks`.
**Automatic scheduling is not confirmed active. Run the installer above from your
own PowerShell terminal and check that `--status` reports `registered: true`.**
The installation script and runner are complete; this limitation concerns task
persistence in the agent environment. The XML task backup is in
`data/refresh_reports/monthly/scheduled-task.xml`.

The task name is saved in `data/refresh_reports/monthly/schedule.json`. Installing
again updates this same project task. Use Windows Task Scheduler to disable or
remove it. Keep this project and its selected Python installation at their current
paths, or reinstall the task after moving them.

## Validation and preservation

The runner reuses existing personal, category and multi-category extraction rules,
pricing enrichment and the original legacy normalizers. Collection is staged;
records are individually validated before atomic replacement. Required source
failures, lost known numeric values and changed conflict/condition flags preserve
the previous active record. Changes outside reviewed extraction patterns require
review; this does not blindly accept a new rate or invent unpublished criteria.
Unverified exact-product document lists remain unverified.

Successful updates retain official source URLs, hashes and real retrieval dates.
Document sources are downloaded before checklist validation, unlike a rebuild from
old evidence. Raw evidence remains under `data/raw/`; old records are backed up in
`data/history/monthly/<run-id>/`. A process lock prevents overlapping runs and is
released automatically on process exit. Unexpected worker errors retry eligibility
after one day. Completed partial runs retain the normal 30-day cadence; inspect the
review reasons or use `--force` after fixing an affected parser/source.

Reports: `data/refresh_reports/monthly/latest.json`, timestamped reports and
`state.json`. Scheduled stdout/stderr logs are in the `logs/` subfolder. A partial
run is explicitly marked `PARTIAL`; an unchanged/stale record is not falsely given
a new retrieval date. The scheduler wrapper exits nonzero for operational errors.

The current app uses local data and reads refreshed files on subsequent API calls.
No mobile reinstall, APK or server restart is needed. If switching to MongoDB mode,
run the controlled backend import after refresh before evaluating imported records.
This program does not retrain experimental approval models or add new bank products.

## First real run

On 17 November 2026 all 100 configured source URLs were attempted: 95 succeeded
and five failed. Sixty-three product records and 48 checklists were refreshed.
Five product records were preserved: Bank of Baroda personal, HDFC personal,
IDBI personal, SBI personal and Bank of Baroda vehicle. HDFC/SBI legacy candidate
parsers lost known amount values, so they were rejected; the other cases involved
unavailable sources. The Bank of Baroda vehicle and IDBI document checklists were
also preserved. Detailed reasons and exact URLs are in the report.

All 98 Python regression tests passed after this live run. Live API health and all
five document-category selectors passed, with all 68 products retained. No APK made.
