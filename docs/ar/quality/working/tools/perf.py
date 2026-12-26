"""Performance measurements of every model: python -X utf8 perf.py [id ...]  ->  Q/tools/perf.json
Geometry work is done by perf_core.js (node). Reads Q/base only."""
import json, math, os, re, subprocess, sys, struct, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
Q = Path(__file__).resolve().parents[1]; A = Q/'base/assets/ar'; T = Q/'base/tools/ar'
CAT = json.loads((A/'catalog.json').read_text(encoding='utf8'))['experiences']
VIEWS = json.loads((T/'gallery_views.json').read_text(encoding='utf8'))
sys.dont_write_bytecode = True; sys.path.insert(0, str(T))

def script(i):
    """The build script of a model, from the name written in the file or from its id."""
    for p in T.glob('build_*.py'):
        if f"'{i}'" in p.read_text(encoding='utf8') and p.stem not in ('build_app_demo','build_sites','build_demo'): return p.stem

def joint_colours(i):
    """Colours used for joints. Every script is loaded in its own process: they change a shared table."""
    s = script(i)
    if not s: return None, []
    code = f"import sys;sys.dont_write_bytecode=True;sys.path.insert(0,{str(T)!r})\nimport json,{s} as m\nc=[]\nJ=getattr(m,'JOINTS',None)\nif isinstance(J,dict):c+=list(J.values())\nfor k in ('JOINT','JOINT_COLOR'):\n  v=getattr(m,k,None)\n  if isinstance(v,tuple):c.append(v)\nprint(json.dumps([list(map(int,x)) for x in c]))"
    r = subprocess.run([sys.executable, '-X', 'utf8', '-B', '-c', code], capture_output=True, text=True)
    return s, (json.loads(r.stdout.strip().splitlines()[-1]) if r.returncode == 0 else [])

def box(path):
    b = path.read_bytes(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20+n]); a = j['meshes'][0]['primitives'][0]['attributes']; blob = b[28+n:]
    import numpy as np
    def rd(k, t, c):
        x = j['accessors'][k]; v = j['bufferViews'][x['bufferView']]; w = np.dtype(t).itemsize*c; s = v.get('byteStride', w); at = v.get('byteOffset', 0)
        return np.lib.stride_tricks.as_strided(np.frombuffer(blob, 'u1', s*(x['count']-1)+w, at), (x['count'], w), (s, 1)).copy().view(t)
    p = rd(a['POSITION'], '<f4', 3)
    if 'COLOR_0' in a: p = p[rd(a['COLOR_0'], 'u1', 4)[:, 3] >= 80]
    return p.min(0).tolist(), p.max(0).tolist()

def one(e):
    i = e['id']; g = A/i/e['model']['file']; lo, hi = box(g); s, J = joint_colours(i)
    marks = e.get('calibration', {}).get('landmarks', []); near, far = e['viewing']['minMetres'], e['viewing']['maxMetres']
    front = max([m['z'] for m in marks], default=hi[2]); mean = lambda k, d=0: sum(m[k] for m in marks)/len(marks) if marks else d
    x, y, zt = mean('x'), mean('y'), min([m['z'] for m in marks], default=0)
    eyes = []
    for d in (near, near+.4*(far-near), far): eyes.append([x, y+1.65, front+d, x, y+min(4, .3*(hi[1]-y)), zt])
    v = VIEWS.get(i, {}).get('visitor')
    if v: a, b = v.split('>'); eyes[1] = [float(t) for t in (a+','+b).split(',')]
    # places: visitor's arc (1), all round, inside at eye height, and the turning 3D viewer from above
    cx, cz = (lo[0]+hi[0])/2, (lo[2]+hi[2])/2; around = [[*q[:3], 1] for q in eyes]
    for d in (near, (near+far)/2, far):
        for t in (-60, -30, 30, 60): around.append([x+d*math.sin(math.radians(t)), y+1.65, front+d*math.cos(math.radians(t)), 1])
    for t in range(0, 360, 30):
        for k in (1.15, 2.0): around.append([cx+(hi[0]-lo[0])/2*k*1.2*math.sin(math.radians(t)), y+1.65, cz+(hi[2]-lo[2])/2*k*1.2*math.cos(math.radians(t)), 0])
    for t in range(0, 360, 45): r = math.hypot(hi[0]-lo[0], hi[2]-lo[2]); around.append([cx+r*.8*math.sin(math.radians(t)), hi[1]+r*.5, cz+r*.8*math.cos(math.radians(t)), 0])
    for a in range(6):
        for b in range(6): around.append([lo[0]+(hi[0]-lo[0])*(a+.5)/6, y+1.65, lo[2]+(hi[2]-lo[2])*(b+.5)/6, 0])
    with tempfile.NamedTemporaryFile('w', suffix='.json', delete=False, dir=Q/'tools') as f: json.dump(dict(glb=str(g), eyes=eyes, around=around, joints=J, list=True), f)
    try: r = subprocess.run(['node', '--max-old-space-size=1500', str(Q/'tools/perf_core.js'), f.name], capture_output=True, text=True)
    finally: os.remove(f.name)
    if r.returncode: raise RuntimeError(i+r.stderr[-800:])
    out = dict(json.loads(r.stdout), script=s, jointColours=len(J), fileBytes=g.stat().st_size, near=near, far=far); print(i, 'done', flush=True); return i, out

if __name__ == '__main__':
    want = sys.argv[1:]; P = Q/'tools/perf.json'; res = json.loads(P.read_text()) if P.exists() else {}
    with ThreadPoolExecutor(3) as pool:
        for i, o in pool.map(one, [e for e in CAT if not want or e['id'] in want]): res[i] = o; P.write_text(json.dumps(res, indent=1))
