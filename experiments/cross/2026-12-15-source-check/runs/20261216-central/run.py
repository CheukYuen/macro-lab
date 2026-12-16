"""Collect MOF monthly releases. Cache HTML outside Git, retain only matched numeric spans."""
from pathlib import Path
from urllib.parse import urljoin
import subprocess,re,json,html,hashlib
from concurrent.futures import ThreadPoolExecutor
from macrolab import ids
root=Path(__file__).resolve().parent
cache=root/'out'
cache.mkdir(exist_ok=True)
sources={r['id']:r['url'] for r in ids.load('central')}
def load(url):
    p=cache/hashlib.sha256(url.encode()).hexdigest()
    if not p.exists():
        data=subprocess.check_output(['curl','-fsSL','--max-time','22','--retry','1',url])
        p.write_bytes(data)
    return p.read_text('utf8')
def clean(url):
    return re.sub(r'\s+','',html.unescape(re.sub('<[^>]+>','',load(url))))
def listing(n):
    u=sources['auction']+(f'index_{n}.htm' if n else '')
    s=load(u)
    results=[]
    for url,issue,date in re.findall(r'href="([^"]+)"\s+title="国债业务公告2026年第\s*(\d+)号"[^>]*>.*?</a>\s*<span>([0-9-]+)',s):
        if date<='2026-12-16':
            results.append(dict(url=urljoin(u,url),issue=int(issue),date=date))
    return results
if __name__=='__main__':
    with ThreadPoolExecutor(3) as pool:
        docs=sum(pool.map(listing,range(54)),[])
        if not any(d["issue"]==167 for d in docs):
            docs.append(dict(issue=167,date="2026-09-30",url=urljoin(sources["auction"],"202609/t20260930_3998348.htm")))
        docs.sort(key=lambda x:x["issue"])
        assert [d["issue"] for d in docs]==list(range(1,215))
        print(len(docs),docs[-1],flush=True)
        (cache/'docs.json').write_text(json.dumps(docs,ensure_ascii=False))
        for url in list(sources.values())[1:]:
            print(clean(url)[:70],flush=True)
        for d,s in zip(docs,pool.map(clean,[x['url'] for x in docs])):
            print(d['issue'],len(s),flush=True)
