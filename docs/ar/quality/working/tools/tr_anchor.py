"""How well the anchors of each monument hold it: baseline of the anchors against the size of what is drawn. -> cache/anchors.json"""
import json,numpy as np
from er_render import *
o={}
for m in json.load(open(BASE+'/catalog.json',encoding='utf8'))['experiences']:
    c=m['calibration']; A=np.array(c.get('anchors') or [[l['x'],l['y'],l['z']] for l in c['landmarks']],float); V,F,N=glb(m['id'],keep=(255,170,85)); X=V[np.unique(F)][::7]; p=A.mean(0); base=np.sqrt((((A-p)[:,[0,2]])**2).sum()); far=np.linalg.norm((X-p)[:,[0,2]],axis=1); near=np.min([np.linalg.norm(X-a,axis=1) for a in A],0)
    o[m['id']]=dict(n=len(A),spread=round(float(base),1),far=round(float(np.percentile(far,99)),1),over8=round(float((near>8).mean()),2),swing=round(float(.05*np.percentile(far,99)/base),3)); print(m['id'],o[m['id']])
json.dump(o,open(HERE+'/cache/anchors.json','w'))
