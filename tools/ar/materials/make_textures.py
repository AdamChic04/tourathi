"""Makes the two shared surface pictures of the AR models: assets/ar/materials/color.webp and surface.webp.

Each is a column of square tiles, one per material. The colour of a stone comes from the model, so color.webp holds
only how the surface differs from its own average (128 = average, twice as bright = 255). surface.webp holds the slope
of the surface (red: along u, green: along v) and its roughness (blue).
Photographed surfaces: Poly Haven (polyhaven.com), CC0. Marble and mosaic are drawn here.
Usage: python -X utf8 tools/ar/materials/make_textures.py <folder for downloads>
"""
import json
import sys
import urllib.request
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'assets/ar/materials'
SIZE = 512
# name: (Poly Haven surface, contrast of the colour, strength of the relief, limit). The order is the material number in the models.
# The limit holds back lichen and dark holes: the buildings are shown in use, not as ruins.
LAYERS = [('limestone', 'rock_2', .32, .50, .13), ('sandstone', 'sandstone_cracks', .40, .38, .13), ('basalt', 'rock_3', .70, .70, .34), ('marble', None, 1, 1, 1),
          ('plaster', 'grey_plaster_02', .35, .45, .10), ('wood', 'old_planks_02', .85, .8, .9), ('tile', 'red_sand', .8, .5, .5), ('mosaic', None, 1, 1, 1),
          ('earth', 'dirt_floor', .8, .8, .4), ('smooth', 'plastered_wall_03', .55, .35, .2)]


def fetch(name, folder):
    """The 1K pictures of one Poly Haven surface."""
    agent = {'User-Agent': 'heritage-ar-research/1.0'}
    get = lambda url: urllib.request.urlopen(urllib.request.Request(url, headers=agent), timeout=90).read()
    out = {}
    listing = folder / f'{name}.json'
    if not listing.exists():
        listing.write_bytes(get(f'https://api.polyhaven.com/files/{name}'))
    files = json.loads(listing.read_text(encoding='utf8'))
    for key in ('Diffuse', 'nor_gl', 'Rough', 'AO'):
        if key in files:
            url = files[key]['1k']['jpg']['url']
            assert url.startswith('https://dl.polyhaven.org/')
            path = folder / f'{name}_{key}.jpg'
            if not path.exists():
                path.write_bytes(get(url))
            out[key] = cv2.imread(str(path)).astype(np.float32) / 255
    return out


def small(image):
    return cv2.resize(image, (SIZE, SIZE), interpolation=cv2.INTER_AREA)


def level(image, width=.22):
    """Takes out broad light and dark areas, which would show as a repeating pattern on a long wall."""
    pad = SIZE // 2
    wide = np.pad(image, ((pad, pad), (pad, pad), (0, 0)), 'wrap')
    broad = cv2.GaussianBlur(wide, (0, 0), SIZE * width)[pad:-pad, pad:-pad]
    return image / np.maximum(broad, 1e-3)


def waves(rng, octaves=6, first=3):
    """Smooth noise that repeats at the edges."""
    out = np.zeros((SIZE, SIZE), np.float32)
    for o in range(octaves):
        n = first * 2 ** o
        g = rng.standard_normal((n, n)).astype(np.float32)
        g = np.pad(g, 3, 'wrap')
        k = (SIZE // n + 1)
        big = cv2.resize(g, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC)[3 * k:-3 * k, 3 * k:-3 * k]
        out += cv2.resize(big, (SIZE, SIZE), interpolation=cv2.INTER_AREA) / 1.9 ** o
    return out / out.std()


def slope(height, strength):
    dx = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * strength
    dy = (np.roll(height, 1, 0) - np.roll(height, -1, 0)) * strength
    n = np.sqrt(1 + dx * dx + dy * dy)
    return -dx / n, -dy / n


def marble():
    rng = np.random.default_rng(4)
    a, b, c = waves(rng), waves(rng), waves(rng, 3)
    vein = np.exp(-(np.abs(a + .35 * b) / .055) ** .8) * np.clip(.5 + .5 * c, 0, 1)
    cloud = 1 + .035 * waves(rng, 4, 2)
    ratio = np.stack([cloud * (1 - .30 * vein), cloud * (1 - .31 * vein), cloud * (1 - .34 * vein)], 2)      # blue, green, red
    x, y = slope(waves(rng, 5, 8), .01)
    return ratio, x, y, np.full((SIZE, SIZE), .5, np.float32)


def mosaic(count=48):
    """Small stone cubes, set by hand: each with its own tint, tilt and slightly crooked joints."""
    rng = np.random.default_rng(9)
    yy, xx = np.mgrid[0:SIZE, 0:SIZE] / SIZE * count
    jx, jy = waves(rng, 3, 6) * .07, waves(rng, 3, 6) * .07
    u, v = xx + jx, yy + jy
    i, j = np.floor(u).astype(int) % count, np.floor(v).astype(int) % count
    fu, fv = u - np.floor(u), v - np.floor(v)
    pick = lambda spread: rng.normal(0, spread, (count, count))
    edge = np.minimum(np.minimum(fu, 1 - fu) + pick(.03)[j, i], np.minimum(fv, 1 - fv) + pick(.03)[j, i])
    face = np.clip((edge - .05) / .06, 0, 1)
    tint = 1 + pick(.10)[j, i]
    warm = pick(.03)[j, i]
    ratio = np.stack([tint * (1 - warm), tint, tint * (1 + warm)], 2) * (.62 + .38 * face)[..., None]
    x, y = slope(face * .9, .5)
    x, y = x + pick(.05)[j, i] * face, y + pick(.05)[j, i] * face
    return ratio, x, y, .85 - .35 * face


def main(folder):
    folder.mkdir(parents=True, exist_ok=True)
    colors, surfaces = [], []
    for name, source, contrast, relief, limit in LAYERS:
        if source:
            p = {k: small(v) for k, v in fetch(source, folder).items()}
            linear = p['Diffuse'] ** 2.2 * p.get('AO', np.ones((SIZE, SIZE, 3), np.float32)) ** .7
            ratio = level(linear, .5 if name == 'wood' else .22)
            grey = ratio.mean(2, keepdims=True)
            ratio = grey + (ratio - grey) * .5
            deep = np.log(np.maximum(ratio, .02)) * contrast
            ratio = np.exp(limit * np.tanh(deep / limit))
            nx, ny = (p['nor_gl'][..., 2] * 2 - 1) * relief, (p['nor_gl'][..., 1] * 2 - 1) * relief
            rough = p['Rough'][..., 0]
        else:
            ratio, nx, ny, rough = marble() if name == 'marble' else mosaic()
        ratio = ratio / ratio.mean((0, 1))
        colors.append(np.clip(ratio * 128, 0, 255))
        rough = np.clip(rough / rough.mean() * .5, 0, 1)            # relative again: the model holds the average
        surfaces.append(np.stack([rough, ny * .5 + .5, nx * .5 + .5], 2) * 255)
        print(f'{name:10} contrast {ratio.std():.2f} relief {np.std(nx):.2f}')
    OUT.mkdir(parents=True, exist_ok=True)
    for file, tiles, quality in (('color', colors, 86), ('surface', surfaces, 88)):
        data = cv2.imencode('.webp', np.vstack(tiles).round().astype('u1'), [cv2.IMWRITE_WEBP_QUALITY, quality])[1]
        (OUT / f'{file}.webp').write_bytes(data.tobytes())
        print(file, len(data) // 1000, 'KB')


if __name__ == '__main__':
    main(Path(sys.argv[1]))
