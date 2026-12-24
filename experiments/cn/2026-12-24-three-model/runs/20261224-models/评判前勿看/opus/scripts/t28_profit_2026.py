# 2026年1—10月工业利润：与 2021—2023 同一分组的拆分（上游原材料 / 电子 / 医药 / 付款方）
import pandas as pd,numpy as np
d=pd.read_csv('profits.csv').set_index('行业'); tot=d.loc['总计']; x=d.drop('总计').copy()
x['b']=x.pft/(1+x.pg/100); x['rb']=x.rev/(1+x.revg/100)
T=tot.pft; Tb=T/(1+tot.pg/100); R=tot.rev; Rb=R/(1+tot.revg/100)
miss=x.index[x.b.isna()]; x.loc[miss,'b']=Tb-x.b.sum(); print('缺失行业残差基数',list(miss),x.loc[miss,'b'].round(0).tolist())
up=['煤炭开采和洗选业','石油和天然气开采业','黑色金属矿采选业','有色金属矿采选业','石油、煤炭及其他燃料加工业','化学原料和化学制品制造业','化学纤维制造业','黑色金属冶炼和压延加工业','有色金属冶炼和压延加工业','非金属矿物制品业']
ph=['医药制造业']; el=['计算机、通信和其他电子设备制造业']; pw=['电力、热力生产和供应业']
def g(L,n):
    y=x.loc[L]; print(f"{n}: 本期{y.pft.sum():.0f} 基数{y.b.sum():.0f} 增速{(y.pft.sum()/y.b.sum()-1)*100:.1f}% 增量{y.pft.sum()-y.b.sum():.0f} 贡献{(y.pft.sum()-y.b.sum())/Tb*100:.1f}pp 占比{y.pft.sum()/T*100:.1f}% 利润率{y.b.sum()/y.rb.sum()*100:.2f}->{y.pft.sum()/y.rev.sum()*100:.2f}")
pay=[i for i in x.index if i not in up+ph+el]
print('总计',T,Tb.round(0),T-Tb)
g(up,'上游原材料'); g(el,'电子'); g(ph,'医药'); g(pay,'付款方'); g([i for i in pay if i not in pw],'付款方(除电力)')
four=['煤炭开采和洗选业','石油和天然气开采业','石油、煤炭及其他燃料加工业','有色金属矿采选业','有色金属冶炼和压延加工业','化学原料和化学制品制造业','化学纤维制造业']+el
g(four,'四条链'); g([i for i in x.index if i not in four],'其余')
z=x.loc[pay].copy(); z['ctr']=z.pft-z.b; print(z[['rev','revg','pft','pg','ctr']].sort_values('ctr').round(1).to_string())
