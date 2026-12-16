import re,html,json
from run import raw,urlopen
urls={'equipment':'https://www.stats.gov.cn/sj/zxfb/202612/t20261215_1966082.html','home':'https://www.stats.gov.cn/sj/zxfb/202612/t20261215_1966077.html','income':'https://www.stats.gov.cn/sj/zxfbhjd/202610/t20261019_1965612.html'}

def read(k):
    dst=raw/(k+'.json')
    if not dst.exists():
        with urlopen(urls[k],timeout=30) as r:
            text=r.read().decode('utf-8')
        dst.write_text(json.dumps(dict(url=urls[k],html=text),ensure_ascii=False))
    return json.loads(dst.read_text())['html']

def clean(txt):
    return re.sub(r'\s+','',html.unescape(re.sub('<[^>]+>','',txt)))

if __name__=='__main__':
    print([clean(t)[:100] for t in re.findall(r'<table.*?</table>',read('home'),re.S|re.I)][:8])
    print(re.findall('全国居民人均可支配收入.{0,60}',clean(read('income')))[:2])
