import json
from pathlib import Path
root=Path('.')
paths=[root/'assets/data/jordan_osm_open_directory.json',root/'docs/research/jordan_discovery_dataset.json',root/'docs/research/audit-2026-11-24/cleaned.json']
for p in paths:
 d=json.loads(p.read_text(encoding='utf-8'))
 if any(x['id']=='amman-childrens-museum' for x in d['places']): continue
 x=dict(next(x for x in d['places'] if x['id']=='amman-jordan-museum'))
 x.update({'id':'amman-childrens-museum','name_en':'Children’s Museum Jordan','name_ar':'متحف الأطفال الأردن','categories':['museums'],'governorate':'Amman','locality':'King Hussein Public Parks, Amman','description':{'en':'A hands-on learning museum with more than 185 interactive exhibits, indoor and outdoor spaces and year-round programs. Families can explore the art studio, library, Tinker Lab and Secret Garden.','ar':'متحف للتعلّم التفاعلي يضم أكثر من 185 معروضة ومساحات داخلية وخارجية وبرامج طوال العام. يمكن للعائلات استكشاف استوديو الفنون والمكتبة ومختبر الابتكار والحديقة السرية.','content_status':'source_summarized'},'source_url':'https://cmj.jo/about-us/','description_source_urls':['https://cmj.jo/about-us/','https://cmj.jo/about-us/?lang=ar','https://museums.visitjordan.com/en/Museum/6'],'image_asset':'assets/images/places/amman-childrens-museum-ai.webp','image_attribution_file':'assets/images/places/amman-childrens-museum-ai.source.json','image_kind':'ai_generated_illustrative','image_is_documentary_photo':False,'contact':{'phone':'+962 6 541 1479'}})
 x['opening_hours']={'text_en':'Seasonal: summer daily 10:00–19:00, closed Tuesday; winter Sun/Mon/Wed 09:00–17:00, Thu/Fri/Sat 10:00–18:00, closed Tuesday. Confirm before visiting.','text_ar':'موسميًا: الصيف يوميًا 10:00–19:00، مغلق الثلاثاء؛ الشتاء الأحد/الاثنين/الأربعاء 09:00–17:00 والخميس/الجمعة/السبت 10:00–18:00، مغلق الثلاثاء. يرجى التأكد قبل الزيارة.','source_ids':['museums_visitjordan_children'],'checked_on':'2026-11-24'}
 x['source_ids']=['cmj_official','museums_visitjordan_children']
 x['prominence']={'label':'not_assessed','reason':'Popularity not measured.'}
 d['places'].append(x);d['record_count']=len(d['places'])
 d['source_registry']['cmj_official']={'source_id':'cmj_official','title':'Children’s Museum Jordan','publisher':'Children’s Museum Jordan','url':'https://cmj.jo/about-us/','source_type':'official_venue','checked_on':'2026-11-24'}
 d['source_registry']['museums_visitjordan_children']={'source_id':'museums_visitjordan_children','title':'The Children’s Museum','publisher':'Jordan Museums','url':'https://museums.visitjordan.com/en/Museum/6','source_type':'government_tourism_portal','checked_on':'2026-11-24'}
 p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
