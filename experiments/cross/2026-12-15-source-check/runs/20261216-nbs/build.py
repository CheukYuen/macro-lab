"""Replay archived responses and publish tables."""
from run import here,raw,reqs,download,ids,manifest,json,csv
from release import urls,clean,read,re

download()
reports=here.parent.parent/'reports'
outputs=[]
def save(suffix,columns,rows):
    name='补充-nbs.'+suffix+'.csv'
    with (reports/name).open('w',encoding='utf-8') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(columns)
        writer.writerows(sorted(rows))
    outputs.append('../../reports/'+name)

records=[]
series={}
for row in ids.load('nbs-extra'):
    key=row['key']
    data=json.loads((raw/(key+'_data.json')).read_bytes())['data']
    values={}
    for d in data:
        for x in d['values']:
            if x['_id']!=row['id'] or x['value'] in ('',None):
                continue
            assert x['i_showname'].strip()==row['name'] and x['da_name']=='全国'
            code=d['code']
            period=code[:4]+('-'+code[4:6] if code.endswith('MM') else 'Q'+code[5])
            assert period not in values
            v=values[period]=float(x['value'])
            records.append([period,row['name'],v,row['id'],key+'_data.json'])
    assert len(values)==(71 if key.startswith('M_11') else 64 if key.startswith('M') else 23 if key.startswith('Q_2') else 27)
    series[row['name']]=values
save('原始序列',['所属期','指标','数值','ID','原始文件'],records)
def get(name):
    return series[next(k for k in series if k.startswith(name))]

gdp=get('国内生产总值当季值')
real=get('国内生产总值指数')
q=[]
for t,v in gdp.items():
    prev=str(int(t[:4])-1)+t[4:]
    if prev not in gdp:
        continue
    ratio=v/gdp[prev]
    q.append([t,v,round(100*(ratio-1),4),round(real[t]-100,1),round((ratio*100/real[t]-1)*100,4)])
assert len(q)==23
save('GDP',['季度','现价当季亿元','名义同比%','实际同比%','隐含平减指数同比%'],q)
orders=get('新订单指数')
stock=get('产成品库存指数')
save('PMI',['月份','制造业新订单','产成品库存','新订单减库存点数'],
     [[t,v,stock[t],round(v-stock[t],1)] for t,v in orders.items()])

home=read('home')
assert '表2：2026年11月70个大中城市二手住宅销售价格指数' in clean(home)
table=re.findall('<table.*?</table>',home,re.S|re.I)[1]
cities=[]
for tr in re.findall('<tr.*?</tr>',table,re.S|re.I)[2:]:
    cols=[clean(t) for t in re.findall('<td.*?</td>',tr,re.S|re.I)]
    assert len(cols)==8
    for j in (0,4):
        city=cols[j]
        mom,yoy=map(float,cols[j+1:j+3])
        cities.append(['2026-11',city,mom,yoy,round(mom-100,1),round(yoy-100,1)])
assert len(cities)==len(set(x[1] for x in cities))==70
save('房价',['月份','城市','环比指数','同比指数','环比%','同比%'],cities)
assert '设备工器具购置8.5其他费用' in clean(read('equipment'))
assert '全国居民人均可支配收入34230元，比上年同期名义增长5.3%，扣除价格因素，实际增长4.4%' in clean(read('income'))
assert get('居民人均可支配收入累计增长')['2026Q3']==4.4
save('发布补录',['月份','指标','累计同比%','来源'],[['2026-11','设备工器具购置投资',8.5,urls['equipment']]])
print(len(records),sorted(q)[-1],sum(t[2]<100 for t in cities),sum(t[2]==100 for t in cities))
for key,url in urls.items():
    reqs[key]=dict(url=url)
assert set(reqs)=={p.stem for p in raw.glob('*.json')}
manifest.write(here,experiment='cross/2026-12-15-source-check',data_source='nbs',
               information_cutoff='2026-12-16 Asia/Shanghai',status='DONE_WITH_LIMITS',
               requests=reqs,outputs=outputs+['../../reports/补充-nbs.md'],
               history=['全国月度目录未定位 70 城房价，改读 11 月发布表 2。设备投资 11 月为空，改用发布表单列。'],
               limits=['70 城仅 11 月','未验证历史首发版本','工业利润至 10 月','居民实际增速仅以最新季度发布值核对'])
