import json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
d=json.loads((root/'assets/data/jordan_osm_open_directory.json').read_text(encoding='utf-8'))
ai=[x for x in d['places'] if x.get('image_kind')=='ai_generated_illustrative']
docs=[x for x in d['places'] if x.get('image_asset') and x.get('image_kind')=='documentary_photo']
print('AI',len(ai),'flags ok',all(x.get('image_is_documentary_photo') is False for x in ai))
print('AI missing image/manifest',[(x['id'],x.get('image_asset')) for x in ai if not (root/x['image_asset']).is_file() or not (root/x['image_attribution_file']).is_file()])
bad=[]
for x in docs:
 mf=json.loads((root/x['image_attribution_file']).read_text(encoding='utf-8'))
 if not mf.get('license') or not mf.get('creator') or not mf.get('sourceUrl'): bad.append((x['id'],mf))
print('documentary rows',len(docs),'missing license/creator/source',len(bad))
print('attribution markdown coverage:')
import subprocess
subprocess.run(['python','scripts/check_image_attribution_coverage.py'],check=False)
