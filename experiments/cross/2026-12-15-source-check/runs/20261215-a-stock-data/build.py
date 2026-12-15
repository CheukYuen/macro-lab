"""Rebuild tables offline. Keep publication values separate from database observations."""
import csv
import json
import re
from decimal import Decimal as D
from macrolab import manifest
from run import raw, root, codes, cached

reports = root.parent.parent / 'reports'
def write(name, headers, rows):
    with (reports/name).open('w',newline='',encoding='utf-8') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow(headers)
        w.writerows(sorted(rows))

monthly = {}
for p in sorted(raw.glob('*_values.json')):
    group = p.stem.split('_')[0]
    for period in cached(p.stem):
        month = period['code'][:6]
        for x in period['values']:
            name = x['i_showname'].strip()
            assert codes[group+'_'+name] == x['_id']
            if x['value'] in ('', None):
                continue
            pct = D(x['value']) - (100 if '=100' in name else 0)
            assert (month,name) not in monthly
            monthly[month,name] = (pct,'国家统计局数据库',x['value'])
assert len({k[1] for k in monthly}) == 12
releases = list(csv.DictReader((root/'release.csv').open()))
for row in releases:
    k = row['month'],row['indicator']
    assert k not in monthly and ('202610',k[1]) in monthly
    monthly[k] = (row['pct'],row['url'],row['pct'])
for row in json.loads((raw/'lpr.json').read_bytes())['result']['data']:
    for tenor,field in [('1年','LPR1Y'),('5年以上','LPR5Y')]:
        if row[field] is not None:
            month = row['TRADE_DATE'][:7].replace('-','')
            monthly[month,tenor+'LPR'] = (row[field],'东方财富',row[field])
write('月度补充-a-stock-data.csv',['所属月','原指标或系列','百分数值','来源','原始读数'],
      [(m,k,*v) for (m,k),v in monthly.items()])

curve = root.parent/'20261215-chinabond/raw/curve.json'
html = json.loads(curve.read_bytes())['html']
bonds = {}
for tr in re.findall(r'<tr.*?</tr>',html,re.S):
    cells = ' '.join(re.sub('<.*?>',' ',tr,flags=re.S).split()).split()
    if cells and cells[0] in ('中债国债收益率曲线','中债中短期票据收益率曲线(AAA)'):
        d = cells[1].replace('-','')
        assert len(cells) >= 9 and len(d)==8
        bonds[d,cells[0]] = cells
daily = []
for row in cached('hs300'):
    d = row['tradeDate']
    if '20261201' <= d <= '20261215':
        assert row['indexCode']==codes['hs300']
        gov = bonds[d,'中债国债收益率曲线']
        aaa = bonds[d,'中债中短期票据收益率曲线(AAA)']
        spread = (D(aaa[5])-D(gov[5]))*100
        daily.append([d,gov[5],aaa[5],round(spread,2),gov[8],row['close'],row['peg']])
assert len(daily)==len({r[0] for r in daily})==11
write('日度补充-a-stock-data.csv',['日期','国债3Y(%)','中短票AAA3Y(%)','信用利差(bp)','国债10Y(%)','沪深300收盘','中证peg原字段'],daily)
print(len(monthly),sorted(daily)[-1])
req=json.loads((root/'requests.json').read_bytes())
assert set(req)=={p.stem for p in raw.glob('*.json')}
manifest.write(root,experiment='cross/2026-12-15-source-check',data_source='a-stock-data',
    status='DONE_WITH_LIMITS',information_cutoff='2026-12-15 Asia/Shanghai',
    reference='simonlin1212/a-stock-data SKILL.md blob b80f0186e890137ab3fd7e73fa9d4455d28ab272',
    requests=req,official_releases=releases,inputs=['../20261215-chinabond/raw/curve.json'],
    history=['统计局部分 11 月为空，按公开发布补录 4 条，未覆盖原响应。'],
    limits=['无窄口径基建、AA 企业债、AA+ 中票或全历史首发值','中证 peg 仅保留原字段','LPR 仅近期 18 条'],
    outputs=['release.csv','requests.json']+['../../reports/'+n+'-a-stock-data.'+ext for n,ext in
             [('月度补充','csv'),('日度补充','csv'),('能力验证','md')]])
