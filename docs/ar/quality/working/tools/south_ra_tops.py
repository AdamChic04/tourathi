import numpy as np
from scipy.optimize import least_squares
from south_ra_cam import Q,proj
from south_proj import load
f,p=load('madaba-umm-ar-rasas-st-stephen')
D=lambda x,y,z:proj(Q,[[x,y,z]])[0]; C=lambda x,y,z:np.array([1.5*v for v in f(z,y,11.5-x)[:2]])
def on(P,uv,z,g=(10,1.5)):
    r=least_squares(lambda q:P(q[0],q[1],z)-np.array(uv),g); return tuple(r.x.round(2)),round(float(np.sqrt(2*r.cost)),1)
print('NORTH, photo C, far top edge z -6.45 | near edge -5.7')
for a,b in ((0,345),(60,400),(180,415),(250,440),(320,455),(430,460),(700,360),(780,320),(950,310)):
    uv=(a/2.6,200+b/2.6); print((a,b),on(C,uv,-6.45),on(C,uv,-5.7))
print('SOUTH, photo D, far top edge z 6.7 | near 5.85')
for uv in ((896,444),(950,462),(992,483),(1096,537),(1124,517),(1164,523),(1203,537),(1239,555),(1264,566),(1335,584),(1396,601),(1417,616)): print(uv,on(D,uv,6.7),on(D,uv,5.85))
print('SOUTH photo C (crop 2.2, off 1200,280)')
for a,b in ((640,430),(720,405),(830,400),(960,430),(1040,470),(1440,970),(1500,945)): 
    uv=(1200+a/2.2,280+b/2.2); print((a,b),on(C,uv,6.7),on(C,uv,5.85))
