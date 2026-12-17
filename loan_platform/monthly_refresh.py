"""Thirty-day catalogue/source refresh with per-record validation and retained history.

Run --plan to inspect coverage, --force for a manual run, or no flags from Task
Scheduler. Changed evidence outside reviewed parser support is retained for review.
"""
import argparse
import contextlib
import hashlib
import json
import os
import re
import sys
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
INTERVAL=timedelta(days=30)


def utcnow():return datetime.now(timezone.utc)


def save(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    temporary=path.with_name(path.name+'.'+uuid.uuid4().hex+'.pending')
    temporary.write_text(json.dumps(value,ensure_ascii=False,indent=2),encoding='utf8')
    temporary.replace(path)


def due(state,now):
    if not state.get('next_due_utc'):return True
    return now>=datetime.fromisoformat(state['next_due_utc'])


@contextlib.contextmanager
def exclusive(path):
    """OS lock releases on crashes; a stale lock file cannot block future runs."""
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('a+b') as handle:
        if handle.tell()==0:handle.write(b'0');handle.flush()
        handle.seek(0)
        if os.name=='nt':
            import msvcrt
            msvcrt.locking(handle.fileno(),msvcrt.LK_NBLCK,1)
        else:
            import fcntl
            fcntl.flock(handle.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
        try:yield
        finally:
            handle.seek(0)
            if os.name=='nt':msvcrt.locking(handle.fileno(),msvcrt.LK_UNLCK,1)
            else:fcntl.flock(handle.fileno(),fcntl.LOCK_UN)


def manifest(catalogue):
    """Every catalogue source, plus document aliases and pricing dependencies."""
    from loan_platform.document_checklists import SPECS,SOURCE_URLS
    from loan_platform.category_pricing import PRICING_SOURCES
    from loan_platform.personal_sources import SOURCES as PERSONAL
    from loan_platform.multi_category_sources import SOURCES as MULTI
    result={}
    def add(url,lender,name,alias=None):
        if not url.startswith('https://'):raise ValueError('Only official configured HTTPS sources are allowed')
        source=result.setdefault(url,dict(url=url,lender=lender,name=name,aliases=[]))
        if alias and alias not in source['aliases']:source['aliases'].append(alias)
    for product in catalogue:
        for source in product['sources']:
            if source.get('url'):add(source['url'],product['lender'],product['product_name'])
    for key,lender,name,url in PERSONAL+MULTI+PRICING_SOURCES:add(url,lender,name,key)
    for key,spec in SPECS.items():
        existing=ROOT/'data/document_checklists'/f'{key}.json'
        lender=json.loads(existing.read_text(encoding='utf8'))['lender'] if existing.exists() else 'Official lender'
        add(SOURCE_URLS[key],lender,'Published loan documents',spec.get('evidence_id',key))
    return list(result.values())


def category_candidate(spec,evidence):
    """Use the existing category collector's reviewed rules, not a new rule system."""
    from loan_platform.catalogue import CategoryRecord
    rules=[]
    for field,operator,value,label,pattern in spec['rules']:
        match=re.search(pattern,evidence['text'],re.I)
        if not match:raise ValueError('Published category evidence changed: '+field)
        rules.append(dict(field=field,operator=operator,value=value,label=label,source_index=0,evidence=match.group(0)))
    product=dict(loan_amount={'min':None,'max':None},interest_rate={'starting_rate':None,'maximum_rate':None,'rate_type':'unknown'},
                 tenure={'min_months':None,'max_months':next((r['value'] for r in rules if r['field']=='loan_tenure_months'),None)},
                 processing_fee={'percentage':None,'fixed_amount':None,'maximum_amount':None})
    for rule in rules:
        if rule['field']=='loan_amount' and rule['operator'] in ('min','max'):product['loan_amount'][rule['operator']]=rule['value']
    source={k:v for k,v in evidence.items() if k in ('url','final_url','retrieved_at_utc','source_file','sha256','fetch_method')}
    source['verification_status']='published_facts_checked'
    return CategoryRecord.model_validate(dict(schema_version='category-v1',id=spec['id'],category=spec['category'],
        lender=spec.get('lender','State Bank of India'),product_name=spec['name'],repayment_type=spec['repayment'],
        sources=[source],product=product,rules=rules,notes=spec['notes'])).model_dump()


def guard(previous,candidate):
    """Never erase a known financial/eligibility value on parser failure."""
    ignored={'sources','source','normalization','data_quality','validation','raw_evidence','evidence','selected_evidence','original_text','notes','conditions'}
    def check(old,new,path=''):
        if isinstance(old,dict):
            if 'conflict' in str(old.get('status','')).lower() and old.get('status')!=(new.get('status') if isinstance(new,dict) else None):
                raise ValueError('Published source conflict changed; review required: '+path)
            for key,value in old.items():
                if key not in ignored:check(value,new.get(key) if isinstance(new,dict) else None,path+'/'+key)
        elif isinstance(old,(int,float,bool)) and new is None:raise ValueError('Known value lost: '+path)
        elif isinstance(old,bool) and old!=new:raise ValueError('Published condition/conflict changed; review required: '+path)
    if previous.get('lender')!=candidate.get('lender'):raise ValueError('Lender identity changed')
    check(previous,candidate)


def legacy_candidate(product,fetched,stage):
    """Feed fresh page evidence into the original normalizer for this schema."""
    pages=[];sources=[]
    for source in product['sources']:
        evidence=fetched.get(source.get('url'))
        if not evidence:raise ValueError('A legacy product source is unavailable; prior record retained')
        provenance={k:v for k,v in evidence.items() if k in ('url','final_url','retrieved_at_utc','source_file','sha256')}
        pages.append(dict(page_name=source.get('page','main'),relevant_text=[evidence['text']],text=evidence['text'],source=provenance))
        sources.append(provenance|{'verification_status':'refreshed_original_normalizer'})
    data=dict(lender=product['lender'],product_name=product['product_name'],category='Personal Loan',pages=pages,source=sources[0])
    if product['id']=='hdfc_bank':
        from hdfc_personal_normalizer import normalize_hdfc,validate_normalized_record
        candidate=normalize_hdfc(data)
        candidate['validation']={'warnings':validate_normalized_record(candidate)}
    elif product['id']=='state_bank_of_india':
        from loan_data_normalizer import normalize_file
        path=stage/'sbi_fresh_input.json';save(path,data);candidate=normalize_file(path)
    else:
        from common_loan_normalizer import normalize_lender,validate_record
        from loan_platform.catalogue import RAW_NAMES
        candidate=validate_record(normalize_lender(data,RAW_NAMES[product['id']]+'_personal_loan_v1.json'))
    if not isinstance(candidate,dict):raise ValueError('Original normalizer returned no valid record')
    candidate['sources']=sources;candidate['source']=sources[0]
    return candidate


def activate(relative,candidate,run_id):
    target=(ROOT/relative).resolve()
    if not target.is_relative_to(ROOT/'data'):raise ValueError('Activation outside data directory')
    if target.exists():
        previous=json.loads(target.read_text(encoding='utf8'));guard(previous,candidate)
        if previous==candidate:return False
        backup=ROOT/'data/history/monthly'/run_id/relative
        backup.parent.mkdir(parents=True,exist_ok=True);backup.write_bytes(target.read_bytes())
    save(target,candidate);return True


def run_refresh(catalogue,run_id):
    import shutil
    from loan_platform import collect_personal as fetcher,category_pricing as pricing,document_checklists as docs
    from loan_platform.personal_rules import build_record as personal_build,SPECS as PERSONAL_RULES
    from loan_platform.multi_category_rules import build_record as multi_build,SPECS as MULTI_RULES
    from loan_platform.collect_categories import SPECS as CATEGORY_RULES
    from loan_platform.catalogue import CategoryRecord
    stage=ROOT/'data/refresh_runs'/run_id/'stage';stage.mkdir(parents=True)
    source_plan=manifest(catalogue);outcomes=[];fetched={}
    original_roots=(fetcher.ROOT,pricing.ROOT,docs.ROOT)
    fetcher.ROOT=stage;pricing.ROOT=stage;docs.ROOT=stage
    try:
        # Sequential requests avoid concurrent requests to the same lender.
        for number,source in enumerate(source_plan,1):
            key='monthly_'+hashlib.sha256(source['url'].encode()).hexdigest()[:16]
            print(f'[{number}/{len(source_plan)}] Checking {source["lender"]}',flush=True)
            response=fetcher.fetch_source((key,source['lender'],source['name'],source['url']),evidence_folder='multi_category')
            outcomes.append({k:v for k,v in response.items() if k!='evidence'}|{'url':source['url']})
            if not response['success']:continue
            evidence=response['evidence'];fetched[source['url']]=evidence
            for alias in source['aliases']:
                save(stage/'data/raw/multi_category'/f'{alias}.json',evidence|{'id':alias})
        # Raw evidence is audit material, never an active loan decision.
        for raw in (stage/'data/raw').rglob('*'):
            if raw.is_file():
                target=ROOT/raw.relative_to(stage);target.parent.mkdir(parents=True,exist_ok=True)
                shutil.copy2(raw,target)
        category_specs={s['id']:s for s in CATEGORY_RULES}
        products=[]
        for product in catalogue:
            key=product['id'];entry=dict(id=key,category=product['category'],status='REVIEW_REQUIRED',previous_record_preserved=True)
            try:
                evidence=fetched.get(product['sources'][0]['url'])
                if not evidence:raise ValueError('Primary official source could not be retrieved')
                evidence=evidence|{'id':key,'lender':product['lender'],'product_name':product['product_name']}
                if key in PERSONAL_RULES:candidate=personal_build(evidence)
                elif key in MULTI_RULES:
                    # Every supplementary schedule must be freshly fetched this run.
                    previous=product['raw']
                    for src in previous.get('sources',[]):
                        if src.get('url') not in fetched:raise ValueError('Supplementary source unavailable; existing values retained')
                    candidate=multi_build(key,evidence)
                elif key in category_specs:candidate=category_candidate(category_specs[key],evidence)
                else:candidate=legacy_candidate(product,fetched,stage)
                legacy=product['raw'].get('schema_version')!='category-v1'
                if not legacy:CategoryRecord.model_validate(candidate)
                relative=Path(product['source_file']) if legacy else Path('data/catalogue')/f'{key}.json'
                changed=activate(relative,candidate,run_id)
                entry.update(status='UPDATED' if changed else 'UNCHANGED',previous_record_preserved=not changed)
            except Exception as exc:entry['reason']=str(exc)
            products.append(entry)
        documents=[]
        for key,spec in docs.SPECS.items():
            entry=dict(id=key,status='REVIEW_REQUIRED',previous_record_preserved=True)
            try:
                if docs.SOURCE_URLS[key] not in fetched:raise ValueError('Document source unavailable this run')
                candidate=docs.build(key)
                # Source files have just been copied to their permanent locations.
                changed=activate(Path('data/document_checklists')/f'{key}.json',candidate,run_id)
                entry.update(status='UPDATED' if changed else 'UNCHANGED',previous_record_preserved=not changed)
            except Exception as exc:entry['reason']=str(exc)
            documents.append(entry)
        return dict(sources=outcomes,products=products,documents=documents)
    finally:fetcher.ROOT,pricing.ROOT,docs.ROOT=original_roots


def execute(force=False,now=None,runner=run_refresh):
    from loan_platform.service import products
    now=now or utcnow();folder=ROOT/'data/refresh_reports/monthly';state_file=folder/'state.json'
    with exclusive(folder/'refresh.lock'):
        state=json.loads(state_file.read_text(encoding='utf8')) if state_file.exists() else {}
        if not force and not due(state,now):return dict(status='NOT_DUE',next_due_utc=state['next_due_utc'])
        run_id=now.strftime('%Y%m%dT%H%M%S')+'_'+uuid.uuid4().hex[:8]
        report=dict(run_id=run_id,started_at_utc=now.isoformat(),interval_days=30,status='RUNNING')
        save(folder/'latest.json',report)
        try:
            report.update(runner(products(),run_id))
            report['status']='PARTIAL' if any(p['status']=='REVIEW_REQUIRED' for p in report['products']+report['documents']) or any(not s['success'] for s in report['sources']) else 'SUCCESS'
            next_due=now+INTERVAL
        except Exception as exc:
            report.update(status='ERROR',error=str(exc));next_due=now+timedelta(days=1)
        report['finished_at_utc']=utcnow().isoformat();report['next_due_utc']=next_due.isoformat()
        save(folder/(run_id+'.json'),report);save(folder/'latest.json',report)
        save(state_file,dict(last_attempt_utc=now.isoformat(),last_status=report['status'],next_due_utc=next_due.isoformat()))
        return report


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--force',action='store_true');parser.add_argument('--plan',action='store_true');parser.add_argument('--status',action='store_true');args=parser.parse_args()
    if args.status:
        path=ROOT/'data/refresh_reports/monthly/latest.json'
        if not path.exists():print('No monthly refresh has run yet.');return 0
        result=json.loads(path.read_text(encoding='utf8'))
        counts={kind:{status:sum(item.get('status')==status for item in result.get(kind,[])) for status in ('UPDATED','UNCHANGED','REVIEW_REQUIRED')} for kind in ('products','documents')}
        summary={k:v for k,v in result.items() if k not in ('sources','products','documents')}|{'counts':counts}
        schedule=ROOT/'data/refresh_reports/monthly/schedule.json'
        if os.name=='nt' and schedule.exists():
            import subprocess
            settings=json.loads(schedule.read_text(encoding='utf-8-sig'))
            check=subprocess.run(['schtasks.exe','/Query','/TN',settings['task_name']],capture_output=True,timeout=15)
            summary['scheduled_task']={'name':settings['task_name'],'registered':check.returncode==0}
        print(json.dumps(summary,indent=2));return 0
    if args.plan:
        from loan_platform.service import products
        catalogue=products();sources=manifest(catalogue)
        print(json.dumps(dict(interval_days=30,products=len(catalogue),unique_sources=len(sources),sources=sources),indent=2));return 0
    try:result=execute(args.force)
    except OSError as exc:print('Refresh could not acquire lock or access state: '+str(exc),file=sys.stderr);return 1
    print(json.dumps({k:v for k,v in result.items() if k not in ('sources','products','documents')},indent=2))
    return 1 if result['status']=='ERROR' else 0


if __name__=='__main__':raise SystemExit(main())
