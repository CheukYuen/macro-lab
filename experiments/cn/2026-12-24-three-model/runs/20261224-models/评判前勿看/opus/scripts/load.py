# 读取数据包与补充数据的公共函数（只读，不改仓库）
import pandas as pd, numpy as np, glob, os
DP='/Users/leon/Stock/macro-lab/experiments/cn/2026-12-19-cn-macro-trial/runs/20261223-ledger/datapack'
RP='/Users/leon/Stock/macro-lab/experiments/cross/2026-12-15-source-check/reports'
pd.set_option('display.width',250); pd.set_option('display.max_rows',800); pd.set_option('display.max_columns',60)
_cat=pd.read_csv(f'{DP}/catalog.csv')
_all=None
def cat(): return _cat
def allrows():
    global _all
    if _all is None:
        fs=[f for f in sorted(glob.glob(f'{DP}/series/*.csv')) if '11_' not in f]
        _all=pd.concat([pd.read_csv(f,low_memory=False) for f in fs],ignore_index=True)
    return _all

def S(sid):
    """按序列编号取一条序列。日/周频返回 DatetimeIndex，月频返回月末日期，季频返回季末。"""
    a=allrows(); x=a[a.series_id==sid].copy()
    if x.empty: raise KeyError(sid)
    return _idx(x)
def _idx(x):
    lab=x['期标'].astype(str)
    s=lab.iloc[0]
    if 'Q' in s: ix=pd.PeriodIndex(lab,freq='Q').to_timestamp('Q').normalize()
    elif len(s)==10: ix=pd.to_datetime(lab)
    elif len(s)==7: ix=pd.PeriodIndex(lab,freq='M').to_timestamp('M').normalize()
    else: ix=pd.PeriodIndex(lab,freq='Y').to_timestamp('Y').normalize()
    return pd.Series(pd.to_numeric(x['数值'],errors='coerce').values,index=ix,name=x['指标'].iloc[0]).sort_index()
def find(kw):
    c=_cat; m=c[c['指标'].str.contains(kw)]
    return m[['series_id','指标','频率','单位','来源','起始期','截止日']]
def tr(code):
    d=pd.read_csv(f'{RP}/补充-gap2.全收益.csv',dtype={'代码':str}); d=d[d['代码']==code]
    return pd.Series(d['收盘'].values,index=pd.to_datetime(d['日期']),name=code).sort_index()
def eom(s): return s.resample('ME').last()
def asof(s,d): return s[:d].iloc[-1]
