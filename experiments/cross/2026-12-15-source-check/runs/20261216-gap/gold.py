"""Sina domestic gold main continuous and SHFE cross-check. a-stock-data §13."""
from curve import raw, json
from macrolab import ids
from urllib.request import Request, urlopen
codes={r['key']:r['id'] for r in ids.load('market-gap')}
au=codes['gold']
urls={'gold':f'https://stock2.finance.sina.com.cn/futures/api/jsonp.php/var%20_{au}=/InnerFuturesNewService.getDailyKLine?symbol={au}'}
for day in ('20261215','20261130','20261030'):
    urls[day]=f'https://www.shfe.com.cn/data/tradedata/future/dailydata/kx{day}.dat'
if __name__=='__main__':
    for key,url in urls.items():
        p=raw/f'{key}.json'
        if p.exists():continue
        try:
            with urlopen(Request(url,headers={'User-Agent':'Mozilla/5.0','Referer':'https://finance.sina.com.cn/' if key=='gold' else 'https://www.shfe.com.cn/'}),timeout=90) as r:
                data=r.read()
            if key=='gold':
                text=data.decode('gbk')
                print(text[:140],text[-150:],flush=True)
                p.write_text(json.dumps(dict(url=url,jsonp=text),ensure_ascii=False))
            else:
                print(key,list(json.loads(data))[:5],flush=True)
                p.write_bytes(data)
        except Exception as e:print(key,repr(e),flush=True)
