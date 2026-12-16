"""Collect MOF monthly releases. Cache HTML outside Git, retain only matched numeric spans."""
from pathlib import Path
from urllib.parse import urljoin
import subprocess,re,json,html,hashlib
from concurrent.futures import ThreadPoolExecutor
from macrolab import ids
root=Path(__file__).resolve().parent
cache=root/'out'
cache.mkdir(exist_ok=True)
sources={r['id']:r['url'] for r in ids.load('fiscal')}
def load(url):
    p=cache/hashlib.sha256(url.encode()).hexdigest()
    if not p.exists():
        data=subprocess.check_output(['curl','-fsSL','--max-time','22','--retry','1',url])
        p.write_bytes(data)
    return p.read_text('utf8')
def listing(item):
    kind,n=item
    u=sources[kind]+(f'index_{n}.htm' if n else '')
    s=load(u)
    out=[]
    if kind=="legacy":
        return [dict(kind="debt",url=urljoin(u,url),title=title,date="") for url,title in re.findall(r'href="([^"]+)"[^>]*title="(2024年(?:[1-9]|10|11)月地方政府债券发行和债务余额情况)"',s)]
    for url,title,date in re.findall(r'href="([^"]+)"\s+title="(20(?:24|25|26)年[^"]*(?:财政收支情况|地方政府债券发行和债务余额情况)[^"]*)"[^>]*>.*?</a>\s*<span>([0-9-]+)',s):
        if date<='2026-12-16':
            out.append(dict(kind=kind,url=urljoin(u,url),title=title,date=date))
    print(n,kind,len(out),out[-1]['title'] if out else '',flush=True)
    return out
def clean(url):
    return re.sub(r'\s+','',html.unescape(re.sub('<[^>]+>','',load(url))))
if __name__=='__main__':
    with ThreadPoolExecutor(3) as pool:
        docs=sum(pool.map(listing,[(k,i) for k in sources for i in (range(1,3) if k=="legacy" else range(6))]),[])
        (cache/'docs.json').write_text(json.dumps(docs,ensure_ascii=False))
        for d,s in zip(docs,pool.map(clean,[x['url'] for x in docs])):
            print(d['title'],len(s),flush=True)
