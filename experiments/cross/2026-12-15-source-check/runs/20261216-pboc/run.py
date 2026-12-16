from pathlib import Path
import re, json, io, base64
from urllib.request import urlopen, Request
from urllib.parse import urljoin
from macrolab import manifest
import pandas as pd

ROOT = Path(__file__).resolve().parent
BASE = 'https://www.pbc.gov.cn'
urls = {}
def get(key,url):
    url=urljoin(BASE,url).replace('http://','https://')
    urls[key]=url
    p=ROOT/'raw'/f'{key}.json'
    if p.exists():
        data=json.loads(p.read_text())
        assert data['url']==url
        return base64.b64decode(data['content'])
    print(key,url,flush=True)
    with urlopen(Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=20) as r:
        b=r.read()
    assert len(b)>500
    p.write_text(json.dumps(dict(url=url,content=base64.b64encode(b).decode())))
    return b
def page(key,url):
    b=get(key,url)
    try: return b.decode()
    except UnicodeDecodeError: return b.decode('gb18030')
def links(html):
    return {title.strip():href for href,title in re.findall(r"""href=["']([^"']+)["'][^>]*>\s*([^<]+)</a>""",html)}
def catalog():
    return links(page('index','/diaochatongjisi/116219/116319/index.html'))
def annual(year):
    y=links(page(f'y{year}',catalog()[f'{year}年统计数据']))
    for key,topic in [('afre','社会融资规模'),('loan','金融机构信贷收支统计')]:
        which=next(v for k,v in y.items() if k.startswith(topic))
        html=page(f'{key}{year}',which)
        books=re.findall(r"""href=["']([^"']+\.xlsx?)["']""",html,re.I)
        print(year,key,len(books),flush=True)
        if key=='afre':
            get(f'book_{key}{year}',books[0])
        else:
            table=next(t for t in re.findall('<tr.*?</tr>',html,re.S|re.I) if '.xls' in t and re.sub('\\s+','',re.sub('<[^>]+>','',t)).startswith('金融机构人民币信贷收支表'))
            link=re.search(r"""href=["']([^"']+\.xlsx?)["']""",table,re.I)[1]
            get(f'book_{key}{year}',link)

def frame(key):
    p=ROOT/'raw'/f'book_{key}.json'
    return pd.read_excel(io.BytesIO(base64.b64decode(json.loads(p.read_text())['content'])),header=None)
