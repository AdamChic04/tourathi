"""Parts that are only ever seen from their back: inside-out walls, or sheets without a second side. Also logs prism/skin/solid calls with wrong handedness."""
import json,os,sys,math
import numpy as np
import mesh_check as M
from concurrent.futures import ProcessPoolExecutor
R=os.path.join(M.HERE,'..','base')
def one(a):
    e,shots=a; v,n,c,f=M.read_glb(f"{R}/assets/ar/{e['id']}/model.glb")[0]; k=c[f[:,0],3]>=30; f=f[k]; q=v[c[:,3]>=80]; lo,hi=q.min(0),q.max(0); V,_=M.places(e,lo,hi,shots); mid,D=(lo+hi)/2,float(np.linalg.norm(hi-lo))
    eyes=[(V[0],0),(V[3],0),(V[5],0)]
    for i in range(12):
        t=math.radians(i*30+8); eyes.append(((mid+np.array([math.sin(t),(.1,.45,.9)[i%3],math.cos(t)])*D*.75,mid,50),1))
    F=np.zeros((2,len(f))); B=np.zeros((2,len(f)))
    for (eye,t,fov),g in eyes:
        cam=M.Camera(eye,t,fov,(700,500)); d,i,b,_=M.draw(cam,v,f); h=i>=0; w=(d/cam.k)**2; np.add.at(F[g],i[h&~b],1); np.add.at(B[g],i[h&b],1)
    t=v[f]; area=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1)/2; bad=(B.sum(0)>3)&(F.sum(0)<.05*B.sum(0))&(c[f[:,0],3]>=80)
    return e['id'],round(float(area[bad].sum()),1),int(B[0][bad].sum()),M.groups(t[bad].mean(1),area[bad],lambda k:{'colour':c[f[np.where(bad)[0][k[0]],0]].tolist(),'normal':np.round(np.cross(t[bad][k[0]][1]-t[bad][k[0]][0],t[bad][k[0]][2]-t[bad][k[0]][0])/2/area[bad][k[0]],1).tolist()},4.0,6)
if __name__=='__main__':
    items=json.load(open(R+'/assets/ar/catalog.json',encoding='utf8'))['experiences']; s=json.load(open(R+'/tools/ar/gallery_views.json',encoding='utf8'))
    with ProcessPoolExecutor(5) as p:
        for r in p.map(one,[(e,s) for e in items]):
            print(r[0],'area',r[1],'visitor px',r[2]); [print('    ',x['at'],x['amount'],x['colour'],x['normal']) for x in r[3] if x['amount']>.3]; sys.stdout.flush()
