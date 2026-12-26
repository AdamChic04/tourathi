"""irbid_mark.py <id> x0 y0 x1 y1 out scale "x,y,z;x,y,z;..." ... : crop of the photo (1280-wide pixels) with model lines drawn in cyan, labelled by order; append r<deg> not used"""
import sys,json,numpy as np
from PIL import Image,ImageDraw
i,x0,y0,x1,y1,o,s=sys.argv[1],*map(float,sys.argv[2:6]),sys.argv[6],float(sys.argv[7])
B='C:/Users/ahmad/AppData/Local/Temp/claude/s/178361782638/scratchpad/sm/';p=json.load(open(B+f'poses/{i}.json'));im=Image.open(B+p['photo']).convert('RGB');k=im.width/1280
im=im.crop(tuple(int(v*k) for v in(x0,y0,x1,y1)));im=im.resize((int((x1-x0)*s),int((y1-y0)*s)),Image.LANCZOS);d=ImageDraw.Draw(im)
M=np.array(p['view']).reshape(4,4).T
def P(q):
    c=M@[*q,1];return ((640-c[0]/c[2]*p['focal']-x0)*s,(p['height']/2+c[1]/c[2]*p['focal']-y0)*s)
for n,l in enumerate(sys.argv[8:]):
    L=[P(tuple(map(float,q.split(',')))) for q in l.split(';')];d.line(L,fill=((0,255,255),(255,0,255),(255,255,0),(0,255,0))[n%4],width=1);d.text(L[0],str(n),fill=(255,0,0))
im.save(o)
