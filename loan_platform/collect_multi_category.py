"""Refresh reviewed multi-bank categories; failures retain prior active records.

Run --probe to review sources, then --from-saved to activate checked facts.
Normal mode downloads and validates. No authentication or challenge bypass.
"""
import argparse
import hashlib
import json
from datetime import datetime, timezone
from loan_platform.collect_personal import ROOT, fetch_source
from loan_platform.multi_category_sources import SOURCES
from loan_platform.multi_category_rules import SPECS, build_record
from loan_platform.category_pricing import PRICING_SOURCES


def saved_source(spec):
    evidence=json.loads((ROOT/'data/raw/multi_category'/f'{spec[0]}.json').read_text(encoding='utf8'))
    source=(ROOT/evidence['source_file']).resolve()
    if not source.is_relative_to(ROOT/'data/raw/multi_category') or evidence['url']!=spec[3] or evidence['lender']!=spec[1]:
        raise ValueError('Saved source identity mismatch')
    if hashlib.sha256(source.read_bytes()).hexdigest()!=evidence['sha256']:
        raise ValueError('Saved source hash mismatch')
    return evidence


def collect(from_saved=False,probe=False):
    outcomes=[]
    if not from_saved:
        for spec in PRICING_SOURCES:
            result=fetch_source(spec,evidence_folder='multi_category')
            outcomes.append({k:v for k,v in result.items() if k!='evidence'})
            if not result['success']:
                # Do not activate products against a stale supplementary schedule.
                report=ROOT/'data/refresh_reports/multi_category_latest.json'
                report.write_text(json.dumps(outcomes,indent=2),encoding='utf8')
                print(json.dumps(outcomes,indent=2));return False
    for spec in SOURCES:
        try:
            if from_saved:evidence=saved_source(spec)
            else:
                fetched=fetch_source(spec,evidence_folder='multi_category')
                if not fetched['success']:raise ValueError(fetched['error'])
                evidence=fetched['evidence']
            ids=[key for key,s in SPECS.items() if s.get('evidence_id',key)==spec[0]]
            # Validate all variants before activating any variant from this source.
            records=[build_record(key,evidence) for key in ids]
            if not probe:
                for record in records:
                    target=ROOT/'data/catalogue'/f'{record["id"]}.json'
                    serialized=json.dumps(record,indent=2,ensure_ascii=False)+'\n'
                    if target.exists() and target.read_text(encoding='utf8')==serialized:continue
                    if target.exists():
                        history=ROOT/'data/history'/datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
                        history.mkdir(parents=True,exist_ok=True);(history/target.name).write_bytes(target.read_bytes())
                    pending=target.with_suffix('.pending');pending.write_text(serialized,encoding='utf8');pending.replace(target)
            outcomes.append(dict(source_id=spec[0],product_ids=ids,success=True,activated=not probe))
        except (ValueError,OSError,KeyError) as exc:
            outcomes.append(dict(source_id=spec[0],success=False,error=str(exc),previous_record_preserved=True))
    report=ROOT/'data/refresh_reports/multi_category_latest.json';report.parent.mkdir(parents=True,exist_ok=True)
    report.write_text(json.dumps(outcomes,indent=2),encoding='utf8')
    print(json.dumps(outcomes,indent=2));return all(o['success'] for o in outcomes)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-saved',action='store_true');parser.add_argument('--probe',action='store_true')
    args=parser.parse_args();raise SystemExit(0 if collect(args.from_saved,args.probe) else 1)
