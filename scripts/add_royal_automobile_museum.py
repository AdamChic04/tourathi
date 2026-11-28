import json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
paths=[root/'assets/data/jordan_osm_open_directory.json',root/'docs/research/jordan_discovery_dataset.json',root/'docs/research/audit-2026-11-24/cleaned.json']
data=json.loads(paths[0].read_text(encoding='utf-8'))
if not any(p.get('id')=='amman-royal-automobile-museum' for p in data['places']):
 template=next(p for p in data['places'] if p.get('id')=='amman-jordan-museum')
 row=json.loads(json.dumps(template))
 row.update({'id':'amman-royal-automobile-museum','name_en':'Royal Automobile Museum','name_ar':'متحف السيارات الملكي','record_type':'place','categories':['heritage'],'discovery_context':'museum and royal history','governorate':'Amman','locality':'King Hussein Public Parks, Amman','address':None,'description':{'en':'The Royal Automobile Museum in Amman displays more than 100 classic royal cars and motorcycles. Its collection offers a perspective on Jordan’s Hashemite history through vehicles associated with the Royal Family. Check the museum’s official website for current opening and ticket details.','ar':'يعرض متحف السيارات الملكي في عمّان أكثر من 100 سيارة ودراجة نارية كلاسيكية ملكية. وتقدم مجموعته نافذة على تاريخ الأردن الهاشمي من خلال مركبات ارتبطت بالعائلة المالكة. يُرجى مراجعة الموقع الرسمي للمتحف لمعرفة أوقات الزيارة وأسعار التذاكر الحالية.','content_status':'source_summarized'},'opening_hours':None,'prices':[],'contact':None,'booking_url':'https://royalautomuseum.jo/','source_ids':['jtb_amman','royal_automobile_museum_official'],'source_url':'https://royalautomuseum.jo/','description_source_urls':['https://royalautomuseum.jo/','https://international.visitjordan.com/wheretogo/amman/'],'image_asset':'assets/images/places/amman-royal-automobile-museum.webp','image_attribution_file':'assets/images/places/amman-royal-automobile-museum.source.json','image_kind':'documentary_photo','image_is_documentary_photo':True,'data_quality':{'status':'partially_verified','notes':['Identity and visitor collection supported by official museum website and Jordan Tourism Board. Opening hours and admission were not rechecked for this entry.']}})
 row['prominence']={'label':'not_assessed','reason':'Popularity was not measured in the source research.'}
 data['places'].append(row)
 data['source_registry']['royal_automobile_museum_official']={'source_id':'royal_automobile_museum_official','title':'Royal Automobile Museum official website','publisher':'Royal Automobile Museum','url':'https://royalautomuseum.jo/','source_type':'official_venue','checked_on':'2026-11-24','reuse_note':'Use for factual metadata; do not reproduce site text or imagery without permission.'}
 data['source_registry']['jtb_amman']={'source_id':'jtb_amman','title':'Amman attractions: Royal Automobile Museum','publisher':'Jordan Tourism Board','url':'https://international.visitjordan.com/wheretogo/amman/','source_type':'official_tourism_authority','checked_on':'2026-11-24','reuse_note':'Summarized factual metadata; no source prose or photos copied.'}
 data['record_count']=len(data['places'])
 if 'coverage_by_governorate' in data:
  data['coverage_by_governorate']['Amman']['records']=sum(1 for p in data['places'] if p.get('governorate')=='Amman')
  data['coverage_by_governorate']['Amman']['categories']=dict(data['coverage_by_governorate']['Amman'].get('categories',{}))
  category=row['tourism_category']; data['coverage_by_governorate']['Amman']['categories'][category]=data['coverage_by_governorate']['Amman']['categories'].get(category,0)+1
 for p in paths: p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Added verified Royal Automobile Museum record; count',data['record_count'])
