"""Write docs/ar/progress/FILES.md: every file added, changed or removed since the backup in backups/.
Usage: python -X utf8 tools/ar/files_list.py
"""
import collections
import zipfile
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SKIP = {'build', '.dart_tool', '.gradle', '.idea', 'backups', '__pycache__', '.cxx', '.kotlin'}
backup = ROOT / 'backups' / 'tourathi_2026-12-25_before_ar_expansion.zip'
old = {i.filename.replace('\\', '/'): i.CRC for i in zipfile.ZipFile(backup).infolist() if not i.is_dir()}
new = {}
for p in ROOT.rglob('*'):
    r = p.relative_to(ROOT)
    if p.is_file() and not SKIP & set(r.parts):
        new[r.as_posix()] = zlib.crc32(p.read_bytes())
old = {k: v for k, v in old.items() if not SKIP & set(k.split('/'))}
groups = {'Added': sorted(set(new) - set(old)), 'Changed': sorted(k for k in new if k in old and new[k] != old[k]), 'Removed': sorted(set(old) - set(new))}
out = ['# Files of the AR expansion', '', f'Compared with `backups/{backup.name}`. Written by `tools/ar/files_list.py`. Paths start at `{ROOT}`.', '']
for title, files in groups.items():
    out += [f'## {title}: {len(files)}', '']
    photos = [f for f in files if f.startswith('assets/images/')]
    by = collections.defaultdict(list)
    for f in files:
        if f not in photos:
            by[f.rpartition('/')[0] or '.'].append(f.rpartition('/')[2])
    if photos:
        out.append(f'- `assets/images/`: {len(photos)} photographs made smaller by `tools/shrink_images.py`')
    out += [f"- `{d}/`: {', '.join(f'`{n}`' for n in ns)}" for d, ns in sorted(by.items())] + ['']
(ROOT / 'docs/ar/progress/FILES.md').write_text('\n'.join(out), encoding='utf8', newline='\n')
print({k: len(v) for k, v in groups.items()})
