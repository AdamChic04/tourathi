import sys,glob
from PIL import Image,ImageDraw
pre,out=sys.argv[1:3]; fs=sorted(glob.glob(pre+'_*.jpg'),key=lambda f:int(f.split('_')[-1][:-4])); a=int(sys.argv[3]) if len(sys.argv)>3 else 0; fs=fs[a:a+30]
S=Image.new('RGB',(6*330,((len(fs)+5)//6)*250))
for i,f in enumerate(fs):
    try: im=Image.open(f).convert('RGB')
    except Exception: continue
    im.thumbnail((326,246)); S.paste(im,(i%6*330,i//6*250)); ImageDraw.Draw(S).text((i%6*330+4,i//6*250+4),f.split('_')[-1][:-4],fill=(255,0,0))
S.save(out,quality=85)
