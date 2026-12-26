import numpy as np,sys; sys.path.insert(0,'/c/x'); sys.path.insert(0,'C:/Users/ahmad/StudioProjects/tourathi/tools/ar'); sys.dont_write_bytecode=True
import trimesh, build_amman_hercules as b
from build_great_temple import Mesh
m=Mesh(); b.porch(m,0); b.entablature(m,0); v,n,c,f=(np.concatenate(a) for a in (m.v,m.n,m.c,m.f)); keep=(c[f][:,:,3]==255).all(1); T=trimesh.Trimesh(v,f[keep],process=False)
from scipy.spatial import cKDTree
K=cKDTree(trimesh.sample.sample_surface(T,900000,seed=1)[0]); near=lambda p:K.query(p)[0]
q=np.load('cloud.npz')['G']
for name,(i,r) in dict(A=(1,0),B=(2,0),C=(3,0),D=(4,0),E=(1,1),F=(4,1),G=(4,2)).items():
    x,z=b.COLUMN_X[i],b.ROW_Z[r]; top=b.STANDING[i,r]; p=q[(np.hypot(q[:,0]-x,q[:,2]-z)<1.5)&(q[:,1]>.05)&(q[:,1]<top)]; d=near(p); print(name,len(p),'median',np.median(d).round(3),'90%',np.percentile(d,90).round(3))
p=q[(q[:,0]>2.8)&(q[:,0]<7.1)&(abs(q[:,2])<1.2)&(q[:,1]>13.5)&(q[:,1]<14.6)]; d=near(p); print('beam',len(p),np.median(d).round(3),np.percentile(d,90).round(3))
