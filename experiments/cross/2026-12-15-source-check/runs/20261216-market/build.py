"""Offline checks and tables for the December 16 market supplement."""
import csv
import re
from decimal import Decimal as D
import pandas as pd
from fetch import raw,root,json,ids,fred,start,end
from wind import queries, request
from macrolab import manifest
import csi

reports=root.parent.parent/'reports'
outputs=[]
requests=[]
def write(key,headers,rows):
    name=f'补充-market.{key}.csv'
    with (reports/name).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(headers)
        w.writerows(rows)
    print(key,len(rows),rows[-1])
    outputs.append('../../reports/'+name)

data={}
for key in queries:
    env=json.loads((raw/f'wind-{key}.json').read_bytes())
    data[key]=json.loads(env['content'][0]['text'])
    requests.append(dict(name=key,request=request(key),request_id=env['_meta']['requestId'],
                         note=data[key].get('summary','')))
series=[]
for m in ids.load('wind-extra'):
    s,=[x for x in data[m['query']]['metrics'] if x['meta']['code']==m['id']]
    assert s['meta']['name']==m['name']
    assert len(s['date'])==len(set(s['date']))==len(s['value'])
    for day,v in zip(s['date'],s['value']):
        if v is not None:
            series.append([day,m['id'],m['name'],v,m['unit'],m['source']])
write('Wind',['期标','代码','指标','值','单位','来源'],series)

loans={}
for d,i,n,v,u,s in series:
    if '新增人民币贷款' in n:
        loans.setdefault(d[:6],{})[i]=v
loan_ids=[m for m in ids.load('wind-extra') if m['query']=='loans']
assert len(loans)==71
write('新增贷款',['月份']+[m['name']+'(亿元)' for m in loan_ids],
      [[d]+[vals[m['id']] for m in loan_ids] for d,vals in sorted(loans.items())])

curves={}
for p in sorted(raw.glob('curve-*.json')):
    b=json.loads(p.read_bytes())
    requests.append(b['url'])
    rows=re.findall('<tr.*?</tr>',b['html'],re.S)
    for row in rows:
        cells=' '.join(re.sub('<.*?>',' ',row,flags=re.S).split()).split()
        if not cells or cells[0] not in ('中债国债收益率曲线','中债中短期票据收益率曲线(AAA)'):
            continue
        name,d,*values=cells
        group='gov' if name=='中债国债收益率曲线' else 'aaa'
        assert group not in curves.setdefault(d,{}) and len(values)==(8 if group=='gov' else 7)
        curves[d][group]=list(map(D,values))
bond=[]
for d,rec in sorted(curves.items()):
    g,a=rec['gov'],rec['aaa']
    bond.append([d,*g,a[3],round((g[6]-g[2])*100,2),round((a[3]-g[3])*100,2)])
assert len({r[0][:7] for r in bond})==132 and bond[-1][-1]==D('52.28')
write('中债',['日期','3M%','6M%','1Y%','3Y%','5Y%','7Y%','10Y%','30Y%','AAA中短票3Y%','10Y-1Y(bp)','AAA中短票-国债3Y(bp)'],bond)

style={}
for k in ['style','style2021','style2023']:
    for code,name,pe,div,day in data[k]['data']['data'][0]['rows']:
        pair=(day[:7],name)
        if pair in style:
            assert style[pair][1:]==[pe,div],pair
        style[pair]=[code,pe,div]
assert len(style)==284
write('估值',['月份','名称','返回代码','市盈率(倍)','股息率%'],[[*k,*v] for k,v in sorted(style.items())])

tr={}
for key in ('stocktr','bondtr'):
    table=data[key]['data']
    assert table['columns'][2]['name']=='MATCH'
    tr[key]={row[0][:7]:float(row[2]) for row in table['rows'] if row[0][:7]<'2026-12'}
frame=pd.DataFrame(tr).sort_index()
assert list(frame.index)==list(pd.period_range('2016-01','2026-11',freq='M').astype(str))
assert frame.notna().all().all()
ret=frame.pct_change(fill_method=None)
for n in [12,36]:
    frame[str(n)]=ret.stocktr.rolling(n).corr(ret.bondtr)
write('股债',['月份','沪深300全收益','中债新综合财富总值','月收益相关12M','月收益相关36M'],
      frame.round(6).fillna('').reset_index().values.tolist())

overseas=[]
for p in sorted(raw.glob('*.csv')):
    sid=p.stem
    requests.append(fred.URL.format(sid=sid,start=str(start)))
    rows=list(csv.reader(p.open()))
    assert rows[0][1]==sid
    for day,val in rows[1:]:
        if val and day<=str(end):
            overseas.append([day,sid,ids.lookup('fred')[sid]['name'],val])
write('FRED',['期标','代码','指标','原始值'],overseas)

csi_rows=[]
for code,name in ((r['id'],r['name']) for r in ids.load('market-csi')):
    requests.append(csi.url(code))
    records=json.loads((raw/f'csi-{code}.json').read_bytes())['data']
    closes={}
    assert len({r['tradeDate'] for r in records})==len(records)
    for r in sorted(records,key=lambda r:r['tradeDate']):
        assert r['indexCode']==code
        date=r['tradeDate']
        if '20160101'<=date<='20261215':
            csi_rows.append([date,code,r['indexNameCn'],r['close'],r['peg'],r['tradingVol']])
            closes[date[:6]]=r['close']
    if name=='沪深300全收益':
        assert all(abs(closes[k.replace('-','')]-v)<=0.01 for k,v in tr['stocktr'].items())
write('中证',['日期','指数代码','指数简称','收盘','peg原字段','成交股数'],csi_rows)

limits=['Wind中债权限受限，AA+为中证口径；7天逆回购仅到10月30日。全市场换手率未取得。',
        '市盈率未确认前瞻口径；股债剔除未完结月。中证日线保留原始零成交记录，未按独立交易日历逐日核实。',
        '当前快照，未锁定历史发布版本。非交易日及空值不填充。']
manifest.write(root,experiment='cross/2026-12-15-source-check',data_source='market',
               status='DONE_WITH_LIMITS',information_cutoff='2026-12-16 Asia/Shanghai，行情截至2026-12-15',
               requests=requests,limits=limits,
               history=['中证全收益长请求首次超时，延长超时后成功。',
                        'Wind 估值第一次只回100行，分段补取，按名称和月份核对重叠后去重。',
                        '全球PMI查询误匹配中国向韩国出口，改查韩国本国出口。'],
               outputs=outputs+['../../reports/补充-market.md'])
