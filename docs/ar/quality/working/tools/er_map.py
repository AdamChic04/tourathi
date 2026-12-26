"""Could the camera recognise this monument by itself? Grows a recognition map from ONE solved photo, the way the Treasury map was made:
features of a solved photo are dropped onto the measured surface of the model; every other photo is then tried with the app's own rules
(32 agreeing points, 35 % of the candidates, spread, upright); a located photo adds its own features; repeated until nothing new is found.
Only the photos already on disk in sm/big are used.  python -X utf8 er_map.py -> cache/map.json"""
import glob,json,os,pickle,re,sys,time
import numpy as np,cv2
from er_render import *
S=os.path.abspath(HERE+'/../..'); cv2.setNumThreads(3); cv2.setRNGSeed(1)
F=json.load(open(S+'/sm/found.json',encoding='utf8')); sift=cv2.SIFT_create(4000,3,.012)
PH={}
def load(id,i):
    im=cv2.imread(PH.get((id,i),f'{S}/sm/big/{id}_{i}.jpg'),0); s=960/max(im.shape); im=cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_AREA); k,d=sift.detectAndCompute(im,None); return im.shape,np.float32([p.pt for p in k]).reshape(-1,2),d
def lift(m,shape,u,d,V):
    """Feature -> point on the measured surface seen at that pixel; edges of depth are left out."""
    f,Vm=V; h,w=shape; D,who=raster(m[0],m[1],Vm,f/2,w/4,h/4,w//2,h//2); x=(u[:,0]/2).astype(int).clip(2,w//2-3); y=(u[:,1]/2).astype(int).clip(2,h//2-3); z=D[y,x]; ring=np.stack([D[y+a,x+b] for a in(-2,0,2) for b in(-2,0,2)]); ok=np.isfinite(ring).all(0); ok&=np.where(ok,np.ptp(np.where(np.isfinite(ring),ring,0),0),9)<.03*np.where(np.isfinite(z),z,0)+.3
    C=np.c_[(u[:,0]-w/2)/f*z,-(u[:,1]-h/2)/f*z,-z][ok]; return ((C-Vm[:3,3])@Vm[:3,:3]).astype(np.float32),d[ok]
def locate(X,D,shape,u,d,fs):
    if len(X)<30 or d is None or len(d)<30: return None
    m=cv2.FlannBasedMatcher(dict(algorithm=1,trees=5),dict(checks=80)); g=sorted([a[0] for a in m.knnMatch(d,D,k=2) if len(a)==2 and a[0].distance<.78*a[1].distance],key=lambda q:q.distance); seen=set(); g=[a for a in g if not(a.trainIdx in seen or seen.add(a.trainIdx))]
    if len(g)<20: return dict(n=0,m=len(g))
    A=X[[a.trainIdx for a in g]]; U=u[[a.queryIdx for a in g]]; h,w=shape; best=dict(n=0,m=len(g))
    for f in fs:
        K=np.array([[f*960,0,w/2],[0,f*960,h/2],[0,0,1.]])
        try: ok,r,t,i=cv2.solvePnPRansac(A,U,K,None,iterationsCount=600,reprojectionError=6,confidence=.995,flags=cv2.SOLVEPNP_SQPNP)
        except cv2.error: continue
        if not ok or i is None or len(i)<=best['n']: continue
        i=i[:,0]; r,t=cv2.solvePnPRefineLM(A[i],U[i],K,None,r,t); R=cv2.Rodrigues(r)[0]; e=np.linalg.norm(cv2.projectPoints(A[i],r,t,K,None)[0][:,0]-U[i],axis=1); sp=np.ptp(U[i],0); V=np.eye(4); V[:3,:3]=np.diag([1,-1,-1])@R; V[:3,3]=np.diag([1,-1,-1])@t[:,0]; roll=np.degrees(np.arctan2(R[0,1],-R[1,1]))
        best=dict(n=len(i),m=len(g),f=f*960,V=V,err=float(np.median(e)),cam=(-R.T@t)[:,0].round(1).tolist(),spread=(sp/[w,h]).round(2).tolist(),roll=float(roll),down=float(np.degrees(np.arcsin(np.clip(R[2,1],-1,1)))))
    return best
def good(b,m,share=.35): return bool(b) and b['n']>=32 and b['n']>=share*b['m'] and b['spread'][0]>.12 and b['spread'][1]>.1 and abs(b['roll'])<9 and b['err']<3.7
if __name__=='__main__':
    out=json.load(open(HERE+'/cache/map.json')) if os.path.exists(HERE+'/cache/map.json') else {}
    for g in sorted(glob.glob(S+'/sm/poses/*.json')):
        if 'texts' in g: continue
        j=json.load(open(g,encoding='utf8')); id=j['id']
        if id in out: continue
        idx=sorted(int(re.search(r'_(\d+)\.jpg$',p).group(1)) for p in glob.glob(f'{S}/sm/big/{id}_*.jpg') if re.search(r'_(\d+)\.jpg$',p)); i0=j['index'] if isinstance(j.get('index'),int) else -1; by=lambda i:F[id][i]['by'] if id in F and 0<=i<len(F[id]) else '?'
        PH[id,i0]=S+'/sm/'+j['photo']; t=time.time(); m=glb(id); I={i:load(id,i) for i in idx if i!=i0}; I[i0]=load(id,i0); V0=np.array(j['view']).reshape(4,4).T; done={i0:(j['focal']*960/max(1280,j['height']),V0)}; X,D=lift(m,*I[i0],done[i0]); first=len(X); best={}
        for rnd in range(3):
            new=0
            for i in I:
                if i in done: continue
                b=locate(X,D,*I[i],np.geomspace(.6,3.2,9)); best[i]=b
                if good(b,m): done[i]=(b['f'],b['V']); x,d=lift(m,*I[i],done[i]); X=np.concatenate([X,x]); D=np.concatenate([D,d]); new+=1
            if not new: break
        a0=by(i0); r=out[id]=dict(photos=len(I),authors=len({by(i) for i in I}),points=first,located=len(done)-1,other_authors=len({by(i) for i in done if i!=i0 and by(i)!=a0}),detail={i:dict(by=by(i),n=b['n'],m=b['m'],cam=b.get('cam'),roll=round(b.get('roll',0),1),err=round(b.get('err',0),1),ok=i in done) for i,b in best.items() if b})
        print(f"{id:34} photos {r['photos']:2} by {r['authors']:2} | points from the solved photo {first:4} | others located {r['located']:2}, by other photographers {r['other_authors']} | best tries",sorted([(b['n'],b['m']) for b in best.values() if b],reverse=True)[:5],round(time.time()-t),'s',flush=True)
        json.dump(out,open(HERE+'/cache/map.json','w'),indent=1)
