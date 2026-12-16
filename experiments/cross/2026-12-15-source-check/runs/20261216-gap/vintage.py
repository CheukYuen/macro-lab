from pathlib import Path
import re,csv,hashlib,json,html
from urllib.request import urlopen, Request
from urllib.parse import urljoin
from concurrent.futures import ThreadPoolExecutor
from macrolab import DATA_IDS,ids
here=Path(__file__).resolve().parent
out=here/'out'
out.mkdir(exist_ok=True)
def discover():
    found={}
    for p in (here.parent/'20261216-housing/out').glob('list*.html'):
        for block in p.read_text().split('</li>'):
            x=re.search(r"""href="([^"]+)"[^>]+title=['"](20\d\d)年([^'"]*)全国固定资产投资""",block)
            if x and int(x[2])>=2023:
                m=re.search('1—(\\d+)月',x[3])
                month=int(m[1]) if m else {'上半年':6,'':12,'一季度':3,'前三季度':9}[x[3]]
                found[f'{x[2]}{month:02d}']=urljoin('https://www.stats.gov.cn/sj/zxfb/',x[1])
    with (DATA_IDS/'investment-release.csv').open('w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['period','id'])
        w.writerows(sorted(found.items()))
def get(row):
    k,url=row['period'],row['id']
    p=here/'raw'/f'inv-{k}.json'
    if p.exists():return
    try:
        with urlopen(Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=20) as r:
            b=r.read()
        s=b.decode()
        t=re.sub(r'\s+','',html.unescape(re.sub('<[^>]+>','',s)))
        dt=re.search(r'20\d\d/\d\d/\d\d \d\d:\d\d',s)[0]
        fragments={name:re.findall(name+r'[^。；]{0,65}',t)[:2] for name in ('基础设施投资','制造业投资')}
        assert all(fragments.values())
        p.write_text(json.dumps(dict(period=k,url=url,sha256=hashlib.sha256(b).hexdigest(),released=dt,fragments=fragments),ensure_ascii=False))
        print(k,fragments['基础设施投资'][0][:48],flush=True)
    except Exception as e:print(k,repr(e),flush=True)
if __name__=='__main__':
    if not (DATA_IDS/'investment-release.csv').exists():discover()
    with ThreadPoolExecutor(3) as t:
        list(t.map(get,ids.load('investment-release')))
