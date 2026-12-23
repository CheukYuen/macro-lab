import sys; sys.path.insert(0,'/tmp/macrolab_calc')
import pandas as pd, dp
pd.set_option('display.width',260); pd.set_option('display.max_rows',500); pd.set_option('display.max_columns',50)
b=dp.panel(['S125','S127','S128','S129','S131','S132','S134','S133','S135','S142','S143','S141','S116','S120','S118','S119','S123'],
 ['3M','1Y','3Y','5Y','10Y','30Y','10-1bp','AAA3Y','AAAcdc','AAAcs','AA+cs','AAcs','NCD1Y','DR001','DR007','ONrepo','ONvol'])
print(b.loc['2026-10-20':].round(3).to_string())
