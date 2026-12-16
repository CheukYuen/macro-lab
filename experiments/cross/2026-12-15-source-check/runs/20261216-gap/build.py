"""Build offline from archived public and vendor responses."""
import csv
import re
from decimal import Decimal as D
from datetime import datetime,timezone,timedelta
import pandas as pd
from macrolab import manifest
from gold import raw, ids, json, codes, urls, au
import curve
import wind

root=raw.parent
reports=root.parent.parent/'reports'
outputs=[]
def write(name,header,rows):
    dest=reports/f'追补-gap.{name}.csv'
    with dest.open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(header)
        w.writerows(rows)
    print(name,len(rows),rows[-1][:8])
    outputs.append('../../reports/'+dest.name)

def read(path):
    with path.open() as f:
        return list(csv.reader(f))[1:]

text=json.loads((raw/'gold.json').read_text())['jsonp']
quotes=json.loads(re.search(r'var _'+au+r'=\((.*)\);',text,re.S)[1])
bydate={r['d']:r for r in quotes if r['d']<='2026-12-15'}
assert len(bydate)==len(quotes)
daily=[]
for d,r in sorted(bydate.items()):
    assert 0<D(r['l'])<=D(r['c'])<=D(r['h'])
    daily.append([d,au,r['o'],r['h'],r['l'],r['c'],r['v'],r['p']])
write('黄金主连',['日期','代码','开盘','最高','最低','收盘元每克','成交量','持仓量'],daily)
s=pd.Series({pd.Timestamp(d):float(r['c']) for d,r in bydate.items()}).sort_index()
m=s.groupby(s.index.to_period('M')).agg(['last','mean','size'])
m['yoy']=m['last'].pct_change(12,fill_method=None)*100
m.loc[m.index[-1],'yoy']=float('nan')
m['period']=['未完月' if str(p)=='2026-12' else '完整月窗口' for p in m.index]
write('黄金月度',['月份','末次收盘','平均收盘','观测数','末价同比%','月份状态'],m.round(5).fillna('').reset_index().values.tolist())
checks=[]
for key in sorted(set(urls)-{'gold'}):
    instruments=json.loads((raw/f'{key}.json').read_bytes())['o_curinstrument']
    row=max((r for r in instruments if r['PRODUCTGROUPID']==codes['gold_ex'] and
            str(r['DELIVERYMONTH']).isdigit()),key=lambda r:float(r['VOLUME']))
    q=bydate[datetime.strptime(key,'%Y%m%d').date().isoformat()]
    assert D(str(row['CLOSEPRICE']))==D(q['c'])
    checks.append([key,row['DELIVERYMONTH'],row['CLOSEPRICE'],q['c'],row['VOLUME']])
write('上期所核对',['日期','交割月','交易所收盘','主连收盘','交易所成交量'],checks)

days={}
for f in sorted(raw.glob('curve-*.json')):
    for item in json.loads(f.read_text()):
        for ts,yield_ in item['seriesData']:
            day=datetime.fromtimestamp(ts/1000,timezone(timedelta(hours=8))).date().isoformat()
            assert item['ycDefName'] not in days.setdefault(day,{})
            days[day][item['ycDefName']]=D(str(yield_))
prior={r[0]:r for r in read(reports/'补充-market.中债.csv')}
assert set(days)==set(prior)
bond=[]
for date,v in sorted(days.items()):
    two,three,ten=[v[k+'年'] for k in ('2','3','10')]
    assert three==D(prior[date][4])
    gap=(ten-D(prior[date][7]))*100
    bond.append([date,two,three,ten,(ten-two)*100,gap])
assert [(r[0],r[-1]) for r in bond if r[-1]]==[('2024-01-04',D('0.01'))]
write('国债',['日期','财政部2年%','财政部3年%','财政部10年%','10年减2年bp','10年与旧表差bp'],bond)

metrics=json.loads(json.loads((raw/'wind-aa.json').read_text())['content'][0]['text'])['metrics']
columns={}
for k in ['gov','aa','aaa']:
    q,=[r for r in metrics if r['meta']['code']==codes[k]]
    assert q['meta']['source']=='中证指数公司'
    columns[k]=dict(zip(q['date'],map(lambda x:D(str(x)),q['value']),strict=True))
assert columns['gov'].keys()==columns['aa'].keys()==columns['aaa'].keys()
aap=next(x['id'] for x in ids.load('wind-extra') if x['query']=='credit')
plus={r[0]:D(r[3]) for r in read(reports/'补充-market.Wind.csv') if r[1]==aap}
credit=[]
for day in sorted(columns['gov']):
    g,a,b=[columns[k][day] for k in ('gov','aa','aaa')]
    credit.append([day,g,a,b,plus.get(day,''),(a-g)*100,(b-g)*100,(plus[day]-g)*100 if day in plus else ''])
write('中证信用',['日期','国债3Y%','AA企业债3Y%','AAA中短票3Y%','AA+中短票3Y%','AA企业债利差bp','AAA中短票利差bp','AA+中短票利差bp'],credit)
print('AA+ matched',sum(r[-1]!='' for r in credit))

equity=[]
for k in ('all','hs','zz'):
    rows=read(raw/f'choice-{k}.csv')
    for code,date,*vals in rows:
        assert code==codes[k] and all(vals[:1]+vals[2:]) and (k=='hs' or vals[1])
        equity.append([date.replace('/','-'),code,*vals])
write('指数',['日期','代码','收盘','换手率%','PE_TTM','股息率TTM%'],equity)

def growth(s):
    x=re.search(r'(增长|下降)([0-9.]+)%',s)
    return D(x[2])*(-1 if x[1]=='下降' else 1)
invest=[]
for p in sorted(raw.glob('inv-*.json')):
    r=json.loads(p.read_text())
    infra,manufacture=[r['fragments'][key][0] for key in ['基础设施投资','制造业投资']]
    old='不含电力' in infra
    assert old==(r['period']<'202601')
    invest.append([r['period'],r['released'],growth(infra) if old else '', '' if old else growth(infra),
                   growth(manufacture),r['url']])
assert len(invest)==43
write('投资发布',['月份','发布时点','基建不含电力累计同比%','现行基建累计同比%','制造业投资累计同比%','来源'],invest)
matched={r[0]:r for r in read(reports/'政策利率-overnight.csv')}
official=read(reports/'追补-omo.csv')
assert len(official)==34 and all(D(r[2])==D(matched[r[0]][2 if r[1]=='隔夜' else 4]) for r in official)
requests=dict(curve=[curve.url(y) for y in range(2016,2027)],gold=urls,
              wind={k:dict(params=wind.request(k),response=json.loads((raw/f'wind-{k}.json').read_text()).get('_meta'))
                    for k in wind.queries},
              investment=ids.load('investment-release'),
              choice=dict(codes=[codes[k] for k in ('all','hs','zz','east')],
                          dates=['2021-01-01','2026-12-15'],fields='CLOSE,TURN,PETTM,DIVIDENDYIELDTTM',
                          options='Period=1,Order=1,AdjustFlag=1,DelType=1,FillData=0,Market=CNSESH,Ispandas=1'))
manifest.write(root,experiment='cross/2026-12-15-source-check',data_source='gap',
    information_cutoff='2026-12-16 Asia/Shanghai，日行情截至12月15日',status='DONE_WITH_LIMITS',
    requests=requests,inputs=['补充-market.中债.csv','补充-market.Wind.csv','政策利率-overnight.csv','追补-omo.csv'],
    history=['Wind 中债指标无权限，取中证同源序列。基建误匹配公司项目，改取统计局发布稿。',
             'Wind 前瞻PE查询积分不足，停止批次。Choice 首次查指数与名称，按返回的800004另查报10003008。',
             '财政部历史曲线与旧表在2024-01-04的10年期相差0.01bp，保留两套读数。'],
    limits=['黄金主连无复权，交易所抽验三日。指数换手率不是全市场。前瞻PE未取得。',
            '2026基建口径变化，历史发布稿不能证明不存在事后修订。'],
    outputs=outputs+['../../reports/追补-gap.md'])
