from meas import *
m=M()
O={ # name:{photo:(x,y)}
'inL cap TL':{17:(466,84),51:(560,310),30:(586,124)},
'inL shaft TL':{17:(478,192),51:(579,403),30:(596,207)},
'inL shaft TR':{17:(571,192),51:(661,402),30:(659,207)},
'inR cap TR':{17:(1603,83),51:(1475,270),30:(1388,141)},
'inR shaft TL':{17:(1518,180),51:(1399,362),30:(1330,214)},
'inR shaft TR':{17:(1603,180),51:(1470,360),30:(1388,214)},
'inR plinth BL':{17:(1575,1030),51:(1425,1047),30:(1357,820)},
'outL shaft TR':{17:(188,200),51:(353,420),30:(385,205)},
'mid up apex':{17:(1042,437),51:(1036,532),30:(981,412)},
'mid up BL':{17:(987,600),51:(992,672),30:(948,513)},
'mid up BR':{17:(1096,600),51:(1080,672),30:(1016,513)},
'mid low apex':{17:(1035,818),51:(1038,850),30:(974,652)}}
P={}
for k,o in O.items(): P[k],e=m.tri(o); print(k,P[k].round(3),'px',round(e,1))
d=lambda a,b:np.linalg.norm(P[a]-P[b])
print('inner span TL-TL',d('inL shaft TL','inR shaft TL'),'width',d('inL shaft TL','inL shaft TR'),d('inR shaft TL','inR shaft TR'),'height',d('inR shaft TL','inR plinth BL'),'clear',d('inL shaft TR','inR shaft TL'))
