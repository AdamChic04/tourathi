"""Build the desktop simulations of the AR camera screen in docs/ar/demo.

They use the app's own models and shader files. The camera picture is a still photo
loaded from Wikimedia Commons, so the pages need a connection. They are not live AR.
Usage: python tools/ar/build_demo.py
"""
import base64
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SHADERS = ROOT / 'android/app/src/main/assets/shaders'
TOOLS = Path(__file__).parent

COMMON = {
    'card': ['1. At the monument', 'The visitor is standing in front of the ruins. Tourathi shows that an AR reconstruction is available here.'],
    'start': ['2. The camera opens', 'The phone starts following its own movement. This takes a moment.'],
    'part': ['6. What is this?', 'Tapping a part shows what it is and how much evidence there is for it.'],
    'compare': ['7. Before and after', 'Drag the gold line. The past is on the left and today is on the right.'],
    'today': ['8. Today', 'The same view without the reconstruction.'],
}

TEMPLE = {
    'id': 'petra-great-temple', 'out': 'ar-demo.html',
    'text': {
        'alt': 'Ruins of the Great Temple in Petra',
        'heading': 'What a visitor sees at the Great Temple',
        'summary': 'Four columns, each about 15 metres tall, once carried the porch of the largest freestanding building yet excavated in Petra. They fell, and the entrance is now a row of short stumps and scattered drums.',
        'note': 'Marking is needed only the first time. Afterwards the visitor can let the phone learn the site, so that on the next visit it looks for the ruins by itself. This also still needs a phone test.',
        'credit': '<a href="https://commons.wikimedia.org/wiki/File:Petra_Great_Temple_2392.jpg">Petra Great Temple 2392</a> by Dosseman, CC BY-SA 4.0',
    },
    'site': {
        'photo': 'https://upload.wikimedia.org/wikipedia/commons/thumb/f/fb/Petra_Great_Temple_2392.jpg/1920px-Petra_Great_Temple_2392.jpg',
        'height': 852, 'sky': 230, 'scale': .76, 'focal': 26 / 36 * 1280,
        'camera': [10.29025, -5.20001, 36.91187, .32593, .10346, .01953],
        'sun': [.478, .8716, -.1087],
        'columns': [x / 3 for x in (1517, 1831, 2323, 2705)], 'floor': 409,
        'names': ['the far-left column', 'the second column from the left', 'the third column from the left', 'the far-right column'],
        'start': [560, -60], 'first': [400, -40], 'whole': [466, -228], 'low': -1.61, 'rise': 21.2, 'part': [2, 1],
        'captions': COMMON | {
            'mark': ['3. Matching the ruins', 'The visitor lines up the mark with each column stump and taps Mark. The app compares them with the positions archaeologists measured.'],
            'spot': ['4. A second spot', 'From this far away, one spot is not accurate enough, so the app asks the visitor to walk sideways and mark again. The photo can’t show that, so the demo skips to the result.'],
            'aligned': ['5. The past appears', 'The columns rise on their own stumps, with the porch above them. Shadows follow the real position of the sun. Drag to look around, tap a part to learn about it, or tap beside the building to hide the controls.'],
            'evidence': ['9. Only what the evidence supports', 'The beam and gable were never found, so visitors can hide them. The columns, capitals and lower side walls remain.'],
        },
    },
}

NYMPHAEUM = {
    'id': 'jerash-nymphaeum', 'out': 'ar-demo-jerash.html',
    'text': {
        'alt': 'Ruins of the Nymphaeum in Jerash',
        'heading': 'What a visitor sees at the Nymphaeum of Jerash',
        'summary': None,
        'note': 'The app is built to recognise the fountain by itself, so there is nothing to mark and no sign to scan. In this demo that step is acted out, because a web page can’t run the app’s recogniser. It was tested separately on visitors’ photos.',
        'credit': '<a href="https://commons.wikimedia.org/wiki/File:Jerash_(Nymphaeum_Temple).jpg">Jerash (Nymphaeum Temple)</a> by Bashar Tabbah, CC BY-SA 4.0',
    },
    'site': {
        'photo': 'https://upload.wikimedia.org/wikipedia/commons/thumb/b/b8/Jerash_(Nymphaeum_Temple).jpg/1920px-Jerash_(Nymphaeum_Temple).jpg',
        'height': 853, 'sky': 520, 'scale': .5, 'focal': 1157.845,
        # Solved from the stones in the photo; column by column, as WebGL wants it.
        'camera': [-.19157, .88129, 36.40012],
        'view': [.99960383, -.02814556, -.00005445, 0, .02798152, .99398274, -.1059025, 0, .00303481, .10585902, .99437652, 0,
                 .05636968, -4.73465686, -36.10210692, 1],
        'sun': [-.8607, .4863, -.1509],
        'columns': None,
        'start': [80, -330], 'first': [180, -350], 'search': [270, -345], 'whole': [283, -505], 'low': -3.9, 'rise': 24, 'part': [5, .7],
        'captions': COMMON | {
            'find': ['3. The app recognises the fountain', 'The visitor points the camera at the ruins and holds still. The app compares what it sees with points learned from visitors’ photos.'],
            'aligned': ['4. The past appears', 'The marble, the painted storey and the half-dome return, and water runs again. Shadows follow the real position of the sun. Drag to look around, tap a part to learn about it, or tap beside the building to hide the controls.'],
            'part': ['5. What is this?', COMMON['part'][1]],
            'compare': ['6. Before and after', COMMON['compare'][1]],
            'today': ['7. Today', COMMON['today'][1]],
            'evidence': ['8. Only what the evidence supports', 'The porch roof, the statues, the gold ribs and the painted lines are guesses, so visitors can hide them.'],
        },
    },
}

HERCULES = {
    'id': 'amman-temple-of-hercules', 'out': 'ar-demo-amman.html',
    'text': {
        'alt': 'Ruins of the Temple of Hercules in Amman',
        'heading': 'What a visitor sees at the Temple of Hercules, Amman',
        'summary': None,
        'note': 'The app also tries to recognise this temple by itself. In tests on visitors’ photos that worked about half the time or less, so the visitor can always mark the four front columns instead, as shown here.',
        'credit': '<a href="https://commons.wikimedia.org/wiki/File:7541710064_IMG_4101.jpg">7541710064 IMG 4101</a> by Lama Sakhnini, CC BY-SA 4.0',
    },
    'site': {
        'photo': 'https://upload.wikimedia.org/wikipedia/commons/thumb/f/f0/7541710064_IMG_4101.jpg/1920px-7541710064_IMG_4101.jpg',
        'height': 1920, 'sky': 0, 'scale': .432, 'markScale': .88, 'focal': 1339.453,
        # Solved from the standing columns; column by column, as WebGL wants it.
        'camera': [-.79293, -2.83399, 26.43647],
        'view': [.99788713, -.03330381, -.05578654, 0, .00367763, .88620908, -.46327091, 0, .06486722, .46208691, .88445912, 0,
                 -.91317894, -9.73084893, -24.73911111, 1],
        'sun': [-.1836, .6665, .7225],
        'columns': [215.0, 460.5, 726.1, 960.0], 'mark': 1300, 'floor': 1483, 'foot': 3, 'close': True,
        'names': ['the far-left column, broken halfway up', 'the second column from the left, the shortest', 'the third column, a tall one under the stone beam', 'the far-right column, the other tall one under the beam'],
        'start': [330, 0], 'first': [200, 0], 'whole': [175, 0], 'low': -4, 'rise': 26, 'part': [3, 1],
        'captions': COMMON | {
            'mark': ['3. Matching the ruins', 'The visitor lines up the mark with each of the four front columns and taps Mark. The app compares them with positions measured from visitors’ photos. The picture is enlarged here so the marks are easy to see.'],
            'aligned': ['4. The past appears', 'The lost columns, walls, gable and roof rise around the real columns. Shadows follow the real position of the sun. Drag to look around, tap a part to learn about it, or tap beside the building to hide the controls.'],
            'part': ['5. What is this?', COMMON['part'][1]],
            'compare': ['6. Before and after', COMMON['compare'][1]],
            'today': ['7. Today', COMMON['today'][1]],
            'evidence': ['8. Only what the evidence supports', 'The gable, the roof and the door are guesses, so visitors can hide them.'],
        },
    },
}


QASR = {
    'id': 'petra-qasr-al-bint', 'out': 'ar-demo-qasr-al-bint.html',
    'text': {
        'alt': 'Ruins of Qasr al-Bint in Petra',
        'heading': 'What a visitor sees at Qasr al-Bint, Petra',
        'summary': None,
        'note': 'The app is built to recognise this temple by itself. In this demo that step is acted out, because a web page can’t run the app’s recogniser. It was tested separately on visitors’ photos. If it doesn’t work, the visitor can mark the four column stumps instead.',
        'credit': '<a href="https://commons.wikimedia.org/wiki/File:Jordan_2021_P225_Petra_Qasr_al-Bint.jpg">Jordan 2021 P225 Petra Qasr al-Bint</a> by Fallaner, CC BY-SA 4.0',
    },
    'site': {
        'photo': 'https://upload.wikimedia.org/wikipedia/commons/thumb/f/f7/Jordan_2021_P225_Petra_Qasr_al-Bint.jpg/1920px-Jordan_2021_P225_Petra_Qasr_al-Bint.jpg',
        'height': 960, 'sky': 640, 'scale': .40, 'focal': 1698.515,
        # Solved from the standing walls; column by column, as WebGL wants it.
        'camera': [17.20021, -3.51356, 40.60139],
        'view': [.94064208, .0674162, .33263725, 0, -.00522394, .98283359, -.18442028, 0, -.33935998, .1717358, .92484681, 0,
                 -2.41911128, -4.67904181, -43.91947184, 1],
        'sun': [-.0654, .639, -.7664],              # matches the sunlight that falls through the arch in the photo
        'columns': None,
        'start': [0, -400], 'first': [120, -420], 'search': [170, -420], 'whole': [125, -560], 'low': -5, 'rise': 27, 'part': [5, .7],
        'captions': COMMON | {
            'find': ['3. The app recognises the temple', 'The visitor points the camera at the ruins and holds still. The app compares what it sees with points learned from visitors’ photos.'],
            'aligned': ['4. The past appears', 'The giant columns rise on their own stumps, with the frieze, gable and marble stairs. Shadows follow the real position of the sun. Drag to look around, tap a part to learn about it, or tap beside the building to hide the controls.'],
            'part': ['5. What is this?', COMMON['part'][1]],
            'compare': ['6. Before and after', COMMON['compare'][1]],
            'today': ['7. Today', COMMON['today'][1]],
            'evidence': ['8. Only what the evidence supports', 'The gable, the roof and the door are guesses, so visitors can hide them.'],
        },
    },
}


BARRACKS = {
    'id': 'mafraq-umm-al-jimal-barracks', 'out': 'ar-demo-umm-al-jimal.html',
    'text': {
        'alt': 'Ruins of the Barracks in Umm al-Jimal',
        'heading': 'What a visitor sees at the Barracks, Umm al-Jimal',
        'summary': None,
        'note': 'This monument always needs marking. Automatic recognition was tested on visitors’ photos and was not reliable enough here, so the app doesn’t use it.',
        'credit': '<a href="https://commons.wikimedia.org/wiki/File:Umm_al-Jamal_56.jpg">Umm al-Jamal 56</a> by Mohammad hajeer, CC BY-SA 4.0',
    },
    'site': {
        'photo': 'https://upload.wikimedia.org/wikipedia/commons/thumb/e/ec/Umm_al-Jamal_56.jpg/1920px-Umm_al-Jamal_56.jpg',
        'height': 960, 'sky': 640, 'clouds': 230, 'scale': .43, 'markScale': .88, 'focal': 856.819,
        # Solved from the standing walls; column by column, as WebGL wants it.
        'camera': [6.22716, 1.18974, 46.96785],
        'view': [.99944528, .00996085, -.03177927, 0, -.01254249, .99654513, -.08210053, 0, .03085168, .08245358, .99611725, 0,
                 -7.65781898, -5.1203271, -46.48990819, 1],
        'sun': [-.7347, .1422, -.6633],              # low in the west when the photo was taken, behind the building
        'columns': [62.0, 412.8, 759.0, 1001.5], 'mark': 535, 'floor': 568, 'foot': 2, 'close': True, 'edges': True,
        'names': ['the right-hand edge of the tall tower', 'the right front corner of the chapel, the part that sticks out towards you', 'the middle of the small gate', 'the far-right end of the long wall'],
        'start': [0, -400], 'first': [120, -420], 'whole': [25, -560], 'low': -2, 'rise': 18, 'part': [2, 1],
        'captions': COMMON | {
            'mark': ['3. Matching the ruins', 'The visitor lines up the mark with four places on the walls and taps Mark. The app compares them with positions measured from visitors’ photos and a plan from 1913. The picture is enlarged here so the marks are easy to see.'],
            'aligned': ['4. The past appears', 'The missing walls, roofs and upper floors rise on the real stones. Shadows follow the real position of the sun. Drag to look around, tap a part to learn about it, or tap beside the building to hide the controls.'],
            'part': ['5. What is this?', COMMON['part'][1]],
            'compare': ['6. Before and after', COMMON['compare'][1]],
            'today': ['7. Today', COMMON['today'][1]],
            'evidence': ['8. Only what the evidence supports', 'The low walls at the edges of the inner roofs and the top of the tower are guesses, so visitors can hide them.'],
        },
    },
}


CHURCH = {
    'id': 'mafraq-umm-al-jimal-west-church', 'out': 'ar-demo-umm-al-jimal-church.html',
    'text': {
        'alt': 'Ruins of the West Church in Umm al-Jimal',
        'heading': 'What a visitor sees at the West Church, Umm al-Jimal',
        'summary': None,
        'note': 'This monument always needs marking, because there were too few free photos to teach the app to recognise it. The photo here was taken after sunset with a long lens, from about 145 metres away. The app asks visitors to stand much closer, 15 to 25 metres from the arches.',
        'credit': '<a href="https://commons.wikimedia.org/wiki/File:Umm_al-Jamal_110.jpg">Umm al-Jamal 110</a> by Mohammad hajeer, CC BY-SA 4.0',
    },
    'site': {
        'photo': 'https://upload.wikimedia.org/wikipedia/commons/thumb/0/0d/Umm_al-Jamal_110.jpg/1920px-Umm_al-Jamal_110.jpg',
        'height': 961, 'sky': 1000, 'scale': .34, 'markScale': .88, 'focal': 4243.7,
        # Solved from 31 points in three photos, with the focal length the camera recorded; column by column, as WebGL wants it.
        'camera': [78.9231, 5.5733, 120.2824],
        'view': [0.85673884, -0.01710895, 0.51546663, 0.0, 0.00936181, 0.99980084, 0.01762464, 0.0, -0.51566551, -0.010274, 0.85672839, 0.0, -5.64315936, -2.98608588, -143.82978671, 1.0],
        'sun': [-.431, .819, .379],                 # soft evening light from the west: the sun itself had just set
        'columns': [321.4, 460.9, 600.4, 882.3], 'mark': 540, 'floor': 512.2, 'foot': 1, 'close': True, 'edges': True,
        'level': 'the top of the ledge that sticks out near the top of the middle pillar, where the arches begin',
        'names': ['the left edge of the first free-standing pillar from the left', 'the left edge of the middle pillar', 'the left edge of the third pillar', 'the far-right corner of the solid wall beyond the arches'],
        'start': [0, -400], 'first': [60, -620], 'whole': [6, -900], 'low': -1, 'rise': 13, 'part': [14, 1],
        'captions': COMMON | {
            'mark': ['3. Matching the ruins', 'The visitor lines up the mark with three pillars and a corner, then with a stone ledge, and taps Mark each time. The app compares them with positions measured from photos and a plan from 1913. The picture is enlarged here so the marks are easy to see.'],
            'aligned': ['4. The past appears', 'The outer walls, side roofs, main roof and towers return. The arches that still stand are now inside, behind the wall. Drag to look around, tap a part to learn about it, or tap beside the building to hide the controls.'],
            'part': ['5. What is this?', COMMON['part'][1]],
            'compare': ['6. Before and after', COMMON['compare'][1]],
            'today': ['7. Today', COMMON['today'][1]],
            'evidence': ['8. Only what the evidence supports', 'The covering of the main roof, the upper towers and the porch are guesses, so visitors can hide them.'],
        },
    },
}


def build(demo, monuments):
    monument = next(m for m in monuments if m['id'] == demo['id'])
    page = (TOOLS / 'demo_template.html').read_text(encoding='utf8')
    text = {'name': monument['name']['en'], 'period': monument['period']['en']} | demo['text']
    text['summary'] = text['summary'] or monument['summary']['en']
    for key, value in text.items():
        page = page.replace('{{' + key + '}}', value)
    for mark, name in (('VERTEX', 'monument.vert'), ('FRAGMENT', 'monument.frag'), ('SHADOW_VERTEX', 'shadow.vert'), ('SHADOW_FRAGMENT', 'shadow.frag')):
        page = page.replace(f'/*{mark}*/', (SHADERS / name).read_text(encoding='utf8').strip())
    page = page.replace('/*RENDERER*/', (TOOLS / 'app_renderer.js').read_text(encoding='utf8'))
    page = page.replace('/*SITE*/', json.dumps(demo['site'], ensure_ascii=False))
    page = page.replace('/*PARTS*/', json.dumps([{**p, 'name': p['name']['en'], 'note': p['note']['en']} for p in monument['parts']], ensure_ascii=False))
    page = page.replace('/*MODEL*/', base64.b64encode((ROOT / 'assets/ar' / demo['id'] / 'model.glb').read_bytes()).decode())
    out = ROOT / 'docs/ar/demo' / demo['out']
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding='utf8', newline='\n')
    print(out, out.stat().st_size, 'bytes')


if __name__ == '__main__':
    catalog = json.loads((ROOT / 'assets/ar/catalog.json').read_text(encoding='utf8'))['experiences']
    for demo in (TEMPLE, NYMPHAEUM, HERCULES, QASR, BARRACKS, CHURCH):
        build(demo, catalog)
