"""Download the reviewed public loanapp teaching dataset; changed sources fail closed."""
import hashlib,json
from datetime import datetime,timezone
from pathlib import Path
import requests
ROOT=Path(__file__).resolve().parents[1]
DEST=ROOT/'data/approval_research'
URL='https://raw.githubusercontent.com/justinmshea/wooldridge/master/data/loanapp.RData'
EXPECTED_SHA256='c4fda6949571ca3a699655fb2dc84749a4835df90b7c1de6c16a3034f4ec2960'
def collect():
    response=requests.get(URL,timeout=(15,45));response.raise_for_status()
    digest=hashlib.sha256(response.content).hexdigest()
    if digest!=EXPECTED_SHA256:raise ValueError('Dataset changed; review before replacing the source')
    DEST.mkdir(parents=True,exist_ok=True)
    target=DEST/'loanapp.RData';pending=target.with_suffix('.pending');pending.write_bytes(response.content);pending.replace(target)
    source=dict(url=URL,retrieved_at_utc=datetime.now(timezone.utc).isoformat(),sha256=digest,file=target.name,
                documentation_url='https://justinmshea.github.io/wooldridge/reference/loanapp.html',
                attribution='Hunter and Walker (1996); public wooldridge package maintained by Justin M. Shea',
                scope='Historical Boston US mortgage sample; not Indian loan products')
    (DEST/'source.json').write_text(json.dumps(source,indent=2),encoding='utf8')
    print(json.dumps(source,indent=2))
if __name__=='__main__':collect()
