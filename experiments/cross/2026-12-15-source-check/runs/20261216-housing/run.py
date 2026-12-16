"""Read monthly NBS table 2, persist only source cells, provenance and checksums."""
import re,html
from discover import here,out,get,json,hashlib,csv
from macrolab import ids,manifest
raw=here/'raw'
raw.mkdir(exist_ok=True)
def clean(t):
    return re.sub(r'\s+', '',html.unescape(re.sub(r'<[^>]*>','',t)))

def parse(b,k):
    s=b.decode('utf-8')
    dt=re.search(r'20\d\d/\d\d/\d\d \d\d:\d\d',s)[0].replace('/','-')
    title=f'{k[:4]}年{int(k[4:])}月70个大中城市二手住宅销售价格指数'
    t=re.findall('<table.*?</table>',s,re.S|re.I)
    assert title in clean(s),clean(s)[clean(s).find('表2'):][:60]
    table=t[1]
    assert '环比同比' in clean(table)[:30]
    rows={}
    for tr in re.findall('<tr.*?</tr>',table,re.S|re.I):
        cells=[clean(x) for x in re.findall('<t[dh].*?</t[dh]>',tr,re.S|re.I)]
        if cells and cells[0] in ('城市','上月=100'): continue
        if len(cells) not in (6,8):continue
        for j in (0,len(cells)//2):
            city=cells[j]
            if city in rows: raise ValueError('重复城市')
            rows[city]=cells[j+1:j+3]
            for x in rows[city]:
                assert 50<float(x)<150
    assert len(rows)==70,len(rows)
    return dict(published=dt,title=title,sha256_html=hashlib.sha256(b).hexdigest(),cells=rows)

def main():
    req=[]
    details=[]
    totals=[]
    sample=here.parent.parent/'reports'/'补充-nbs.房价.csv'
    with sample.open() as f:
        expected={r['城市']:[float(r['环比指数']),float(r['同比指数'])] for r in csv.DictReader(f)}
    for x in ids.load('housing'):
        k=x['month']
        p=raw/(k+'.json')
        if not p.exists():
            b=get(k,x['id'])
            data=parse(b,k)
            data.update(url=x['id'],source='NBS table 2')
            p.write_text(json.dumps(data,ensure_ascii=False,indent=1)+'\n')
        d=json.loads(p.read_text())
        assert d['url']==x['id'] and d['published'][:10]==x['published']
        assert set(d['cells'])==set(expected), (k,set(d['cells'])^set(expected))
        req.append(dict(month=k,url=d['url'],published=d['published'],source=d['source']))
        count=[0,0,0]
        for city,vals in d['cells'].items():
            a,b=map(float,vals)
            assert 50<a<150 and 50<b<150
            if k=='202611':assert [a,b]==expected[city]
            count[(a>100)-(a<100)+1]+=1
            details.append([k,d['published'],city,a,b,round(a-100,1),round(b-100,1)])
        totals.append([k,d['published'],*count,d['url']])
    assert len(totals)==71 and len(details)==4970
    assert [r[0] for r in totals]==[f"{y}{m:02d}" for y in range(2021,2027) for m in range(1,13)][:-1]
    assert all(sum(r[2:5])==70 for r in totals)
    print(len(totals),len(details),totals[-1])
    outputs=[]
    for suffix,header,rows in [('城市',['月份','发布日期时间','城市','环比指数','同比指数','环比%','同比%'],details),
                              ('涨跌',['月份','发布日期时间','下跌城市','持平城市','上涨城市','发布链接'],totals)]:
        path='../../reports/追补-housing.'+suffix+'.csv'
        with (here/path).open('w') as f:
            writer=csv.writer(f,lineterminator='\n')
            writer.writerow(header)
            writer.writerows(sorted(rows))
        outputs.append(path)
    manifest.write(here,experiment='cross/2026-12-15-source-check',data_source='housing',
        information_cutoff='2026-12-16 Asia/Shanghai',status='DONE_WITH_LIMITS',requests=req,
        limits=['网页存表2城市、环比和同比读数，HTML仅留在out。网页归档日期并不保证首发时版次。'],
        history=['较早月份部分目录及旧页仅返回 JavaScript 提示，另据官方公开发布表核实。'],
        outputs=outputs+['../../reports/追补-housing.md'])

if __name__=='__main__':
    main()
