import json
from pathlib import Path
from urllib.request import urlopen

url = ('https://yield.chinabond.com.cn/cbweb-pbc-web/pbc/historyQuery'
       '?startDate=2026-12-01&endDate=2026-12-15&gjqx=0&qxId=ycqx&locale=cn_ZH')
with urlopen(url, timeout=30) as r:
    data = dict(url=url,status=r.status,html=r.read().decode('utf-8'))
(Path(__file__).parent/'raw/curve.json').write_text(json.dumps(data,ensure_ascii=False))
print(data['status'],data['html'].count('中债国债收益率曲线'))
