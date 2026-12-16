import re,json,html,csv
from pathlib import Path
from urllib.request import Request,urlopen
from macrolab import manifest
root=Path(__file__).resolve().parent
base='https://www.pbc.gov.cn'
path='/zhengcehuobisi/125207/125213/125431/'
urls={}
def fetch(key,href):
    url=base+href
    dest=root/'raw'/f'{key}.json'
    urls[key]=url
    if not dest.exists():
        with urlopen(Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=18) as response:
            data=response.read().decode('utf-8')
            assert '<title>' in data
            dest.write_text(json.dumps(dict(url=url,html=data),ensure_ascii=False))
    saved=json.loads(dest.read_text())
    assert saved['url']==url
    return saved['html']

def extract(htmltext):
    return re.findall(r'<a href="([^"]+)"[^>]+title="([^"]+)" istitle="true">.*?</a>.*?class="hui12">([0-9-]+)',htmltext)

def pull():
    fetch('general',path+'index.html')
    all_links=[]
    for i,p in enumerate(('index.html','17081-2.html')):
        listing=fetch('list'+str(i),path+'125475/'+p)
        for href,title,date in extract(listing):
            if '2026-10-29'<=date<='2026-12-16':
                text=fetch(href.split('/')[-2],href)
                print(title,date,flush=True)
                all_links.append((href,title,date,text))
    return all_links

def clean(s):
    return re.sub(r'\s+','',html.unescape(re.sub('<[^>]*>','',s)))

def rule():
    link=next(x[0] for x in extract(fetch('general',path+'index.html')) if '公开市场业务公告' in x[1] and '第13号' in x[1])
    return clean(fetch('switch',link))

if __name__=='__main__':
    from datetime import date, timedelta
    policy=rule()
    assert all(x in policy for x in ('2026年11月2日起','隔夜逆回购操作招标','多重价位中标'))
    rates={}
    for href,title,stamp,body in pull():
        s=clean(body)
        if '央行票据（香港）' in s:
            assert stamp=='2026-11-24'
            continue
        (tenor,rate,bid,volume),=re.findall(r'(隔夜|7天)([\d.]+)%([\d.]+)亿元([\d.]+)亿元',s)
        dt=date.fromisoformat(stamp)
        assert f'{dt.year}年{dt.month}月{dt.day}日' in s and stamp not in rates
        assert bid==volume
        rates[stamp]=(stamp,tenor,rate,volume,title,base+href)
    days=[date(2026,10,29)+timedelta(days=i) for i in range(49)]
    assert sorted(rates)==[d.isoformat() for d in days if d.weekday()<5]
    assert all(r[1:3]==(('7天','1.40') if k<'2026-11-02' else ('隔夜','1.25')) for k,r in rates.items())
    out=root.parent.parent/'reports'
    daily=sorted(rates.values())
    for filename,rows in [('追补-omo.csv',daily[:-1]),('追补-omo.20261216.csv',daily[-1:])]:
        with (out/filename).open('w',newline='') as f:
            w=csv.writer(f,lineterminator='\n')
            w.writerow(['操作日期','固定利率逆回购期限','操作利率(%)','中标量(亿元)','公告','来源'])
            w.writerows(rows)
    manifest.write(root,experiment='cross/2026-12-15-source-check',data_source='pboc-omo',
        status='DONE',information_cutoff='2026-12-15 Asia/Shanghai',
        supplemental_observation='2026-12-16 另表，不进入主样本',
        requests=urls,history=['沙箱内无法解析官网域名，联网访问成功。36 份交易公告剔除 11 月 24 日香港央票 1 份。'],
        limits=['仅记录固定利率逆回购，11 月 2 日开始换为隔夜，未填充七天期利率。'],
        outputs=['../../reports/追补-omo'+s for s in ('.csv','.20261216.csv','.md')])
