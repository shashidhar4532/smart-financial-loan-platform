"""Staged refresh: failures never replace the last normalized product snapshots.

Run once with --fetch for network collection, or --interval-hours 24 for a scheduler.
The legacy HDFC normalizer's missing input is reported rather than fabricated.
"""
import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def refresh(fetch=False):
    stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    report = {"at_utc": stamp, "network_requested": fetch, "jobs": [], "changed": []}
    with tempfile.TemporaryDirectory(prefix='loan-refresh-') as directory:
        stage = Path(directory)
        for script in ROOT.glob('*.py'):
            shutil.copy2(script, stage / script.name)
        shutil.copytree(ROOT / 'data' / 'processed', stage / 'data' / 'processed')
        shutil.copytree(ROOT / 'data' / 'normalized', stage / 'data' / 'normalized')
        jobs = [('scraper.py', 'loan_data_normalizer.py')] if fetch else [(None, 'loan_data_normalizer.py')]
        jobs += [('hdfc_personal_loan_v2.py' if fetch else None, 'hdfc_personal_normalizer.py')]
        for scraper, normalizer in jobs:
            outcome = {"normalizer": normalizer, "success": True, "commands": []}
            for script in filter(None, (scraper, normalizer)):
                try:
                    if script == 'hdfc_personal_normalizer.py':
                        expected = stage / 'data' / 'processed' / 'hdfc_personal_loan_v2.json'
                        nested = stage / 'data' / 'processed' / 'hdfc' / 'hdfc_personal_loan_v2.json'
                        if not expected.exists() and nested.exists():
                            # Bridge the actual scraper's output path only for raw page datasets.
                            dataset = json.loads(nested.read_text(encoding='utf-8'))
                            if 'pages' in dataset and 'product' not in dataset:
                                shutil.copy2(nested, expected)
                    run = subprocess.run([sys.executable, str(stage / script)], cwd=stage,
                                         capture_output=True, text=True, encoding='utf-8', errors='replace',
                                         timeout=180, env=__import__('os').environ | {'PYTHONIOENCODING': 'utf-8'})
                    failed = run.returncode != 0 or any(x in (run.stdout + run.stderr).lower() for x in ('[error]', 'error:', 'traceback', 'input file not found', 'failed to fetch'))
                    outcome['commands'].append({"script": script, "exit_code": run.returncode,
                                                "output": (run.stdout + run.stderr)[-6000:]})
                    if failed:
                        outcome['success'] = False
                        break
                except (subprocess.TimeoutExpired, OSError) as exc:
                    outcome.update(success=False, error=str(exc))
                    break
            report['jobs'].append(outcome)
            if not outcome['success']:
                continue
            filename = ('state_bank_of_india' if normalizer == 'loan_data_normalizer.py' else 'hdfc_bank') + '_personal_loan_normalized_v2.json'
            candidate = stage / 'data' / 'normalized' / filename
            target = ROOT / 'data' / 'normalized' / filename
            try:
                record = json.loads(candidate.read_text(encoding='utf-8'))
                if not record.get('lender') or not record.get('product'):
                    raise ValueError('Invalid normalized product')
                sources = record.get('sources') or [record.get('source', {})]
                if not any(s.get('url') for s in sources):
                    raise ValueError('No source URL')
                # Data loss is a failed refresh, not permission to erase known terms.
                old = json.loads(target.read_text(encoding='utf-8'))
                for field in ('loan_amount', 'interest_rate'):
                    if not any(v is not None for k,v in record['product'].get(field, {}).items() if k in ('min','max','starting_rate')):
                        raise ValueError(f'Missing pricing field: {field}')
                if digest(candidate) != digest(target):
                    history = ROOT / 'data' / 'history' / stamp
                    history.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(target, history / filename)
                    # Keep the exact staged collection evidence for auditability.
                    shutil.copytree(stage / 'data' / 'processed', history / 'processed', dirs_exist_ok=True)
                    if (stage / 'data' / 'raw').exists():
                        shutil.copytree(stage / 'data' / 'raw', history / 'raw', dirs_exist_ok=True)
                    temporary = target.with_suffix('.pending')
                    shutil.copy2(candidate, temporary)
                    temporary.replace(target)
                    report['changed'].append(filename)
            except (ValueError, OSError) as exc:
                outcome.update(success=False, error=str(exc))
    destination = ROOT / 'data' / 'refresh_reports'
    destination.mkdir(parents=True, exist_ok=True)
    (destination / f'{stamp}.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    print(json.dumps(report, indent=2))
    return all(job['success'] for job in report['jobs'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--fetch', action='store_true')
    parser.add_argument('--interval-hours', type=float)
    options = parser.parse_args()
    if options.interval_hours is not None and options.interval_hours < 1:
        parser.error('Interval must be at least one hour')
    while True:
        success = refresh(options.fetch)
        if options.interval_hours is None:
            sys.exit(0 if success else 1)
        time.sleep(options.interval_hours * 3600)
