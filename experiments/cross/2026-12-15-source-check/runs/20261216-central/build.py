"""Group face amounts by release date, not settlement date."""
import csv
from decimal import Decimal as D
from run import root,cache,clean,load,hashlib,sources,re,json
from macrolab import manifest
out=root.parent.parent/'reports'
docs=json.loads((cache/'docs.json').read_text())
def sha(url):
    return hashlib.sha256(load(url).encode()).hexdigest()

def table(name,header,rows):
    with (out/name).open('w',encoding='utf8',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(header)
        w.writerows(rows)

def save(name,data):
    (root/'raw'/name).write_text(json.dumps(data,ensure_ascii=False,indent=1)+'\n',encoding='utf8')

annual=[]
for y in (2024,2025):
    url=sources[f'year{y}']
    s=clean(url)
    vals=[re.search(x+r'([0-9.]+)',s)[1] for x in ['国债发行额','内债发行额','外债发行额','国债还本额','内债还本额','外债还本额','超长期特别国债','中央金融机构注资特别国债']]
    a,b,c,d,e,f,g,h=map(D,vals)
    assert a==b+c and d==e+f
    annual.append(dict(year=y,url=url,sha256=sha(url),gross=vals[:3],principal=vals[3:6],next_year_special_budget=vals[6:]))
save('annual.json',annual)
table('追补-central.annual.csv',['年份','国债发行额','内债发行额','外债发行额','国债还本额','内债还本额','外债还本额','发行减还本','来源'],
      [[r['year'],*r['gross'],*r['principal'],D(r['gross'][0])-D(r['principal'][0]),r['url']] for r in annual])
types=['记账式附息','记账式贴现','超长期特别国债','中央金融机构注资特别国债']
for doc in docs:
    s=clean(doc['url']).split('来源：-->')[1]
    doc['sha256']=sha(doc['url'])
    m=re.search(r'计划续?发行([\d.]+)亿元，实际续?发行面值金额([\d.]+)亿元',s)
    if not m:
        assert '做市支持' in s[:40] or '储蓄国债' in s[:40] or doc['issue']==1
        continue
    t=next(t for t in types if t in s[:40])
    doc.update(category=t,plan=m[1],actual=m[2],reopening='实际续发行' in s,series=re.search(r'（([^）]+期)）',s)[1])
save('announcements.json',docs)
matched=[d for d in docs if 'actual' in d]
monthly=[]
for m in range(1,13):
    month=f'2026-{m:02}'
    subset=[d for d in matched if d['date'][:7]==month]
    plan=sum(D(d['plan']) for d in subset)
    by_type=[sum(D(d['actual']) for d in subset if d['category']==t) for t in types]
    cumulative=[sum(D(d['actual']) for d in matched if d['category']==t and d['date'][:7]<=month) for t in types[2:]]
    monthly.append([month,len(subset),plan,sum(by_type),*by_type,*cumulative])
assert monthly[-1][-2:]==list(map(D,annual[-1]['next_year_special_budget']))
assert monthly[5][-2]==5720
table('追补-central.csv',['公告月','公告数','招标计划合计','实际面值合计',*types,'超长期特别累计','注资特别累计'],monthly)
print(len(matched),sum(x[3] for x in monthly),monthly[-1],monthly[9],next(d['url'] for d in docs if d['issue']==176))
manifest.write(root,experiment='cross/2026-12-15-source-check',data_source='central',status='DONE_WITH_LIMITS',
    information_cutoff='2026-12-16 Asia/Shanghai',requests=dict(sources=sources,index_range=[0,53],announcements='raw/announcements.json'),
    history=['首次请求部分页面超时，重试完成。列表缺第 167 号，按财政部原文补查，178 号标题空格已处理。'],
    limits=['2026 年按公告日汇总招标面值，12 月不完整。未计储蓄债、做市操作和境外发行，无 2026 年全口径净融资。','2024、2025 年为年度国债额，未逐月展开。'],
    outputs=['../../reports/追补-central.'+suffix for suffix in ['csv','annual.csv','md']])
