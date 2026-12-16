"""Archive reported numeric fields, with release dates and provenance. No imputation."""
from run import root,cache,clean,sources,json,re,load,hashlib
from macrolab import manifest
from datetime import datetime
import csv

output=root.parent.parent/'reports'
docs=json.loads((cache/'docs.json').read_text())
fields=['全国一般公共预算收入','全国一般公共预算支出','全国政府性基金预算收入','全国政府性基金预算支出','国有土地使用权出让收入']
debt=['地方新增债券','新增一般债券','新增专项债券','地方再融资债券']
rows={}
for d in docs:
    s=clean(d['url'])
    title=d['title']
    year=title[:4]
    fiscal=d['kind']=='budget'
    key=title[5:].split('财政收支')[0]
    month={'':12,'一季度':3,'上半年':6,'前三季度':9}.get(key)
    if month is None:
        month=int(re.search(r'(\d+)月',title)[1])
    period=f'{year}-{month:02}'
    if not d['date']:
        date=re.search(r'(202\d年\d+月\d+日)来源：预算司',s)[1]
        d['date']=datetime.strptime(date,'%Y年%m月%d日').date().isoformat()
    assert period < d['date'][:7] and d['date']<='2026-12-16', d
    row=rows.setdefault(period,{'所属月':period})
    prefix='财政' if fiscal else '地方债'
    assert prefix+'发布日期' not in row
    row[prefix+'发布日期']=d['date']
    row[prefix+'网址']=d['url']
    d['period']=period
    d['sha256_html_utf8']=hashlib.sha256(load(d['url']).encode()).hexdigest()
    d['reported']={}
    if fiscal:
        for label in fields:
            a=re.findall(label+r'(\d+)亿元，((?:同比|比上年)(?:下降|增长)[\d.]+%|与去年同期持平)',s)
            assert len(a)==1,(period,label)
            amount,change=a[0]
            d['reported'][label]=[amount,change]
            row[label]=int(amount)
            row[label+'同比%']=0 if '持平' in change else ('-' if '下降' in change else '')+re.search(r'[\d.]+',change)[0]
    else:
        matches=re.findall(r'((?:1-)?\d+)月，全国发行新增(?:地方政府)?债券(\d+)亿元，其中一般债券(\d+)亿元、专项债券(\d+)亿元。全国发行再融资债券(\d+)亿元',s)
        span,*nums=matches[-1]
        assert span==('1' if month==1 else f'1-{month}'),d
        d['reported']=dict(zip(debt,nums,strict=True))
        row.update({k:int(v) for k,v in d['reported'].items()})
        assert row[debt[0]]==row[debt[1]]+row[debt[2]]
assert len(rows)==34 and len(docs)==65
for k,v in rows.items():
    assert ('财政发布日期' not in v)==k.endswith('-01')
    if not k.endswith('-01'):
        for label in fields+debt:
            assert v[label]>=rows[k[:5]+f'{int(k[-2:])-1:02}'].get(label,0)
csv_path=output/'补充-fiscal.csv'
with csv_path.open('w',encoding='utf8',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows['2026-10']),lineterminator='\n')
    w.writeheader()
    w.writerows(rows[k] for k in sorted(rows))
(root/'raw/releases.json').write_text(json.dumps(docs,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print(rows['2026-10'])
manifest.write(root,experiment='cross/2026-12-15-source-check',data_source='fiscal',
    status='DONE_WITH_LIMITS',information_cutoff='2026-12-16 Asia/Shanghai',
    requests=dict(indexes=sources,pages={'budget':[0,5],'debt':[0,5],'legacy':[1,2]},
                  releases=[d['url'] for d in docs]),
    history=['沙箱首次 DNS 失败，联网重试成功。债务管理司列表从 2024 年 12 月开始，2024 年 1–11 月从预算司归档补齐。'],
    limits=['财政 1–2 月合并，地方债逐月。最新均至 2026 年 10 月。未提取中央债券。','保留原始数字字段与出处，HTML 仅缓存。发布日期不证明该版本未经后续修订。'],
    outputs=['../../reports/补充-fiscal.csv','../../reports/补充-fiscal.md'])
