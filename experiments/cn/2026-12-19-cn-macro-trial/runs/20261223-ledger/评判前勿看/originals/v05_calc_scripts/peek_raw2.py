import json, re, html
R='/Users/leon/Stock/macro-lab/experiments/cross/2026-12-15-source-check/runs/'
for f in ['20261216-market/raw/wind-valuation.json','20261215-wind/raw/invest.json','20261215-wind/raw/alternate.json','20261216-market/raw/wind-korea.json']:
    o=json.load(open(R+f,encoding='utf-8'))
    print('=====',f)
    for c in o['content']:
        print(c['text'][:3500])
