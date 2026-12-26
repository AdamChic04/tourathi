"""Build the AR simulations shown inside the app: assets/ar_demo/page.html, sites.json and the card pictures.

The page uses the app's own models and shader files on a still visitor photo. It is not live AR, and the app says so.
Camera positions and sun come from build_demo.py, the names of marks and parts from assets/ar/catalog.json when it runs.
Usage: python -X utf8 tools/ar/build_app_demo.py [--cards]     --cards also draws the card pictures (needs Chrome)
"""
import base64
import http.server
import json
import re
import subprocess
import sys
import tempfile
import threading
from pathlib import Path

import build_demo as demos
from simulation_sites import POSES, framing
from simulation_texts import TEXTS
from simulation_copy import for_simulation

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'assets/ar_demo'
CHROME = 'C:/Program Files/Google/Chrome/Application/chrome.exe'


def two(en, ar):
    return {'en': en, 'ar': ar}


COMMON = {
    'check': (two('Checking the match', 'التحقق من المطابقة'), two('Only the parts that still stand are laid over the real stones, fading in and out, so you can see how well they fit.', 'تظهر الأجزاء التي ما زالت قائمة فقط فوق الحجارة الحقيقية، وتبهت ثم تعود، لترى مدى تطابقها.')),
    'start': (two('The camera opens', 'تُفتح الكاميرا'), two('The phone starts following its own movement.', 'يبدأ الهاتف بتتبع حركته.')),
    'compare': (two('Before and after', 'قبل وبعد'), two('Drag the gold line to compare the past with today.', 'اسحب الخط الذهبي لتقارن الماضي باليوم.')),
    'today': (two('Today', 'اليوم'), two('The same view without the reconstruction.', 'المشهد نفسه من دون إعادة البناء.')),
}
FACT = two('Only what the evidence supports', 'ما تدعمه الأدلة فقط')
PAST = two('The past appears', 'يظهر الماضي')
MATCH = two('Matching the ruins', 'مطابقة الآثار')

SITES = [
    (demos.NYMPHAEUM, 'Bashar Tabbah', {
        'find': (two('The app recognises the fountain', 'يتعرف التطبيق على السبيل'), two('It compares the camera picture with points learned from visitors’ photos.', 'يقارن صورة الكاميرا بنقاط تعلّمها من صور الزوار.')),
        'aligned': (PAST, two('The marble, the painted storey and the half-dome return, and water runs again.', 'يعود الرخام والطابق الملوّن ونصف القبة، ويجري الماء من جديد.')),
        'evidence': (FACT, two('The porch roof, the statues, the gold ribs and the painted lines are guesses, so visitors can hide them.', 'سقف الرواق والتماثيل والأضلاع الذهبية والخطوط الملوّنة افتراضية، لذلك يمكن إخفاؤها.')),
    }, two('The recognition step is acted out here. It was tested separately on visitors’ photos, not on a phone at the site.', 'خطوة التعرف على المعلم تمثيلية هنا. وقد اختُبرت على حدة باستخدام صور الزوار، لا بهاتف في الموقع.')),
    (demos.TEMPLE, 'Dosseman', {
        'mark': (MATCH, two('The visitor lines up the mark with each column stump, then with one point for the height, and taps Mark each time.', 'يطابق الزائر العلامة مع جذع كل عمود ثم مع نقطة واحدة للارتفاع، ويضغط حدّد في كل مرة.')),
        'spot': (two('A second spot', 'مكان ثانٍ'), two('From this far, the app asks for a second set of marks from the side. A photo can’t show that, so the simulation skips it.', 'من هذه المسافة يطلب التطبيق تحديدًا ثانيًا من الجانب. لا تستطيع الصورة إظهار ذلك، لذا تتخطاه المحاكاة.')),
        'aligned': (PAST, two('The columns rise on their own stumps, with the porch above them.', 'ترتفع الأعمدة فوق جذوعها، ويعلوها الرواق.')),
        'evidence': (FACT, two('The beam and gable were never found, so visitors can hide them.', 'لم يُعثر على العارضة والجملون، لذلك يمكن إخفاؤهما.')),
    }, two('At the site the visitor marks the columns by hand. This has not been tested on a phone yet.', 'في الموقع يحدّد الزائر الأعمدة بنفسه. لم يُختبر ذلك على هاتف بعد.')),
    (demos.QASR, 'Fallaner', {
        'find': (two('The app recognises the temple', 'يتعرف التطبيق على المعبد'), two('It compares the camera picture with points learned from visitors’ photos.', 'يقارن صورة الكاميرا بنقاط تعلّمها من صور الزوار.')),
        'aligned': (PAST, two('The giant columns rise on their own stumps, with the frieze, gable and marble stairs.', 'ترتفع الأعمدة الضخمة فوق جذوعها، ومعها الإفريز والجملون والدرج الرخامي.')),
        'evidence': (FACT, two('The gable, the roof and the door are guesses, so visitors can hide them.', 'الجملون والسقف والباب افتراضية، لذلك يمكن إخفاؤها.')),
    }, two('The recognition step is acted out here. It was tested separately on visitors’ photos, not on a phone at the site.', 'خطوة التعرف على المعلم تمثيلية هنا. وقد اختُبرت على حدة باستخدام صور الزوار، لا بهاتف في الموقع.')),
    (demos.HERCULES, 'Lama Sakhnini', {
        'mark': (MATCH, two('The visitor lines up the mark with each of the four front columns, then with one point for the height, and taps Mark each time.', 'يطابق الزائر العلامة مع كل من الأعمدة الأمامية الأربعة ثم مع نقطة واحدة للارتفاع، ويضغط حدّد في كل مرة.')),
        'aligned': (PAST, two('The lost columns, walls, gable and roof rise around the real columns.', 'ترتفع الأعمدة والجدران والجملون والسقف المفقودة حول الأعمدة الحقيقية.')),
        'evidence': (FACT, two('The gable, the roof and the door are guesses, so visitors can hide them.', 'الجملون والسقف والباب افتراضية، لذلك يمكن إخفاؤها.')),
    }, two('At the site the visitor marks the columns by hand. This has not been tested on a phone yet.', 'في الموقع يحدّد الزائر الأعمدة بنفسه. لم يُختبر ذلك على هاتف بعد.')),
    (demos.BARRACKS, 'Mohammad hajeer', {
        'mark': (MATCH, two('The visitor lines up the mark with four places on the walls, then with one point for the height, and taps Mark each time.', 'يطابق الزائر العلامة مع أربعة مواضع على الجدران ثم مع نقطة واحدة للارتفاع، ويضغط حدّد في كل مرة.')),
        'aligned': (PAST, two('The missing walls, roofs and upper floors rise on the real stones.', 'ترتفع الجدران والسقوف والطوابق العليا المفقودة فوق الحجارة الحقيقية.')),
        'evidence': (FACT, two('The low walls at the edges of the inner roofs and the top of the tower are guesses, so visitors can hide them.', 'الجدران المنخفضة على حواف السقوف الداخلية وأعلى البرج افتراضية، لذلك يمكن إخفاؤها.')),
    }, two('At the site the visitor marks the walls by hand. This has not been tested on a phone yet.', 'في الموقع يحدّد الزائر الجدران بنفسه. لم يُختبر ذلك على هاتف بعد.')),
    (demos.CHURCH, 'Mohammad hajeer', {
        'mark': (MATCH, two('The visitor lines up the mark with three pillars, a corner and a stone ledge, and taps Mark.', 'يطابق الزائر العلامة مع ثلاث دعامات وزاوية وحافة حجرية ويضغط حدّد.')),
        'aligned': (PAST, two('The outer walls, roofs and towers return. The arches that still stand are now inside, behind the wall.', 'تعود الجدران الخارجية والسقوف والأبراج، وتصبح الأقواس القائمة اليوم في الداخل خلف الجدار.')),
        'evidence': (FACT, two('The covering of the main roof, the upper towers and the porch are guesses, so visitors can hide them.', 'غطاء السقف الرئيسي وأعلى البرجين والرواق الأمامي افتراضية، لذلك يمكن إخفاؤها.')),
    }, two('At the site the visitor marks the pillars by hand, from much closer than this photo. This has not been tested on a phone yet.', 'في الموقع يحدّد الزائر الدعامات بنفسه، من مسافة أقرب بكثير من هذه الصورة. لم يُختبر ذلك على هاتف بعد.')),
]
LIGHTS = ROOT / 'tools/ar/simulation_light.json'
KEEP = ('height', 'sky', 'clouds', 'scale', 'markScale', 'focal', 'camera', 'view', 'sun', 'columns', 'mark', 'floor', 'close', 'start', 'first', 'search', 'whole', 'low', 'rise', 'part')


MARKED = two('The visitor marks several points by hand at the site. This has not been tested on a phone yet.', 'في الموقع يحدّد الزائر عدة نقاط بنفسه. لم يُختبر ذلك على هاتف بعد.')
UNSEEN = two('This photo does not show all the points a visitor marks, so the simulation skips that step. Marking has not been tested on a phone yet.',
             'لا تُظهر هذه الصورة كل النقاط التي يحدّدها الزائر، لذا تتخطى المحاكاة هذه الخطوة. ولم يُختبر التحديد على هاتف بعد.')


def told(settings):
    """The part that the simulation explains, by its number. How sure it is, the page works out from the model itself."""
    part = settings.get('part')
    return settings | {'part': part[0]} if isinstance(part, (list, tuple)) else settings


def matched(pose, monument):
    """A simulation whose settings are worked out from a photo matched to the model."""
    words = pose.get('texts') or TEXTS[pose['id']]
    settings = framing(pose, monument, words.get('part'))
    captions = {'mark': (MATCH, words.get('mark') or two('The visitor lines up the mark with several points on the ruins and then with one point for the height, and taps Mark each time.',
                                                                       'يطابق الزائر العلامة مع عدة نقاط على الآثار ثم مع نقطة واحدة للارتفاع، ويضغط حدّد في كل مرة.')),
                'aligned': (PAST, words['aligned'])}
    if 'find' in words:
        captions['find'] = words['find']
        settings['search'] = settings['whole']
    if 'evidence' in words:
        captions['evidence'] = (FACT, words['evidence'])
    note = words.get('note') or (MARKED if 'columns' in settings else UNSEEN)
    return {
        'id': pose['id'], 'photoBy': pose['by'], 'photoPage': pose['page'], 'licence': pose['licence'], 'note': note,
        **({'edited': True} if pose.get('edited') else {}), **({'cropped': True} if pose.get('cropped') else {}), **({'texture': True} if (ROOT / f"assets/ar/{pose['id']}/texture.webp").exists() else {}),
        'site': told(settings) | {'captions': {k: {'title': v[0], 'text': v[1]} for k, v in (COMMON | captions).items()}},
    }


def site(demo, author, captions, note):
    credit = demo['text']['credit']
    return {
        'id': demo['id'], 'photoBy': author, 'photoPage': credit.split('"')[1], 'licence': 'CC BY-SA 4.0', 'note': note,
        'site': told({k: demo['site'][k] for k in KEEP if k in demo['site']}) | {
            'captions': {k: {'title': v[0], 'text': v[1]} for k, v in (COMMON | captions).items()}},
    }


def page():
    text = (ROOT / 'tools/ar/app_demo_template.html').read_text(encoding='utf8')
    for mark, name in (('VERTEX', 'monument.vert'), ('FRAGMENT', 'monument.frag'), ('SHADOW_VERTEX', 'shadow.vert'), ('SHADOW_FRAGMENT', 'shadow.frag')):
        text = text.replace(f'/*{mark}*/', (demos.SHADERS / name).read_text(encoding='utf8').strip())
    return text.replace('/*RENDERER*/', (ROOT / 'tools/ar/app_renderer.js').read_text(encoding='utf8').strip())


def filled(text, item, monument, ar=False, still=False):
    """The same filling-in that lib/features/ar/simulation/ar_simulation.dart does."""
    mark = monument.get('calibration', {})
    data = lambda path, kind: base64.b64encode(path.read_bytes()).decode() if kind is None else f'data:{kind};base64,' + base64.b64encode(path.read_bytes()).decode()
    demo = {
        'ar': ar, 'still': still, 'site': item['site'], 'name': monument['name'], 'parts': monument['parts'],
        'landmarks': [m['name'] for m in mark.get('landmarks', [])], 'level': mark.get('level'), 'edges': mark.get('marks') == 'edges', 'foot': mark.get('floorLandmark', 0),
        'photo': data(OUT / f"{item['id']}.webp", 'image/webp'), 'model': data(ROOT / f"assets/ar/{item['id']}/model.glb", None),
    }
    texture = ROOT / f"assets/ar/{item['id']}/texture.webp"
    if texture.exists():
        demo['texture'] = data(texture, 'image/webp')
    else:
        demo['materials'] = [data(ROOT / f'assets/ar/materials/{n}.webp', 'image/webp') for n in ('color', 'surface')]
    return text.replace('/*DEMO*/null', json.dumps(demo, ensure_ascii=False).replace('</', '<\\/'))


def shoot(files, png, width, height, seconds=100):
    """Pictures of pages side by side, taken once every page has called done(), however slow the computer is."""
    finished, enough = [], threading.Event()

    class Bell(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path.startswith('/done'):
                finished.append(1)
                if len(finished) >= len(files):
                    enough.set()
            else:
                enough.wait(seconds)              # this picture keeps the page loading, and Chrome waits for it
            self.send_response(204)
            self.end_headers()

        def log_message(self, *_):
            pass

    server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Bell)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    url = f'http://127.0.0.1:{server.server_port}'
    done = f"<script>const done = () => setTimeout(() => {{ new Image().src = '{url}/done?' + Math.random(); }}, 400);</script>"
    try:
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
            for n, text in enumerate(files):
                (Path(tmp) / f'{n}.html').write_text(text.replace('<script', done + '<script', 1), encoding='utf8')
            whole = Path(tmp) / 'all.html'
            whole.write_text('<body style="margin:0;font-size:0">' + ''.join(f'<iframe src="{n}.html" style="width:{width}px;height:{height}px;border:0"></iframe>' for n in range(len(files)))
                             + f'<img src="{url}/wait" style="position:absolute">', encoding='utf8')
            subprocess.run([CHROME, '--headless=new', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--hide-scrollbars', f'--user-data-dir={tmp}/profile',
                            f'--window-size={width * len(files)},{height}', f'--screenshot={Path(png).resolve()}', whole.as_uri()], check=True, capture_output=True, timeout=seconds + 40)
    finally:
        server.shutdown()
    assert enough.is_set(), 'The page did not finish drawing'


# Where the past ends in the picture, and how far the view moves right and down from the usual one, in photo pixels
CARD = {'petra-great-temple': (.6, 0, 0), 'irbid-pella-civic-complex-church': (.5, 0, 420), 'maan-jabal-haroun-church': (.56, 60, 60),
        'madaba-machaerus-royal-courtyard': (.62, 0, 160), 'jerash-cathedral': (.45, 0, 480), 'mafraq-qasr-burqu': (.42, 0, 60)}


def card(text, item, monument):
    import cv2
    half, right, down = CARD.get(item['id'], (.5, 0, 0))
    still = """<style>#split text { display:none }</style><script>const pose = () => { measure(); SCALE = BASE; phase = 'aligned'; mode = 1; half = HALF; clear = true;
      refresh(); const at = view(SITE.whole); place(at[0] + RIGHT, at[1] + DOWN); done(); };
      ready.then(() => photo.decode()).then(pose);</script>""".replace('HALF', str(half)).replace('RIGHT', str(right)).replace('DOWN', str(down))
    with tempfile.TemporaryDirectory() as tmp:
        png = Path(tmp) / 'card.png'
        shoot([filled(text, item, monument, still=True).replace('max-width:62vh', 'max-width:none').replace('</html>', still + '</html>')], png, 900, 560)
        image = cv2.imread(str(png))[:520]
        (OUT / f"{item['id']}-card.webp").write_bytes(cv2.imencode('.webp', image, [cv2.IMWRITE_WEBP_QUALITY, 80])[1].tobytes())


if __name__ == '__main__':
    monuments = {m['id']: m for m in json.loads((ROOT / 'assets/ar/catalog.json').read_text(encoding='utf8'))['experiences']}
    text = page()
    items = [site(*s) for s in SITES] + [matched(p, monuments[p['id']]) for p in json.loads(POSES.read_text(encoding='utf8'))]
    items = [for_simulation(item) for item in items]
    # The light of each photo, measured on its standing stones by simulation_match.py --light.
    lights = json.loads(LIGHTS.read_text(encoding='utf8')) if LIGHTS.exists() else {}
    for i in items:
        kept = i['site'] if isinstance(i['site'], dict) else json.loads(i['site'])
        if i['id'] in lights:
            kept['light'] = lights[i['id']]
            i['site'] = kept if isinstance(i['site'], dict) else json.dumps(kept, ensure_ascii=False)
    (OUT / 'page.html').write_text(text, encoding='utf8', newline='\n')
    (OUT / 'sites.json').write_text(json.dumps(items, ensure_ascii=False, indent=1) + '\n', encoding='utf8', newline='\n')
    print(len(items), 'simulations written')
    listed = set(re.findall(r"^    '([a-z0-9-]+)',$", (ROOT / 'lib/features/ar/simulation/ar_simulation.dart').read_text(encoding='utf8'), re.M))
    print('Update ArSimulation.ids:', sorted(listed ^ {i['id'] for i in items}) or 'nothing to do')
    if '--cards' in sys.argv:                    # all of them, or only the ones named after it
        wanted = sys.argv[sys.argv.index('--cards') + 1:]
        items = [i for i in items if not wanted or i['id'] in wanted]
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(2) as pool:
            list(pool.map(lambda i: card(text, i, monuments[i['id']]), items))
        print('cards drawn')
