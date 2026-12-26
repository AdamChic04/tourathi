import numpy as np
from meas import M
m=M(); G=[p for p in m.R.points3D.values() if p.track.length()>=3 and p.error<1.5]; q=np.array([m.to(p.xyz) for p in G])
def lv(n,s): h=q[s][:,1]; print(n,len(h),np.percentile(h,[2,10,25,50,75,90,98]).round(2) if len(h) else '')
x,y,z=q.T
lv('porch floor',(abs(x)<12)&(z>-8.5)&(z<-1.6)&(y<-7)); lv('upper steps',(abs(x)<12)&(z>-.3)&(z<1.2)&(y<-9)); lv('landing',(abs(x)<14)&(z>1.8)&(z<4.6)&(y<-9)); lv('stair top',(abs(x)<14)&(z>4.8)&(z<5.6)&(y<-9)); lv('stair mid',(abs(x)<14)&(z>7.5)&(z<8.3)); lv('stair foot',(abs(x)<14)&(z>10)&(z<11)); lv('ground front',(abs(x)<20)&(z>13)&(z<30)&(y<-9)); lv('altar',(abs(x)<14)&(z>14)&(z<40)); lv('ground east',(x<-18)&(x>-30)&(z<0)&(z>-25))
s=(abs(x)<14)&(z>.5)&(z<12)&(y<-9)
for a in np.arange(.5,12,.75): lv(f'z {a:.2f}',s&(z>=a)&(z<a+.75))
print('back wall z',np.histogram(z[(abs(x)<13)&(z<-22)&(z>-29)&(y>-9)],bins=np.arange(-29,-21.9,.25)))
