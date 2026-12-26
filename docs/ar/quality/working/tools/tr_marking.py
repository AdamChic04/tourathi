"""Port of Registration.solve (batched over runs and the 36 start headings) and what happens when marking goes wrong, for every marked monument.
python -X utf8 tr_marking.py  -> cache/marking.json"""
import json,os,sys,time
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); CAT=[m for m in json.load(open(HERE+'/../base/assets/ar/catalog.json',encoding='utf8'))['experiences'] if m['tracking']=='guided_columns']
wrap=lambda a:(a+np.pi)%(2*np.pi)-np.pi; NOISE=np.radians(.2)
def marks(m): return np.array([[l['x'],l['y'],l['z']] for l in m['calibration']['landmarks']],float)
def solve(L,k,ox,oz,b):
    """L marks, k mark of each sighting (S,), eye and bearing (R,S). Returns dict of arrays over R, as Registration.solve does."""
    R,S=b.shape; mx,mz=L[k,0],L[k,2]; dx,dz=np.sin(b),-np.cos(b); yaw=np.radians(np.arange(-180,180,10.))[None,:,None]
    qx=np.cos(yaw)*mx+np.sin(yaw)*mz-ox[:,None]; qz=-np.sin(yaw)*mx+np.cos(yaw)*mz-oz[:,None]; dx1,dz1=dx[:,None],dz[:,None]; rhs=-(dz1*qx-dx1*qz)
    aa,ab,bb=(dz1**2).sum(2),-(dz1*dx1).sum(2),(dx1**2).sum(2); ra,rb=(dz1*rhs).sum(2),-(dx1*rhs).sum(2); det=aa*bb-ab*ab
    p=np.stack([np.broadcast_to(yaw[:,:,0],(R,36)),(bb*ra-ab*rb)/det,(aa*rb-ab*ra)/det],-1).copy(); ox1,oz1,b1=ox[:,None],oz[:,None],b[:,None]
    def res(p,jac=True):
        c,n=np.cos(p[...,:1]),np.sin(p[...,:1]); qx=c*mx+n*mz+p[...,1:2]-ox1; qz=-n*mx+c*mz+p[...,2:3]-oz1; r=wrap(np.arctan2(qx,-qz)-b1)
        if not jac: return r
        r2=np.maximum(qx*qx+qz*qz,1e-6); ax,az=-qz/r2,qx/r2; return r,np.stack([ax*(-n*mx+c*mz)+az*(-c*mx-n*mz),ax,az],-1)
    cost=np.sqrt((res(p,False)**2).mean(2)); damp=np.full(cost.shape,1e-3)
    for _ in range(40):
        r,J=res(p); H=np.einsum('...sa,...sb->...ab',J,J); g=-np.einsum('...sa,...s->...a',J,r); i=np.arange(3); H[...,i,i]=H[...,i,i]*(1+damp[...,None])+1e-15; st=np.linalg.solve(H,g[...,None])[...,0]; q=p+st; q[...,0]=wrap(q[...,0]); c=np.sqrt((res(q,False)**2).mean(2)); good=c<=cost; p=np.where(good[...,None],q,p); cost=np.where(good,c,cost); damp=np.where(good,np.maximum(damp/5,1e-9),damp*8)
    c,n=np.cos(p[...,:1]),np.sin(p[...,:1]); qx=c*mx+n*mz+p[...,1:2]-ox1; qz=-n*mx+c*mz+p[...,2:3]-oz1; front=n*(ox1-p[...,1:2])+c*(oz1-p[...,2:3])-L[:,2].mean(); reach=np.hypot(qx,qz)
    ok=((qx*dx1+qz*dz1>0)&(front>1)&(reach>=1)&(reach<=200)).all(2); cost=np.where(ok,cost,np.inf); j=np.argmin(cost,1); r=np.arange(R); best=p[r,j]; err=cost[r,j]
    rival=np.where((np.abs(wrap(p[...,0]-best[:,None,0]))>np.radians(8))|(np.hypot(p[...,1]-best[:,None,1],p[...,2]-best[:,None,2])>1.5),cost,np.inf).min(1); amb=rival<np.maximum(1.5*err,1.2*NOISE)
    _,J=res(best[:,None]); J=J[:,0]; C=np.linalg.inv(np.einsum('rsa,rsb->rab',J,J)+1e-18*np.eye(3)); sd=np.maximum(NOISE,err); yaw_sd=np.degrees(sd*np.sqrt(C[:,0,0])); pos_sd=sd*np.sqrt(C[:,1,1]+C[:,2,2])
    def spread(x,z): c,n=np.cos(best[:,0]),np.sin(best[:,0]); a=-n*x+c*z; e=-c*x-n*z; return np.sqrt(np.maximum(0,a*a*C[:,0,0]+2*a*C[:,0,1]+C[:,1,1])+np.maximum(0,e*e*C[:,0,0]+2*e*C[:,0,2]+C[:,2,2]))
    within=1.9*sd*np.max([spread(*l) for l in L[:,[0,2]]],0); rms=np.degrees(err); found=np.isfinite(err); fit=np.where(~found|amb|(rms>.8)|(yaw_sd>4)|(pos_sd>.8),0,np.where((yaw_sd>1.5)|(pos_sd>.3),1,2))
    return dict(p=best,rms=rms,fit=fit,rejected=~found|(rms>.8),within=within,pos_sd=pos_sd,yaw_sd=yaw_sd,spread=lambda x,z:sd*spread(x,z))
def place(m,near,runs,rng,two=True,wrong=None,same=True,sd=.2,scale=0.,swap=None):
    """Truth: identity. wrong=(mark, metres sideways): aimed at something else next to that mark. same: the same mistake from both places. scale: ARCore length error between the two places."""
    L=marks(m); v=m['viewing']; d=v['minMetres'] if near else v['minMetres']+.35*(v['maxMetres']-v['minMetres']); front=L[:,2].max()+d; mid=(L[:,0].max()+L[:,0].min())/2; steps=.7*(3 if v['maxMetres']<=10 else 5 if v['maxMetres']<=25 else 8)
    spots=[(mid+steps/2,front),(mid-steps/2,front)] if two else [(mid,front)]; k=[];ox=[];oz=[];B=[]
    for s,(x,z) in enumerate(spots):
        for i in range(len(L)):
            t=L[swap[i] if swap and (same or s==0) else i]; tx,tz=t[0],t[2]
            if wrong and wrong[0]==i and (same or s==0): r=np.hypot(tx-x,tz-z); tx,tz=tx+wrong[1]*-(tz-z)/r,tz+wrong[1]*(tx-x)/r
            k.append(i); ox.append(x*(1+scale) if s else x+0); oz.append(z); B.append(np.arctan2(tx-x,-(tz-z)))
    if scale and two: ox=[spots[0][0]]*len(L)+[spots[0][0]+(spots[1][0]-spots[0][0])*(1+scale)]*len(L)
    S=len(k); o=solve(L,np.array(k),np.tile(ox,(runs,1)),np.tile(oz,(runs,1)),np.array(B)+rng.normal(size=(runs,S))*np.radians(sd)); p=o['p']; c,n=np.cos(p[:,:1]),np.sin(p[:,:1]); o['off']=np.hypot(c*L[:,0]+n*L[:,2]+p[:,1:2]-L[:,0],-n*L[:,0]+c*L[:,2]+p[:,2:3]-L[:,2]).max(1); return o
def one(m):
    rng=np.random.default_rng(5); L=marks(m); a={}; id=m['id']
    o=place(m,False,200,rng); a['base']=dict(shown=float((o['fit']>0).mean()),p50=float(np.median(o['off'])),p90=float(np.percentile(o['off'],90)))
    # one mark aimed at a neighbouring stone, 0.25 to 2 m beside the right one
    for w in(.25,.5,1.,2.):
        r=[place(m,False,60,rng,wrong=(i,s*w),same=True) for i in range(4) for s in(-1,1)]; sh=np.concatenate([(x['fit']>0)&~x['rejected'] for x in r]); off=np.concatenate([x['off'] for x in r]); wi=np.concatenate([x['within'] for x in r]); a[f'both{w}']=dict(shown=float(sh.mean()),off=float(np.median(off[sh])) if sh.any() else None,lies=float((sh&(off>2*wi)).mean()))
        r=[place(m,False,60,rng,wrong=(i,s*w),same=False) for i in range(4) for s in(-1,1)]; sh=np.concatenate([(x['fit']>0)&~x['rejected'] for x in r]); off=np.concatenate([x['off'] for x in r]); a[f'once{w}']=dict(shown=float(sh.mean()),off=float(np.median(off[sh])) if sh.any() else None)
    sw=[tuple(int(j) for j in x) for x in([1,0,2,3],[0,2,1,3],[0,1,3,2],[3,2,1,0],[1,2,3,0])]; r=[place(m,False,40,rng,swap=x) for x in sw]; a['swap']=[float(((x['fit']>0)&~x['rejected']).mean()) for x in r]
    for e in(.03,.06): o=place(m,False,200,rng,scale=e); a[f'scale{e}']=dict(p50=float(np.median(o['off'])),p90=float(np.percentile(o['off'],90)),true=float((o['off']<=o['within']).mean()))
    for s in(.4,): o=place(m,False,200,rng,sd=s); a['sd0.4']=dict(p90=float(np.percentile(o['off'],90)),true=float((o['off']<=o['within']).mean()),shown=float(((o['fit']>0)&~o['rejected']).mean()))
    o=place(m,False,200,rng); an=m['calibration'].get('anchors') or L.tolist(); pv=np.mean(an,0); a['sd_origin']=float(np.median(o['pos_sd'])); a['sd_pivot']=float(np.median(o['spread'](pv[0],pv[2]))); a['good']=float((o['fit']==2).mean()); a['fair']=float((o['fit']==1).mean())
    f=lambda x:'%.0f%%/%s'%(100*x['shown'],'-' if x['off'] is None else '%.2f'%x['off']); print(f"{id[:32]:32} ok {a['base']['p50']:.2f}/{a['base']['p90']:.2f} same mistake .25:{f(a['both0.25'])} .5:{f(a['both0.5'])} 1:{f(a['both1.0'])} 2:{f(a['both2.0'])} | once .5:{f(a['once0.5'])} 1:{f(a['once1.0'])} | swaps {a['swap']} | scale3% p90 {a['scale0.03']['p90']:.2f} true {a['scale0.03']['true']:.2f} 6% {a['scale0.06']['p90']:.2f} {a['scale0.06']['true']:.2f} | aim.4 true {a['sd0.4']['true']:.2f} | sd origin {a['sd_origin']:.2f} pivot {a['sd_pivot']:.2f}",flush=True)
    return id,a
if __name__=='__main__':
    from multiprocessing import Pool
    t=time.time()
    with Pool(7) as P: out=dict(P.imap(one,CAT))
    json.dump(out,open(HERE+'/cache/marking.json','w'),indent=1); print(round(time.time()-t),'s')
