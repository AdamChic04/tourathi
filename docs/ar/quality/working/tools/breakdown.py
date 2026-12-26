# what the visitor's pixels with a back face are, and what is never seen, by colour, for one model
import json,sys,numpy as np,collections
from winding import load
i=sys.argv[1]; p,n,c,f=load(i)
d=json.load(open('perf.json'))[i]
g=np.cross(p[f[:,1]]-p[f[:,0]],p[f[:,2]]-p[f[:,0]]); e=np.array(d['views'][int(sys.argv[2])]['eye'][:3]); m=p[f].mean(1); w=((e-m)*g).sum(1)
nn=n[f].sum(1); 
A=np.linalg.norm(g,axis=1)/2
# area seen from behind among triangles whose stored normal faces the eye
s=(w<0)&(((e-m)*nn).sum(1)>0)&(c[f[:,0],3]>=80)
print(i,'triangles whose normal faces the eye but whose winding does not:',s.sum(),'area',A[s].sum())
k=collections.defaultdict(float)
for t in np.nonzero(s)[0]: k[tuple(map(int,c[f[t,0]]))]+=A[t]
print(sorted(k.items(),key=lambda x:-x[1])[:5])
