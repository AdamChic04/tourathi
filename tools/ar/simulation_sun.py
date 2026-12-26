"""Finds the direction of the sun in a simulation photo from light and shade on the standing stones.

Every direction is drawn with its shadows and compared with the photo. The direction is only a proposal: look at the picture before using it.
Usage: python -X utf8 tools/ar/simulation_sun.py <picture folder> <ids>
"""
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import cv2
import numpy as np

import simulation_match as m


def error(item, sun, sky, stone, photo, size=16):
    """Typical difference in brightness (natural log) after the best strength of sun and sky and one factor per kind of stone."""
    line = lambda a: (a.astype(float) / 255) ** 2.2
    grey = lambda a: a @ [.07, .72, .21]
    full = cv2.erode((sky[..., 3] > 250).astype('u1'), np.ones((7, 7))) > 0
    P, A, B, K = [], [], [], []
    for y in range(0, sun.shape[0] - size + 1, size):
        for x in range(0, 1280 - size + 1, size):
            w = np.s_[y:y + size, x:x + size]
            if full[w].mean() > .8:
                k = full[w]
                P.append(grey(np.median(line(photo[w][k]), 0))), A.append(grey(np.median(line(sun[w][k][:, :3]), 0)))
                B.append(grey(np.median(line(sky[w][k][:, :3]), 0))), K.append(np.bincount(stone[w][k] % 1000003).argmax())
    P, A, B = (np.array(v) for v in (P, A, B))
    K = np.unique(K, return_inverse=True)[1]
    best = 9
    for share in (.3, .6, 1, 1.6, 2.5, 4, 7):
        r = np.log(P + .002) - np.log(share * A + B + .002)
        middle = np.median(r)
        for k in range(K.max() + 1):                    # stones may be a little lighter or darker than the palette says, not much
            r[K == k] -= middle + np.clip(np.median(r[K == k]) - middle, -.25, .25)
        best = min(best, float(np.mean(np.minimum(np.abs(r), .8))))
    return best


def search(item):
    h = round(item['height'])
    photo = cv2.resize(cv2.imread(item['photo']), (1280, h), interpolation=cv2.INTER_AREA)
    stone = m.kinds(item, h)
    sky = m.drawn([item], only='sky')[item['id']]

    def test(directions):
        items = [{**item, 'id': item['id'], 'sun': d} for d in directions]
        return [(error(item, m.drawn([i], only='sun')[item['id']], sky, stone, photo), i['sun']) for i in items]

    def of(azimuth, height):
        a, e = np.radians([azimuth, height])
        return [round(float(v), 3) for v in (np.cos(e) * np.sin(a), np.sin(e), np.cos(e) * np.cos(a))]
    first = [of(a, e) for a in range(0, 360, 30) for e in (25, 50)]
    now = error(item, m.drawn([item], only='sun')[item['id']], sky, stone, photo)
    with ThreadPoolExecutor(5) as pool:
        found = sorted(sum(pool.map(test, [[d] for d in first]), []))
        x, y, z = found[0][1]
        a, e = np.degrees(np.arctan2(x, z)), np.degrees(np.arcsin(y))
        found = sorted(found + sum(pool.map(test, [[of(a + i, max(10, e + j))] for i in (-15, 0, 15) for j in (-12, 0, 12) if i or j]), []))
    return now, found


if __name__ == '__main__':
    folder = Path(sys.argv[1])
    folder.mkdir(parents=True, exist_ok=True)
    every = m.sites()
    for i in sys.argv[2:]:
        now, found = search(every[i])
        print(f"{i}: now {now:.3f} {every[i]['sun']}", ' '.join(f'{e:.3f} {s}' for e, s in found[:5]), flush=True)
