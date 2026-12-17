"""Repeatable, evidence-checked personal-loan collection; no access-control bypass.

--probe saves official evidence for review, without activating product records.
Default collection requires reviewed rules from personal_rules.py.
"""
import argparse
import io
import hashlib
import json
import re
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
import requests
from bs4 import BeautifulSoup
from pypdf.errors import PyPdfError
from loan_platform.personal_sources import SOURCES

ROOT = Path(__file__).resolve().parents[1]


def fetch_browser_source(spec):
    """Render two public pages needing JS or the OS certificate store.

    Chrome keeps normal certificate validation. Blocked/CAPTCHA pages are not solved.
    Never used as an alternate route around an HTTP 403.
    """
    product_id,lender,name,url=spec
    if product_id not in ('yes_bank_personal','idbi_personal'):
        return dict(id=product_id,lender=lender,success=False,error='Browser collection is not configured for this source')
    browser=Path(r'C:\Program Files\Google\Chrome\Application\chrome.exe')
    # Browser profiles must stay outside Metro's watched project tree.
    profile=tempfile.mkdtemp(prefix='smart-loan-public-source-'+product_id+'-')
    try:
        run=subprocess.run([str(browser),'--headless','--disable-gpu','--no-first-run',f'--user-data-dir={profile}',
                            '--dump-dom','--virtual-time-budget=12000',url],capture_output=True,timeout=55,
                           creationflags=subprocess.CREATE_NO_WINDOW)
        if run.returncode!=0:raise ValueError('Public-page browser rendering failed')
        soup=BeautifulSoup(run.stdout,'html.parser')
        for element in soup(['script','style','nav','header','footer']):element.decompose()
        text=re.sub(r'\s+',' ',soup.get_text(' ',strip=True))
        if len(text)<200 or any(s in text.lower() for s in ('please solve this captcha','verify you are human','access denied','your connection is not private','radware block page')):
            title=soup.title.get_text(' ',strip=True) if soup.title else '(no title)'
            raise ValueError(f'Public page did not render usable product content ({len(text)} characters; title {title[:100]}); restrictions were not bypassed')
        destination=ROOT/'data'/'raw'/'personal_expansion';destination.mkdir(parents=True,exist_ok=True)
        stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
        html=destination/f'{product_id}_{stamp}.html';html.write_bytes(run.stdout)
        evidence=dict(id=product_id,lender=lender,product_name=name,url=url,final_url=None,
                      retrieved_at_utc=datetime.now(timezone.utc).isoformat(),text=text,
                      source_file=str(html.relative_to(ROOT)).replace('\\','/'),sha256=hashlib.sha256(run.stdout).hexdigest(),
                      fetch_method='public_page_rendered_with_normal_browser_TLS_validation')
        serialized=json.dumps(evidence,indent=2,ensure_ascii=False)
        (destination/f'{product_id}_{stamp}.json').write_text(serialized,encoding='utf-8')
        (destination/f'{product_id}.json').write_text(serialized,encoding='utf-8')
        return dict(id=product_id,lender=lender,success=True,characters=len(text),evidence=evidence)
    except (ValueError,OSError,subprocess.TimeoutExpired) as exc:
        return dict(id=product_id,lender=lender,success=False,error=str(exc),previous_record_preserved=True)


def fetch_source(spec, evidence_folder='personal_expansion'):
    product_id, lender, name, url = spec
    try:
        response = requests.get(url, timeout=30, headers={'User-Agent':'SmartLoanAcademicProject/1.0 (public product data; manual refresh)'})
        response.raise_for_status()
        is_pdf=response.content.startswith(b'%PDF')
        if is_pdf:
            from pypdf import PdfReader
            text=' '.join(page.extract_text() or '' for page in PdfReader(io.BytesIO(response.content)).pages)
        else:
            soup = BeautifulSoup(response.text, 'html.parser')
            for element in soup(['script','style','nav','header','footer']):
                element.decompose()
            text=soup.get_text(' ',strip=True)
        text = re.sub(r'\s+', ' ', text)
        if len(text)<200:
            raise ValueError('No usable public product text')
        if any(marker in text.lower() for marker in ('radware block page','your activity and behavior on this website made us think that you are a bot','access denied')):
            raise ValueError('Access restriction or bot challenge returned; no attempt to bypass it')
        if evidence_folder not in ('personal_expansion', 'multi_category'):
            raise ValueError('Unsupported evidence folder')
        destination=ROOT/'data'/'raw'/evidence_folder
        destination.mkdir(parents=True,exist_ok=True)
        stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
        html=destination/f'{product_id}_{stamp}{".pdf" if is_pdf else ".html"}'
        html.write_bytes(response.content)
        evidence=dict(id=product_id,lender=lender,product_name=name,url=url,final_url=response.url,
                      retrieved_at_utc=datetime.now(timezone.utc).isoformat(),text=text,
                      source_file=str(html.relative_to(ROOT)).replace('\\','/'),sha256=hashlib.sha256(response.content).hexdigest(),
                      fetch_method='public_pdf' if is_pdf else 'public_html')
        serialized=json.dumps(evidence,indent=2,ensure_ascii=False)
        (destination/f'{product_id}_{stamp}.json').write_text(serialized,encoding='utf-8')
        (destination/f'{product_id}.json').write_text(serialized,encoding='utf-8')
        return dict(id=product_id,lender=lender,success=True,characters=len(text),evidence=evidence)
    except (requests.RequestException,ValueError,OSError,PyPdfError) as exc:
        return dict(id=product_id,lender=lender,success=False,error=str(exc),previous_record_preserved=True)


def collect(probe=False, bank=None, from_saved=False, render=False):
    specs=[s for s in SOURCES if not bank or bank.lower() in s[0].lower() or bank.lower() in s[1].lower()]
    if not specs:
        raise ValueError('No matching lender source')
    # Different lenders are independent. No simultaneous requests to the same lender.
    if from_saved:
        outcomes=[]
        for product_id,lender,name,url in specs:
            try:
                evidence=json.loads((ROOT/'data'/'raw'/'personal_expansion'/f'{product_id}.json').read_text(encoding='utf-8'))
                source=(ROOT/evidence['source_file']).resolve()
                if not source.is_relative_to(ROOT) or evidence['url']!=url or hashlib.sha256(source.read_bytes()).hexdigest()!=evidence['sha256']:
                    raise ValueError('Saved source identity or hash mismatch')
                outcomes.append(dict(id=product_id,lender=lender,success=True,characters=len(evidence['text']),evidence=evidence))
            except (ValueError,OSError,KeyError,TypeError) as exc:
                outcomes.append(dict(id=product_id,lender=lender,success=False,error=str(exc),previous_record_preserved=True))
    else:
        with ThreadPoolExecutor(max_workers=2 if render else 4) as pool:
            outcomes=list(pool.map(fetch_browser_source if render else fetch_source,specs))
    if not probe:
        from loan_platform.personal_rules import build_record
        from loan_platform.catalogue import CategoryRecord
        for job in outcomes:
            if not job['success']:
                continue
            try:
                record=build_record(job['evidence'])
                CategoryRecord.model_validate(record)
                destination=ROOT/'data'/'catalogue'
                destination.mkdir(parents=True,exist_ok=True)
                target=destination/f'{record["id"]}.json'
                serialized=json.dumps(record,indent=2,ensure_ascii=False)
                if target.exists() and target.read_text(encoding='utf-8')==serialized:
                    job.update(activated=True,rules=len(record['rules']),changed=False)
                    continue
                if target.exists():
                    history=ROOT/'data'/'history'/datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
                    history.mkdir(parents=True,exist_ok=True)
                    (history/target.name).write_bytes(target.read_bytes())
                pending=target.with_suffix('.pending')
                pending.write_text(serialized,encoding='utf-8')
                pending.replace(target)
                job['activated']=True
                job['rules']=len(record['rules'])
            except (ValueError,OSError) as exc:
                job.update(success=False,error=str(exc),previous_record_preserved=True)
    report=[{k:v for k,v in job.items() if k!='evidence'} for job in outcomes]
    destination=ROOT/'data'/'refresh_reports'
    destination.mkdir(parents=True,exist_ok=True)
    (destination/('personal_probe_latest.json' if probe else 'personal_collection_latest.json')).write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps(report,indent=2))
    return all(job['success'] for job in outcomes)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--probe',action='store_true')
    parser.add_argument('--bank')
    parser.add_argument('--from-saved',action='store_true',help='Validate previously fetched, hashed evidence without changing retrieval timestamps')
    parser.add_argument('--render',action='store_true',help='Render the configured public YES/IDBI pages with normal browser TLS validation')
    args=parser.parse_args()
    if args.render and not args.bank:parser.error('--render requires --bank to select a configured source')
    raise SystemExit(0 if collect(args.probe,args.bank,args.from_saved,args.render) else 1)
