import numpy as np,json
from winding import load,Q
r=[]
for e in json.loads((Q/'base/assets/ar/catalog.json').read_text(encoding='utf8'))['experiences']:
    p,n,c,f=load(e['id'])
    if n is None: continue
    b=c[f[:,0],3]>=80;f=f[b];g=np.cross(p[f[:,1]]-p[f[:,0]],p[f[:,2]]-p[f[:,0]]);A=np.linalg.norm(g,axis=1);u=np.abs(g)/np.maximum(A,1e-12)[:,None];w=u**4;w/=np.maximum(w.sum(1,keepdims=True),1e-12);r.append([(A*(w.max(1)>.9)).sum()/A.sum(),(A*((w>.1).sum(1)>=3)).sum()/A.sum()])
r=np.array(r);print('area where one axis has >90% weight (|n|^4): mean',r[:,0].mean(),'min',r[:,0].min(),'three axes needed: mean',r[:,1].mean(),'max',r[:,1].max())
