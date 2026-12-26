import numpy as np,cv2
from ortho import *
m=M(); G=[p for p in m.R.points3D.values() if p.track.length()>=3 and p.error<1.5]; q=np.array([m.to(p.xyz) for p in G])+[0,9.45,0]; x,y,z=q.T
s=(z<-26.5)&(z>-27.6)&(y>-2)
for a in range(-14,14,2): k=s&(x>=a)&(x<a+2); print('back',a,k.sum(),y[k].max().round(1) if k.any() else '')
s=(abs(x-13)<1.4)&(y>-2)
for a in range(-28,1,3): k=s&(z>=a)&(z<a+3); print('west',a,k.sum(),np.percentile(y[k],97).round(1) if k.sum()>3 else '')
r=70; cv2.imwrite('oS.png',np.vstack([ortho(m,k,(-9,-14.3,.6),(1,0,0),(0,1,0),18,6.2,r) for k in (68,16,56)]))
