"""Reproducible conservative tourism audit. No external fetching or invented facts."""
import json, shutil, hashlib, collections, re, math, ast, tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
AUD=ROOT/'docs/research/audit-2026-11-24'; AUD.mkdir(exist_ok=True)
ASSET=ROOT/'assets/data/jordan_osm_open_directory.json'
BACK=AUD/'original.json'
if not BACK.exists(): shutil.copy2(ASSET,BACK)
D=json.loads(BACK.read_text(encoding='utf-8'))
J='https://international.visitjordan.com/'
T='https://ticket.gov.jo/en'
F=J+'page/17/entrance-fees/'
# Explicit record-level matches: name, mapped feature type and coordinates inspected.
E={}
def add(ids,cat,url):
 for i in ids.split(): E[i]=(cat,url)
add('osm-way-35200794 osm-way-1056469265','heritage',J+'wheretogo/ajloun/')
add('osm-way-295183528','tourist_natural',J+'wheretogo/ajloun/')
add('osm-way-35200952 osm-way-608094627 osm-way-350877997 osm-way-769451030 osm-way-82908941 osm-way-1057951988','heritage',T)
add('osm-node-597297758 osm-node-597303024 osm-way-106995824 osm-node-4788898321 osm-way-179440338','heritage',F)
add('osm-way-981642437 osm-way-981642439 osm-way-565964984','tourist_natural',F)
add('osm-way-696170481','heritage',J+'wheretogo/as-salt/')
add('osm-node-547993845 osm-way-48012532 osm-way-424506592','heritage',J+'where-to-go/')
add('osm-way-1449540816','heritage',J+'wheretogo/desert-castles/')
add('osm-node-9704158937 osm-node-7098675686','food_drink','https://jerash.visitjordan.com/en/Sites/2')
add('osm-way-392645977','food_drink','https://traveljordanian.imagine.com.jo/en/Experiences')
# Preserve exact cached boundary provenance, not a claim of current legal boundaries.
cache=Path(tempfile.gettempdir())/'tourathi_osm_research'
for name in ['geoBoundaries-JOR-ADM1.geojson','geoBoundaries-JOR-ADM1-metadata.json']:
 if not (AUD/name).exists(): shutil.copy2(cache/name,AUD/name)
tree=ast.parse((ROOT/'scripts/build_osm_jordan_directory.py').read_text(encoding='utf-8'))
funs=[x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name in ('in_ring','in_geometry','canonical_governorate','governorate_at')]
ns={};exec(compile(ast.Module(body=funs,type_ignores=[]),'<boundary-functions>','exec'),ns)
features=json.loads((AUD/'geoBoundaries-JOR-ADM1.geojson').read_text())['features']
bounds=[(x['properties']['shapeName'],x['geometry']) for x in features]
def govname(s): return {'Tafileh':'Tafilah',"Ma'an":'Ma’an'}.get(s,s)
def category(r):
 t=r.get('source_tags',{})
 if t.get('amenity') in ('restaurant','cafe','fast_food','food_court','ice_cream') or t.get('shop') in ('bakery','confectionery','tea','coffee'): return 'food_drink'
 if t.get('historic') or t.get('tourism') in ('museum','gallery'): return 'heritage'
 if t.get('natural') or t.get('leisure')=='nature_reserve' or t.get('tourism')=='viewpoint': return 'tourist_natural'
 return 'activities_events'
def write(name,obj): (AUD/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
kept=[];review=[];removed=[];seen={};duplicates=[]
for original in D['places']:
 r=json.loads(json.dumps(original)); rid=r.get('id');t=r.get('source_tags',{}); c=r.get('coordinates') or {};lat=c.get('latitude');lon=c.get('longitude')
 reason=None
 if not rid or not any(r.get(k) for k in ['name_en','name_ar','name_native']): reason='missing_identity'
 if not isinstance(lat,(float,int)) or not isinstance(lon,(float,int)) or not (-90<=lat<=90 and -180<=lon<=180): reason='invalid_coordinates'
 if rid in seen:
  if original==seen[rid]:
   removed.append({'record':original,'reason':'exact_duplicate_id_and_payload','duplicate_of':rid});duplicates.append(rid);continue
  reason='conflicting_duplicate_id'
 seen[rid]=original
 if t.get('access') in ('private','no'): reason='private_or_no_access_requires_visitor_permission_evidence'
 excluded=(t.get('place') in ('neighbourhood','suburb','quarter','residential') or t.get('shop') in ('supermarket','convenience','chemist') or t.get('amenity') in ('pharmacy','bank','post_office'))
 if excluded and rid not in E:
  removed.append({'record':original,'reason':'non_tourism_primary_source_tag','evidence':t});continue
 g=ns['governorate_at'](lon,lat,bounds) if reason!='invalid_coordinates' else None
 if not g: reason=reason or 'outside_reference_boundaries_or_invalid_location'
 if rid not in E: reason=reason or ('generic_geographic_feature_without_visitor_evidence' if t.get('natural') in ('peak','spring','wood','water','cliff','rock') else 'independent_place_identity_and_visitor_use_not_yet_verified')
 if reason:
  review.append({'record':original,'reason':reason,'candidate_category':category(r),'boundary_governorate':govname(g),'required_action':'Verify named site/branch, coordinates, visitor relevance and public access with operator or authoritative source. Do not reject merely for low popularity.'});continue
 cat,url=E[rid];r['governorate']=govname(g)
 r['tourism_category']=cat
 r['prominence']={'label':'not_assessed','reason':'No comparable visitor popularity evidence collected.'}
 r['verification']={'checked_on':'2026-11-24','status':'identity_and_tourism_scope_supported','source_urls':[url,r['source_url']],'coordinate_status':'Original OSM point/way average retained; not a surveyed entrance.','governorate_method':'Point in cached geoBoundaries ADM1 polygon; boundary vintage 2006, not current cadastral verification.','operational_status':'not_verified','fields_not_rechecked':['hours','prices','contact','accessibility']}
 r['data_quality']={'status':'partially_verified','notes':['Identity and tourism scope supported; current opening, exact entrance coordinates and operational fields are not independently verified.']}
 r['event_details']=None
 for k in ['name_en','name_ar','name_native']:
  if isinstance(r.get(k),str):r[k]=' '.join(r[k].split())
 kept.append(r)
G=['Amman','Irbid','Zarqa','Balqa','Madaba','Jerash','Ajloun','Mafraq','Karak','Tafilah','Ma’an','Aqaba']
C=['heritage','tourist_natural','food_drink','activities_events']
coverage={g:{c:sum(r['governorate']==g and r['tourism_category']==c for r in kept) for c in C} for g in G}
out=json.loads(json.dumps(D));out.update(places=kept,record_count=len(kept),generated_on='2026-11-24',coverage_statement='Conservative source-supported subset. Excluded candidates remain in the dated audit review list; no claim of exhaustive coverage or current operation.',coverage_by_governorate={g:{'records':sum(coverage[g].values()),'categories':coverage[g]} for g in G})
out.pop('record_target_per_governorate',None)
write('cleaned.json',out);write('removed.json',removed);write('review.json',review);write('coverage.json',coverage)
summary={'original':len(D['places']),'retained':len(kept),'removed':len(removed),'duplicates':len(duplicates),'review':len(review),'new_records':0,'counts_definition':'Original = retained + removed + review. Confirmed duplicates are a subset of removed. Suspected duplicates remain in review; distinct branches not automatically merged.','original_sha256':hashlib.sha256(BACK.read_bytes()).hexdigest()}
write('summary.json',summary)
assert len(kept)+len(removed)+len(review)==len(D['places'])
assert len({r['id'] for r in kept})==len(kept)
assert all(r.get('source_url') and r.get('categories') for r in kept)
for path in [ASSET,ROOT/'docs/research/jordan_osm_open_directory.json']: path.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(summary));print(json.dumps(coverage,ensure_ascii=True))
