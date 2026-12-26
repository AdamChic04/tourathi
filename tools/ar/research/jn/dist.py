import json,struct,sys,numpy as np,trimesh
b=open('assets/ar/jerash-nymphaeum/model.glb','rb').read(); n=struct.unpack('<I',b[12:16])[0]; d=json.loads(b[20:20+n]); base=28+n
def acc(i,t,w):
    a=d['accessors'][i]; v=d['bufferViews'][a['bufferView']]; o=base+v.get('byteOffset',0)+a.get('byteOffset',0); s=v.get('byteStride') or np.dtype(t).itemsize*w
    return np.ndarray((a['count'],w),t,b,o,(s,np.dtype(t).itemsize)).copy()
p=d['meshes'][-1]['primitives'][0]; V=acc(p['attributes']['POSITION'],'<f4',3); F=acc(p['indices'],'<u4',1).reshape(-1,3); C=acc(p['attributes']['COLOR_0'],'u1',4)
F=F[C[F[:,0],3]>150]; m=trimesh.Trimesh(V,F,process=False); X=np.concatenate([np.array(r['xyz']) for r in json.load(open('assets/ar/jerash-nymphaeum/landmarks.json'))['references']])
rng=np.random.default_rng(1); X=X[rng.choice(len(X),1500,False)]; _,q,_=trimesh.proximity.closest_point_naive(m,X[:0]) if False else (0,0,0)
from scipy.spatial import cKDTree
s,_=trimesh.sample.sample_surface(m,600000,seed=1); r=cKDTree(s).query(X)[0]
print('stone points to model surface: median %.3f m, 75%% %.3f, 90%% %.3f'%tuple(np.percentile(r,[50,75,90])))
