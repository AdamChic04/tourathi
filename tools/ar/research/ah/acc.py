from var import *; import glob
import var, fz
if __name__=='__main__':
    t=time.time(); start(); V=pickle.load(open('votes.pkl','rb')); refs=group(V,[-150,-60,-28,0,35,100,210],6000,2); pickle.dump(refs,open('refs.pkl','wb')); print('landmarks',sum(len(x) for x,_ in refs))
    L=var.L
    C=pickle.load(open('allcams.pkl','rb')); meta={m['k']:m['author'] for m in json.load(open('meta.json',encoding='utf8'))}; au=sorted({meta[k] for k in L}); res=[]
    for g in range(4):
        names=set(au[g::4]); out=[k for k in L if meta[k] in names]; pickle.dump({k:v for k,v in L.items() if k not in out},open('lift_g.pkl','wb'))
        with Pool(5,start,('lift_g.pkl',)) as Q: keepV={k:(v,X) for k,v,X in Q.map(votes,[(k,) for k in L if k not in out],chunksize=3)}
        rf=group(keepV,[-150,-60,-28,0,35,100,210],6000,2); q=test(rf,[(f'ph/{k:03d}.jpg',960,[C[k]['f']/max(C[k]['w'],C[k]['h'])]) for k in out],5)
        res+=[(k,x and float(np.linalg.norm(x['cam']-C[k]['c'])),float(np.linalg.norm(C[k]['c']-[0,4,-3])),x and x['n'],round(float(az(k)))) for k,x in zip(out,q)]
    ok=[x for x in res if x[1] is not None]; e=np.array([x[1] for x in ok]); d=np.array([x[2] for x in ok]); print('left-out photographers: found',len(ok),'of',len(res),'error median',np.median(e).round(2),'90%',np.percentile(e,90).round(2),'max',e.max().round(2),'as share of distance median',np.median(e/d).round(4),round(time.time()-t),'s')
    for lo,hi in ((-60,-28),(-28,0),(0,35),(35,100),(100,210)): s=[x for x in res if lo<=(x[4]+150)%360-150<hi]; print(lo,hi,sum(x[1] is not None for x in s),'of',len(s))
    print('worst',sorted([(round(x[1],2),x[0],round(x[2]),x[3]) for x in ok])[-6:]); near=[x for x in res if x[2]<35]; print('within 35 m',sum(x[1] is not None for x in near),'of',len(near),'median error',np.median([x[1] for x in near if x[1] is not None]).round(2))
