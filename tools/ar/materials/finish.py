"""Last step for every AR model, called by write_glb: what each surface is made of, its masonry and its light.

- material: from palette.json, by the colour the build script used. The colour may be corrected there too.
- masonry: joints drawn as thin geometry are replaced by rows of blocks that the shader draws, with the same heights.
- light: Bake.java works out how open each point is and how much light other surfaces send back.
"""
import hashlib
import inspect
import json
import shutil
import subprocess
import sys
import tempfile
import time
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
JAVA = Path('C:/Program Files/Android/Android Studio/jbr/bin/java.exe')
# The order of make_textures.LAYERS.
MATERIALS = ['limestone', 'sandstone', 'basalt', 'marble', 'plaster', 'wood', 'tile', 'mosaic', 'earth', 'smooth']
SAME = {'painted_plaster': 'plaster', 'roof_tile': 'tile', 'brick': 'tile', 'paving': 'limestone', 'metal': 'smooth', 'water': 'smooth', 'cloth': 'smooth'}
STONES = {'limestone', 'sandstone', 'basalt', 'marble', 'brick'}
MOST = 7                                        # kinds of masonry in one model
GROUND = 80                                     # evidence below this is the ground, not the building


def joint_colors():
    """Wall colour of every joint colour that the running build script has set."""
    found = {}
    for module in list(sys.modules.values()):
        table = getattr(module, 'JOINTS', None)
        if isinstance(table, dict):
            for wall, joint in table.items():
                found.setdefault(tuple(joint), set()).add(tuple(wall))
    return found


def pieces(count, f):
    """Number of the separate piece each vertex belongs to."""
    pairs = np.r_[f[:, :2], f[:, 1:]]
    return connected_components(coo_matrix((np.ones(len(pairs)), pairs.T), (count, count)), directed=False)[1]


def extents(v, label, total):
    low, high = np.full((total, 3), 1e9), np.full((total, 3), -1e9)
    np.minimum.at(low, label, v)
    np.maximum.at(high, label, v)
    return low, high


def take_joints(v, n, c, f, joints):
    """Splits the thin joint lines from the walls. Returns the faces to keep and the lines: wall colours, normal, plane, y or None, length."""
    label = pieces(len(v), f)
    total = label.max() + 1
    low, high = extents(v, label, total)
    size = high - low
    first = np.unique(label, return_index=True)[1]
    colors = [tuple(int(k) for k in c[i, :3]) for i in first]
    side = np.sort(size, 1)
    thin = side[:, 1] <= .035           # also the short ends beside a round window head, or they stay as stray dashes
    long = side[:, 2] > 4 * np.maximum(side[:, 1], .004)
    upright = np.abs(n[first, 1]) < .3
    is_joint = np.array([thin[k] and upright[k] and colors[k] in joints for k in range(total)], bool)
    lines = []
    for k in np.flatnonzero(is_joint):
        if not long[k]:
            continue
        m = n[first[k]]
        middle = (low[k] + high[k]) / 2
        level = size[k, 1] <= .035
        lines.append((joints[colors[k]], tuple(np.round(m, 1) + 0.0), float(middle @ m), float(middle[1]) if level else None, float(side[k, 2])))
    return f[~is_joint[label[f[:, 0]]]], lines


def rows(lines):
    """Course height and starting level for each wall plane, from the level joints."""
    planes = defaultdict(list)
    for walls, normal, plane, y, length in lines:
        if y is not None:
            for wall in walls:
                planes[wall, normal, round(plane * 5)].append((y, length))
    out = {}
    for key, found in planes.items():
        ys = np.unique(np.round([y for y, _ in found], 3))
        gaps = np.diff(ys)
        gaps = gaps[gaps > .12]
        if len(gaps) == 0:
            continue
        step = float(np.median(gaps[gaps < 1.5 * gaps.min()]))
        turn = np.exp(2j * np.pi * ys / step).mean()
        if abs(turn) > .8:                      # really one regular set of rows
            out[key] = (round(step, 3), round(float(np.angle(turn) / (2 * np.pi) % 1) * step, 3), sum(k for _, k in found))
    return out


def walls_of(v, n, c, f, usable):
    """Groups touching pieces of the same wall. Returns a group number per vertex (-1: not a wall face) and the groups' sizes."""
    tri_n = n[f]
    turn = np.arccos(np.clip(np.einsum('ij,ij->i', tri_n[:, 0], tri_n[:, 1]), -1, 1)) + np.arccos(np.clip(np.einsum('ij,ij->i', tri_n[:, 1], tri_n[:, 2]), -1, 1))
    way = np.linalg.norm(v[f[:, 1]] - v[f[:, 0]], axis=1) + np.linalg.norm(v[f[:, 2]] - v[f[:, 1]], axis=1)
    round_part = turn * 1.4 > way               # radius under 1.4 m: columns and mouldings, not walls
    bad = np.zeros(len(v), bool)
    bad[f[round_part].ravel()] = True
    ok = usable & ~bad & (np.abs(n[:, 1]) < .3)
    label = pieces(len(v), f)
    spoiled = np.zeros(label.max() + 1, bool)
    spoiled[label[~ok]] = True
    ok &= ~spoiled[label]
    at = np.flatnonzero(ok)
    if len(at) == 0:
        return np.full(len(v), -1), None, None
    # Corners closer than 1 cm, facing the same way and of the same colour, belong together. A grid would part some neighbours at its lines.
    a = label[at]
    near = cKDTree(np.c_[v[at], np.round(n[at] * 4), c[at, :3]]).query_pairs(.01, output_type='ndarray')
    graph = coo_matrix((np.ones(len(near)), (a[near[:, 0]], a[near[:, 1]])), [label.max() + 1] * 2)
    group = connected_components(graph, directed=False)[1]
    out = np.full(len(v), -1)
    out[at] = np.unique(group[a], return_inverse=True)[1]
    low, high = extents(v[at], out[at], out.max() + 1)
    return out, low, high


def java(name, memory, *files):
    """Runs Bake or Order. Compiled once, into the computer's temporary folder."""
    source = (HERE / f'{name}.java').read_bytes()
    folder = Path(tempfile.gettempdir()) / f'tourathi_{name}_{hashlib.sha1(source).hexdigest()[:12]}'
    if not (folder / f'{name}.class').exists():
        with tempfile.TemporaryDirectory(dir=tempfile.gettempdir()) as fresh:
            subprocess.run([str(JAVA.with_name('javac.exe')), '-d', fresh, str(HERE / f'{name}.java')], check=True)
            folder.mkdir(exist_ok=True)
            for made in sorted(Path(fresh).glob('*.class'), key=lambda x: x.stem == name):      # the main class last
                shutil.copy(made, folder / made.name)
    slot = wait_for_turn()
    try:
        run_java(folder, name, memory, files)
    finally:
        slot.rmdir()


def wait_for_turn(places=2):
    """At most two heavy calculations at a time on this computer, also when several people or programs build models."""
    while True:
        for i in range(places):
            slot = Path(tempfile.gettempdir()) / f'tourathi_bake_{i}'
            try:
                slot.mkdir()
                return slot
            except FileExistsError:
                try:
                    if time.time() - slot.stat().st_mtime > 300:       # left behind by a program that was stopped
                        slot.rmdir()
                except OSError:
                    pass
        time.sleep(.5)


def run_java(folder, name, memory, files):
    subprocess.run([str(JAVA), f'-Xmx{memory}m', '-Djava.util.concurrent.ForkJoinPool.common.parallelism=6', '-cp', str(folder), name, *map(str, files)], check=True)


def bake(v, n, albedo, f, solid):
    """Openness and light from other surfaces for every corner; equal corners are worked out once."""
    _, first, new = np.unique(np.c_[np.round(v * 1000), np.round(n * 20), np.round(albedo * 100)].astype('i4'), axis=0, return_index=True, return_inverse=True)
    new = new.ravel()
    v, n, albedo, f = v[first], n[first], albedo[first], new[f]
    with tempfile.TemporaryDirectory() as folder:
        source, result = Path(folder) / 'in.bin', Path(folder) / 'out.bin'
        source.write_bytes(np.array([len(v), len(f)], '<i4').tobytes() + v.astype('<f4').tobytes() + n.astype('<f4').tobytes()
                           + albedo.astype('<f4').tobytes() + f.astype('<i4').tobytes() + solid.astype('u1').tobytes())
        java('Bake', 1200, source, result)
        return np.fromfile(result, '<f4').reshape(-1, 2)[new]


def lit(v, n, albedo, f, solid):
    """bake(), corrected for large pieces whose corners are hidden under a roof or a floor while their middle is in the open:
    without this a whole strip of wall would be as dark as its ends."""
    a, b, d = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
    long = np.maximum(np.linalg.norm(b - a, axis=1), np.maximum(np.linalg.norm(d - b, axis=1), np.linalg.norm(a - d, axis=1)))
    big = np.flatnonzero(long > 1.0)
    if not len(big):
        return bake(v, n, albedo, f, solid)
    middle = v[f[big]].mean(1)
    facing = n[f[big]].mean(1)
    facing /= np.maximum(np.linalg.norm(facing, axis=1), 1e-6)[:, None]
    # Middles are extra points that no triangle uses.
    light = bake(np.r_[v, middle], np.r_[n, facing], np.r_[albedo, albedo[f[big, 0]]], f, solid)
    light, wanted = light[:len(v)].copy(), light[len(v):]
    _, same = np.unique(np.c_[np.round(v * 200), np.round(n * 20)].astype('i4'), axis=0, return_inverse=True)      # corners of neighbours
    same = same.ravel()
    corner = same[f[big]]
    count = np.maximum(np.bincount(corner.ravel(), minlength=same.max() + 1), 1)
    # Openness is only raised. Light from other surfaces is also lowered: a corner against a pillar gets much of it, the wall between hardly any,
    # and without this the wall shines beside every pillar. No corner passes the brightest or darkest middle beside it.
    most, least = np.zeros((len(count), light.shape[1]), light.dtype), np.ones((len(count), light.shape[1]), light.dtype)
    for k in range(light.shape[1]):
        np.maximum.at(most[:, k], corner.ravel(), np.repeat(wanted[:, k], 3))
        np.minimum.at(least[:, k], corner.ravel(), np.repeat(wanted[:, k], 3))
    most, least = np.maximum(most[same], light), np.minimum(least[same], light)
    before = light[:, 0].copy()
    for _ in range(3):
        short = wanted - light[f[big]].mean(1)
        short[:, 0] = np.maximum(short[:, 0], 0)
        for k in range(light.shape[1]):
            light[:, k] += (np.bincount(corner.ravel(), np.repeat(short[:, k], 3), minlength=len(count)) / count)[same]
        light = np.clip(light, least, most)
    # Such light comes from the blocked part of the view only, so it shrinks with it.
    light[:, 1] *= np.clip((1 - light[:, 0]) / np.maximum(1 - before, .02), 0, 1)
    return np.clip(light, 0, 1)


def adapted(open_share, back):
    """Indoors a visitor's eyes get used to the dark, and a camera opens up. The more open a point is, the less it is lifted."""
    back = np.clip(back, .0004, 1)
    lifted = np.maximum(back, .52 * (np.minimum(back, .52) / .52) ** .16)
    indoors = np.clip(1 - 1.25 * open_share, 0, 1)
    return back + (lifted - back) * indoors


def palette_of(name):
    file = HERE / 'palette' / f'{name}.json'
    return json.loads(file.read_text(encoding='utf8')) if file.exists() else {}


def finish(name, lods):
    """lods: (positions, normals, colours, faces, detail) per level. Returns the same with five detail bytes, the masonry table and the draw ranges."""
    palette = palette_of(name)
    colors = {tuple(item['old']): item for item in palette.get('colors', {}).values()}
    joints = joint_colors()
    split = [take_joints(v, n, c, f, joints) for v, n, c, f, _ in lods]
    found = rows(split[0][1])
    best = {}
    for (wall, *_), (step, start, length) in found.items():
        best.setdefault(wall, Counter())[step, start] += length
    kinds, out = [], []

    def kind(step, length, start, joint):
        """Number of a kind of masonry, 1 to 7; close ones are shared."""
        for i, k in enumerate(kinds):
            gap = abs((start - k[2] + step / 2) % step - step / 2)
            if abs(k[0] - step) < .004 and gap < .02 and k[3] == joint:
                return i + 1
        if len(kinds) < MOST:
            kinds.append([step, length, start, joint])
            return len(kinds)
        return 1 + min(range(MOST), key=lambda i: abs(kinds[i][0] - step) + .2 * abs((start - kinds[i][2] + step / 2) % step - step / 2))

    missing = Counter()
    for (v, n, c, f, detail), (kept, _) in zip(lods, split):
        used = np.zeros(len(v), bool)
        used[kept.ravel()] = True
        renumber = np.cumsum(used) - 1
        v, n, c, detail, f = v[used], n[used], c[used].copy(), detail[used], renumber[kept]
        rgb, which = np.unique(c[:, :3], axis=0, return_inverse=True)
        which = which.ravel()
        material = np.zeros(len(v), int)
        block = np.zeros(len(v), int)
        wall_ok = np.zeros(len(v), bool)
        info = []
        for i, old in enumerate(map(lambda k: tuple(int(x) for x in k), rgb)):
            item = colors.get(old)
            here = which == i
            if item is None:
                missing[old] += int(here.sum())
                item = {'class': 'limestone'}
            kind_name = item['class']
            material[here] = MATERIALS.index(SAME.get(kind_name, kind_name))
            info.append(item)
            wall_ok |= here & (kind_name in STONES) & (c[:, 3] >= GROUND)
        group, low, high = walls_of(v, n, c, f, wall_ok)
        if low is not None:
            lead = np.unique(group, return_index=True)
            for g, i in zip(*lead):
                if g < 0:
                    continue
                old, item = tuple(int(x) for x in rgb[which[i]]), info[which[i]]
                rule = item.get('masonry') or {}
                if rule.get('joint') == 'none':
                    continue
                size = high[g] - low[g]
                along = max(size[0], size[2])
                key = (old, tuple(np.round(n[i], 1) + 0.0), round(float(v[i] @ n[i]) * 5))
                rowset = found.get(key) or (max(best[old], key=best[old].get) if old in best else None)
                if rowset is None and not rule.get('course'):
                    continue
                step = rowset[0] if rowset else rule['course']
                start = rowset[1] if rowset else 0.0
                if size[1] < 1.35 * step or along < (.06 if rule.get('narrow') else .3):         # a moulding or a single stone; 'narrow' in the palette: a curved wall in narrow pieces
                    continue
                length = rule.get('length') or min(1.5, max(.5, 1.9 * step))
                block[group == g] = kind(step, length, start, {'tight': .35, 'normal': .7, 'rough': 1.0}[rule.get('joint', 'normal')])
        fresh = c.copy()
        for i, item in enumerate(info):
            if item.get('new'):
                fresh[which == i, :3] = item['new']
        linear = (fresh[:, :3] / 255.0) ** 2.2 @ [.2126, .7152, .0722]
        light = lit(v, n, linear, f, c[f[:, 0], 3] >= 20)
        # How open the same corner is today, when only the standing stones and the ground are left.
        # 'stands' in the palette file: 170 where a vault still stands although its height was never published; lost plaster never counts.
        level = c[f[:, 0], 3]
        lost = np.isin(which[f[:, 0]], [i for i, item in enumerate(info) if 'plaster' in item['class']]) & (level < 255)
        today = lit(v, n, linear, f, (level >= palette.get('stands', 255)) & ~lost | (level >= 20) & (level < GROUND))[:, 0]
        # In a building of dark stone the eye opens wider.
        mean = max(float(linear[c[:, 3] >= GROUND].mean()), .02)
        open_eye = 1 + (min(max((.32 / mean) ** .6, 1), 2.0) - 1) * np.clip(1 - 1.25 * light[:, 0], 0, 1)
        rough = np.array([item.get('roughness', -1) for item in info])[which]
        rough = np.where(rough > 0, rough * 255, detail[:, 1])
        packed = np.c_[light[:, 0] * 255, rough, np.sqrt(np.clip(adapted(*light.T) * open_eye, 0, 1)) * 255, material + 16 * block, today * 127]
        out.append((v, n, fresh, f, np.clip(np.round(packed), 0, 255).astype('u1')))
    if missing:
        print('  no material given for', dict(missing.most_common(12)))
    done = [tidy(*mesh) for mesh in out]
    return [mesh for mesh, _ in done], [[round(float(x), 3) for x in k] for k in kinds], [ends for _, ends in done]


def tidy(v, n, c, f, detail):
    """Merges equal corners, sorts the triangles from the surest evidence to the ground, and orders each group for speed.
    Returns the mesh and the number of indices up to the end of: measured, inferred, hypothetical, platform, ground."""
    normal = np.round(n * 127).astype('i1')
    every = np.c_[np.round(v * 2000).astype('<i4'), normal, c.astype('i4'), detail.astype('i4')]
    _, first, new = np.unique(every, axis=0, return_index=True, return_inverse=True)
    f = new.ravel()[f]
    v, n, c, detail = v[first], n[first], c[first], detail[first]
    f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 2] != f[:, 0])]
    level = np.digitize(c[f[:, 0], 3], [20, 80, 128, 212])          # 0 ground, 1 platform, 2 hypothetical, 3 inferred, 4 measured
    f = f[np.argsort(-level, kind='stable')]
    ends = [int((level >= k).sum()) for k in (4, 3, 2, 1, 0)]
    with tempfile.TemporaryDirectory() as folder:
        source, result = Path(folder) / 'in.bin', Path(folder) / 'out.bin'
        source.write_bytes(np.r_[len(v), len(f), len(ends), ends, f.ravel()].astype('<i4').tobytes())
        java('Order', 600, source, result)
        g = np.fromfile(result, '<i4').reshape(-1, 3)
    assert len(g) == len(f) and np.array_equal(np.sort(np.sort(g, 1).view('i4,i4,i4').ravel()), np.sort(np.sort(f, 1).astype('i4').view('i4,i4,i4').ravel()))
    order = np.unique(g.ravel(), return_index=True)                  # corners in the order in which they are used
    order = order[0][np.argsort(order[1])]
    place = np.zeros(len(v), int)
    place[order] = np.arange(len(order))
    return (v[order], n[order], c[order], place[g], detail[order]), [k * 3 for k in ends]


def colors_of(script_module):
    """Every colour constant a build script uses, by name (for writing palette.json)."""
    return {k: tuple(x) for k, x in inspect.getmembers(script_module) if isinstance(x, tuple) and len(x) == 3 and all(isinstance(i, int) and 0 <= i <= 255 for i in x) and k.isupper()}
