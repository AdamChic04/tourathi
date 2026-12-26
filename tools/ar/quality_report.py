"""Writes docs/ar/quality/QUALITY_REPORT.md from the records in docs/ar/quality/findings.

inspection/<speciality>.json  what each inspector found before the repairs
repairs/<monument>.json       what was changed in the first round, and what was not; repairs-round-2 and repairs-round-3 the same after each review
review-round-1/<monument>.json  first review by somebody who had not made the changes
review/<monument>.json        second review, after the second round; the scores after come only from here
final-check/<monument>.json   a reviewer's look at faults that were repaired after the second review: {"reviewer", "solved": bool, "what"}
measurements/match.json       simulation_match.py: fit and colour of the standing parts against the photo
Nothing is scored here. A monument without a review is shown as not reviewed.
Usage: python -X utf8 tools/ar/quality_report.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'docs/ar/quality'
FOUND = OUT / 'findings'
MOST = {'historical': 20, 'alignment': 15, 'tracking': 8, 'geometry': 15, 'visual': 10, 'performance': 6}
ENOUGH = 70.3
KINDS = {'Historical accuracy': ('history1', 'history2', 'history3'), 'Look': ('visual',), 'Shape of the model': ('geometry',),
         'Alignment and tracking': ('alignment', 'tracking'), 'Performance and use': ('performance', 'experience')}


def read(path):
    return json.loads(path.read_text(encoding='utf8')) if path.exists() else None


def clean(text):
    return ' '.join(str(text).split()).replace('|', '/')


def number(x):
    return f'{x:.1f}'.rstrip('0').rstrip('.')


def main():
    catalogue = read(ROOT / 'assets/ar/catalog.json')['experiences']
    inspectors = {p.stem: read(p) for p in sorted((FOUND / 'inspection').glob('*.json')) if p.stem != 'palette'}
    match = read(FOUND / 'measurements/match.json') or {}
    rows, body, count = [], [], {'approved': 0, 'improved': 0, 'serious': 0, 'site': 0}
    for item in catalogue:
        name = item['id']
        title = item['name']['en']
        before, whys, problems, who = {}, {}, [], []
        for role, data in inspectors.items():
            entry = data['monuments'].get(name)
            if not entry:
                continue
            who.append(role)
            problems += [{**p, 'by': role} for p in entry.get('problems', [])]
            for key, value in entry.get('score', {}).items():
                before[key] = before.get(key, 0) + value
        if 'experience' in before:
            before['performance'] = before.get('performance', 0) + before.pop('experience')
        repair = read(FOUND / f'repairs/{name}.json') or {}
        review = read(FOUND / f'review/{name}.json')
        after = (review or {}).get('score', {})
        first = (read(FOUND / f'review-round-1/{name}.json') or {}).get('score', {})
        later = [(k, read(FOUND / f'repairs-round-{k}/{name}.json') or {}) for k in (2, 3)]
        check = read(FOUND / f'final-check/{name}.json')
        old, new = sum(before.values()), sum(after.values())
        assert all(k in MOST and v <= MOST[k] for s in (before, after) for k, v in s.items()), name
        serious = [p for p in (review or {}).get('open', []) if p['severity'] in ('critical', 'major')]
        if not review:
            status = 'Not reviewed'
        elif review['verdict'] == 'approve' and not serious and new >= ENOUGH:
            status, _ = 'Approved digitally', count.__setitem__('approved', count['approved'] + 1)
        else:
            count['serious'] += any(p.get('where') == 'computer' for p in serious) and not (check and check['solved'])
            count['site'] += any(p.get('where') != 'computer' for p in serious)
            status, _ = 'Improved, not approved', count.__setitem__('improved', count['improved'] + 1)
        m = match.get(name) or {}
        fit = m.get('fit') or {}
        kinds = [(s['differs'], s['patches']) for s in m.get('stones', [])]
        tone = sum(d * n for d, n in kinds) / sum(n for _, n in kinds) if kinds else None
        seen = (review or {}).get('fit') or {}
        cm = seen.get('cm', fit.get('clear_cm'))
        rows.append(f"| [{title}](#{name}) | {item.get('governorate', '')} | {number(old)} | {number(sum(first.values())) if first else '–'} | {number(new) if review else '–'} | "
                    f"{clean(cm) if cm is not None else 'no photo' if name not in match else 'not measurable'} | {number(tone) if tone is not None else '–'} | {status} |")
        part = [f'<a id="{name}"></a>', f'### {title}', '',
                f"Destination `{item['placeId']}` · {item.get('governorate', '')} · **{status}**", '',
                f"Inspected before by: {', '.join(who)}. Reviewed after by: {(review or {}).get('reviewer', 'nobody yet')}.", '',
                '| | Historical /20 | Alignment /15 | Tracking /8 | Geometry /15 | Look /10 | Performance /6 | Total /74 |', '|---|---|---|---|---|---|---|---|']
        for label, score, total in (('Before', before, old), ('First review', first, sum(first.values())), ('Second review', after, new)):
            if score:
                part.append(f'| {label} | ' + ' | '.join(number(score[k]) if k in score else '–' for k in MOST) + f' | **{number(total)}** |')
        part.append('')
        pictures = [k for k in ('before', 'after') if (OUT / f'pictures/{name}-{k}.jpg').exists()]
        if len(pictures) == 2:
            part += ['| Before | After |', '|---|---|', f'| ![before](pictures/{name}-before.jpg) | ![after](pictures/{name}-after.jpg) |', '']
        done = repair.get('problems', [])
        for kind, roles in KINDS.items():
            lines = [f"- {'Done' if p.get('done') else 'Not done by the repairer'}: {clean(p['what'])}. {clean(p.get('how or why not', ''))}"
                     for p in done if any(r in clean(p.get('found_by', '')) for r in roles)]
            if lines:
                part += [f'**{kind}: problems and corrections**', '', *lines, '']
        for k, record in later:
            lines = [f"- {'Done' if p.get('done') else 'Not done'}: {clean(p['what'])}. {clean(p.get('how or why not', ''))}" for p in record.get('problems', [])]
            if lines:
                part += [f"**Repairs after the {'first' if k == 2 else 'second'} review{'' if k == 2 else ' (not scored again)'}**", '', *lines, '']
        if check:
            part += [f"**Check of the serious fault by {check['reviewer']}:** {'solved' if check['solved'] else 'not solved'}. {clean(check['what'])}", '']
        if review:
            part += ['**Second review**', ''] + [f'- {k.capitalize()}: {clean(v)}' for k, v in review.get('why', {}).items()]
            if seen:
                part.append(f"- Fit in the photo: {clean(seen.get('px', '–'))} px, {clean(seen.get('cm', '–'))} cm. {clean(seen.get('where', ''))}")
            if review.get('colour'):
                part.append(f"- Colour: {clean(review['colour'])}")
            part.append('')
            left = review.get('open', []) + [{'severity': 'not confirmed', 'what': x} for x in review.get('notConfirmed', [])]
            if left:
                part += ['**Open at the second review** (see the later repairs above)', ''] + [f"- {p['severity'].capitalize()}: {clean(p['what'] if isinstance(p['what'], str) else p['what'])}" for p in left] + ['']
        body += part + ['Still needed: a test with a phone at the monument.', '']
    severe = [p['severity'] for d in inspectors.values() for e in d['monuments'].values() for p in e.get('problems', [])]
    head = (OUT / 'findings/summary.md').read_text(encoding='utf8') if (OUT / 'findings/summary.md').exists() else '# Quality report\n'
    table = ['## All monuments', '',
             f"{len(catalogue)} monuments. Approved digitally: {count['approved']}. Improved, not approved: {count['improved']}, of which {count['serious']} have a serious fault that can be solved on a computer and is not confirmed as solved, and {count['site']} have one that needs a visit, a phone or a missing source. Tested with a phone at the site: 0.", '',
             f"The inspectors recorded {len(severe)} problems: {severe.count('critical')} critical, {severe.count('major')} major, {severe.count('minor')} minor. The same problem can be counted by more than one inspector.", '',
             'Scores are out of the 74 points that can be shown on a computer. Fit is the typical distance between the standing parts of the model and the real stone in one photo. '
             'Colour is the average difference between each kind of stone in the model and the same stone in the photo (CIE Lab); below about 2 it cannot be seen, and above 5 it is clear.', '',
             '| Monument | Governorate | Before /74 | First review | Second review | Fit (cm) | Colour difference | Status |', '|---|---|---:|---:|---:|---:|---:|---|', *rows, '', '## Each monument', '']
    (OUT / 'QUALITY_REPORT.md').write_text('\n'.join([head.rstrip(), '', *table, *body]), encoding='utf8', newline='\n')
    print(len(catalogue), 'monuments', count, 'without review', len(catalogue) - count['approved'] - count['improved'])


if __name__ == '__main__':
    main()
