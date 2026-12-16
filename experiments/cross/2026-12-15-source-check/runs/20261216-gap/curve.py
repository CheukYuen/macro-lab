from pathlib import Path
import json
from urllib.request import urlopen
from urllib.parse import urlencode
raw=Path(__file__).resolve().parent/'raw'
def url(year):
    params=dict(zblx='yz',gjqx='2,3,10',startTime=f'{year}-01-01',
                endTime=min(f'{year}-12-31','2026-12-15'),locale='cn_ZH',qxmc=1)
    return 'https://yield.chinabond.com.cn/cbweb-czb-web/czb/czbQueryYz?'+urlencode(params,safe=',')
if __name__=='__main__':
    for y in range(2026,2015,-1):
        p=raw/f'curve-{y}.json'
        if not p.exists():
            with urlopen(url(y),timeout=60) as r:
                body=r.read()
            series=json.loads(body)
            print(y,[(s['ycDefName'],len(s['seriesData'])) for s in series],flush=True)
            p.write_bytes(body)
