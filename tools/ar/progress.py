"""Keep docs/ar/progress up to date: which of the app's destinations have AR, which are next and why the rest do not suit it.

Decisions are in docs/ar/progress/decisions.json. What is finished is read from the app's own catalogue, so it cannot drift.
Usage: python -X utf8 tools/ar/progress.py
"""
import collections
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'docs/ar/progress'
LABEL = {'done': 'AR in the app', 'improve': 'AR in the app, improvements open', 'todo': 'Suitable, not built yet',
         'research': 'Being checked', 'evidence': 'Not possible yet, evidence missing', 'unsuitable': 'Not suitable'}
ORDER = ('Amman', 'Irbid', 'Zarqa', 'Balqa', 'Madaba', 'Jerash', 'Ajloun', 'Mafraq', 'Karak', 'Tafileh', 'Ma’an', 'Aqaba')


def rows():
    data = json.loads((ROOT / 'assets/data/tourathi_curated_destinations.json').read_text(encoding='utf8'))
    places = data if isinstance(data, list) else next(v for v in data.values() if isinstance(v, list))
    catalog = json.loads((ROOT / 'assets/ar/catalog.json').read_text(encoding='utf8'))['experiences']
    choice = json.loads((OUT / 'decisions.json').read_text(encoding='utf8'))
    built = collections.defaultdict(list)
    for e in catalog:
        for place in (e['placeId'], *e.get('alsoAt', ())):
            built[place].append(e)
    seen = set()
    for p in places:
        d = choice['places'].get(p['id']) or choice['types'].get(p['record_type'])
        if d is None:
            raise SystemExit(f"No decision for {p['id']}")
        seen.add(p['id'])
        have = built.pop(p['id'], [])
        status = d['status']
        if have:
            status = 'improve' if d.get('open') else 'done'
        yield {'id': p['id'], 'name': p['name_en'], 'governorate': p['governorate'], 'type': p['record_type'], 'status': status,
               'monuments': [e['id'] for e in have], 'target': d.get('target', ''), 'reason': d['reason'], 'next': d.get('open', ''), 'needs': d.get('needs', '')}
    stray = set(choice['places']) - seen
    if stray or built:
        raise SystemExit(f'Unknown destination: {sorted(stray)} {sorted(built)}')


def main():
    table = list(rows())
    count = collections.Counter(r['status'] for r in table)
    if any(r['governorate'] not in ORDER for r in table):
        raise SystemExit('Unknown governorate')
    (OUT / 'destinations.json').write_text(json.dumps(table, ensure_ascii=False, indent=1) + '\n', encoding='utf8', newline='\n')
    out = ['# Every destination and its AR status', '',
           f'{len(table)} destinations in the app. This file is written by `tools/ar/progress.py`; edit `decisions.json` instead.', '',
           '| Status | Destinations |', '|---|---|'] + [f'| {LABEL[k]} | {count[k]} |' for k in LABEL if count[k]]
    out += ['', '| Governorate | ' + ' | '.join(LABEL[k] for k in LABEL if count[k]) + ' |', '|---' * (1 + sum(1 for k in LABEL if count[k])) + '|']
    for g in ORDER:
        c = collections.Counter(r['status'] for r in table if r['governorate'] == g)
        out.append(f'| {g} | ' + ' | '.join(str(c[k]) for k in LABEL if count[k]) + ' |')
    for k in LABEL:
        some = [r for r in table if r['status'] == k]
        if not some:
            continue
        out += ['', f'## {LABEL[k]}', '', '| Destination | Governorate | Monument | Why |', '|---|---|---|---|']
        for r in sorted(some, key=lambda r: (ORDER.index(r['governorate']), r['type'] != 'place', r['name'])):
            what = ', '.join(f'`{m}`' for m in r['monuments']) or r['target'] or '–'
            out.append(f"| {r['name']} | {r['governorate']} | {what} | {r['reason']}{' Open: ' + r['next'] if r['next'] else ''}{' **What is needed:** ' + r['needs'] if r['needs'] else ''} |")
    (OUT / 'DESTINATIONS.md').write_text('\n'.join(out) + '\n', encoding='utf8', newline='\n')
    print(dict(count))


if __name__ == '__main__':
    main()
