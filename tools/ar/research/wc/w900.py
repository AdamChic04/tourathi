import numpy as np,cv2
from scipy.optimize import least_squares
from cams import cam,proj,SZ
W=-12.81; T=-17.5
# px, x, z, y (None: unknown shared height by name)
O=[((1727,195),W,0,8.66),((1727,330),W,0,None),((150,812),W,-12.61,'m'),((1500,820),W,None,'m'),((152,452),W,-12.61,'st'),((1755,350),T,-.67,'tw'),((2394,345),T,3.49,'tw'),((742,None),T,-7.63,None),((1125,462),W,-4.84,'sill'),((1257,462),W,-3.79,'sill'),((1190,270),W,-4.31,'win'),((1207,968),W,-4.31,'door'),((700,505),W,None,'c'),((1700,508),W,None,'c')]
N=['m','st','tw','sill','win','door','c']
def f(p,full=False):
    c=np.r_[p[:7],p[7:9],0]; h=dict(zip(N,p[9:16])); r=[]
    for i,((u,v),x,z,y) in enumerate(O):
        yy=h[y] if isinstance(y,str) else y if y else p[16+i]; zz=z if z is not None else p[16+len(O)+i]
        q=proj(c,[[x,yy,zz]],900)[0]; r+=[(q[0]-u)/2,0 if v is None else (q[1]-v)/2]
    C=-cv2.Rodrigues(c[:3])[0].T@c[3:6]
    return np.r_[r,(C[1]-2.5)/1,p[7]/60,p[8]/60,(c[6]-np.log(3300))/.6]
b=None
for d in (25,32,40):
    p=np.r_[cam((T-d,2.5,-3),(W,5,-4),900)[:9],4,6.7,6.4,6.6,8.1,2.6,6.3,np.full(len(O),5.),np.full(len(O),-3.)]
    r=least_squares(f,p,x_scale=np.r_[np.full(3,.05),np.full(3,1),.1,20,20,np.full(7+2*len(O),.3)],max_nfev=400)
    if b is None or r.cost<b.cost: b=r
p=b.x; print(round(b.cost,2),'cam',(-cv2.Rodrigues(p[:3])[0].T@p[3:6]).round(1),'f',np.exp(p[6]).round(),dict(zip(N,p[9:16].round(2)))); print(np.round(b.fun[:2*len(O)]*2,1))
