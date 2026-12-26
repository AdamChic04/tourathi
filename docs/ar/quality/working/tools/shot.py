"""Pictures of a model, never more than two browsers at a time. Same arguments as tools/ar/preview.py, first argument: base | new
python -X utf8 shot.py base <monument id> <out.png> "ex,ey,ez>tx,ty,tz" [more views, two per row] [--fov 60] [--min .2] [--size 900x600] [--sun x,y,z]"""
import os,subprocess,sys,time
Q=os.path.dirname(os.path.abspath(__file__)); root=Q+'/base' if sys.argv[1]=='base' else 'C:/Users/ahmad/StudioProjects/tourathi'
while True:
    for k in (0,1):
        p=f'{Q}/lock{k}'
        try:
            if os.path.exists(p) and time.time()-os.path.getmtime(p)>150: os.remove(p)
            h=os.open(p,os.O_CREAT|os.O_EXCL); os.close(h); break
        except OSError: p=None
    if p: break
    time.sleep(1.5)
try: subprocess.run([sys.executable,'-X','utf8',root+'/tools/ar/preview.py',*sys.argv[2:]],check=True)
finally: os.remove(p)
