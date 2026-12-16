"""Rebuild observed same-tenor spreads, without forward fills or cross-regime changes."""
import csv
import hashlib
import json
from decimal import Decimal
from datetime import date
from macrolab import ids, manifest
from run import root, raw, codes, params

reports=root.parent.parent/'reports'
old=root.parent/'20261216-market/raw/wind-rates.json'
requests=[]
def metrics(p):
    env=json.loads(p.read_bytes())
    body=json.loads(env['content'][0]['text'])
    if p.parent==raw:
        requests.append(dict(params=params(p.stem),request_id=env['_meta']['requestId'],
                             summary=body.get('summary','')))
    return {s['meta']['code']:s for s in body['metrics']}

def series(m):
    assert m['meta']['unit']=='%' and m['meta']['freq']=='日'
    assert len(set(m['date']))==len(m['date'])==len(m['value'])
    return {date.fromisoformat(d):Decimal(str(x)) for d,x in zip(m['date'],m['value']) if x is not None}

prev=metrics(old)
by_name={r['name']:r['id'] for r in ids.load('wind-extra')}
dr7=series(prev[by_name['DR007']])
omo7=series(prev[by_name['中国:逆回购利率:7天']])
dr1=series(metrics(raw/'dr001.json')[codes['dr001']])
omo1=series(metrics(raw/'overnight.json')[codes['overnight']])
cut=date(2026,11,2)
assert max(omo7)==date(2026,10,30) and min(omo1)==cut
assert set(omo1)=={d for d in dr1 if d>=cut}=={d for d in dr7 if d>=cut}
assert len(omo1)==32 and len(dr1)==1246
rows=[]
for day in sorted(dr1.keys() | dr7.keys() | omo7.keys() | omo1.keys()):
    rate,market,tenor=(omo1,dr1,'隔夜') if day>=cut else (omo7,dr7,'7天')
    gap=(market[day]-rate[day])*100 if day in rate and day in market else None
    rows.append([day,dr1.get(day),omo1.get(day),dr7.get(day),omo7.get(day),
                 tenor if day in rate else None,gap])
dst=reports/'政策利率-overnight.csv'
with dst.open('w',newline='',encoding='utf-8') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['日期','DR001(%)','隔夜逆回购(%)','DR007(%)','7天逆回购(%)','配对期限','同期限利差(bp)'])
    w.writerows(rows)
assert rows[-1][-1]==Decimal('-0.41')
print(len(rows),sum(r[-1] is not None for r in rows),rows[0],rows[-1])
requests.append(dict(params=params('early'),error=json.loads((raw/'early.json').read_bytes())['message']))
manifest.write(root,experiment='cross/2026-12-15-source-check',data_source='Wind EDB',
    status='DONE_WITH_LIMITS',information_cutoff='2026-12-15 收盘，12 月 16 日提取',
    requests=requests,inputs=[dict(path='../20261216-market/raw/wind-rates.json',
    sha256=hashlib.sha256(old.read_bytes()).hexdigest())],
    history=['DR001 首次查询截断为五年，向前分段请求提示积分不足，停止后续请求。'],
    limits=['只对同日同期限观测计算利差，未补空值。DR001 早于 2021-12-15 的记录未取到。'],
    outputs=['../../reports/'+dst.name,'../../reports/政策利率-overnight.md'])
