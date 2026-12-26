"""Pictures of a model drawn with the app's own shaders, in a private headless browser.

Usage: python -X utf8 tools/ar/preview.py <monument id> <out.png> "ex,ey,ez>tx,ty,tz" [more views] [--fov 60] [--min .2]
--min hides parts below that evidence level: .2 shows everything, .5 hides guesses, .8 leaves only what is measured.
"""
import argparse
import base64
import json
import math
import subprocess
import tempfile
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
SHADERS = ROOT / 'android/app/src/main/assets/shaders'
CHROME = 'C:/Program Files/Google/Chrome/Application/chrome.exe'


def look(eye, target):
    e, t = np.array(eye, float), np.array(target, float)
    f = (t - e) / np.linalg.norm(t - e)
    s = np.cross(f, [0, 1, 0])
    s /= np.linalg.norm(s)
    m = np.eye(4)
    m[0, :3], m[1, :3], m[2, :3] = s, np.cross(s, f), -f
    m[:3, 3] = -m[:3, :3] @ e
    return m.T.ravel().tolist()


def main():
    a = argparse.ArgumentParser()
    a.add_argument('id'), a.add_argument('out'), a.add_argument('views', nargs='+')
    a.add_argument('--fov', type=float, default=60), a.add_argument('--min', type=float, default=.2)
    a.add_argument('--size', default='900x600'), a.add_argument('--sun', default='.45,.7,.55')
    o = a.parse_args()
    w, h = map(int, o.size.split('x'))
    views = [look(*[[float(x) for x in p.split(',')] for p in v.split('>')]) for v in o.views]
    q = lambda n: json.dumps((SHADERS / n).read_text(encoding='utf8').strip())
    source = Path(o.id) if o.id.endswith('.glb') else ROOT / f'assets/ar/{o.id}/model.glb'      # a file may be given as well
    model = base64.b64encode(source.read_bytes()).decode()
    picture = source.with_name('texture.webp')
    picture = 'data:image/webp;base64,' + base64.b64encode(picture.read_bytes()).decode() if picture.exists() else ''
    surfaces = [f"data:image/webp;base64,{base64.b64encode((ROOT / f'assets/ar/materials/{n}.webp').read_bytes()).decode()}" for n in ('color', 'surface')]
    k = 1 / math.tan(math.radians(o.fov) / 2)
    html = f'''<!doctype html><meta charset=utf8><body style="margin:0;width:{2 * w}px;font-size:0">{''.join(f'<img src="{x}" style="position:fixed;left:-9999px">' for x in [*surfaces, *([picture] if picture else [])])}<script>{(ROOT / 'tools/ar/app_renderer.js').read_text(encoding='utf8')}
const B=Uint8Array.from(atob("{model}"),c=>c.charCodeAt(0)), N=.3, F=400;
window.onload=()=>{{ const photo=document.images[2];
const M=[...document.images].slice(0,2);
for(const view of {json.dumps(views)}){{ const c=document.createElement('canvas'); c.width={w}; c.height={h}; c.style.background='linear-gradient(#7fa8cf,#cfdbe2)'; document.body.append(c);
const gl=c.getContext('webgl2',{{alpha:true,premultipliedAlpha:true,antialias:true,preserveDrawingBuffer:true}});
const r=appRenderer(gl,{{vert:{q('monument.vert')},frag:{q('monument.frag')},shadowVert:{q('shadow.vert')},shadowFrag:{q('shadow.frag')}}},B,photo,M);
r({{view:new Float32Array(view),projection:new Float32Array([{k * h / w},0,0,0,0,{k},0,0,0,0,-(F+N)/(F-N),-1,0,0,-2*F*N/(F-N),0]),width:{w},height:{h},sun:[{o.sun}],opacity:1,min:{o.min}}}); }} }};</script>'''
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        page = Path(tmp) / 'page.html'
        page.write_text(html, encoding='utf8')
        rows = math.ceil(len(views) / 2)
        subprocess.run([CHROME, '--headless=new', f'--user-data-dir={tmp}/profile', '--use-angle=d3d11', '--ignore-gpu-blocklist', '--hide-scrollbars',
                        f'--window-size={2 * w if len(views) > 1 else w},{h * rows}', '--virtual-time-budget=30000', f'--screenshot={Path(o.out).resolve()}', page.as_uri()],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=100, check=True)


if __name__ == '__main__':
    main()
