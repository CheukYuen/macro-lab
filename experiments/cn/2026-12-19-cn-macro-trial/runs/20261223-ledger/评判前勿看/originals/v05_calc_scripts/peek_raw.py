import json, os
R='/Users/leon/Stock/macro-lab/experiments/cross/2026-12-15-source-check/runs/'
def walk(o, d=0, maxd=3, pre=''):
    if d>maxd: return
    if isinstance(o, dict):
        for k,v in list(o.items())[:14]:
            t=type(v).__name__
            print(' '*d*2+f'{pre}{k}: {t}', (str(v)[:140] if not isinstance(v,(dict,list)) else f'len={len(v)}'))
            walk(v,d+1,maxd)
    elif isinstance(o, list) and o:
        print(' '*d*2+f'[0]: {type(o[0]).__name__}', (str(o[0])[:200] if not isinstance(o[0],(dict,list)) else ''))
        walk(o[0],d+1,maxd)
for f in ['20261216-nbs/raw/M_11_0_data.json','20261216-nbs/raw/Q_4_0_data.json','20261216-pboc/raw/loan2026.json','20261216-pboc/raw/book_loan2026.json','20261215-wind/raw/pmi.json','20261216-market/raw/wind-cycle.json','20261216-market/raw/wind-valuation.json']:
    print('=====',f)
    o=json.load(open(R+f,encoding='utf-8'))
    walk(o)
