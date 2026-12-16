from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request,urlopen
import json,csv,sys
from macrolab import ids,manifest,DATA_IDS
from macrolab.sources import nbs

here=Path(__file__).resolve().parent
raw=here/'raw'
base=nbs.URL.split('/stream')[0]
headers={'Referer':'https://data.stats.gov.cn/dg/website/page.html','Content-Type':'application/json','User-Agent':'Mozilla/5.0'}
reqs={}
def fetch(key,route,params=None,body=None):
    path=raw/(key+'.json')
    url=base+route+('?' + urlencode(params) if params else '')
    reqs[key]=dict(url=url,body=body)
    if not path.exists():
        req=Request(url, data=json.dumps(body).encode() if body else None, headers=headers)
        with urlopen(req,timeout=45) as r:
            data=r.read()
        if not json.loads(data)['success']:
            raise ValueError(data[:200])
        path.write_bytes(data)
    return json.loads(path.read_bytes())['data']

def cat(key,pid='',code=1):
    return fetch(key,'/new/queryIndexTreeAsync',dict(pid=pid,code=code))

def tree(freq,ii):
    key='M' if freq==1 else 'Q'
    node=cat(key+'root',code=freq)[0]
    for idx in [-1]+ii:
        if idx>=0:
            node=nodes[idx]
            key+='_'+str(idx)
        if node['isLeaf']:
            nodes=fetch(key,'/new/queryIndicatorsByCid',dict(cid=node['_id'],dt='',name=''))['list']
            return nodes
        nodes=cat(key,node['_id'],freq)
    return nodes

def check(*args):
    for s in args:
        nodes=tree(1 if s.startswith('M') else 2,list(map(int,s.split('_')[1:])))
        print(s,[(i,n.get('i_showname',n.get('name'))) for i,n in enumerate(nodes)][:42],flush=True)

if __name__=='__main__' and len(sys.argv)>1:
    check(*sys.argv[1:])

def register():
    selected={'Q_0_0':[0],'Q_0_2':[0],'Q_0_3':[0],'Q_2_1_0':[0,8],'Q_4_0':[0,1],
              'M_11_0':[0,1,2,3,5],'M_11_1':[0,10,11],'M_1_11':[49,50,51],'M_3_1':[5]}
    rows=[]
    for k in [*selected,'M_0','M_6']:
        code=1 if k.startswith('M') else 2
        path=list(map(int,k.split('_')[1:]))
        nodes=tree(code,path)
        catrow=tree(code,path[:-1])[path[-1]]
        for i in selected.get(k,[]):
            x=nodes[i]
            rows.append([k,x['i_showname'].strip(),x['_id'],catrow['_id'],cat(k[0]+'root',code=code)[0]['_id']])
    return rows

def download():
    meta=register()
    table=ids.load('nbs-extra')
    assert meta==[list(x.values()) for x in table]
    for k in dict.fromkeys(x['key'] for x in table):
        group=[x for x in table if x['key']==k]
        date='202101MM-202611MM' if k.startswith('M') else '202001SS-202603SS'
        body=dict(cid=group[0]['catalog'],indicatorIds=[x['id'] for x in group],
                  daCatalogId='',showType='1',rootId=group[0]['root'],
                  das=[dict(text='全国',value='000000000000')],dts=[date])
        data=fetch(k+'_data','/stream/esData',body=body)
        print(k,len(data),[(x['i_showname'],x['value']) for x in data[0]['values']],flush=True)
if __name__=='__main__' and len(sys.argv)==1:
    download()
