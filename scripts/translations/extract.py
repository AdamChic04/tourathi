"""Collects every English text of the app into assets/i18n/en.json.

The code writes English next to Arabic, so a text is found by its Arabic twin,
or because it is passed to tr(). Run it after changing texts, then build.py.
"""
import glob
import json
import re
from pathlib import Path

from dart_text import AR, groups, key, text

ROOT = Path(__file__).resolve().parents[2]
SKIP = re.compile(r'features/(ar|petra_ar|ruins_ar)/|core/i18n/')
found: dict[str, str] = {}


def add(s, where):
    s = s or ''
    if re.search('[A-Za-z]{2}', s) and s not in found:
        found[s] = where


def scan(t, name):
    g = groups(t)

    def src(i):
        return t[g[i][1]:g[i][2]] if 0 <= i < len(g) else ''

    def ar(i):
        return 0 <= i < len(g) and g[i][0] == 'str' and AR.search(text(g[i][3]))

    def en(i):
        return 0 <= i < len(g) and g[i][0] == 'str' and not ar(i)

    for i, k in enumerate(g):
        if k[0] == 'str':
            for kind, code in k[3]:
                if kind == 'exp' and ("'" in code or '"' in code):
                    scan(code, name)
        if not en(i):
            continue
        s, values = key(k[3])
        if src(i - 1) == '(' and src(i - 2) in ('tr', 'trSafe'):
            add(s, name)
        elif src(i - 1) in ('?', ':') and inside_tr(src, i):
            add(s, name)  # tr(one ? 'a' : 'b')
        elif values:
            continue
        elif src(i + 1) == ',' and ar(i + 2):
            add(s, name)
        elif src(i + 1) == ',' and en(i + 2) and src(i + 3) == ',' and ar(i + 4) and src(i + 5) == ',' and ar(i + 6):
            add(s, name)  # (title, body, Arabic title, Arabic body)
            add(text(g[i + 2][3]), name)
        elif src(i - 1) == ':' and g[i - 2][0] == 'id' and src(i - 2) != 'name':
            field = src(i - 2)
            if any(src(j) == field + 'Ar' and src(j + 1) == ':' for j in range(i, min(len(g), i + 40))):
                add(s, name)


def inside_tr(src, i):
    """Whether an open "tr(" encloses token i."""
    depth = 0
    for j in range(i - 1, max(0, i - 25), -1):
        if src(j) == ')':
            depth += 1
        elif src(j) == '(':
            if depth == 0:
                return src(j - 1) == 'tr'
            depth -= 1
        elif src(j) in (';', '{', '}'):
            return False
    return False


for f in sorted(glob.glob(str(ROOT / 'lib/**/*.dart'), recursive=True)):
    if not SKIP.search(f):
        scan(open(f, encoding='utf-8').read(), str(Path(f).relative_to(ROOT / 'lib')))

data = ROOT / 'assets/data'
places = json.loads((data / 'tourathi_curated_destinations.json').read_text(encoding='utf-8'))['places']
for p in places:
    d = p.get('description')
    add(d.get('en') if isinstance(d, dict) else d, 'places')
    spot = f"{p['locality']}, " if p.get('locality') else ''
    add(f"{p['governorate']} Governorate, {spot}Jordan", 'places')
    add((p.get('opening_hours') or {}).get('text_en'), 'hours')
    for price in p.get('prices') or []:
        add(price.get('label_en'), 'prices')
        add(price.get('conditions_en'), 'prices')
for w in json.loads((data / 'creative_workshops_abdali.json').read_text(encoding='utf-8')):
    add(w['description'], 'workshops')

for s in json.loads((data / 'heritage_shops.json').read_text(encoding='utf-8'))['shops']:
    add(s['text'], 'gift shops')

for s in ('Jordan', 'Admission', 'A description is not available in the mapped source data.'):
    add(s, 'places')

if __name__ == '__main__':
    out = ROOT / 'assets/i18n/en.json'
    out.parent.mkdir(exist_ok=True)
    out.write_text('[\n' + ',\n'.join(json.dumps(s, ensure_ascii=False) for s in found) + '\n]\n', encoding='utf-8')
    print(len(found), 'texts')
