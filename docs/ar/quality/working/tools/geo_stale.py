"""Does each shipped model equal what its script makes now? Shading is skipped, so only shape and colour are compared."""
import sys,glob,re,os,importlib
import numpy as np
sys.dont_write_bytecode=True
import mesh_check as M
B=os.path.join(M.HERE,'..','base'); sys.path.insert(0,B+'/tools/ar')
import build_great_temple as G
G.ambient_occlusion=lambda v,n,c,f,*a,**k: np.ones(len(v))
for p in sorted(glob.glob(B+'/tools/ar/build_*.py')):
    name=os.path.basename(p)[:-3]; s=open(p,encoding='utf8').read()
    g=re.search(r"'ar' / '([a-z-]+)'",s) or re.search(r"assets/ar/([a-z-]+)/model",s) or re.search(r"assets/ar/([a-z-]+)",s)
    if name in('build_demo','build_app_demo','build_sites','build_treasury') or not g: print('skip',name,flush=True); continue
    try:
        m=importlib.import_module(name); out=[]
        L=M.read_glb(f'{B}/assets/ar/{g[1]}/model.glb')
        for lod in (0,1):
            r=m.build(lod); v,c,f=np.asarray(r[0],float),np.asarray(r[2]),np.asarray(r[3]); V,_,C,F=L[lod]
            key=lambda v,c,f: {tuple(x) for x in np.c_[np.round(v[f].mean(1),2)*100,c[f[:,0]]].round().astype(int)}
            a,b=key(v,c,f),key(V,C,F); out.append((len(f),len(F),'only source',len(a-b),'only shipped',len(b-a)))
        print(g[1],out,flush=True)
    except Exception as x: print(g[1],'ERROR',type(x).__name__,x,flush=True)
