"""Datapack loader (read-only)."""
import glob
import pandas as pd

BASE = '/Users/leon/Stock/macro-lab/experiments/cn/2026-12-19-cn-macro-trial/runs/20261223-ledger/datapack/'
_cache = {}


def _all():
    if 'df' not in _cache:
        parts = []
        for f in sorted(glob.glob(BASE + 'series/*.csv')):
            if '11_housing' in f:
                continue
            parts.append(pd.read_csv(f, dtype={'期标': str}))
        _cache['df'] = pd.concat(parts, ignore_index=True)
    return _cache['df']


def to_period(lbl):
    lbl = str(lbl)
    if 'Q' in lbl:
        y, q = lbl.split('Q')
        return pd.Timestamp(int(y), int(q) * 3, 1)
    if len(lbl) == 4:
        return pd.Timestamp(int(lbl), 12, 1)
    if len(lbl) == 7:
        return pd.Timestamp(lbl + '-01')
    return pd.Timestamp(lbl)


def s(sid):
    d = _all()
    x = d[d['series_id'] == sid]
    out = pd.Series(pd.to_numeric(x['数值'], errors='coerce').values,
                    index=[to_period(v) for v in x['期标']], name=sid)
    return out.sort_index().dropna()


def housing():
    return pd.read_csv(BASE + 'series/11_housing_70cities_panel.csv')


def panel(ids, names=None):
    df = pd.concat([s(i) for i in ids], axis=1)
    if names:
        df.columns = names
    return df
