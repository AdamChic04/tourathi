"""Copy photos matched to a model into the app: tools/ar/add_simulation_photos.py <folder with <id>.json and the photos> [--all]

Each <id>.json holds the photo, its credit and the solved camera. The photo is stored 1600 px wide as WebP,
and the settings go into tools/ar/simulation_poses.json. Run build_app_demo.py --cards afterwards.
"""
import json
import re
import sys
from pathlib import Path

import cv2
import numpy as np

from simulation_sites import POSES, ROOT

KEEP = ('id', 'title', 'by', 'licence', 'page', 'height', 'focal', 'view', 'camera', 'sun', 'errors', 'landmarks_visible', 'check', 'clouds', 'indoor', 'frame', 'markHeight', 'close', 'fade', 'edited', 'cropped', 'top', 'min', 'texts')

# How each photo is shown; the match itself is not touched. indoor: seen from inside, frame: left, right, top and, if needed, bottom of the view,
# min: .5 leaves the guessed parts out because they would block this view,
# landmarks_visible [False]: the visitor's marks are hidden, outside or far away in this photo, so the marking step is left out (check_marks.py),
# clouds: height of the strip mirrored above the photo, fade: softness of its upper edge, top: colours of the added sky.
SHOW = {
    'karak-castle-reception-hall': {'indoor': True}, 'maan-shobak-reception-hall': {'indoor': True}, 'amman-darat-al-funun-church': {'indoor': True},
    'madaba-umm-ar-rasas-st-stephen': {'indoor': True}, 'maan-petra-byzantine-church': {'indoor': True}, 'jerash-cathedral': {'frame': [0, 860, -330, 820]}, 'madaba-mount-nebo-basilica': {'indoor': True, 'frame': [280, 960, -600], 'clouds': 200},
    'mafraq-umm-al-jimal-praetorium': {'markHeight': [1.2, 1.2, 2.95, 1.2]},
    'mafraq-qasr-burqu': {'min': .5}, 'irbid-abila-area-e-church': {'cropped': True, 'landmarks_visible': [False]},
    'maan-petra-temple-winged-lions': {'top': ['#85abd7'] * 5, 'fade': 90, 'landmarks_visible': [False]},
    'maan-jabal-haroun-church': {'top': ['#a4b3c4', '#aab8c7', '#b0bcc9', '#aab8c7', '#a4b3c4'], 'fade': 110},
    'amman-qasr-al-abd': {'edited': True, 'fade': 30},
    'ajloun-castle': {'landmarks_visible': [False]}, 'zarqa-hallabat-mosque': {'landmarks_visible': [False]}, 'jerash-temple-of-zeus': {'landmarks_visible': [False]},
    'aqaba-wadi-ramm-temple-of-allat': {'frame': [60, 1010, -520], 'top': ['#262952', '#2b3058', '#2f355e', '#2f355e', '#2b3058']},
}


def sky(image):
    """Five colours for the sky added above the photo; a column or tree at the edge takes its neighbour's colour."""
    strip = image[:max(3, image.shape[0] // 150)].astype(float)
    parts = np.array([np.median(p.reshape(-1, 3), 0) for p in np.array_split(strip, 5, 1)])
    usual = np.median(parts, 0)
    good = np.flatnonzero(np.abs(parts - usual).sum(1) < 110)
    return ['#%02x%02x%02x' % tuple(int(c) for c in parts[good[np.abs(good - i).argmin()]][::-1]) for i in range(5)]


if __name__ == '__main__':
    folder = Path(sys.argv[1])
    everything = '--all' in sys.argv         # the folder holds every match, so matches missing from it are withdrawn
    order = [e['id'] for e in json.loads((ROOT / 'assets/ar/catalog.json').read_text(encoding='utf8'))['experiences']]
    known = {} if everything else {p['id']: p for p in (json.loads(POSES.read_text(encoding='utf8')) if POSES.exists() else [])}
    for file in sorted(f for f in folder.glob('*.json') if not f.name.endswith(('.texts.json', '.before.json'))):
        pose = json.loads(file.read_text(encoding='utf8'))
        if 'licence' not in pose:                # only a camera: that simulation is described in build_demo.py
            continue
        pose |= SHOW.get(pose['id'], {})
        if pose['id'] not in order:
            print('not in the catalogue yet:', pose['id'])
            continue
        texts = file.with_suffix('.texts.json')
        if texts.exists():
            pose['texts'] = json.loads(texts.read_text(encoding='utf8'))
        assert pose['licence'].startswith(('CC BY', 'CC0', 'Public domain')) and 'NC' not in pose['licence'] and 'ND' not in pose['licence'], pose['licence']
        image = cv2.imread(str(folder.parent / pose['photo']))
        assert abs(image.shape[0] * 1280 / image.shape[1] - pose['height']) < 1.5, (file.name, image.shape, pose['height'])
        if not any(pose.get(k) for k in ('clouds', 'top')):
            pose['top'] = sky(image)
        small = cv2.resize(image, (1600, round(image.shape[0] * 1600 / image.shape[1])), interpolation=cv2.INTER_AREA)
        (ROOT / 'assets/ar_demo' / f"{pose['id']}.webp").write_bytes(cv2.imencode('.webp', small, [cv2.IMWRITE_WEBP_QUALITY, 80])[1].tobytes())
        known[pose['id']] = {k: pose[k] for k in KEEP if k in pose}
    POSES.write_text(json.dumps(sorted(known.values(), key=lambda p: order.index(p['id'])), ensure_ascii=False, indent=1) + '\n', encoding='utf8', newline='\n')
    if everything:
        fixed = set(re.findall(r'"id": "([^"]+)"', (ROOT / 'assets/ar_demo/sites.json').read_text(encoding='utf8'))[:6])
        for f in (ROOT / 'assets/ar_demo').glob('*.webp'):
            if f.stem.removesuffix('-card') not in fixed | set(known):
                f.unlink()
                print('removed', f.name)
    print(len(known), 'matched photos')
