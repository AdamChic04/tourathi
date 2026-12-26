"""Pictures of one simulation at phone size, for looking at: tools/ar/check_simulation.py <id> <out.png> [ar]
Left to right: the photo as it opens, marking, the past, before and after, evidence only."""
import json
import sys

import build_app_demo as app

if __name__ == '__main__':
    items = {i['id']: i for i in json.loads((app.OUT / 'sites.json').read_text(encoding='utf8'))}
    monuments = {m['id']: m for m in json.loads((app.ROOT / 'assets/ar/catalog.json').read_text(encoding='utf8'))['experiences']}
    item, ar = items[sys.argv[1]], 'ar' in sys.argv[3:]
    states = ["SCALE=BASE;phase='start';place(...view(SITE.first));refresh()", "if(AXES){phase='mark';step=1;topic='mark';SCALE=CLOSE;refresh();place(...target())}else{phase=SITE.search?'find':'skip';topic=SITE.search?'find':'mark';refresh()}",
              "phase='aligned';topic='aligned';tour=run=1;SCALE=BASE;refresh();place(...view(SITE.whole))", "phase='aligned';topic='compare';tour=run=1;SCALE=BASE;mode=1;half=.5;refresh();place(...view(SITE.whole));draw()",
              "phase='aligned';topic='evidence';tour=run=1;SCALE=BASE;look.min=.5;refresh();place(...view(SITE.whole))"]
    text = app.filled(app.page(), item, monuments[item['id']], ar=ar, still=True).replace('max-width:62vh', 'max-width:none')
    app.shoot([text.replace('</html>', '<script>const go=()=>setTimeout(()=>{' + s + ';done()},50);ready.then(()=>photo.decode()).then(go)</script></html>') for s in states], sys.argv[2], 372, 826)
