import sys; sys.path.insert(0,'/tmp/macrolab_calc')
import pandas as pd, dp
pd.set_option('display.width',260); pd.set_option('display.max_rows',500); pd.set_option('display.max_columns',50)
e=dp.panel(['S149','S151','S155','S157','S190','S189','S191','S192','S144','S194','S205','S206','S207','S209','S218','S211','S212','S201','S202','S200','S199','S145'],
 ['300TR','300','Div','KC50','CYB','SH','HSI','SPX','VIX','CNY','CNH','DXY','Brent','Comex','AU0','CU','Nanhua','US10','US2','TIPS','DFF','Margin%'])
print(e.loc['2026-10-20':].dropna(how='all').round(3).to_string())
