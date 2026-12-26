"""Make the app's photographs smaller: at most 1280 pixels on the long side, WebP or JPEG quality 76.

A file is replaced only when that saves at least a fifth. Names and formats stay the same. The larger
originals are in backups/tourathi_2026-12-25_before_ar_expansion.zip. Running it again changes little.
Usage: python tools/shrink_images.py [--write]
"""
import sys
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1] / 'assets' / 'images'
LONG, QUALITY = 1280, 76


def main(write):
    before = after = changed = 0
    worst = []
    for path in sorted(p for p in ROOT.rglob('*') if p.suffix.lower() in ('.webp', '.jpg', '.jpeg')):
        raw = path.read_bytes()
        before += len(raw)
        after += len(raw)
        image = cv2.imdecode(np.frombuffer(raw, np.uint8), cv2.IMREAD_UNCHANGED)
        if image is None or image.ndim != 3 or image.shape[2] != 3:
            continue
        scale = LONG / max(image.shape[:2])
        small = cv2.resize(image, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA) if scale < 1 else image
        kind, flag = ('.webp', cv2.IMWRITE_WEBP_QUALITY) if path.suffix.lower() == '.webp' else ('.jpg', cv2.IMWRITE_JPEG_QUALITY)
        new = cv2.imencode(kind, small, [flag, QUALITY])[1].tobytes()
        if len(new) > .8 * len(raw):
            continue
        worst.append((cv2.PSNR(small, cv2.imdecode(np.frombuffer(new, np.uint8), cv2.IMREAD_COLOR)), path.name))
        after += len(new) - len(raw)
        changed += 1
        if write:
            path.write_bytes(new)
    print(f'{changed} files, {before / 2**20:.1f} -> {after / 2**20:.1f} MB; lowest quality', [(round(q, 1), n) for q, n in sorted(worst)[:4]])


if __name__ == '__main__':
    main('--write' in sys.argv)
