"""CSI daily observations. Keep peg as returned, without assuming forward P/E."""
import json
from urllib.request import urlopen, Request
from urllib.parse import urlencode
from fetch import ids,raw

def url(code):
    return 'https://www.csindex.com.cn/csindex-home/perf/index-perf?'+urlencode(
        dict(indexCode=code,startDate='20151216',endDate='20261215'))

if __name__=='__main__':
    for code in ids.lookup('market-csi'):
        p=raw/f'csi-{code}.json'
        if p.exists():
            continue
        try:
            with urlopen(Request(url(code),headers={'Referer':'https://www.csindex.com.cn/',
                         'User-Agent':'Mozilla/5.0'}),timeout=150) as r:
                s=r.read()
            d=json.loads(s)
            p.write_bytes(s)
            rows=d['data']
            print(code,len(rows),rows[0]['indexNameCn'],rows[0]['tradeDate'],rows[-1]['tradeDate'],flush=True)
        except Exception as exc:
            print(code,repr(exc),flush=True)
