from fz import *
from lm import cams
if __name__=='__main__':
    t=time.time(); L=pickle.load(open('lift.pkl','rb')); meta={m['k']:m for m in json.load(open('meta.json',encoding='utf8'))}; C=cams()
    au=sorted({meta[k]['author'] for k in C}); G=[[a for i,a in enumerate(au) if i%5==g] for g in range(5)]; res=[]
    for g in G:
        out=[k for k in C if meta[k]['author'] in g]; refs=fuse({k:v for k,v in L.items() if k not in out})
        r=test(refs,[(f'ph/{k:03d}.jpg',960,[C[k]['f']/max(C[k]['w'],C[k]['h'])]) for k in out],6)
        for k,x in zip(out,r): res.append((k,x and np.linalg.norm(x['cam']-C[k]['c']),np.linalg.norm(C[k]['c']-[0,4,0]),float(np.degrees(np.arctan2(C[k]['c'][0],C[k]['c'][2]))),x and x['n']))
    ok=[r for r in res if r[1] is not None]; e=np.array([r[1] for r in ok]); d=np.array([r[2] for r in ok])
    print('held-out photographers: found',len(ok),'of',len(res),'position error median',e.mean() and np.median(e).round(3),'90%',np.percentile(e,90).round(2),'max',e.max().round(2),'relative median',np.median(e/d).round(4))
    print('missed',[(r[0],round(r[2]),round(r[3])) for r in res if r[1] is None]); print('worst',sorted([(round(r[1],2),r[0],round(r[2]),r[4]) for r in ok])[-6:]); print('range found',d.min().round(1),d.max().round(1),'angles',min(r[3] for r in ok),max(r[3] for r in ok),round(time.time()-t),'s')
