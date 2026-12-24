# 用统计局 2021—2023 年报表，拆“涨价收款方（上游与原材料）”与“付款方（中下游制造+公用事业）”的利润
import re,html,pandas as pd,numpy as np
base='/private/tmp/claude-501/s/427897770094/scratchpad/nbs/'
def rows(p):
    t=open(p,encoding='utf-8',errors='replace').read(); out={}
    for tr in re.findall(r'<tr.*?</tr>',t,flags=re.S|re.I):
        c=[re.sub(r'\s+','',html.unescape(re.sub(r'<[^>]+>','',x))) for x in re.findall(r'<t[dh].*?</t[dh]>',tr,flags=re.S|re.I)]
        if len(c)==7 and c[0] and c[0] not in out:
            out[c[0]]=c[1:]
    return out
def num(x):
    try: return float(x)
    except: return np.nan
up=['煤炭开采和洗选业','石油和天然气开采业','黑色金属矿采选业','有色金属矿采选业','石油、煤炭及其他燃料加工业','化学原料和化学制品制造业','化学纤维制造业','黑色金属冶炼和压延加工业','有色金属冶炼和压延加工业','非金属矿物制品业']
ph=['医药制造业']; el=['计算机、通信和其他电子设备制造业']
res={}
for y in ('2021','2022','2023'):
    r=rows(base+f'p{y}.html')
    d=pd.DataFrame({k:[num(v[0]),num(v[1]),num(v[4]),num(v[5]),v[5]] for k,v in r.items()},index=['rev','revg','pft','pg','raw']).T
    tot=d.loc['总计']; ind=d.drop([i for i in d.index if i=='总计' or '其中' in i or i in ('制造业','电力、热力、燃气及水生产和供应业','外商及港澳台商投资企业')])
    for c in ('rev','revg','pft','pg'): ind[c]=ind[c].astype(float)
    base_t=tot.pft/(1+tot.pg/100)
    ind['b']=ind.pft/(1+ind.pg/100)
    def g(L):
        x=ind[ind.index.isin(L)]; miss=x.b.isna().sum(); return x.pft.sum(), x.b.sum(), miss, list(x.index[x.b.isna()])
    U=g(up); P=g(ph); E=g(el)
    # 付款方 = 总计 − 上游 − 医药 − 电子（基数用总计残差）
    pay=tot.pft-U[0]-P[0]-E[0]; payb=base_t-U[1]-P[1]-E[1]
    rv=ind.rev.sum(); print(y,'总计',tot.pft,tot.pg,'n行业',len(ind),'缺失',U[2:],P[2:],E[2:])
    print('  上游原材料 %.0f 基数 %.0f 增速 %.1f%% 贡献 %.1fpp'%(U[0],U[1],(U[0]/U[1]-1)*100,(U[0]-U[1])/base_t*100))
    print('  医药 %.1f%%  电子 %.1f%%'%((P[0]/P[1]-1)*100,(E[0]/E[1]-1)*100))
    print('  付款方 %.0f 基数 %.0f 增速 %.1f%% 贡献 %.1fpp'%(pay,payb,(pay/payb-1)*100,(pay-payb)/base_t*100))
    x=ind[~ind.index.isin(up+ph+el)].copy(); x['ctr']=x.pft-x.b
    print(x[['rev','revg','pft','pg','ctr']].sort_values('ctr').round(1).to_string())
    # 付款方利润率
    urev=ind[ind.index.isin(up+ph+el)].rev.sum(); prev=tot.rev-urev
    ub=(ind[ind.index.isin(up+ph+el)].rev/(1+ind[ind.index.isin(up+ph+el)].revg/100)).sum(); tb=tot.rev/(1+tot.revg/100)
    print('  付款方利润率 %.2f%% -> %.2f%%'%(payb/(tb-ub)*100,pay/prev*100))
