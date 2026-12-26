import json,numpy as np,re
s=open('C:/Users/ahmad/StudioProjects/tourathi/tools/ar/build_irbid_abila_area_e_church.py',encoding='utf8').read()
C=eval(re.search(r'COLUMNS = (\{.*?\n\})',s,re.S).group(1))
p=json.load(open('C:/Users/ahmad/AppData/Local/Temp/claude/s/178361782638/scratchpad/sm/poses/irbid-abila-area-e-church.json'));M=np.array(p['view']).reshape(4,4).T;f=p['focal']
def P(x,y,z):
    c=M@[x,y,z,1];return 640-c[0]/c[2]*f,p['height']/2+c[1]/c[2]*f
for n,(x,z,t,*r) in sorted(C.items(),key=lambda k:P(k[1][1],0,-k[1][0])[0]):
    a,b=P(z,0,-x),P(z,t,-x);print(n,'crop foot %.0f,%.0f top %.0f,%.0f'%tuple((v-o)*3.6 for v,o in zip((*a,*b),(360,780,360,780))))
print()
def at(n,b):
    x,z=C[n][:2];v=780+b/3.6;ys=np.linspace(-.5,6,651);e=[abs(P(z,y,-x)[1]-v) for y in ys];return round(float(ys[int(np.argmin(e))]),2)
import sys
for a in sys.argv[1:]:
    n,b=a.split('=');print(n,at(n,float(b)))
