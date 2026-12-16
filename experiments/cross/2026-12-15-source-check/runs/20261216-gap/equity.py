"""Check the index turnover proxy and explicitly labelled trailing valuations."""
import sys
from macrolab.sources import choice
from gold import codes,raw,json
import pandas as pd

site=raw.parent/'out/site-packages'
site.mkdir(parents=True,exist_ok=True)
(site/'EmQuantAPI.pth').write_text(str(choice.SDK_DIR)+'\n')
sys.path.insert(0,str(site))
options='Period=1,Order=1,AdjustFlag=1,DelType=1,FillData=0,Market=CNSESH,Ispandas=1'
with choice.session() as c:
    for key in ('all','hs','zz','east'):
        if (raw/f'choice-{key}.csv').exists():
            continue
        code=codes[key]
        d=c.csd(code,'CLOSE,TURN,PETTM,DIVIDENDYIELDTTM','2021-01-01','2026-12-15',options)
        if isinstance(d,pd.DataFrame):
            d.to_csv(raw/f'choice-{key}.csv')
            print(code,d.count(),d.tail(1))
        else:
            print(code,d.ErrorCode,d.ErrorMsg)
    if (raw/"lookup.json").exists():
        sys.exit(0)
    found=choice.lookup(c,[(k,'006') for k in ('中证全指','东财全A','全部A股','沪深京A股')]+[('DR001','017')])
    (raw/'lookup.json').write_text(json.dumps(found,ensure_ascii=False))
    print(found)
