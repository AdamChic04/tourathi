import json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
paths=[root/'assets/data/jordan_osm_open_directory.json',root/'docs/research/jordan_discovery_dataset.json',root/'docs/research/audit-2026-11-24/cleaned.json']
for p in paths:
 d=json.loads(p.read_text(encoding='utf-8'))
 if not any(r.get('id')=='aqaba-seven-pillars' for r in d['places']):
  template=next(r for r in d['places'] if r.get('id')=='maan-wadi-rum')
  row=json.loads(json.dumps(template))
  row.update({'id':'aqaba-seven-pillars','name_en':'Seven Pillars of Wisdom, Wadi Rum','name_ar':'أعمدة الحكمة السبعة في وادي رم','record_type':'place','categories':['adventure','tourism'],'discovery_context':'named natural landmark within Wadi Rum Protected Area','governorate':'Aqaba','locality':'Wadi Rum','address':None,'coordinates':None,'description':{'en':'The Seven Pillars of Wisdom is a sandstone landmark in Wadi Rum that the Jordan Tourism Board lists among the area’s notable sites. Its name is associated with T. E. Lawrence’s memoir. Visitors can view the formation as part of a guided Wadi Rum excursion; routes and access depend on local operators and conditions.','ar':'أعمدة الحكمة السبعة معلم من الحجر الرملي في وادي رم تذكره هيئة تنشيط السياحة الأردنية ضمن المواقع البارزة في المنطقة. ويرتبط اسمه بمذكرات تي. إي. لورنس. يمكن مشاهدة التكوين ضمن جولة إرشادية في وادي رم؛ ويعتمد المسار وإمكانية الوصول على المشغّلين المحليين والظروف.','content_status':'source_summarized'},'visitor_activities':'View the sandstone landmark during a locally arranged Wadi Rum excursion; verify the route and access with the operator.','opening_hours':None,'prices':[],'visit_duration_minutes':None,'contact':None,'booking_url':None,'source_ids':['jtb_wadi_rum_landmark','unesco_wadi_rum'],'source_url':'https://international.visitjordan.com/blog/13/have-you-seen-the-martian-heres-how-you-can-travel-to-mars/','description_source_urls':['https://international.visitjordan.com/blog/13/have-you-seen-the-martian-heres-how-you-can-travel-to-mars/','https://whc.unesco.org/en/list/1377/'],'image_asset':'assets/images/places/aqaba-seven-pillars-ai.webp','image_attribution_file':'assets/images/places/aqaba-seven-pillars-ai.source.json','image_kind':'ai_generated_illustrative','image_is_documentary_photo':False,'data_quality':{'status':'partially_verified','notes':['Jordan Tourism Board identifies the Seven Pillars as a notable Wadi Rum site; exact trail/route, access, hours, and coordinates not verified. The image is AI-generated and illustrative, not an exact view.']}})
  row['prominence']={'label':'not_assessed','reason':'Popularity was not measured in the source research.'}
  d['places'].append(row)
  d['source_registry']['jtb_wadi_rum_landmark']={'source_id':'jtb_wadi_rum_landmark','title':'Wadi Rum attractions and notable sites','publisher':'Jordan Tourism Board','url':'https://international.visitjordan.com/blog/13/have-you-seen-the-martian-heres-how-you-can-travel-to-mars/','source_type':'official_tourism_authority','checked_on':'2026-11-24','reuse_note':'Summarized factual metadata; no source prose or photos copied.'}
  d['source_registry']['unesco_wadi_rum']={'source_id':'unesco_wadi_rum','title':'Wadi Rum Protected Area','publisher':'UNESCO World Heritage Centre','url':'https://whc.unesco.org/en/list/1377/','source_type':'international_heritage_authority','checked_on':'2026-11-24','reuse_note':'Summarized factual context; no source prose or photos copied.'}
  d['record_count']=len(d['places'])
  if 'coverage_by_governorate' in d:
   gov=d['coverage_by_governorate'].setdefault('Aqaba',{'records':0,'categories':{}})
   gov['records']=sum(r.get('governorate')=='Aqaba' for r in d['places'])
   gov.setdefault('categories',{})['tourist_natural']=gov['categories'].get('tourist_natural',0)+1
 p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
