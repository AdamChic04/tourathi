import json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
paths=[root/'assets/data/jordan_osm_open_directory.json',root/'docs/research/jordan_discovery_dataset.json',root/'docs/research/audit-2026-11-24/cleaned.json']
manifest={'id':'amman-souq-al-sukar-ai','name':'Souq Al-Sukar, downtown Amman','media_type':'ai_generated_illustrative_image','source':'OpenAI built-in image generation tool','generated_on':'2026-11-24','documentary_photo':False,'prompt_summary':'Illustrative traditional produce market scene in downtown Amman, based on the Jordan Tourism Board Souq Al-Sukar visitor description.','fact_basis_urls':['https://international.visitjordan.com/wheretogo/amman/'],'notice':'AI-generated illustration; not an actual photograph of Souq Al-Sukar or a specific vendor.'}
for p in paths:
 data=json.loads(p.read_text(encoding='utf-8'))
 row=next(x for x in data['places'] if x['id']=='amman-al-balad-markets')
 row.update({'name_en':'Souq Al-Sukar (Downtown Produce Market)','name_ar':'سوق السكر (سوق المنتجات في وسط البلد)','locality':'Downtown Amman','description':{'en':'Souq Al-Sukar is a busy downtown Amman fruit and vegetable market where local residents shop for fresh produce. Visitors can walk through the market and see everyday produce trading; hours and vendor availability are not verified.','ar':'سوق السكر سوق مزدحم للفواكه والخضروات في وسط عمّان، يتسوق فيه السكان لشراء المنتجات الطازجة. يمكن للزوار التجول بين المحال ومشاهدة حركة البيع اليومية؛ لم تُتحقق ساعات العمل أو توفر الباعة.','content_status':'source_summarized'},'description_source_urls':['https://international.visitjordan.com/wheretogo/amman/'],'image_asset':'assets/images/places/amman-souq-al-sukar-ai.webp','image_attribution_file':'assets/images/places/amman-souq-al-sukar-ai.source.json','image_kind':'ai_generated_illustrative','image_is_documentary_photo':False})
 p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(root/'assets/images/places/amman-souq-al-sukar-ai.source.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
# Keep the preexisting research review queue consistent with the now-specific venue.
patch=root/'docs/research/agent-patches/amman_balqa.json'
if patch.is_file():
 d=json.loads(patch.read_text(encoding='utf-8'))
 d['review_items']=[i for i in d.get('review_items',[]) if i.get('id')!='amman-al-balad-markets']
 patch.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
