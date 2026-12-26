import sys; sys.path.insert(0,'.')
import build_great_temple as g, numpy as np
from build_great_temple import Mesh,subdivide
for lod in (0,1):
    for name,fn in [('col',lambda m:g.column(m,0,0,lod,g.STUMP)),("cap",lambda m:g.capital(m,0,0,0,1.75,.65,lod)),('sidecol',lambda m:g.column(m,0,0,lod,.75,0,.6,near=False)),('walls',lambda m:g.outer_walls(m,lod)),('inner',lambda m:g.inner_temple(m,lod)),('seats',lambda m:g.seats(m,lod)),('floors',lambda m:g.floors(m)),('super',lambda m:g.superstructure(m,lod))]:
        m=Mesh(); fn(m); v,n,c,f=(np.concatenate(a) for a in (m.v,m.n,m.c,m.f)); r=len(f); f=subdivide(v,n,c,f,(2.6,6)[lod])[3]; print(lod,name,r,len(f))
