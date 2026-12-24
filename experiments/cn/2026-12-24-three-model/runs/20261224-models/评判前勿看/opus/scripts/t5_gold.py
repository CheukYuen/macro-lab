from load import *
from t1_dividend import ols
g=S('S218'); tips=S('S200'); dxy=S('S203'); fx=S('S198'); spx=S('S192')
W=lambda s: s.resample('W-FRI').last()
usd=g/31.1035*0+g*31.1035  # 元/盎司
D=pd.DataFrame({'gold_cny':W(g),'fx':W(fx),'tips':W(tips),'dxy':W(dxy),'spx':W(spx)}).ffill(limit=1)
D['gold_usd']=D.gold_cny*31.1035/D.fx
R=pd.DataFrame({'g':np.log(D.gold_usd).diff()*100,'gc':np.log(D.gold_cny).diff()*100,'dt':D.tips.diff()*100,'dd':np.log(D.dxy).diff()*100,'ds':np.log(D.spx).diff()*100,'fx':np.log(D.fx).diff()*100})
for a,b in [('2016-02','2021-12'),('2022-01','2025-12'),('2024-01','2025-12'),('2026-01','2026-12'),('2026-07','2026-12')]:
    x=R[a:b]; cols=['dt','dd'] if a<'2021' else ['dt','dd','ds']
    m,r2,n=ols(x['g'],x[cols]); print('\n',a,b,n,'R2',round(r2,2)); print(m.round(3).T.to_string())
print('\npeak/trough'); 
x=g['2025-06':]; print('peak',x.idxmax().date(),x.max(),'trough',x[x.idxmax():].idxmin().date(),x[x.idxmax():].min())
print(D['2026-01':].iloc[::2].round(2).to_string())
