from meas import *
import itertools
m=M()
O={'R plinth FL':{23:(1325.7,1038.9),68:(1306.6,1062.6),51:(1789,1376.5),3:(1784,1090)},
'R slab FL':{23:(1325.7,985),68:(1299.6,1002),51:(1803.7,1250),3:(1784,983)},
'L plinth FR':{68:(503,1052),3:(303.6,1169.6),51:(206,1410.8)},
'L slab FR':{68:(496,1001),3:(301,1061),51:(210.8,1279)}}
for k,o in O.items():
    X,e=m.tri(o); print(k,X.round(3),'px',round(e,1),{c:m.tri({a:o[a] for a in c})[0][2].round(2) for c in itertools.combinations(o,2) if abs(m.cam(c[0])[2]-m.cam(c[1])[2])>.5 or 68 in c})
