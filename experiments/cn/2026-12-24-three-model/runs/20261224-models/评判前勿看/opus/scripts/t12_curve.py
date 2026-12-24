from load import *
y10=S('S131');y30=S('S132');y1=S('S127');y3=S('S128');a=S('S133')
sl=((y30-y10)*100).dropna()
print('30-10 月末'); print(sl.resample('ME').last()['2023-06':].round(1).to_string())
print('10-1 月末'); print((((y10-y1)*100).resample('ME').last()['2023-12':]).round(1).to_string())
