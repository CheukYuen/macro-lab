from pathlib import Path
from urllib.request import Request,urlopen
from urllib.parse import urljoin
from concurrent.futures import ThreadPoolExecutor
import json,csv,re,time,hashlib
from macrolab import DATA_IDS
here=Path(__file__).resolve().parent
out=here/'out'
out.mkdir(exist_ok=True)
base='https://www.stats.gov.cn/sj/zxfb/'
def get(name,url):
    p=out/(name+'.html')
    if not p.exists():
        for i in range(2):
            try:
                with urlopen(Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=14) as r:
                    b=r.read()
                    assert len(b)>5000
                    p.write_bytes(b)
                break
            except Exception as e:
                print(name,e,flush=True)
                time.sleep(1)
        time.sleep(.2)
    return p.read_bytes()
def scan(i):
    listing=base+(f'index_{i}.html' if i else '')
    src=get('list'+str(i),listing).decode()
    for li in src.split('</li>'):
        m=re.search(r'href="([^"]+)"[^>]*title=[\'"](20\d\d)年(\d+)月份?70个大中城市[^\'"]*住宅销售价格变动情况',li)
        if not m:continue
        url=urljoin(listing,m[1])
        date=re.search(r'20\d\d-\d\d-\d\d',li[m.end():])[0]
        k=m[2]+'%02d'%int(m[3])
        if k<'202101': continue
        row=[k,url,date,listing]
        (out/(k+'.json')).write_text(json.dumps(row))
        print(k,flush=True)
        get(k,url)
def write():
    rs=sorted([json.loads(p.read_text()) for p in out.glob('20*.json')])
    with (DATA_IDS/'housing.csv').open('w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['month','id','published','listing'])
        w.writerows(rs)
