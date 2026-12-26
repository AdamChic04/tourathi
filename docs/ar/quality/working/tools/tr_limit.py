"""Would a stricter agreement limit catch a mark set beside the right stone? Two viewpoints, all marked monuments. Also: which mark is the dangerous one.  -> cache/limit.json"""
from tr_marking import *
if __name__=='__main__':
    H={s:[] for s in(.2,.3,.4)}; W={w:[] for w in(.5,1.)}; per={}
    for m in CAT:
        rng=np.random.default_rng(7); L=marks(m); id=m['id']; nm=[l['name']['en'] for l in m['calibration']['landmarks']]
        for s in H: o=place(m,False,60,rng,sd=s); H[s].append((o['rms'],o['fit']>0,o['off']))
        q={}
        for w in W:
            for i in range(4):
                r=[place(m,False,30,rng,wrong=(i,s*w)) for s in(-1,1)]; rms=np.concatenate([x['rms'] for x in r]); sh=np.concatenate([x['fit']>0 for x in r]); off=np.concatenate([x['off'] for x in r]); W[w].append((rms,sh,off)); q[f'{w}:{i}']=(round(float(sh.mean()),2),round(float(np.median(off[sh])),2) if sh.any() else None,round(float((sh&(rms<.4)).mean()),2))
        per[id]=dict(names=nm,marks=q); print(id,q,flush=True)
    for T in(.8,.5,.4,.35,.3):
        f=lambda R:'%.0f%%'%(100*np.mean([((r<T)&s).mean() for r,s,_ in R])); print(f'limit {T} deg: honest marking accepted with aim error .2: {f(H[.2])}, .3: {f(H[.3])}, .4: {f(H[.4])} | one mark .5 m off: {f(W[.5])}, 1 m off: {f(W[1.])}')
    json.dump(per,open(HERE+'/cache/limit.json','w'),indent=1)
