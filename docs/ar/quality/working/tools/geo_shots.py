"""Round 1 pictures for the geometry inspector: visitor, close from the visitor's side, two three-quarter views."""
import json,os,subprocess,sys
import numpy as np
import mesh_check as M
Q=os.path.dirname(M.HERE); root=Q+'/base'
items=json.load(open(root+'/assets/ar/catalog.json',encoding='utf8'))['experiences']; shots=json.load(open(root+'/tools/ar/gallery_views.json',encoding='utf8'))
s=lambda a,b: ','.join(f'{x:.2f}' for x in a)+'>'+','.join(f'{x:.2f}' for x in b)
for e in items:
    n=e['id']; out=f'{Q}/shots/geometry_{n}.png'
    if os.path.exists(out) or (sys.argv[1:] and n not in sys.argv[1:]): continue
    v,_,c,_=M.read_glb(f'{root}/assets/ar/{n}/model.glb')[0]; q=v[c[:,3]>=80]; lo,hi=q.min(0),q.max(0); V,_=M.places(e,lo,hi,shots); eye,t,fov=V[0]
    mid,R=(lo+hi)/2,float(np.linalg.norm(hi-lo)); near=eye+(V[3][0]-eye); up=t+np.array([0,.06*(hi[1]-lo[1]),0])
    a=mid+np.array([-.45,.22,.62])*R; b=mid+np.array([.62,.45,-.45])*R
    subprocess.run([sys.executable,'-X','utf8',Q+'/shot.py','base',n,out,s(eye,t),s(near,up),s(a,mid),s(b,mid)]); print(n,flush=True)
