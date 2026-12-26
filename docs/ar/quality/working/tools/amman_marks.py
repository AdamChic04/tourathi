import sys,numpy as np
from tr_marking import place
def test(name,L,lo,hi):
    m={'id':name,'viewing':{'minMetres':lo,'maxMetres':hi},'calibration':{'landmarks':[dict(x=a,y=0,z=c) for a,c in L]}}
    out=[]
    for near in (True,False):
        o=place(m,near,300,np.random.default_rng(5)); out.append('%.2f/%.2f'%(np.median(o['off']),np.percentile(o['off'],90)))
    r=[place(m,False,60,np.random.default_rng(5),wrong=(i,s*.5)) for i in range(len(L)) for s in(-1,1)]; sh=np.concatenate([(x['fit']>0)&~x['rejected'] for x in r]); off=np.concatenate([x['off'] for x in r])
    print(name,lo,hi,'near/mid error',out,'| mark 0.5 off shown %.0f%% off %.2f'%(100*sh.mean(),np.median(off[sh]) if sh.any() else 0),flush=True)
