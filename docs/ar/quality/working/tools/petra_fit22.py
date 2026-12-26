import sys; sys.path.insert(0,'C:/Users/ahmad/AppData/Local/Temp/claude/s/178361782638/scratchpad/sm')
import numpy as np
from fit import fit
H=834
P={(8.56,2.33,0):(364,410),(3.53,2.33,0):(497,421),(-3.53,2.33,0):(686,422),(-8.56,2.33,0):(819,423),
   (8.56,0,0):(364,464),(3.53,0,0):(497,471),(-3.53,0,0):(687,478),
   (3.6,2.6,-8.8):(462,464),(-3.6,2.6,-8.8):(668,473)}
k=list(P)
r=fit(k,[P[i] for i in k],H); print(r['camera'],r['focal'],r['err'])
from fit import project
pr=lambda p: project(r['view'],r['focal'],H,[p])[0][0]
for n,p in {'rear4.9':(4.905,6,-37.4),'rear1.6':(1.635,6,-37.4),'rear-1.6':(-1.635,6,-37.4),'rear-4.9':(-4.905,6,-37.4),'heartW':(8.8,8.45,-37.4),'heartE':(-8.8,6.86,-37.4),'antaE top front':(-8.75,2.12,-7.74),'antaW':(8.75,3.52,-7.74),'side-1':(-8.8,3,-15.7),'Ewall SW':(-12.4,4.4,-41),'Wwall':(12.4,3.4,-25)}.items(): print(n,np.round(pr(p),0))
