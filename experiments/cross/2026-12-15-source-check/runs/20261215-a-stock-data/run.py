"""Public endpoints from simonlin1212/a-stock-data §§11,12. Reuse saved replies offline."""
import json
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from macrolab import ids

root = Path(__file__).resolve().parent
raw = root / 'raw'
raw.mkdir(exist_ok=True)
codes = {r['key']:r['id'] for r in ids.load('a-stock-data')}
requests = {}
nbs = 'https://data.stats.gov.cn/dg/website/publicrelease/web/external'

def fetch(name, url, params, ref, body=None):
    path = raw / (name+'.json')
    if params:
        url += '?' + urlencode(params)
    requests[name] = dict(url=url,body=body)
    if not path.exists():
        req = Request(url, data=json.dumps(body).encode() if body else None,
                      headers={'Referer':ref,'Content-Type':'application/json','User-Agent':'Mozilla/5.0'})
        with urlopen(req, timeout=40) as resp:
            data = resp.read()
        json.loads(data)
        path.write_bytes(data)
    return json.loads(path.read_bytes())

def stats(name, route, params=None, body=None):
    d = fetch(name,nbs+route,params,'https://data.stats.gov.cn/dg/website/page.html',body)
    if d.get('success') is not True:
        raise ValueError(str(d)[:180])
    return d['data']

def tree(key, pid):
    return stats(key,'/new/queryIndexTreeAsync',dict(pid=pid,code=1))

def index():
    fetch('hs300','https://www.csindex.com.cn/csindex-home/perf/index-perf',
              dict(indexCode=codes['hs300'],startDate='20261116',endDate='20261215'),
              'https://www.csindex.com.cn/')

def discover():
    base = tree('base','')[0]['_id']
    groups = tree('groups',base)
    for key, name in [('invest','固定资产投资'),('service','服务业生产指数'),('estate','房地产'),('trade','对外经济'),('price','价格指数')]:
        group = next(g for g in groups if name in g['name'])
        nodes = tree(key,group['_id'])
        if key in ('invest','service','trade'):
            for n in nodes[:3]:
                if n['isLeaf']:
                    listing(key+str(nodes.index(n)),n)

def listing(key, node):
    ls = stats(key+'_ids','/new/queryIndicatorsByCid',dict(cid=node['_id'],dt='',name=''))['list']
    return ls

def extra():
    fetch('lpr','https://datacenter-web.eastmoney.com/api/data/v1/get',
          dict(reportName=codes['lpr'],columns='TRADE_DATE,LPR1Y,LPR5Y',sortColumns='TRADE_DATE',
               sortTypes=-1,pageNumber=1,pageSize=18,source='WEB',client='WEB'),'https://data.eastmoney.com/')

def cached(key):
    return json.loads((raw/f'{key}.json').read_bytes())['data']

def details():
    for i in (0,6):
        listing('estate'+str(i),cached('estate')[i])
    for key,i in [('cpi',0),('mom',2),('ppi',7)]:
        nodes=tree(key,cached('price')[i]['_id'])

def values(key, node, indicators):
    body = dict(cid=node['_id'],indicatorIds=indicators,daCatalogId='',showType='1',
                rootId=cached('base')[0]['_id'],das=[dict(text='全国',value='000000000000')],
                dts=['202501MM-202611MM'])
    stats(key+'_values','/stream/esData',body=body)

def prices():
    for key in ['cpi0','mom0','ppi6']:
        listing(key,cached(key[:-1])[int(key[-1])])

if __name__=='__main__':
    index()
    extra()
    discover()
    details()
    prices()
    for k in dict.fromkeys(key.split('_')[0] for key in codes if '_' in key):
        node = cached(k[:-1])[int(k[-1])]
        selected = [v for name,v in codes.items() if name.startswith(k+'_')]
        assert set(selected) <= {x['_id'] for x in cached(k+'_ids')['list']}
        values(k,node,selected)
    (root/'requests.json').write_text(json.dumps(requests,ensure_ascii=False,indent=2)+'\n')
