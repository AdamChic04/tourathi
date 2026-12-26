import edge_refine as e,sys,time,numpy as np
from multiprocessing import Pool
if __name__=='__main__':
    P=[p for i,p in enumerate(e.chosen()) if p['key']=='sim' or i%6==0]; J=[(p,int(sys.argv[1]),mode,i) for i,p in enumerate(P) for mode in ('wide','mark')]; t=time.time()
    with Pool(4) as Q: R=sum(Q.map(e.job,J,chunksize=2),[])
    for mode in('wide','mark'):
        r=[o for o in R if o['mode']==mode and 'end' in o]; a=np.array([o['end'][0] for o in r]); s=np.array([o['start'][0] for o in r]); print(mode,len(P),'photos',len(r),'runs: end<.35deg %.2f, <.5 %.2f, >.8 %.2f; start median %.2f end median %.2f; better than start %.2f'%((a<.35).mean(),(a<.5).mean(),(a>.8).mean(),np.median(s),np.median(a),(a<s).mean()),'truth scores higher in %.2f'%np.mean([o['true']>o['s'] for o in r]))
    print(round(time.time()-t),'s')
    import json; json.dump(R,open(e.HERE+'/cache/bench.json','w'))
