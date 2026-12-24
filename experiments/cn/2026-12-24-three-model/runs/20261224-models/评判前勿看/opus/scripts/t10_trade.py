from load import *
q=pd.read_csv(f'{RP}/补充-gap2.商品量价.csv'); print(q['商品'].unique()); 
q['期标']=q['期标'].astype(str)
p=q.pivot_table(index='期标',columns='商品',values='金额_亿美元'); print(p['2024-01':].round(0).to_string())
u=q[q['商品'].str.contains('集成电路')].pivot_table(index='期标',columns='商品',values='单价_美元每个_自算'); 
n=q[q['商品'].str.contains('集成电路')].pivot_table(index='期标',columns='商品',values='数量_亿个')
print(pd.concat([u,n],axis=1)['2024-10':].round(3).to_string())
