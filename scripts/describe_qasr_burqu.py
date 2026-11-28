import json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
paths=[root/'assets/data/jordan_osm_open_directory.json',root/'docs/research/jordan_discovery_dataset.json',root/'docs/research/audit-2026-11-24/cleaned.json']
en='Qasr Burqu is a remote desert archaeological complex in Mafraq Governorate. The Jordan Tourism Board describes its Roman construction around a freshwater source; research documents later Roman-to-early-Islamic use and water-management works. Visitors should verify access and travel arrangements before setting out.'
ar='قصر برقع مجمّع أثري صحراوي ناءٍ في محافظة المفرق. يذكر موقع هيئة تنشيط السياحة الأردنية أن الرومان بنوه للتحكم بمصدر للمياه العذبة؛ وتوثّق الأبحاث استخدامًا امتد من العصر الروماني إلى بدايات العصر الإسلامي ومنشآت لإدارة المياه. يُنصح بالتحقق من إمكانية الوصول وترتيبات الرحلة قبل التوجه إليه.'
sources=['https://international.visitjordan.com/wheretogo/desert-castles/','https://www.dainst.org/en/research/projects/qasr-burqu-siedlungstaetigkeit-und-ressourcennutzung-in-der-wuestensteppe-im-uebergang-vom-3-zum-8-jh-jordanien/5586']
for p in paths:
 d=json.loads(p.read_text(encoding='utf-8'))
 row=next(r for r in d['places'] if r['id']=='osm-way-1449540816')
 row['description']={'en':en,'ar':ar,'content_status':'source_summarized'}
 row['description_source_urls']=sources
 row['governorate']='Mafraq'
 p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
