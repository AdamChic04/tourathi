"""irbid_ray.py <id> <axis x|y|z> <value> "u,v;u,v;..." : where the photo pixels (1280 wide) meet a plane"""
import sys,json,numpy as np
i,ax,val,pts=sys.argv[1:5];p=json.load(open(f'C:/Users/ahmad/AppData/Local/Temp/claude/s/178361782638/scratchpad/sm/poses/{i}.json'));M=np.array(p['view']).reshape(4,4).T;R,t=M[:3,:3],M[:3,3];e=-R.T@t;k='xyz'.index(ax)
for q in pts.split(';'):
    u,v=map(float,q.split(','));d=R.T@np.array([(u-640)/p['focal'],(p['height']/2-v)/p['focal'],-1]);w=e+d*(float(val)-e[k])/d[k];print((u,v),np.round(w,2).tolist(),'dist %.1f'%np.linalg.norm(w-e))
