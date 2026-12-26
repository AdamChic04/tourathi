import json,struct,numpy as np
from scipy.spatial import cKDTree
from cm import CM
b=open('C:/Users/ahmad/StudioProjects/tourathi/assets/ar/mafraq-umm-al-jimal-barracks/model.glb','rb').read(); n=struct.unpack('<I',b[12:16])[0]; J=json.loads(b[20:20+n]); B=b[28+n:]
def acc(i,t,k):
    a=J['accessors'][i]; v=J['bufferViews'][a['bufferView']]; return np.frombuffer(B,t,a['count']*(k if a['type']!='SCALAR' else 1),v['byteOffset']).reshape(-1,k)
p=J['meshes'][0]['primitives'][0]; V=acc(p['attributes']['POSITION'],'<f4',3); C=acc(p['attributes']['COLOR_0'],'u1',4); F=acc(p['indices'],'<u4',3)
F=F[C[F[:,0],3]==255]; a,b_,c=(V[F[:,i]] for i in range(3)); A=np.linalg.norm(np.cross(b_-a,c-a),axis=1)/2; r=np.random.default_rng(1); k=r.choice(len(F),900000,p=A/A.sum()); s,t=np.sqrt(r.random(len(k))),r.random(len(k)); P=a[k]*(1-s)[:,None]+b_[k]*(s*(1-t))[:,None]+c[k]*(s*t)[:,None]; T=cKDTree(P)
M=CM(); Y=np.array([y for y in M.Y.values()])-[0,1.33,0]; w=(Y[:,1]>.6)&(np.abs(Y[:,0])<28.5)&(Y[:,2]<20)&(Y[:,2]>-1.5); d,_=T.query(Y[w]); Z=Y[w]
print('all',w.sum(),np.median(d).round(3),np.percentile(d,90).round(2))
for n,q in {'tower':(Z[:,0]<-23.3)&(Z[:,2]<1),'S part':(Z[:,0]>-23.3)&(Z[:,0]<-13.4)&(Z[:,2]<1),'gate':(Z[:,0]>10)&(Z[:,0]<18)&(Z[:,2]<2),'NE':(Z[:,0]>22)&(Z[:,2]<2),'chapel':(Z[:,2]>2)}.items(): print(n,q.sum(),np.median(d[q]).round(3),'above gate' if n=='gate' else '',np.median(Z[q][:,2]).round(2))
