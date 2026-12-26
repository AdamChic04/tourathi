import sys,numpy as np
from PIL import Image,ImageDraw,ImageOps
from south_ra_cam import Q,proj
from south_proj import load
f,p=load('madaba-umm-ar-rasas-st-stephen')
D=lambda x,y,z:tuple(proj(Q,[[x,y,z]])[0]); C=lambda x,y,z:tuple(1.5*v for v in f(z,y,11.5-x)[:2])
def grid(src,P,b,s,zs,xs,ys,out):
    im=ImageOps.exif_transpose(Image.open(src)).convert('RGB').crop(b); im=ImageOps.autocontrast(im,cutoff=.5).resize((int((b[2]-b[0])*s),int((b[3]-b[1])*s)),3); d=ImageDraw.Draw(im)
    q=lambda *a:tuple((v-o)*s for v,o in zip(P(*a),b[:2]))
    col=[(255,0,0),(255,140,0),(255,255,0),(0,255,0),(0,255,255),(255,0,255)]
    for k,y in enumerate(ys):
        for a,c in zip(xs,xs[1:]): d.line([q(a,y,zs[0]),q(c,y,zs[0])],fill=col[k%6],width=1)
    for x in xs:
        d.line([q(x,ys[0],zs[0]),q(x,ys[-1],zs[0])],fill=(255,255,255),width=1); d.text(q(x,ys[0],zs[0]),f'{x:g}',fill=(255,255,255),font_size=22)
    im.save(out)
S='../shots/'
grid('../dl/fix_south/ras2/big_route_D_2813.jpeg',D,(520,220,1720,860),1.6,(5.85,),[6,7,7.4,8.2,9,10,10.8,11.8,13,14,15,16,17],(0,.5,1,1.5,2,2.5),S+'g_s.jpg')
grid('../../sm/big/madaba-umm-ar-rasas-st-stephen_c2812.jpg',C,(0,200,420,860),2.6,(-5.7,),[8,8.5,9,9.5,10,10.5,11,11.5,12,12.5,13],(0,.5,1,1.5,2,2.5),S+'g_n.jpg')
grid('../../sm/big/madaba-umm-ar-rasas-st-stephen_c2812.jpg',C,(1200,280,1920,960),2.2,(5.85,),[8,9,10,10.8,11.8,13,14,15,16,17],(0,.5,1,1.5,2,2.5),S+'g_c.jpg')
