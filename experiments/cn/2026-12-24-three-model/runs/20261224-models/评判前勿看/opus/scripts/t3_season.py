from load import *
y=S('S131'); y30=S('S132'); y1=S('S127')
rows=[]
for yr in range(2016,2026):
    try:
        n30=asof(y,f'{yr}-11-15'); d15=asof(y,f'{yr}-12-15'); d31=asof(y,f'{yr}-12-31')
        q=y[f'{yr+1}-01-01':f'{yr+1}-03-31']; m1=asof(y,f'{yr+1}-01-31'); m3=asof(y,f'{yr+1}-03-15'); m12=asof(y,f'{yr+1}-12-15') if yr+1<=2026 else np.nan
        hi=y[f'{yr}-12-15':f'{yr+1}-03-31'].max(); lo=y[f'{yr}-12-15':f'{yr+1}-03-31'].min()
        rows.append([yr,n30,d15,round((d15-n30)*100,1),round((d31-d15)*100,1),round((m1-d15)*100,1),round((m3-d15)*100,1),round((hi-d15)*100,1),round((lo-d15)*100,1),round((m12-d15)*100,1)])
    except Exception as e: print(yr,e)
print(pd.DataFrame(rows,columns=['年','11-15','12-15','前1月变动','12-15→年末','→1月末','→3-15','至3月末最高','至3月末最低','→次年12-15']).to_string())
# 任意日期：过去20日下行>=8bp后，未来60、245日
D=pd.DataFrame({'y':y}); D['p20']=(y-y.shift(20))*100
for h in (20,60,120,245): D[f'f{h}']=(y.shift(-h)-y)*100
for a,b in [('2016','2026'),('2021','2026'),('2024','2026')]:
    x=D[a:b]
    s=x[x.p20<=-8]; print(a,b,'20日下行>=8bp n',len(s), s[['f20','f60','f120','f245']].mean().round(1).to_dict(),'全样本',x[['f20','f60','f120','f245']].mean().round(1).to_dict())
print(D['p20'].iloc[-1])
