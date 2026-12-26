from lm import cams
import numpy as np,json
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Q
C=cams(); meta={m['k']:m for m in json.load(open('meta.json',encoding='utf8'))}
G=np.array([[x,y,z] for x in np.linspace(-11,11,12) for y in np.linspace(-2,11,8) for z in (0,-4,10)])
for k in (17,23,29,30,51,62,61,0,28):
    c=C[k]; s=1280/c['w']; p=(G-c['c'])@c['R'].T; n=p[:,:2]/p[:,2:]; r2=(n**2).sum(1); q=(n*(1+c['r']*r2)[:,None]*c['f']+[c['cx'],c['cy']])*s; H=c['h']*s
    ok=(p[:,2]>1)&(q[:,0]>0)&(q[:,0]<1280)&(q[:,1]>0)&(q[:,1]<H)
    def res(a):
        p=(G[ok]-a[3:6])@Q.from_rotvec(a[:3]).as_matrix().T; return ((p[:,:2]/p[:,2:])*a[6]+[640,H/2]-q[ok]).ravel()
    o=least_squares(res,np.r_[Q.from_matrix(c['R']).as_rotvec(),c['c'],c['f']*s],x_scale=[.01]*3+[1]*3+[100]); e=np.hypot(*o.x[:0].reshape(2,0)) if 0 else np.linalg.norm(o.fun.reshape(-1,2),axis=1)
    m=meta[k]; print(k,'pinhole error px mean %.2f max %.2f'%(e.mean(),e.max()),'H',round(H),'r',round(c['r'],3),'pos',o.x[3:6].round(2),'f',round(o.x[6]),m['lic'],m['author'][:30],m['exif'].get('DateTimeOriginal'),m['title'][:70])
    json.dump(dict(cam=o.x[3:6].tolist(),R=Q.from_rotvec(o.x[:3]).as_matrix().tolist(),f=o.x[6],H=H),open(f'cam{k}.json','w'))
