import numpy as np,cv2
F=np.load('fr2.npz'); A=F['A']; k=float(F['k'])/float(F['s']); off=np.array([float(F['x0']),0,float(F['anta'])]); np.savez('frame.npz',A=A,o=F['c']+A.T@off*float(F['s']),k=k)
from ortho import *; m=M()
print({k:m.cam(k).round(1).tolist() for k in (4,16,42,46,68,80,88,76,72,2,61,90,93,31)})
# east wall: u runs from front (z=0) to the back, seen from outside
r=44
for ph in (88,): cv2.imwrite('oE.png',grid(ortho(m,ph,(-13.95,-11,-31),(0,0,1),(0,1,0),32,22,r),-31,-11,22,r))
r=40
a=ortho(m,80,(-15.5,-11,-9.55),(1,0,0),(0,1,0),31,22,r); cv2.imwrite('oD.png',grid(a,-15.5,-11,22,r))
