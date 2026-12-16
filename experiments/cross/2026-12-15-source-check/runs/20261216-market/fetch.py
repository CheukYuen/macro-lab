"""Archive public data for 2016 through the last complete local day."""
import sys
import json
from datetime import date,timedelta
from pathlib import Path
from urllib.request import urlopen
from macrolab import ids
from macrolab.sources import fred

root=Path(__file__).resolve().parent
raw=root/'raw'
start=date(2016,1,1)
end=date(2026,12,15)

def bonds():
    day=start
    while day<=end:
        stop=min(day+timedelta(days=359),end)
        url=('https://yield.chinabond.com.cn/cbweb-pbc-web/pbc/historyQuery'
             f'?startDate={day}&endDate={stop}&gjqx=0&qxId=ycqx&locale=cn_ZH')
        p=raw/f'curve-{day}.json'
        if not p.exists():
            with urlopen(url,timeout=50) as r:
                s=r.read().decode()
            if '中债国债收益率曲线' not in s or s.count('中债国债收益率曲线')<2:
                raise ValueError(day)
            p.write_text(json.dumps(dict(url=url,html=s),ensure_ascii=False))
            print(day,len(s),flush=True)
        day=stop+timedelta(days=1)

def overseas():
    for sid in ids.lookup('fred'):
        if (raw/f'{sid}.csv').exists():
            continue
        try:
            p=fred.download(sid,str(start),raw)
            print(sid,p.read_text().splitlines()[-1],flush=True)
        except OSError as e:
            print(sid,str(e),flush=True)

if __name__=='__main__':
    {'fred':overseas,'bond':bonds}[sys.argv[1]]()
