"""Run with uv run --with xlrd --with openpyxl python build.py"""
from run import ROOT, annual, frame, urls, manifest, pd, re

REPORT = ROOT.parent.parent / 'reports'
monthly = []
for year in range(2020, 2027):
    annual(year)
    a = frame('afre'+str(year))
    b = frame('loan'+str(year))
    assert '亿元' in ''.join(a.head().fillna('').astype(str).values.ravel())
    assert '亿元' in ''.join(b.head().fillna('').astype(str).values.ravel())
    cols = [re.sub(r'\s+', '', str(x)) for x in a.iloc[next(i for i, x in enumerate(a[0]) if str(x).strip().startswith('月份')), 1:12]]
    assert cols[:1] == ['社会融资规模增量'] and cols[7] == '政府债券'
    labels = [re.sub(r'\s+', '', str(x)) for x in b[0]]
    hh, corp = [i for i,x in enumerate(labels) if '中长期贷款' in x]
    paper, = [i for i,x in enumerate(labels) if '票据融资' in x]
    assert '住户贷款' in labels[hh-4] and '企（事）业单位贷款' in labels[corp-2] and paper == corp+1
    header = next(i for i,x in enumerate(labels) if '项目' in x)
    for month in range(1,13):
        stamp = f'{year}.{month:02d}'
        assert f'{float(b.iloc[header, month]):.2f}' == stamp
        afre = a[pd.to_numeric(a[0], errors='coerce') == float(stamp)]
        assert len(afre) == 1
        amounts = list(afre.iloc[0,1:12])
        loans = list(b.iloc[[hh,corp,paper],month])
        if stamp=='2026.12':
            assert pd.isna(amounts[0]) and pd.isna(loans[0])
            continue
        assert not any(pd.isna(x) for x in amounts + loans)
        monthly.append({'月份':stamp.replace('.', '-'), **dict(zip(cols,amounts)),
                        '住户中长期贷款余额':loans[0], '企事业单位中长期贷款余额':loans[1],
                        '票据融资余额':loans[2]})
df = pd.DataFrame(monthly)
for col in df.columns[1:]:
    df[col] = pd.to_numeric(df[col].map(lambda v: str(v).strip()),errors="raise")
assert df["月份"].tolist() == pd.period_range("2020-01", "2026-11", freq="M").astype(str).tolist()
print(df.tail(2).to_string(), df.shape)
assert df.shape == (83,15) and not df.isna().any().any()
df.to_csv(REPORT/'补充-pboc.csv',index=False)
assert df.tail(11)[['社会融资规模增量','政府债券','人民币贷款']].sum().tolist()==[302145,127843,109862]
manifest.write(ROOT, experiment='cross/2026-12-15-source-check',data_source='pboc',
               information_cutoff='2026-12-16 Asia/Shanghai',status='DONE_WITH_LIMITS',
               requests=urls,encoding='raw/*.json content is the original response in Base64',
               history=['央行统计页及 14 份附件取数成功，兼容 2020 年双语表头，清洗 2022 年余额非断行空格后校验全表数值。'],
               limits=['当前版本，非首发档案','收支表为月末余额','部分分项逐月加总与官方累计相差 1–2 亿元'],
               outputs=['../../reports/补充-pboc.csv','../../reports/补充-pboc.md'])
