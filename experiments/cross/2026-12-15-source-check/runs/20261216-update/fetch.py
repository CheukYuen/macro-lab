from pathlib import Path
import json,sys
from urllib.parse import urlencode
from urllib.request import Request,urlopen
from macrolab.sources import nbs
from macrolab import ids
root=Path(__file__).parent
raw=root/'raw'
old=root.parent/'20261215-a-stock-data/raw'
requests={}
def get(filename,request):
    requests[filename]=dict(url=request.full_url,body=json.loads(request.data) if request.data else None)
    file=raw/(filename+'.json')
    if not file.exists():
        with urlopen(request,timeout=22) as reply:
            data=reply.read()
        assert json.loads(data)['success']
        file.write_bytes(data)
    return json.loads(file.read_bytes())['data']

def listing(key, node):
    url=nbs.URL.split('/stream')[0]+'/new/'
    route='queryIndicatorsByCid' if node['isLeaf'] else 'queryIndexTreeAsync'
    params=dict(cid=node['_id'],dt='',name='') if node['isLeaf'] else dict(pid=node['_id'],code=1)
    req=Request(url+route+'?'+urlencode(params),headers={'Referer':'https://data.stats.gov.cn/dg/website/page.html','User-Agent':'Mozilla/5.0','Content-Type':'application/json'})
    data=get(key,req)
    result=data['list'] if node['isLeaf'] else data
    print(key, [x.get('i_showname',x.get('name')) for x in result],flush=True)
    return result

def discover():
    for file,names in [('groups',{'城镇调查失业率':'jobs'}),('estate',{'商品住宅销售面积':'area','商品住宅销售额':'sales'})]:
        for node in json.loads((old/(file+'.json')).read_bytes())['data']:
            if node['name'] in names:
                k=names[node['name']]
                for i,x in enumerate(listing(k,node)):
                    if not node['isLeaf']:
                        listing(k+str(i),x)
def initial():
    trade=get('trade',nbs.monthly_request('trade0','202610','202611'))
    print([(r['code'],[i['value'] for i in r['values']]) for r in trade],flush=True)
    discover()

def more():
    for r in ids.load("nbs-update"):
        key=r["key"]
        body=dict(cid=r["catalog"],indicatorIds=[r['id']],daCatalogId='',showType='1',
                  rootId=r['root'],das=[dict(text='全国',value='000000000000')],
                  dts=[('202312' if key=='jobs0' else '202101')+'MM-202611MM'])
        req=Request(nbs.URL,data=json.dumps(body).encode(),headers={'Referer':'https://data.stats.gov.cn/dg/website/page.html','Content-Type':'application/json','User-Agent':'Mozilla/5.0'})
        values=get(key+'_values',req)
        print(key,len(values),[(x['code'],x['values'][0]['value']) for x in values[:3]],flush=True)

def fetch():
    initial()
    more()
    sources = {r["key"]:r["id"] for r in ids.load("update-sources")}
    params=dict(reportName=sources["customs"],columns="ALL",sortColumns="REPORT_DATE",
                sortTypes=-1,pageNumber=1,pageSize=23,source="WEB",client="WEB")
    url='https://datacenter-web.eastmoney.com/api/data/v1/get?'+urlencode(params)
    requests["customs"]=url
    requests["release"]=sources["release"]
    for key,src in [('customs',url),('release',sources['release'])]:
        dest=raw/(key+'.json')
        if dest.exists():
            continue
        with urlopen(Request(src,headers={'User-Agent':'Mozilla/5.0'}),timeout=30) as resp:
            data=resp.read()
        if key=='release':
            data=json.dumps(dict(url=src,html=data.decode('utf-8')),ensure_ascii=False).encode()
        json.loads(data)
        dest.write_bytes(data)
    (root/'requests.json').write_text(json.dumps(requests,ensure_ascii=False,indent=2)+'\n')

if __name__=='__main__':
    fetch()
