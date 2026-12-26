"""Check docs/ar/sites/ar_sites.json and write the readable list and the spreadsheet from it.

Usage: python tools/ar/build_sites.py
"""
import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FOLDER = ROOT / 'docs/ar/sites'
GOVERNORATES = ['Amman', 'Irbid', 'Zarqa', 'Balqa', 'Madaba', 'Jerash', 'Ajloun', 'Mafraq', 'Karak', 'Tafilah', "Ma'an", 'Aqaba']
METHODS = {'facade_recognition': 'Automatic façade recognition', 'surveyed_visual_map': 'Recognition after an on-site scan',
           'guided_columns': 'First visit marks column bases, then an on-site scan', 'not_recommended_yet': 'None recommended yet'}
sites = json.loads((FOLDER / 'ar_sites.json').read_text(encoding='utf8'))
places = json.loads((ROOT / 'assets/data/tourathi_curated_destinations.json').read_text(encoding='utf8'))
places = places if isinstance(places, list) else next(v for v in places.values() if isinstance(v, list))
known = {p['id'] for p in places}

assert len({s['id'] for s in sites}) == len(sites), 'duplicate id'
assert {s['governorate'] for s in sites} == set(GOVERNORATES), 'a governorate is missing'
for s in sites:
    assert re.search('[\u0600-\u06ff]', s['name_ar']) and s['references'], s['id']
    assert s['existing_place_id'] is None or s['existing_place_id'] in known, s['id']
    assert s['latitude'] is None or (29.1 < s['latitude'] < 33.4 and 34.9 < s['longitude'] < 39.4), s['id']
    # High means strong evidence and strong feasibility, not just a famous place.
    if s['priority'] == 'High':
        assert s['historical_confidence'] == s['markerless_feasibility'] == 'high' and s['build_order'], s['id']

flat = lambda v: '; '.join(f"{x['title']} <{x['url']}>" if isinstance(x, dict) else str(x) for x in v) if isinstance(v, list) else ('' if v is None else v)
with open(FOLDER / 'ar_sites.csv', 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f); keys = list(sites[0]); w.writerow(keys); w.writerows([flat(s[k]) for k in keys] for s in sites)

# Sites that have a reconstruction. Some records here were named before the monument was.
OTHER_NAME = {'ajloun-mar-elias-great-church': 'ajloun-mar-elias-church', 'ajloun-castle-ayyubid-phases': 'ajloun-castle', 'amman-roman-theatre-stage-building': 'amman-roman-theatre-stage',
              'amman-umm-ar-rasas-st-stephen': 'madaba-umm-ar-rasas-st-stephen', 'karak-castle-palace-reception-hall': 'karak-castle-reception-hall', 'maan-petra-qasr-al-bint': 'petra-qasr-al-bint',
              'maan-shobak-ayyubid-palace-hall': 'maan-shobak-reception-hall', 'maan-jabal-harun-monastery-church': 'maan-jabal-haroun-church'}
SHIPPED = {e['id'] for e in json.loads((FOLDER.parents[2] / 'assets/ar/catalog.json').read_text(encoding='utf8'))['experiences']}
BUILT = {s['id']: OTHER_NAME.get(s['id'], s['id']) for s in sites if OTHER_NAME.get(s['id'], s['id']) in SHIPPED}

md = ['# Possible AR sites in Jordan', '',
      f'{len(sites)} buildings and ruins in all 12 governorates where AR could show something that is now lost. '
      'The Great Temple and the Treasury in Petra were built first, so they are not listed. '
      f'**{len(BUILT)} of these sites have since been built** and are marked below; [all monuments](../MONUMENTS.md) describes them.', '',
      'This is desk research from 25 December 2026. **Nobody has checked these sites in person.** Feasibility is a judgement from photographs and publications. '
      'Some references were read only as search extracts, and some Arabic names are descriptive translations; ask the Department of Antiquities for official names.', '',
      'The same data, with every field, is in [ar_sites.csv](ar_sites.csv) (opens in Excel) and [ar_sites.json](ar_sites.json). '
      'The other sites do not appear in the app, because they have no reconstruction yet.', '',
      '- **High**: strong evidence, a meaningful reconstruction and high feasibility', '- **Medium**: worthwhile, but needs more research or preparation', '- **Low**: thin evidence or serious technical problems', '',
      '## Recommended order', '', '| | Site | Governorate | Why |', '|---|---|---|---|']
for s in sorted((s for s in sites if s['priority'] == 'High'), key=lambda s: s['build_order']):
    md.append(f"| {s['build_order']} | [{s['name_en']}](#{s['id']}) | {s['governorate']} | {s['priority_reason']} |")
md += ['', '## Count', '', '| Governorate | High | Medium | Low |', '|---|---|---|---|']
for g in GOVERNORATES:
    n = [sum(s['governorate'] == g and s['priority'] == p for s in sites) for p in ('High', 'Medium', 'Low')]
    md.append(f'| [{g}](#{re.sub("[^a-z]", "", g.lower())}) | ' + ' | '.join(str(k or '–') for k in n) + ' |')
for g in GOVERNORATES:
    md += ['', f'<a id="{re.sub("[^a-z]", "", g.lower())}"></a>', f'## {g}']
    for s in sorted((s for s in sites if s['governorate'] == g), key=lambda s: ('High', 'Medium', 'Low').index(s['priority'])):
        where = f"{s['latitude']}, {s['longitude']} ({s['coordinate_precision']})" if s['latitude'] else 'Not confirmed'
        md += ['', f'<a id="{s["id"]}"></a>', f"### {s['name_en']} · {s['name_ar']}", '', *([f"**In the app now:** [reconstruction](../MONUMENTS.md#{BUILT[s['id']]}).", ''] if s['id'] in BUILT else []), f"**{s['priority']} priority.** {s['priority_reason']}", '',
               f"- **Period:** {s['period']}", f"- **Coordinates:** {where}. {s['coordinate_source']}", f"- **In the app already:** {'`' + s['existing_place_id'] + '`' if s['existing_place_id'] else 'no'}",
               f"- **Significance:** {s['significance']}", f"- **Today:** {s['current_condition']}", f"- **Originally:** {s['original_appearance']}",
               f"- **To rebuild:** {flat(s['elements_to_reconstruct'])}", f"- **Measurements:** {s['measurements']}", f"- **Pictures and models:** {flat(s['visual_records'])}",
               f"- **Without markers:** {s['markerless_feasibility']}. {s['markerless_reason']}", f"- **Tracking:** {METHODS[s['tracking_method']]}",
               f"- **Complexity, difficulty:** {s['reconstruction_complexity']}, {s['implementation_difficulty']}", f"- **Confidence:** {s['historical_confidence']}. {s['confidence_reason']}",
               f"- **Access:** {s['access_notes']}", f"- **Still uncertain:** {flat(s['uncertainties'])}",
               '- **References:** ' + '; '.join(f"[{r['title']}]({r['url'].replace(' ', '%20').replace('(', '%28').replace(')', '%29')})" for r in s['references'])]
(FOLDER / 'README.md').write_text('\n'.join(md) + '\n', encoding='utf8', newline='\n')
print(len(sites), 'sites,', sum(s['existing_place_id'] is not None for s in sites), 'linked to', len({s['existing_place_id'] for s in sites} - {None}), 'existing places')
