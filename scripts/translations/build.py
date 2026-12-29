"""Makes assets/i18n/<code>.json and the language list from hand/ and machine/.

A written translation always wins over a computer's. A language that nobody
wrote is only offered when most of its texts are there."""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / 'assets/i18n'
ENOUGH = .9


def read(p):
    return json.loads(p.read_text(encoding='utf-8')) if p.exists() else {}


en = read(OUT / 'en.json')
hand = {p.stem: read(p) for p in (HERE / 'hand').glob('*.json')}
machine = {p.stem: read(p) for p in (HERE / 'machine').glob('*.json')}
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
for code in sorted(set(hand) | set(machine)):
    words = {**machine.get(code, {}), **hand.get(code, {})}
    row = [words.get(s) for s in en]
    share = sum(t is not None for t in row) / len(en)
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
