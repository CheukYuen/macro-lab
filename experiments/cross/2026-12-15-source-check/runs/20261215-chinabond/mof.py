import json
from pathlib import Path
from urllib.request import urlopen

url = 'https://yield.chinabond.com.cn/cbweb-czb-web/czb/moreInfo?locale=cn_ZH&nameType=1'
with urlopen(url, timeout=30) as r:
    data = dict(url=url,status=r.status,html=r.read().decode('utf-8'))
(Path(__file__).parent/'raw/mof.json').write_text(json.dumps(data,ensure_ascii=False))
print(data['status'],data['html'].count('2年'))
