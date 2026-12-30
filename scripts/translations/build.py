"""Makes assets/i18n/<code>.json and the language list from hand/ and machine/.

A written translation always wins over a computer's. A language that nobody
wrote is only offered when most of its texts are there."""
import json
import re
import sys
import unicodedata
from pathlib import Path

from fixes import FIXES, NOT_GOOD_ENOUGH, REPLACE
from machine import one_alphabet

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / 'assets/i18n'
ENOUGH = .85
# The page where a missing or wrong word about allergies could hurt someone.
NEEDED = ['Vegan', 'Meat and fish', 'Dairy', 'Eggs', 'Wheat', 'Nuts', 'Sesame']


def read(p):
    return json.loads(p.read_text(encoding='utf-8')) if p.exists() else {}


HIDES = 'et fi fil ja ko ro sk sq sr vi'.split()
DAYS = re.compile(r'\b(Sat|Sun|Mon|Tue|Wed|Thu|Fri)(\b|s|day|sday|nesday|rsday|urday)')


def glued(text):
    """True when small Latin letters are stuck to a word in another alphabet."""
    return any(c.isalpha() + (unicodedata.category(c)[0] == 'M') and 'LATIN' not in unicodedata.name(c, 'LATIN')
               and 'COMBINING' not in unicodedata.name(c, '') and re.match('[a-z]{3}', text[i + 1:])
               for i, c in enumerate(text))


en = read(OUT / 'en.json')
hand = {p.stem: read(p) for p in (HERE / 'hand').glob('*.json')}
machine = {p.stem: read(p) for p in (HERE / 'machine').glob('*.json')}
for code, words in machine.items():
    for s, w in list(words.items()):
        w = words[s] = re.sub(r'\w*[^\W\da-zA-Z]rathi\b', 'TouRathi', w)
        if code == 'ka':
            # Georgian has no capitals in ordinary writing; many phones lack them.
            w = words[s] = ''.join(chr(ord(c) - 0x1C90 + 0x10D0) if 0x1C90 <= ord(c) <= 0x1CBF else c for c in w)
        if not one_alphabet(s, w, code.split('-')[0]):
            del words[s]
            continue
        # Most languages said "shows" here.
        if s == 'Hides places whose hours we do not know.' and code not in HIDES:
            del words[s]
            continue
        # Opening days: "Saturday–Thursday" became "Monday–Friday" in Slovak.
        if code not in hand and re.search(r'\d', s) and DAYS.search(s):
            del words[s]
            continue
        if code not in ('ja', 'ko', 'th', 'zh') and glued(w):
            del words[s]
            continue
        # The model explained a slot instead of leaving it alone.
        if re.search(r'[(（]\{\d\}', w) and not re.search(r'\(\{\d\}', s):
            del words[s]
            continue
        # Times of day: any word added next to them is wrong.
        if s.startswith('Golden light') and not re.search(r'\{0\}\W{1,3}\{1\}.*\{2\}\W{1,3}\{3\}\D*\{3\}[^\w]*$', w):
            del words[s]
            continue
        # An explanation in brackets that nobody asked for, on a short text.
        if '(' not in s and len(s) < 45 and code not in hand:
            short = re.sub(r'\s+\((?![^)]*\{)([^)]*)\)', lambda m: m[0] if m[1] in s else '', w)
            if short.strip(' .:'):
                w = words[s] = short
        # A title that the model took for the start of a list.
        if not s.rstrip().endswith((':', '：')) and w.endswith((':', '：')):
            words[s] = w.rstrip(' :：')
try:
    from opencc import OpenCC
    to_tw = OpenCC('s2twp').convert
    hand['zh-Hant'] = {k: to_tw(v) for k, v in hand['zh'].items()}
    machine['zh-Hant'] = {k: to_tw(v) for k, v in machine.get('zh', {}).items()}
except ImportError:
    sys.exit('pip install opencc-python-reimplemented')

for p in OUT.glob('*.json'):
    if p.name != 'en.json':
        p.unlink()
offered = {'en', 'ar'}
for code in sorted((set(hand) | set(machine)) - NOT_GOOD_ENOUGH):
    fixes = FIXES.get(code, {}) if code not in hand else {}
    words = {**machine.get(code, {}), **fixes, **hand.get(code, {})}
    for wrong, right in REPLACE.get(code, []):
        words = {s: w.replace(wrong, right) for s, w in words.items()}
    row = [words.get(s) for s in en]
    share = sum(t is not None for t in row) / len(en)
    if code not in hand and not all(s in fixes for s in NEEDED):
        print(f'{code}: the allergy words are not checked, not offered')
        continue
    if code not in hand and share < ENOUGH:
        print(f'{code}: only {share:.0%}, not offered')
        continue
    offered.add(code)
    (OUT / f'{code}.json').write_text(
        '[\n' + ',\n'.join(json.dumps(t, ensure_ascii=False) for t in row) + '\n]\n', encoding='utf-8')

# languages.txt: code|own name|English name|rtl, in the order of the page.
rows = [x.split('|') for x in (HERE / 'languages.txt').read_text(encoding='utf-8').splitlines() if x]
lines = []
for code, name, english, rtl in rows:
    if code not in offered:
        continue
    extra = (', checked: true' if code in hand or code in ('en', 'ar') else '') + (', rtl: true' if rtl else '')
    lines.append(f"  AppLanguage('{code}', '{name}', '{english}'{extra}),")
f = ROOT / 'lib/core/i18n/languages.dart'
t = f.read_text(encoding='utf-8')
t = re.sub(r'(const appLanguages = <AppLanguage>\[\n).*?(\n\];)', lambda m: m[1] + '\n'.join(lines) + m[2], t, flags=re.S)
f.write_text(t, encoding='utf-8')
print(len(lines), 'languages,', round(sum(p.stat().st_size for p in OUT.glob('*.json')) / 1e6, 1), 'MB')
