import cv2
from ortho import *; m=M(); r=90
# front of the east and west piers, and the frieze
a=[grid(ortho(m,k,(x,-11,z),(1,0,0),(0,1,0),2.6,19.5,r),x,-11,19.5,r) for k,x,z in ((68,-14.4,0),(78,-14.4,0),(80,-14.4,0),(80,11.9,.03),(42,11.9,.03),(68,11.9,.03))]
cv2.imwrite('oP.png',np.hstack(a))
r=150; cv2.imwrite('oF.png',ortho(m,88,(-13.95,3.0,-15.2),(0,0,1),(0,1,0),7.4,6.4,r))
r=60; b=[grid(ortho(m,k,(-15,-14.5,-.2),(1,0,0),(0,1,0),30,9.5,r),-15,-14.5,9.5,r) for k in (68,16)]; cv2.imwrite('oC.png',np.vstack(b))
