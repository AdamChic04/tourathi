"""Moves the colour of a stone towards its photo where the comparison in simulation_match.py shows a clear difference.

Only part of the way, because one photo also holds shadow, dust and camera colours; less where several photos already agreed ("sure": "high").
The light of the photo is worked out first from all standing stones together, so this corrects one stone against the others.
Usage: python -X utf8 tools/ar/materials/match_palette.py <result.json> [--write] [ids]      then build the models again
"""
import json
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent / 'palette'
PART = {'high': .4, 'medium': .7, 'low': .8}
# Differences that are not the colour of the stone: shadow in the photo, plants, a mosaic that the model does not draw, coloured lamps.
LEAVE = {('mafraq-qasr-burqu', 'ROUGH'), ('maan-jabal-haroun-church', 'STONE'), ('maan-jabal-haroun-church', 'DRUM'), ('mafraq-umm-al-jimal-cathedral', 'ROUGH'),
         ('mafraq-umm-al-jimal-cathedral', 'SLABS'), ('irbid-pella-civic-complex-church', 'STONE'), ('irbid-pella-civic-complex-church', 'PINK'), ('ajloun-castle', 'PALE'), ('madaba-umm-ar-rasas-st-stephen', '*')}


def main():
    ids = [a for a in sys.argv[2:] if a[0] != '-']
    for i, result in json.loads(Path(sys.argv[1]).read_text(encoding='utf8')).items():
        file = HERE / f'{i}.json'
        if ids and i not in ids or not file.exists() or (i, '*') in LEAVE:
            continue
        text = file.read_text(encoding='utf8')
        for k in result['stones']:
            if k['differs'] <= 3.5 or k['patches'] < 60:
                continue
            for name, c in json.loads(text)['colors'].items():
                if np.abs(np.array(c['new']) - k['stone']).max() > 1 or (i, name) in LEAVE:
                    continue
                ratio = np.clip(np.array(k['better']) / np.array(k['stone']), .72, 1.35) ** PART[c['sure']]
                new = np.clip(np.array(c['new']) * ratio, 20, 238).round().astype(int).tolist()
                print(f"{i:36} {name:12} {c['new']} -> {new}   differed by {k['differs']}")
                line = re.search(r'"' + re.escape(name) + r'": \{.*?"new": (\[[^\]]*\])', text, re.S)
                text = text[:line.start(1)] + json.dumps(new) + text[line.end(1):]
        if '--write' in sys.argv:
            json.loads(text)
            file.write_text(text, encoding='utf8', newline='\n')


main()
