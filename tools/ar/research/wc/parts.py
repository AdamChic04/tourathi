import json,struct,numpy as np
R='C:/Users/ahmad/StudioProjects/tourathi/assets/ar/'; m=[e for e in json.load(open(R+'catalog.json',encoding='utf8'))['experiences'] if e['id'].endswith('west-church')][0]
b=open(R+m['id']+'/model.glb','rb').read(); n=struct.unpack('<I',b[12:16])[0]; d=json.loads(b[20:20+n]); B=b[28+n:]
a=d['meshes'][0]['primitives'][0]['attributes']
def get(k,t,c):
    A=d['accessors'][a[k]]; v=d['bufferViews'][A['bufferView']]; o=v['byteOffset']; return np.frombuffer(B[o:o+v['byteLength']],t).reshape(-1,c)
P=get('POSITION','<f4',3); C=get('COLOR_0','u1',4); left=C[:,3]>=80; own={}
for q in m['parts']:
    x=abs(P[:,0]); h=(P[:,1]>=q['low'])&(P[:,1]<=q['high'])&(x>=q.get('inner',0))&(x<=q.get('outer',1e3))&(P[:,2]>=q.get('back',-1e3))&(P[:,2]<=q.get('front',1e3))&(P[:,0]*q.get('side',0)>=0)&left
    own[q['name']['en']]=own.get(q['name']['en'],0)+int(h.sum()); left&=~h
print(own); print(left.sum()); print(np.unique(np.round(P[left],1),axis=0)[:60])
