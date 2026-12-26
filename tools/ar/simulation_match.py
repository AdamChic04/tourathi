"""Does the rebuilt monument sit on the real one in every simulation, and does its stone have the colour of the real stone?

For each simulation the parts that were found or measured at the site are drawn with the simulation's own camera, light and shader,
and compared with the photo behind them:
- fit: the model's edges against the photo's edges. 'shift' is how far the whole drawing would have to move to fit best, 'parts' the same
  for each part of the picture, 'seen' the strength of the evidence (below 3 the photo is too rough to measure: look at it instead).
- colour: the drawn stone against the photo at the same place, as CIEDE2000 difference (about 2 is just visible side by side, 5 clearly similar, over 10 different).
With --light the strength and colour of the sun and the sky in each photo are worked out first, from the same stones, and kept in
tools/ar/simulation_light.json: the phone does the same on site with ARCore's light estimate. One light serves the whole picture, so it cannot
hide that one stone has the wrong colour next to another; 'light' in the result shows how far it is from plain daylight.
Usage: python -X utf8 tools/ar/simulation_match.py <result.json> [--poses folder] [--pictures folder] [ids]
"""
import argparse
import base64
import json
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
import numpy as np

import photo_edges as pe

ROOT = Path(__file__).resolve().parents[2]
SHADERS = ROOT / 'android/app/src/main/assets/shaders'
CHROME = 'C:/Program Files/Google/Chrome/Application/chrome.exe'
INDOOR = {'sky': [.62, .6, .56, .03, .05, .07], 'sunLight': [.5, .47, .4]}

# A photo with two lights: a dark hall before a bright court. From this distance in metres the second one counts.
BEYOND = {'karak-castle-reception-hall': (5.0, 11.0)}      # dark hall, bright court, dark hall behind it
# Only stone at least this far away shows the light; nearer walls are hidden behind the walkway for visitors.
CLEAR = {'madaba-umm-ar-rasas-st-stephen': 9.5}
# Thin columns show the light in this photo: smaller patches, or only the shaded walls would count.
THIN = ('jerash-church-of-st-theodore',)
# Floors that lie under sand in the photo say nothing about the light: only walls and columns count.
COVERED = {'maan-jabal-haroun-church'}


def sites(poses=None):
    out = {}
    for s in json.loads((ROOT / 'assets/ar_demo/sites.json').read_text(encoding='utf8')):
        k = json.loads(s['site']) if isinstance(s['site'], str) else s['site']
        v = k.get('view')
        v = v or view_from(k['camera'])
        out[s['id']] = {'id': s['id'], 'photo': str(ROOT / f"assets/ar_demo/{s['id']}.webp"), 'height': k['height'], 'focal': k['focal'], 'view': v, 'sun': k['sun'],
                        'light': INDOOR if k.get('indoor') else None, 'photoLight': k.get('light'), 'indoor': bool(k.get('indoor'))}
    for f in Path(poses).glob('*.json') if poses else ():
        if f.stem in out:
            p = json.loads(f.read_text(encoding='utf8'))
            out[f.stem].update({'height': p['height'], 'focal': p['focal'], 'view': p['view'], 'sun': p.get('sun', out[f.stem]['sun'])})
    return out


def view_from(c):
    """Same as viewFrom() in app_renderer.js: x, y, z, then yaw, pitch and roll in radians; column by column."""
    (yaw, pitch, roll), C, S = c[3:6], np.cos, np.sin
    R = (np.array([[C(yaw), 0, S(yaw)], [0, 1, 0], [-S(yaw), 0, C(yaw)]]) @ np.array([[1, 0, 0], [0, C(pitch), -S(pitch)], [0, S(pitch), C(pitch)]])
         @ np.array([[C(roll), -S(roll), 0], [S(roll), C(roll), 0], [0, 0, 1]]))
    m = np.eye(4)
    m[:3, :3], m[:3, 3] = R.T, -R.T @ np.array(c[:3], float)
    return m.T.ravel().tolist()


def drawn(items, least=.9, only=None):
    """RGBA pictures of the models, 1280 wide, as the simulation draws them. only: 'sun' or 'sky' draws one part of the light."""
    part = {'sun': {'sun': [1] * 3, 'sky': [0] * 3}, 'sky': {'sun': [0] * 3, 'sky': [1] * 3}}.get(only)
    q = lambda n: json.dumps((SHADERS / n).read_text(encoding='utf8').strip())
    b64 = lambda f: base64.b64encode(Path(f).read_bytes()).decode()
    surfaces = ''.join(f'<img src="data:image/webp;base64,{b64(ROOT / f"assets/ar/materials/{n}.webp")}">' for n in ('color', 'surface'))
    jobs, textures = [], ''
    for i in items:
        folder = ROOT / f"assets/ar/{i['id']}"
        has = (folder / 'texture.webp').exists()
        textures += f'<img id="t-{i["id"]}" src="data:image/webp;base64,{b64(folder / "texture.webp")}">' if has else ''
        jobs.append({'id': i['id'], 'model': b64(folder / 'model.glb'), 'view': i['view'], 'f': i['focal'], 'h': round(i['height']), 'sun': i['sun'], 'light': i['light'], 'photoLight': part or i.get('photoLight'), 'textured': has})
    html = f'''<!doctype html><meta charset=utf8><body>{surfaces}{textures}<script>{(ROOT / 'tools/ar/app_renderer.js').read_text(encoding='utf8')}
const J={json.dumps(jobs)};window.onload=()=>{{const M=[...document.images].slice(0,2);let out='';
for(const j of J){{const s=atob(j.model),B=new Uint8Array(s.length);for(let i=0;i<s.length;i++)B[i]=s.charCodeAt(i);
const c=document.createElement('canvas');c.width=1280;c.height=j.h;const gl=c.getContext('webgl2',{{alpha:true,premultipliedAlpha:true,antialias:true,preserveDrawingBuffer:true}});
const r=appRenderer(gl,{{vert:{q('monument.vert')},frag:{q('monument.frag')},shadowVert:{q('shadow.vert')},shadowFrag:{q('shadow.frag')}}},B,j.textured?document.getElementById('t-'+j.id):null,M);
const N=.3,F=300,L=j.light?{{sunLight:j.light.sunLight,sky:Float32Array.from({{length:27}},(_,i)=>j.light.sky[i]??0)}}:{{}};
if(j.photoLight)L.photoLight=j.photoLight;
r({{...L,view:new Float32Array(j.view),projection:new Float32Array([2*j.f/1280,0,0,0,0,2*j.f/j.h,0,0,0,0,-(F+N)/(F-N),-1,0,0,-2*F*N/(F-N),0]),width:1280,height:j.h,sun:j.sun,opacity:1,min:{least}}});
out+='[['+j.id+'|'+c.toDataURL('image/png').slice(22)+']]';gl.getExtension('WEBGL_lose_context')?.loseContext();}}
document.body.innerHTML='<pre>'+out+'</pre>';}};</script>'''
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        page = Path(tmp) / 'p.html'
        page.write_text(html, encoding='utf8')
        dom = subprocess.run([CHROME, '--headless=new', f'--user-data-dir={tmp}/profile', '--use-angle=d3d11', '--ignore-gpu-blocklist', '--virtual-time-budget=60000', '--dump-dom', page.as_uri()],
                             capture_output=True, timeout=170).stdout.decode('utf8', 'replace')
    found = {k: cv2.imdecode(np.frombuffer(base64.b64decode(v), 'u1'), cv2.IMREAD_UNCHANGED) for k, v in re.findall(r'\[\[([a-z0-9-]+)\|([A-Za-z0-9+/=]+)\]\]', dom)}
    assert len(found) == len(items), f'only {list(found)} were drawn'
    return found


def shift_of(maps, u, v, a, reach=24):
    """Best common shift of the points, in pixels, and how clearly it stands out."""
    b = np.minimum((a / np.pi * pe.BINS).astype(int), pe.BINS - 1)
    g = maps.gain(2.)
    d = np.arange(-reach, reach + 1, 1)
    table = np.zeros((len(d), len(d)))
    for i, dy in enumerate(d):
        for j, dx in enumerate(d):
            x, y = (u + dx).astype(int), (v + dy).astype(int)
            ok = (x >= 0) & (y >= 0) & (x < maps.w) & (y < maps.h)
            table[i, j] = (g[b[ok], y[ok], x[ok]]).sum() / len(u)
    prefer = table - .0004 * np.hypot(*np.meshgrid(d, d))           # of equally good places the nearest
    i, j = np.unravel_index(np.argmax(prefer), table.shape)
    far = np.hypot(*np.meshgrid(d - d[j], d - d[i])) > 6
    return int(d[j]), int(d[i]), float((table[i, j] - table[far].mean()) / (table[far].std() + 1e-6)), float(table[i, j]), float(table[reach, reach])


CLEARLY = 3.5         # how much better than at a random place a match must be, in standard deviations


def fit(item):
    im = cv2.imread(item['photo'])
    h = round(item['height'])
    im = cv2.cvtColor(cv2.resize(im, (1280, h), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
    V, F, N = pe.glb(item['id'])
    M = np.array(item['view'], float).reshape(4, 4).T
    f, cx, cy = item['focal'], 640, h / 2
    D, who = pe.raster(V, F, M, f / 2, cx / 2, cy / 2, 640, h // 2)
    W, G, _ = pe.glb(item['id'], keep=(255, 40, 0))         # the ground and the platform hide what is buried
    alone = D, who
    if len(G) > len(F):
        near, _ = pe.raster(W, G, M, f / 2, cx / 2, cy / 2, 640, h // 2)
        hidden = near < D - .15
        D, who = np.where(hidden, near, D), np.where(hidden, -1, who)
    X, T = pe.visible(pe.edges(V, F, N), N, D, who, M, f, cx, cy, k=2., most=4000, rng=np.random.default_rng(1))
    if len(X) < 300:        # rough modelled ground that also covers the stones themselves says nothing about them
        D, who = alone
        X, T = pe.visible(pe.edges(V, F, N), N, D, who, M, f, cx, cy, k=2., most=4000, rng=np.random.default_rng(1))
    if len(X) < 80:
        return {'points': len(X)}
    maps, P = pe.Maps(im), pe.Pose(M, X.mean(0), f, cx, cy)
    u, v, a, ok = [z[0] for z in P.lines(np.zeros((1, 4)), X, T)]
    u, v, a = u[ok], v[ok], a[ok]
    metres = float(np.median(D[np.isfinite(D)]))
    dx, dy, z, best, now = shift_of(maps, u, v, a)
    parts = []
    for i in range(3):
        for j in range(2):
            x0, x1 = np.quantile(u, [i / 3, (i + 1) / 3])
            y0, y1 = np.quantile(v, [j / 2, (j + 1) / 2])
            k = (u >= x0) & (u <= x1) & (v >= y0) & (v <= y1)
            if k.sum() > 120:
                px, py, pz, _, _ = shift_of(maps, u[k], v[k], a[k])
                parts.append([round(float(u[k].mean())), round(float(v[k].mean())), px, py, round(pz, 1)])
    cm = lambda px: round(px * metres / f * 100, 1)
    # Stairs, rows of blocks and rubble repeat, so a weak match can lie a whole step off. Only parts that match clearly count here.
    clear = [np.hypot(q[2], q[3]) for q in parts if q[4] >= CLEARLY]
    return {'points': len(X), 'clear_cm': cm(float(np.median(clear))) if clear else None, 'clear_parts': len(clear), 'metres': round(metres, 1), 'shift': [dx, dy], 'shift_cm': cm(np.hypot(dx, dy)), 'seen': round(z, 1), 'score': [round(now, 3), round(best, 3)], 'parts': parts, 'px_cm': cm(1)}


def lab(bgr):
    return cv2.cvtColor(np.float32(bgr).reshape(-1, 1, 3) / 255, cv2.COLOR_BGR2LAB).reshape(-1, 3).astype(float)


def difference(p, q):
    """CIEDE2000."""
    (L1, a1, b1), (L2, a2, b2) = np.asarray(p, float).T, np.asarray(q, float).T
    C = (np.hypot(a1, b1) + np.hypot(a2, b2)) / 2
    G = .5 * (1 - np.sqrt(C ** 7 / (C ** 7 + 25 ** 7)))
    a1, a2 = a1 * (1 + G), a2 * (1 + G)
    C1, C2 = np.hypot(a1, b1), np.hypot(a2, b2)
    h1, h2 = np.degrees(np.arctan2(b1, a1)) % 360, np.degrees(np.arctan2(b2, a2)) % 360
    dh = (h2 - h1 + 180) % 360 - 180
    H, Lm, Cm = (h1 + dh / 2) % 360, (L1 + L2) / 2, (C1 + C2) / 2
    t = np.radians
    T = 1 - .17 * np.cos(t(H - 30)) + .24 * np.cos(t(2 * H)) + .32 * np.cos(t(3 * H + 6)) - .2 * np.cos(t(4 * H - 63))
    SL = 1 + .015 * (Lm - 50) ** 2 / np.sqrt(20 + (Lm - 50) ** 2)
    SC, SH = 1 + .045 * Cm, 1 + .015 * Cm * T
    RT = -2 * np.sqrt(Cm ** 7 / (Cm ** 7 + 25 ** 7)) * np.sin(t(60 * np.exp(-((H - 275) / 25) ** 2)))
    l, c, e = (L2 - L1) / SL, (C2 - C1) / SC, 2 * np.sqrt(C1 * C2) * np.sin(t(dh) / 2) / SH
    return np.sqrt(l * l + c * c + e * e + RT * c * e)


def telling(item, picture):
    """The picture without the parts whose stone the photo does not show: floors under sand, walls behind a walkway."""
    if item['id'] not in {**CLEAR, **dict.fromkeys(COVERED)}:
        return picture
    h, picture = picture.shape[0], picture.copy()
    V, F, N = pe.glb(item['id'])
    D, face = pe.raster(V, F, np.array(item['view'], float).reshape(4, 4).T, item['focal'], 640, h / 2, 1280, h)
    good = N[np.maximum(face, 0), 1] < .7 if item['id'] in COVERED else D >= CLEAR[item['id']]
    picture[..., 3][~(np.isfinite(D) & good)] = 0
    return picture


def colour(item, picture, size=32):
    """Compares patches of 32 pixels that the standing parts fill, so that single stones and joints do not matter."""
    h = picture.shape[0]
    photo = cv2.resize(cv2.imread(item['photo']), (1280, h), interpolation=cv2.INTER_AREA)
    full = cv2.erode((picture[..., 3] > 250).astype('u1'), np.ones((9, 9)))
    real, model, rough = [], [], []
    fine = [a - cv2.GaussianBlur(a, (0, 0), 10) for a in (cv2.cvtColor(v, cv2.COLOR_BGR2GRAY).astype('f4') for v in (photo, picture[..., :3]))]
    for y in range(0, h - size + 1, size):
        for x in range(0, 1280 - size + 1, size):
            k = full[y:y + size, x:x + size] > 0
            if k.mean() > .6:
                real.append(np.median(photo[y:y + size, x:x + size][k], axis=0))
                model.append(np.median(picture[y:y + size, x:x + size][k][:, :3], axis=0))
                rough.append([f[y:y + size, x:x + size][k].std() / (np.median(b) + 20) for f, b in zip(fine, (real[-1], model[-1]))])
    if len(real) < 12:
        return {'patches': len(real)}
    p, q = lab(np.array(real)), lab(np.array(model))
    mp, mq = np.median(p, 0), np.median(q, 0)
    return {'patches': len(real), 'photo': [round(x) for x in np.median(real, 0)[::-1]], 'model': [round(x) for x in np.median(model, 0)[::-1]],
            'overall': round(float(difference([mp], [mq])[0]), 1), 'typical': round(float(np.median(difference(p, q))), 1),
            'lighter': round(float(mq[0] - mp[0]), 1), 'redder': round(float(mq[1] - mp[1]), 1), 'yellower': round(float(mq[2] - mp[2]), 1),
            'pattern': [round(float(v), 3) for v in np.median(rough, 0)]}


def stones(item, picture, size=8):
    """The same comparison for every kind of stone in the model by itself. A wrong column cannot hide behind a large floor that is right.

    better: the colour that this stone would need in the model to look like the photo under the same light.
    """
    h = picture.shape[0]
    photo = cv2.resize(cv2.imread(item['photo']), (1280, h), interpolation=cv2.INTER_AREA)
    base = kinds(item, h)
    full = cv2.erode((picture[..., 3] > 250).astype('u1'), np.ones((5, 5))) > 0
    out = []
    for rgb in np.unique(base[base >= 0]):
        mine = cv2.erode(((base == rgb) & full).astype('u1'), np.ones((3, 3))) > 0
        real, model = [], []
        for y, x in {(y // size, x // size) for y, x in np.argwhere(mine)}:
            w = np.s_[y * size:(y + 1) * size, x * size:(x + 1) * size]
            k = mine[w]
            if k.mean() > .6:
                real.append(np.median(photo[w][k], 0)), model.append(np.median(picture[w][k][:, :3], 0))
        if len(real) < 12:
            continue
        a, b = np.median(real, 0)[::-1], np.median(model, 0)[::-1]
        own = np.array([rgb >> 16, rgb >> 8 & 255, rgb & 255])
        p, q = lab(a[None, ::-1]), lab(b[None, ::-1])
        better = np.clip(255 * ((own / 255) ** 2.2 * (np.maximum(a, 4) / np.maximum(b, 4)) ** 2.2) ** (1 / 2.2), 20, 250)
        out.append({'stone': own.tolist(), 'patches': len(real), 'photo': a.round().astype(int).tolist(), 'model': b.round().astype(int).tolist(),
                    'differs': round(float(difference(p, q)[0]), 1), 'lighter': round(float(q[0, 0] - p[0, 0]), 1), 'better': better.round().astype(int).tolist()})
    return sorted(out, key=lambda k: -k['patches'])


def kinds(item, h):
    """Colour number of the stone that each pixel shows, -1 where no standing part is."""
    data = (ROOT / f"assets/ar/{item['id']}/model.glb").read_bytes()
    n = int.from_bytes(data[12:16], 'little')
    d = json.loads(data[20:20 + n])
    accessor = d['accessors'][d['meshes'][0]['primitives'][0]['attributes'].get('COLOR_0', 0)]
    if 'COLOR_0' not in d['meshes'][0]['primitives'][0]['attributes']:
        return np.full((h, 1280), -1)
    view = d['bufferViews'][accessor['bufferView']]
    at, step = 28 + n + view.get('byteOffset', 0) + accessor.get('byteOffset', 0), view.get('byteStride') or 4
    color = np.lib.stride_tricks.as_strided(np.frombuffer(data, 'u1', (accessor['count'] - 1) * step + 4, at), (accessor['count'], 4), (step, 1)).astype(int)
    V, F, _ = pe.glb(item['id'])
    _, who = pe.raster(V, F, np.array(item['view'], float).reshape(4, 4).T, item['focal'], 640, h / 2, 1280, h)
    c = color[F[:, 0]]
    number = np.r_[(c[:, 0] << 16) + (c[:, 1] << 8) + c[:, 2], -1]
    return number[who]


def light_of(item, sun, sky, size=16, part=None):
    """Strength of sun and sky per colour, so that both together look like the photo on the standing stones. Fitted in linear light."""
    h = sun.shape[0]
    size = 8 if item['id'] in THIN else size
    photo = cv2.resize(cv2.imread(item['photo']), (1280, h), interpolation=cv2.INTER_AREA)
    if item['id'] in {**BEYOND, **CLEAR, **dict.fromkeys(COVERED)} and part is None:
        V, F, N = pe.glb(item['id'])
        D, face = pe.raster(V, F, np.array(item['view'], float).reshape(4, 4).T, item['focal'], 640, h / 2, 1280, h)
        if item['id'] in COVERED:
            return light_of(item, sun, sky, size, np.isfinite(D) & (N[np.maximum(face, 0), 1] < .7))
        if item['id'] in CLEAR:
            return light_of(item, sun, sky, size, np.isfinite(D) & (D >= CLEAR[item['id']]))
        edges = [0, *BEYOND[item['id']], np.inf]
        found = [light_of(item, sun, sky, size, np.isfinite(D) & (D >= a) & (D < b)) for a, b in zip(edges, edges[1:])]
        whole = found[-1]
        for light, edge in zip(found[-2::-1], edges[-2:0:-1]):
            whole = light | {'beyond': edge, 'far': whole} if light and whole else light or whole
        return whole
    full = cv2.erode(((sky[..., 3] > 250) & (True if part is None else part)).astype('u1'), np.ones((size // 2 + 1,) * 2)) > 0
    line = lambda a: (a.astype(float) / 255) ** 2.2
    P, A, B = [], [], []
    for y in range(0, h - size + 1, size):
        for x in range(0, 1280 - size + 1, size):
            w = np.s_[y:y + size, x:x + size]
            if full[w].mean() > .8:
                k = full[w]
                P.append(np.median(line(photo[w][k]), 0)), A.append(np.median(line(sun[w][k][:, :3]), 0)), B.append(np.median(line(sky[w][k][:, :3]), 0))
    if len(P) < 40:
        return None
    P, A, B = (np.array(v)[:, ::-1] for v in (P, A, B))         # red, green, blue
    gain = []
    for c in range(3):
        M, y, w = np.c_[A[:, c], B[:, c]], P[:, c], np.ones(len(P))
        start = np.median(y) / max(np.median(M.sum(1)), 1e-3)
        g, tie = np.array([start, start]), .15 * len(P) * np.median(M.sum(1)) ** 2
        for _ in range(12):
            K = np.array([[1., -1.]])                           # sun and sky differ only as far as the photo asks for it
            g = np.linalg.solve(M.T @ (M * w[:, None]) + tie * K.T @ K + 1e-6 * np.eye(2), M.T @ (y * w))
            r = np.abs(y - M @ g)
            w = 1 / np.maximum(1, r / (1.5 * np.median(r) + 1e-4))
        gain.append(np.clip(g, .02, 5))
    return {'sun': [round(float(g[0]), 3) for g in gain], 'sky': [round(float(g[1]), 3) for g in gain]}


def main():
    a = argparse.ArgumentParser()
    a.add_argument('out'), a.add_argument('ids', nargs='*'), a.add_argument('--poses'), a.add_argument('--pictures'), a.add_argument('--light', action='store_true')
    o = a.parse_args()
    items = [i for i in sites(o.poses).values() if not o.ids or i['id'] in o.ids]
    groups = [items[k:k + 5] for k in range(0, len(items), 5)]
    with ProcessPoolExecutor(4) as pool:
        fits = pool.map(fit, items)
        pictures, kept = {}, ROOT / 'tools/ar/simulation_light.json'
        lights = json.loads(kept.read_text(encoding='utf8')) if kept.exists() else {}
        if o.light:
            for g in groups:
                sun, sky = drawn(g, only='sun'), drawn(g, only='sky')
                for i in g:
                    found = None if (ROOT / f"assets/ar/{i['id']}/texture.webp").exists() else light_of(i, sun[i['id']], sky[i['id']])
                    lights.pop(i['id'], None)
                    if found:
                        lights[i['id']] = found
            kept.write_text('{\n' + ',\n'.join(f' {json.dumps(k)}: {json.dumps(v)}' for k, v in sorted(lights.items())) + '\n}\n', encoding='utf8', newline='\n')
        for i in items:
            i['photoLight'] = lights.get(i['id'])
        for g in groups:
            pictures.update(drawn(g))
        out = {i['id']: {'fit': f, 'colour': colour(i, telling(i, pictures[i['id']])), 'stones': stones(i, telling(i, pictures[i['id']])), 'light': i['photoLight']} for i, f in zip(items, fits)}
    if o.pictures:
        Path(o.pictures).mkdir(parents=True, exist_ok=True)
        for i in items:
            p = pictures[i['id']].astype(float)
            photo = cv2.resize(cv2.imread(i['photo']), (1280, p.shape[0]), interpolation=cv2.INTER_AREA).astype(float)
            mixed = p[..., :3] * (p[..., 3:] / 255) + photo * (1 - p[..., 3:] / 255)
            cv2.imwrite(str(Path(o.pictures) / f"{i['id']}.jpg"), np.hstack([photo, mixed]).astype('u1'), [cv2.IMWRITE_JPEG_QUALITY, 82])
    Path(o.out).write_text('{\n' + ',\n'.join(f' {json.dumps(k)}: {json.dumps(v)}' for k, v in out.items()) + '\n}\n', encoding='utf8', newline='\n')
    for k, v in out.items():
        f, c = v['fit'], v['colour']
        print(f"{k:42} shift {str(f.get('shift')):10} {f.get('shift_cm', '-')!s:>6} cm  seen {f.get('seen', '-')!s:>5}  colour {c.get('overall', '-')!s:>5} photo {c.get('photo')} model {c.get('model')}")


if __name__ == '__main__':
    main()
