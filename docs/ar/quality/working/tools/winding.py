import json,struct,sys,collections,numpy as np
from pathlib import Path
Q=Path(__file__).resolve().parents[1]
def load(i,l=0):
    b=(Q/f'base/assets/ar/{i}/model.glb').read_bytes();n=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+n]);bl=b[28+n:];P=j['meshes'][l]['primitives'][0]
    def rd(k,t,c):
        x=j['accessors'][k];v=j['bufferViews'][x['bufferView']];w=np.dtype(t).itemsize*c;s=v.get('byteStride',w);return np.lib.stride_tricks.as_strided(np.frombuffer(bl,'u1',s*(x['count']-1)+w,v.get('byteOffset',0)),(x['count'],w),(s,1)).copy().view(t).reshape(-1,c)
    a=P['attributes'];return rd(a['POSITION'],'<f4',3).astype(float),rd(a['NORMAL'],'i1',3).astype(float) if 'NORMAL' in a else None,rd(a['COLOR_0'],'u1',4) if 'COLOR_0' in a else None,rd(P['indices'],'<u4',1).reshape(-1,3)
if __name__=='__main__':
  for e in json.loads((Q/'base/assets/ar/catalog.json').read_text(encoding='utf8'))['experiences']:
    p,n,c,f=load(e['id'])
    if n is None: continue
    g=np.cross(p[f[:,1]]-p[f[:,0]],p[f[:,2]]-p[f[:,0]]);A=np.linalg.norm(g,axis=1)/2;m=n[f].sum(1);d=(g*m).sum(1);bad=(d<0)&(A>1e-7);b=c[f[:,0],3]>=80
    bad&=b
    k=collections.Counter(tuple(int(t) for t in c[f[t0,0]]) for t0 in np.nonzero(bad)[0])
    if bad.sum(): print(e['id'],bad.sum(),f'{bad.sum()/b.sum():.3f} of triangles, area {A[bad].sum():.1f} m2 of {A[b].sum():.0f}',k.most_common(3))
