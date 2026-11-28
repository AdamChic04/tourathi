import json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
paths=[root/'assets/data/jordan_osm_open_directory.json',root/'docs/research/jordan_discovery_dataset.json',root/'docs/research/audit-2026-11-24/cleaned.json']
data=json.loads(paths[0].read_text(encoding='utf-8'))
by_id={r['id']:r for r in data['places']}
aliases={
 'osm-node-597297758':'zarqa-qasr-azraq',
 'osm-node-597303024':'zarqa-qasr-amra',
 'osm-way-35200794':'ajloun-castle',
 'osm-way-35200952':'amman-citadel',
 'osm-way-48012532':'madaba-mukawir',
 'osm-way-106995824':'aqaba-fort',
 'osm-way-608094627':'amman-roman-theatre',
 'osm-way-696170481':'balqa-abu-jaber-museum',
 'osm-way-769451030':'irbid-pella',
 'osm-way-1056469265':'ajloun-mar-elias',
 'osm-way-1057951988':'mafraq-umm-al-jimal',
}
merged=[]
for patch_path in sorted((root/'docs/research/agent-patches').glob('*.json')):
 patch=json.loads(patch_path.read_text(encoding='utf-8'))
 for item in patch.get('records',[]):
  item_id=item.get('id')
  target=by_id.get(item_id) or by_id.get(aliases.get(item_id))
  if target is None: raise SystemExit(f"Unknown ID {item.get('id')} in {patch_path.name}")
  changes=item.get('fields',{})
  if not changes:
   changes={k:v for k,v in item.items() if k in {'description','description_source_urls','image_asset','image_attribution_file','image_kind','image_is_documentary_photo','governorate','verification_note'}}
  changes={k:v for k,v in changes.items() if v not in (None,'',[])}
  if item_id in aliases:
   desc=changes.get('description',{})
   current=target.setdefault('description',{})
   for language in ('en','ar'):
    if not current.get(language) and desc.get(language): current[language]=desc[language]
   urls=list(target.get('description_source_urls') or [])
   target['description_source_urls']=list(dict.fromkeys(urls+changes.get('description_source_urls',[])))
  else:
   target.update(changes)
  merged.append((patch_path.name,target['id']))
for p in paths: p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(f'Merged {len(merged)} scoped record overlays, skipping blank values.')
