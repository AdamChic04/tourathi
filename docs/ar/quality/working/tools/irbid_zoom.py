"""irbid_zoom.py <id> x0 y0 x1 y1 scale out : crop in 1280-wide pixels with a pixel ruler"""
import sys,json
from PIL import Image,ImageDraw
i=sys.argv[1];x0,y0,x1,y1,s=map(float,sys.argv[2:7]);B='C:/Users/ahmad/AppData/Local/Temp/claude/s/178361782638/scratchpad/sm/'
p=json.load(open(B+f'poses/{i}.json'));im=Image.open(B+p['photo']).convert('RGB');k=im.width/1280
im=im.crop(tuple(int(v*k) for v in (x0,y0,x1,y1))).resize((int((x1-x0)*s),int((y1-y0)*s)),3);d=ImageDraw.Draw(im)
g=20
x=int(x0//g+1)*g
while x<x1: d.line([((x-x0)*s,0),((x-x0)*s,im.height)],fill=(255,0,0) if x%100==0 else (120,60,60));d.text(((x-x0)*s+2,2),str(x),fill=(255,255,0));x+=g
y=int(y0//g+1)*g
while y<y1: d.line([(0,(y-y0)*s),(im.width,(y-y0)*s)],fill=(255,0,0) if y%100==0 else (120,60,60));d.text((2,(y-y0)*s+2),str(y),fill=(255,255,0));y+=g
im.save(sys.argv[7])
