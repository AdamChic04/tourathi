"""For given ids: back-facing surfaces from the standard visitor views."""
import sys,json,subprocess,numpy as np,mesh_check as M
R=M.HERE+'/../base'; items={e['id']:e for e in json.load(open(R+'/assets/ar/catalog.json',encoding='utf8'))['experiences']}; s=json.load(open(R+'/tools/ar/gallery_views.json',encoding='utf8'))
for i in sys.argv[1:]:
    v,n,c,f=M.read_glb(f"{R}/assets/ar/{i}/model.glb")[0]; q=v[c[:,3]>=80]; V,_=M.places(items[i],q.min(0),q.max(0),s)
    for k in (0,3):
        e,t,fov=V[k]; view=','.join(f'{x:.2f}' for x in e)+'>'+','.join(f'{x:.2f}' for x in t); print('==',i,view,fov,flush=True)
        print('\n'.join(subprocess.run([sys.executable,'-X','utf8','geo_seen.py',i,view,str(fov)],capture_output=True,text=True).stdout.splitlines()[:6]))
