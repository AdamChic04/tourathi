import json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
paths=[root/'assets/data/jordan_osm_open_directory.json',root/'docs/research/jordan_discovery_dataset.json',root/'docs/research/audit-2026-11-24/cleaned.json']
pairs={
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
primary=json.loads(paths[0].read_text(encoding='utf-8'))
if not primary['source_registry'].get('openstreetmap'):
 primary['source_registry']['openstreetmap']={'source_id':'openstreetmap','title':'OpenStreetMap contributors','publisher':'OpenStreetMap','url':'https://www.openstreetmap.org/copyright','source_type':'open_geodata','checked_on':'2026-11-20','reuse_note':'Map data is available under the Open Database License (ODbL); attribute OpenStreetMap and retain source feature links where coordinates are reused.'}
removed=[]
for duplicate_id,canonical_id in pairs.items():
 duplicate=next((r for r in primary['places'] if r['id']==duplicate_id),None)
 canonical=next((r for r in primary['places'] if r['id']==canonical_id),None)
 if duplicate is None: continue
 if canonical is None: raise SystemExit(f'Missing canonical record {canonical_id}')
 if not canonical.get('coordinates') and duplicate.get('coordinates'):
  canonical['coordinates']=duplicate['coordinates']
  canonical.setdefault('data_quality',{}).setdefault('notes',[]).append(f"Approximate map coordinates merged from duplicate OpenStreetMap feature {duplicate_id}; not a surveyed entrance.")
 canonical['source_ids']=list(dict.fromkeys((canonical.get('source_ids') or [])+(duplicate.get('source_ids') or [])+['openstreetmap']))
 canonical['merged_osm_record_ids']=list(dict.fromkeys(canonical.get('merged_osm_record_ids',[])+[duplicate_id]))
 if not canonical.get('image_asset') and duplicate.get('image_asset'):
  for key in ('image_asset','image_attribution_file','image_kind','image_is_documentary_photo'):
   if duplicate.get(key): canonical[key]=duplicate[key]
 removed.append({'duplicate_id':duplicate_id,'merged_to':canonical_id,'reason':'same named, source-identified physical site already has a canonical app record; retained the canonical record and merged missing approximate coordinates and OSM provenance.','duplicate_record':duplicate})
if removed:
 remove_ids={r['duplicate_id'] for r in removed}
 primary['places']=[r for r in primary['places'] if r['id'] not in remove_ids]
 primary['record_count']=len(primary['places'])
for p in paths:
 data=primary if p==paths[0] else json.loads(p.read_text(encoding='utf-8'))
 if p!=paths[0]:
  remove_ids={r['duplicate_id'] for r in removed}
  for row in data['places']:
   if row['id'] in pairs.values():
    src=next((r['duplicate_record'] for r in removed if r['merged_to']==row['id']),None)
    if src and not row.get('coordinates') and src.get('coordinates'): row['coordinates']=src['coordinates']
    if src: row['source_ids']=list(dict.fromkeys((row.get('source_ids') or [])+(src.get('source_ids') or [])+['openstreetmap'])); row['merged_osm_record_ids']=list(dict.fromkeys(row.get('merged_osm_record_ids',[])+[next(r['duplicate_id'] for r in removed if r['merged_to']==row['id'])]))
  data['places']=[r for r in data['places'] if r['id'] not in remove_ids]
  data['record_count']=len(data['places'])
  data['source_registry']['openstreetmap']=primary['source_registry']['openstreetmap']
 p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
if removed:
 (root/'docs/research/audit-2026-11-24/semantically-merged-duplicates.json').write_text(json.dumps({'removed_duplicate_count':len(removed),'resulting_record_count':len(primary['places']),'records':removed},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Merged verified duplicate sites:',len(removed),'remaining records:',len(primary['places']))
