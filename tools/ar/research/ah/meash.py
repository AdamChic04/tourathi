import numpy as np
from meas import M
from scipy.optimize import brentq
m=M()
def Y(k,x,z,v): return brentq(lambda y:m.px(k,(x,y,z))[1]-v,-3,12)
def Xx(k,y,z,u): return brentq(lambda x:m.px(k,(x,y,z))[0]-u,-14,14)
# photo 86 (front, 40 widths away)
cb=lambda a:(1136+a[0]/2.09,690+a[1]/2.09); ct=lambda a:(1144+a[0]/2.22,26+a[1]/2.22); db=lambda a:(1386+a[0]/2.11,696+a[1]/2.11); dt=lambda a:(1386+a[0]/2.22,34+a[1]/2.22)
C,D=1.805,5.064
r={}
for n,x,z,v in (('cushion bottom C',C,.75,cb((0,304))[1]),('cushion top C',C,.7,cb((0,254))[1]),('shaft foot C',C,.55,cb((0,172))[1]),('neck C',C,.45,ct((0,455))[1]),('capital top C',C,.6,ct((0,270))[1]),('beam bottom C',C+.3,.45,ct((0,262))[1]),('beam top C',C+.3,.5,ct((0,150))[1]),
 ('cushion bottom D',D,.75,db((0,300))[1]),('cushion top D',D,.7,db((0,250))[1]),('shaft foot D',D,.55,db((0,172))[1]),('neck D',D,.45,dt((0,440))[1]),('capital top D',D,.6,dt((0,268))[1]),('beam bottom D',D-.3,.45,dt((0,265))[1]),('beam top D',D-.3,.5,dt((0,138))[1])):
    r[n]=Y(86,x,z,v); print(n,round(r[n],3))
y0=r['cushion top C']; y=(r['cushion bottom C']+y0)/2
print('cushion width C',Xx(86,y,0.,cb((371,0))[0])-Xx(86,y,0.,cb((87,0))[0]),'plinth',Xx(86,y0+.2,0.,cb((341,0))[0])-Xx(86,y0+.2,0.,cb((130,0))[0]),'shaft at 1.5',Xx(86,1.6,0.,cb((302,0))[0])-Xx(86,1.6,0.,cb((147,0))[0]))
print('cushion width D',Xx(86,y,0.,db((375-0,0))[0])-Xx(86,y,0.,db((57,0))[0]),'plinth D',Xx(86,y0+.2,0.,db((333,0))[0])-Xx(86,y0+.2,0.,db((97,0))[0]))
print('capital abacus',Xx(86,9.2,0,dt((337,0))[0])-Xx(86,9.2,0,dt((98,0))[0]),'neck width',Xx(86,8.2,0,dt((285,0))[0])-Xx(86,8.2,0,dt((140,0))[0]),'beam',Xx(86,9.7,.4,ct((240,0))[0]),Xx(86,9.7,.4,dt((226,0))[0]))
