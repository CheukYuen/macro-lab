"""从项目根目录以 .venv/bin/python 运行脚本。仅读取截至指定时点的档案，无需联网。"""
from pathlib import Path
import sys
sys.dont_write_bytecode=True
import pandas as pd
import numpy as np
ROOT=Path('/Users/leon/Stock/macro-lab/experiments')
P=ROOT/'cn/2026-12-19-cn-macro-trial/runs/20261223-ledger/datapack/series'
X=ROOT/'cross/2026-12-15-source-check/reports'
R=ROOT/'cn/2026-12-24-three-model/runs/20261224-ledger-3/raw'
def panel(file,ids=None):
    data=pd.read_csv(next(P.glob(f'{file:02d}_*.csv')))
    data['sid']=data.series_id.str[1:].astype(int)
    if ids is not None:data=data[data.sid.isin(ids)]
    data=data[data.期标<='2026-12-15']
    tab=data.pivot(index='期标',columns='sid',values='数值')
    return tab.sort_index()
def px(file,ids):
    t=panel(file,ids)
    t.index=pd.to_datetime(t.index)
    return t
pd.set_option('display.width',210)
pd.set_option('display.max_columns',30)
pd.set_option('display.precision',4)
