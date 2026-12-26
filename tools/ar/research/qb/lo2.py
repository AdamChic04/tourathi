import sys
from var import *; import var
E5=[-180,-95,-62,-35,10,180]
def run(edges,cap,need,folds=5):
    var.start(sys.argv[1]); L=var.L; C=pickle.load(open('allcams.pkl','rb')); meta={m['k']:m['author'] for m in json.load(open('meta.json',encoding='utf8'))}; L={k:v for k,v in L.items() if np.hypot(*(v['cam'][[0,2]]-[0,-10]))<95}
    au=sorted({meta[k] for k in L},key=lambda a:-sum(meta[k]==a for k in L)); res=[]
    for g in range(folds):
        names=set(au[g::folds]); out=[k for k in L if meta[k] in names]; f=f'lo{g}{sys.argv[1]}'; pickle.dump({k:v for k,v in var.L.items() if meta[k] not in names},open(f,'wb'))
        with Pool(5,start,(f,)) as Q: V={k:(v,X) for k,v,X in Q.map(votes,[(k,) for k in var.L if meta[k] not in names],chunksize=3)}
        rf=group(V,edges,cap,need); q=test(rf,[(f'ph1/{k:03d}.jpg',960,[C[k]['f']/max(C[k]['w'],C[k]['h'])]) for k in out],6)
        res+=[(k,meta[k],x and float(np.linalg.norm(x['cam']-C[k]['c'])),float(np.linalg.norm(C[k]['c']-[0,5,-8])),x and x['n'],round(float(az(k)))) for k,x in zip(out,q)]
    return res
def show(res):
    ok=[x for x in res if x[2] is not None]; e=np.array([x[2] for x in ok]); print('found',len(ok),'of',len(res),'error median',np.median(e).round(2),'90%',np.percentile(e,90).round(2),'max',e.max().round(2))
    for lo,hi in ((-180,-95),(-95,-62),(-62,-35),(-35,30),(30,180)): s=[x for x in res if lo<=x[5]<hi]; print(' ',lo,hi,sum(x[2] is not None for x in s),'of',len(s),[(x[0],x[4],x[2] and round(x[2],1)) for x in s])
if __name__=='__main__':
    t=time.time(); E={'5':E5,'8':[-180,-110,-80,-62,-45,-25,3,13,180]}[sys.argv[2]]; r=run(E,5000,int(sys.argv[3])); pickle.dump(r,open('r_'+'_'.join(sys.argv[1:])+'.pkl','wb')); show(r); print(round(time.time()-t),'s')
