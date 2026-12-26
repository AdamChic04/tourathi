import numpy as np,json,struct
from scipy.spatial import cKDTree
from meas import M
b=open('C:/Users/ahmad/StudioProjects/tourathi/assets/ar/petra-qasr-al-bint/model.glb','rb').read(); n=struct.unpack('<I',b[12:16])[0]; d=json.loads(b[20:20+n]); B=b[28+n:]
def acc(i,t,w):
    a=d['accessors'][i]; v=d['bufferViews'][a['bufferView']]; o=v['byteOffset']; return np.frombuffer(B[o:o+v['byteLength']],t).reshape(-1,w)
p=d['meshes'][0]['primitives'][0]; V=acc(p['attributes']['POSITION'],'<f4',3); C=acc(p['attributes']['COLOR_0'],'u1',4); F=acc(p['indices'],'<u4',3); F=F[C[F[:,0],3]==255]; T=V[F]
ar=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)/2; r=np.random.default_rng(0); N=np.maximum(1,np.ceil(ar/.0012).astype(int)); N=np.minimum(N,20000); k=np.repeat(np.arange(len(T)),N); u,v=r.random((2,len(k))); f=u+v>1; u[f],v[f]=1-u[f],1-v[f]; P=T[k,0]+(T[k,1]-T[k,0])*u[:,None]+(T[k,2]-T[k,0])*v[:,None]; print('samples',len(P)); K=cKDTree(P)
m=M(); q=np.array([m.to(x.xyz) for x in m.R.points3D.values() if x.track.length()>=4 and x.error<1.2])+[0,9.45,0]; x,y,z=q.T
def s(nm,w): e=K.query(q[w])[0]; print(nm,w.sum(),'median',np.median(e).round(3),'90%',np.percentile(e,90).round(3))
s('door wall',(abs(z+9.55)<.6)&(abs(x)<12.3)&(y>1)&(y<15)); s('east wall',(abs(x+13.95)<.6)&(z<-2)&(z>-27)&(y>1)&(y<12)); s('piers',(abs(z)<.5)&(abs(abs(x)-13.15)<.8)&(y>-.4)&(y<11.5)); s('frieze',(x<-13.5)&(x>-15.3)&(y>14.9)&(y<17.6)&(((z>-14)&(z<-9))|((z>-22)&(z<-17.5))))
for X,t in zip((-8.57,-3.55,3.2,8.25),(1.5,2.1,.85,3.35)): s(f'stump {X}',(abs(x-X)<1.1)&(abs(z+.85)<1.1)&(y>.1)&(y<t))
s('stairs',(abs(x)<14)&(z>5)&(z<10)&(y<-1.5))
