from __future__ import annotations
import json, re, html
from pathlib import Path
from datetime import date

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs' / 'research' / 'jordan_discovery_dataset.json'
CHECKED = '2026-11-20'

# Parse the app's existing owner-supplied 61-place seed without editing it.
seed_text = (ROOT / 'lib/data/mock/jordan_place_seed.dart').read_text(encoding='utf-8')
place_rx = re.compile(r"_place\('((?:\\.|[^'])*)',\s*'((?:\\.|[^'])*)',\s*'((?:\\.|[^'])*)',\s*'((?:\\.|[^'])*)',\s*'((?:\\.|[^'])*)',\s*'((?:\\.|[^'])*)'\)")
def unescape_dart(s: str) -> str:
    return s.replace("\\'", "'").replace('\\\\', '\\')
raw_places = [tuple(unescape_dart(x) for x in m.groups()) for m in place_rx.finditer(seed_text)]

# Current app descriptions are editorial summaries and the README explicitly says
# they are not fact-verified. Retain them only with this provenance label.
guide_text = (ROOT / 'lib/data/content/destination_guides.dart').read_text(encoding='utf-8')
guide_rx = re.compile(r"'([^']+)':\s*DestinationGuide\(\s*'((?:\\.|[^'])*)',\s*'((?:\\.|[^'])*)'\s*\)", re.S)
guides = {unescape_dart(k): (unescape_dart(en), unescape_dart(ar)) for k,en,ar in guide_rx.findall(guide_text)}

# Parse independent visitor facts from the existing research seed.
facts_text = (ROOT / 'supabase/seed/20261111_researched_visit_facts.sql').read_text(encoding='utf-8')
stmt_rx = re.compile(r"update public\.place_visit_facts set (.*?) where place_id = '([^']+)';", re.S)
val_rx = re.compile(r"([a-z_]+)\s*=\s*(NULL|'(?:''|[^'])*'|[-+]?[0-9]+(?:\.[0-9]+)?)")
def sql_value(v):
    if v == 'NULL': return None
    if v.startswith("'"): return v[1:-1].replace("''", "'")
    try: return float(v) if '.' in v else int(v)
    except ValueError: return v
facts = {}
for body, pid in stmt_rx.findall(facts_text):
    facts[pid] = {k: sql_value(v) for k,v in val_rx.findall(body)}

source_registry = {}
def add_source(sid, title, url, organization, notes=None, local_path=None):
    source_type = ('official_events_calendar' if 'official events calendar' in organization.lower()
                   else 'government_tourism_portal' if 'Jordan Ministry of Tourism' in organization or 'Jordan Tourism Board' in organization
                   else 'tourism_business_guide' if 'Royal Jordanian' in organization
                   else 'industry_association' if 'Association' in organization
                   else 'local_discovery_platform' if 'JoAlive' in organization
                   else 'public_business_directory' if any(site in organization for site in ('Paijes','EatOutMap','Cybo'))
                   else 'public_review_platform' if 'Tripadvisor' in organization
                   else 'local_destination_portal' if 'As-Salt Story' in organization or 'Visit Karak' in organization or 'Visit Aqaba' in organization or 'Visit Jerash' in organization
                   else 'business_or_operator' if organization in ('Beit Sitti',)
                   else 'project_supplied_data' if 'Project' in organization or 'TouRathi' in organization
                   else 'source_listing')
    source_registry[sid] = {
      'source_id': sid, 'title': title, 'publisher': organization,
      'url': url, 'source_type': source_type, 'checked_on': CHECKED, 'publication_or_update_date': None,
      'reuse_note': 'Metadata and short factual summaries only; do not reproduce source prose or photos without permission.'
    }
    if notes: source_registry[sid]['notes'] = notes
    if local_path: source_registry[sid]['local_reference'] = local_path

add_source('tourathi_seed','Existing TouRathi 61-place catalog',None,'Project owner supplied data',
           'Names, governorates, categories and discovery context are taken from the existing project catalog; this is not independent verification.',
           'lib/data/mock/jordan_place_seed.dart')
add_source('tourathi_guides','Existing destination editorial summaries',None,'TouRathi project',
           'Descriptions are already in the project and explicitly marked unverified in the project README. They are retained as draft text, not source-verified facts.',
           'lib/data/content/destination_guides.dart')
add_source('tourathi_fact_seed','Existing sourced visitor-facts seed',None,'TouRathi project research',
           'Operational facts in the seed were checked 2026-11-11; check date is not a live guarantee. See source URLs per field.',
           'supabase/seed/20261111_researched_visit_facts.sql')

places=[]
for pid,en,ar,gov,cat,kind in raw_places:
    desc_en, desc_ar = guides.get(pid, ('',''))
    f=facts.get(pid,{})
    refs=['tourathi_seed']
    if desc_en or desc_ar: refs.append('tourathi_guides')
    for url_field,name_field in [('gps_source_url','gps_source_name'),('hours_source_url','hours_source_name'),('admission_source_url','admission_source_name')]:
        url=f.get(url_field)
        if url:
            sid='url_'+str(abs(hash(url)))
            if sid not in source_registry:
                add_source(sid, f.get(name_field) or 'Source recorded in project research', url,
                           f.get(name_field) or 'Source recorded in project research',
                           'Supports only the matching field(s) that cite it; values are not guaranteed current.')
            refs.append(sid)
    opening=None
    if f.get('hours_text_en') or f.get('hours_text_ar'):
        opening={'text_en':f.get('hours_text_en'),'text_ar':f.get('hours_text_ar'),
                 'source_ids':[r for r in refs if r.startswith('url_') and source_registry[r]['url']==f.get('hours_source_url')],
                 'checked_on':f.get('hours_checked_on')}
    coords=None
    if f.get('gps_lat') is not None and f.get('gps_lon') is not None:
        coords={'latitude':f['gps_lat'],'longitude':f['gps_lon'],'precision':f.get('gps_precision'),
                'source_ids':[r for r in refs if r.startswith('url_') and source_registry[r]['url']==f.get('gps_source_url')],
                'checked_on':f.get('gps_checked_on')}
    prices=[]
    if f.get('admission_kind'):
        prices.append({'kind':f.get('admission_kind'),'label_en':f.get('admission_name_en'),
          'label_ar':f.get('admission_name_ar'),'currency':'JOD','unit_en':f.get('admission_unit_en'),
          'amount_by_visitor_type':{'Jordanian':f.get('admission_jordanian'),'resident':f.get('admission_resident'),
                                    'international':f.get('admission_international'),'same_day_visitor':f.get('admission_day_visitor')},
          'conditions_en':f.get('admission_conditions_en'),'conditions_ar':f.get('admission_conditions_ar'),
          'source_ids':[r for r in refs if r.startswith('url_') and source_registry[r]['url']==f.get('admission_source_url')],
          'checked_on':f.get('admission_checked_on'),'is_live_quote':False})
    places.append({
      'id':pid,'name_en':en,'name_ar':ar,'record_type':'place',
      'categories':[cat], 'discovery_context':kind,
      'prominence':{'label':'not_assessed','reason':'Popularity was not measured in the source research; inherited app-catalog inclusion is not evidence of visitor popularity.'},
      'event_details':None,
      'governorate':gov,'locality':None,'address':None,'coordinates':coords,
      'description':{'en':desc_en or None,'ar':desc_ar or None,'content_status':'existing_editorial_summary_unverified' if (desc_en or desc_ar) else 'missing'},
      'visitor_activities':None,'opening_hours':opening,'prices':prices or None,
      'visit_duration_minutes':None,'visit_duration_text':None,
      'accessibility':None,'facilities':None,'contact':None,'booking_url':None,
      'data_quality':{'status':'partial','notes':['Catalog identity/category/governorate are owner-supplied, not independently checked.','Existing description is unverified editorial content.','Null means unknown/not sourced; do not interpret as free, open, accessible, or unavailable.']},
      'source_ids':list(dict.fromkeys(refs))
    })

# Additional places / food spots / bookable experiences researched from operator,
# tourism board, national carrier, restaurant association and local destination portal sources.
extra_sources = [
('jtb_ummqais','Umm Qais, Jordan — official destination and experiences page','https://international.visitjordan.com/wheretogo/umm-qais/?tabId=156','Jordan Tourism Board'),
('jtb_ajloun','Ajloun — official destination, reserve trails and food page','https://international.visitjordan.com/wheretogo/ajloun/','Jordan Tourism Board'),
('jtb_meaningful','Meaningful Trips in Jordan','https://international.visitjordan.com/whattodo/meaningful-trips/','Jordan Tourism Board'),
('rj_food_index','Where to Dine in Amman / Street Food in Amman','https://www.rj.com/ar/explore-jordan/taste-of-jordan/fine-dining/','Royal Jordanian'),
('rj_falafel_quds','Falafel Al-Quds — Taste of Jordan listing','https://www.rj.com/ar/explore-jordan/taste-of-jordan/fine-dining/falafel-al-quds','Royal Jordanian'),
('rj_habiba','Habiba Downtown — Taste of Jordan listing','https://www.rj.com/ar/explore-jordan/taste-of-jordan/fine-dining/habiba-downtown','Royal Jordanian'),
('rj_hashem','Hashem — Taste of Jordan listing','https://www.rj.com/ar/explore-jordan/taste-of-jordan/fine-dining/hashem','Royal Jordanian'),
('rj_shawarma_reem','Shawarma Reem — Taste of Jordan listing','https://www.rj.com/ar/explore-jordan/taste-of-jordan/fine-dining/shawarma-reem','Royal Jordanian'),
('rj_alquds','Al Quds — Taste of Jordan listing','https://www.rj.com/ar/explore-jordan/taste-of-jordan/fine-dining/al-quds','Royal Jordanian'),
('beit_sitti','Cook and Dine — Beit Sitti operator page','https://beitsitti.com/ar/cook-and-dine/','Beit Sitti'),
('salt_story_gherbal','Gherbal Restaurant','https://www.visit-assalt.com/en/Experinces/31','As-Salt Story / Visit As-Salt'),
('salt_jra_jalad','Jalad Hills Restaurant','https://www.jra.jo/jalad-hills-restaurant','Jordan Restaurant Association'),
('jordan_heritage_kitchen','Jordan Heritage Kitchen','https://www.traveljordanian.com/explore/history-and-cultural-tourism/jordan-heritage-Kitchen?lang=en','Travel Jordanian'),
('jtb_amman_food_map','Amman attractions, culture and food directory','https://international.visitjordan.com/Brochures/Amman%20map-English%20for%20Web.pdf','Jordan Tourism Board'),
('traveljordanian_cultural_index','History and Cultural Tourism experiences directory','https://traveljordanian.com/explore/history-and-cultural-tourism','Jordan Ministry of Tourism and Antiquities / Travel Jordanian'),
('traveljordanian_rural_index','Agri and Rural Tourism experiences directory','https://traveljordanian.com/explore/agri-and-rural-tourism','Jordan Ministry of Tourism and Antiquities / Travel Jordanian'),
('ferial_kitchen','Ferial’s Culinary Kitchen','https://www.traveljordanian.com/explore/history-and-cultural-tourism/ferial-s-cuilnary-kitchen?lang=en','Jordan Ministry of Tourism and Antiquities / Travel Jordanian'),
('cheesemaking_irbid','Cheesemaking Experience','https://traveljordanian.com/explore/history-and-cultural-tourism/cheesemaking-experience?lang=en','Jordan Ministry of Tourism and Antiquities / Travel Jordanian'),
('durzi_azraq','Durzi Food','https://traveljordanian.com/explore/history-and-cultural-tourism/durzi-food?lang=en','Jordan Ministry of Tourism and Antiquities / Travel Jordanian'),
('walking_history_mafraq','Walking with History','https://traveljordanian.com/explore/history-and-cultural-tourism/walking-with-history?lang=en','Jordan Ministry of Tourism and Antiquities / Travel Jordanian'),
('jerash_festival','Jerash Festival for Culture and Arts','https://international.visitjordan.com/wheretogo/jerash/','Jordan Tourism Board'),
('beesan_beekeeping','Beesan Beekeeping','https://traveljordanian.com/explore/agri-and-rural-tourism','Jordan Ministry of Tourism and Antiquities / Travel Jordanian'),
('beit_khairat_souf','Bait Khairat Souf','https://traveljordanian.com/explore/history-and-cultural-tourism','Jordan Ministry of Tourism and Antiquities / Travel Jordanian'),
('jam_making_seham','Jam Making with Seham','https://traveljordanian.com/explore/history-and-cultural-tourism','Jordan Ministry of Tourism and Antiquities / Travel Jordanian'),
('farm_table_ghor','Farm to Table - Ghor','https://traveljordanian.com/explore/agri-and-rural-tourism','Jordan Ministry of Tourism and Antiquities / Travel Jordanian'),
('farmer_abu_ashraf','Farmer Experience with Abu Ashraf','https://traveljordanian.com/explore/agri-and-rural-tourism','Jordan Ministry of Tourism and Antiquities / Travel Jordanian'),
('straw_plates_karak','Straw Plates, Barley Coffee Roast Making and Gardening Experience','https://international.visitjordan.com/whattodo/eco-adventures/','Jordan Tourism Board'),
('rural_life_dhana','Rural Life in Dhana','https://traveljordanian.com/explore/agri-and-rural-tourism','Jordan Ministry of Tourism and Antiquities / Travel Jordanian'),
('cooking_dhana','Cooking Experience at Dhana','https://traveljordanian.com/explore/history-and-cultural-tourism','Jordan Ministry of Tourism and Antiquities / Travel Jordanian'),
('um_ali_ma_an','Um Ali’s Cultural Kitchen','https://traveljordanian.com/explore/history-and-cultural-tourism','Jordan Ministry of Tourism and Antiquities / Travel Jordanian'),
('bait_al_alya','Bait Al-Alya','https://traveljordanian.com/explore/history-and-cultural-tourism','Jordan Ministry of Tourism and Antiquities / Travel Jordanian'),
('sayadeyyeh_aqaba','Sayadeyyeh Making','https://traveljordanian.com/explore/history-and-cultural-tourism/sayaddeyeh-making?lang=en','Jordan Ministry of Tourism and Antiquities / Travel Jordanian'),
('aqaba_by_locals','Aqaba by Locals','https://traveljordanian.com/explore/history-and-cultural-tourism/aqaba-by-locals?lang=en','Jordan Ministry of Tourism and Antiquities / Travel Jordanian'),
('beit_beiruti_madaba','Beit Al-Beiruti','https://traveljordanian.com/explore/history-and-cultural-tourism/beit-al-beiruti?lang=en','Jordan Ministry of Tourism and Antiquities / Travel Jordanian'),
('mrah_salameh_madaba','Mrah Salameh Culinary Experience','https://traveljordanian.com/explore/history-and-cultural-tourism','Jordan Ministry of Tourism and Antiquities / Travel Jordanian'),
('fatima_salt','Fatima Guesthouse Traditional Food','https://traveljordanian.com/explore/history-and-cultural-tourism','Jordan Ministry of Tourism and Antiquities / Travel Jordanian'),
('salt_folklore','Al Salt Folklore Dancing Experience','https://traveljordanian.com/explore/history-and-cultural-tourism','Jordan Ministry of Tourism and Antiquities / Travel Jordanian'),
('jordan_official_events','Jordan Official Calendar of Events','https://calendar.jo/','Jordan Tourism Board / official events calendar'),
('petra_by_night_official','Petra By Night — Visit Petra official event page','https://visitpetra.jo/en/Event/25','Petra Development and Tourism Region Authority'),
('traveljordanian_full_experiences','Travel Jordanian experiences directory','https://traveljordanian.imagine.com.jo/en/Experiences','Jordan Ministry of Tourism and Antiquities / Travel Jordanian'),
('jerash_where_to_eat','Jerash Where to Eat directory','https://jerash.visitjordan.com/en/Sites/2','Visit Jerash / Jordan Tourism Board'),
('karak_restaurants_traditional','Visit Karak traditional restaurant listings','https://visitkarak.com/restaurants.php?category=14&lang=en','Visit Karak'),
('karak_restaurants_mixed','Visit Karak mixed-cuisine restaurant listings','https://visitkarak.com/restaurants.php?category=15&lang=en','Visit Karak'),
('aqaba_where_to_eat','Where to Eat in Aqaba guide','https://www.visitaqaba.com/ebv4.0/root_storage/en/eb_list_page/your_guide_to_aqaba_english_.pdf','Visit Aqaba'),
('mota_restaurants_register','Tourism restaurants register (PDF)','https://www.mota.gov.jo/EBV4.0/Root_Storage/AR/EB_List_Page/%D9%85%D8%B7%D8%A7%D8%B9%D9%8519.pdf','Jordan Ministry of Tourism and Antiquities'),
('joalive_local_attractions','JoAlive local experiences and attractions directory','https://joalive.com/attractions','JoAlive local discovery platform'),
('hand_by_hand_facebook','Hand by Hand Heritage public Facebook page','https://www.facebook.com/HandbyHandHeritage','Hand by Hand Heritage (social profile linked by JoAlive)'),
('ummaljimal_operator_site','Hand by Hand / Umm Al Jimal project website','https://www.ummaljimal.com','Umm Al Jimal community tourism project'),
('paijes_mafraq_food','Paijes restaurants in Mafraq directory','https://paijes.com/mafraq/restaurants','Paijes local business directory'),
('eatoutmap_zarqa_food','EatOutMap Zarqa restaurant directory','https://eatoutmap.com/en/jordan/zarqa/restaurants','EatOutMap local business directory'),
('cybo_tafileh_food','Cybo Tafilah restaurant directory','https://www.cybo.com/JO/tafilah/restaurants/','Cybo business directory'),
('paijes_dana_food','Paijes Dana restaurant listing','https://paijes.com/tafilah/restaurants/mtam-wastraha-dana-dana-restaurant','Paijes local business directory'),
('tripadvisor_irbid_food','Tripadvisor Irbid restaurants directory','https://www.tripadvisor.com/Restaurants-g656904-Irbid_Irbid_Governorate.html','Tripadvisor'),
('tripadvisor_omar_abu_hilal','Omar Abu Hilal Tourist Restaurant profile','https://www.tripadvisor.com/Restaurant_Review-g656904-d32814493-Reviews-Omar_Abu_Hilal_Tourist_Restaurant-Irbid_Irbid_Governorate.html','Tripadvisor'),
('tripadvisor_madaba_food','Tripadvisor Madaba restaurants directory','https://www.tripadvisor.com/Restaurants-g293989-Madaba_Madaba_Governorate.html','Tripadvisor'),
('tripadvisor_mafraq_mazaj','Mazaj House Mafraq profile','https://www.tripadvisor.com/Restaurant_Review-g20170791-d33334421-Reviews-Mazaj_House-Al_Mafraq_Al_Mafraq_Governorate.html','Tripadvisor'),
('tripadvisor_petra_food','Tripadvisor Petra/Wadi Musa restaurants directory','https://www.tripadvisor.com/Restaurants-g318895-Petra_Wadi_Musa_Ma_an_Governorate.html','Tripadvisor'),
('paijes_ajloun_food','Paijes Ajloun restaurants directory','https://paijes.com/ajloun/restaurants','Paijes local business directory'),
('ajloun_toprated_food','Ajloun public restaurant discovery page','https://www.top-rated.online/countries/Jordan/cities/Ajloun/%40restaurant/top-rated','Top-Rated.online listing aggregator'),
]
for src in extra_sources:
    add_source(*src, notes='Checked 2026-11-20. A checked date records when this source was reviewed, not a promise that details remain current.')

# source IDs and helper, preserve unsupported facts as null.
def extra(pid,name,gov,locality,record_type,cats,desc,source_ids,**kw):
    record={'id':pid,'name_en':name,'name_ar':None,'record_type':record_type,'categories':cats,
      'discovery_context':'source_added_candidate','governorate':gov,'locality':locality,'address':None,'coordinates':None,
      'prominence':kw.pop('prominence',{'label':'lesser_known_candidate','reason':'A named community, operator or local-experience listing surfaced in a national tourism directory; this is a discovery label, not a measured popularity ranking.'}),
      'event_details':kw.pop('event_details',None),
      'description':{'en':desc,'ar':None,'content_status':'source_summarized'},
      'visitor_activities':kw.pop('visitor_activities',None),
      'opening_hours':kw.pop('opening_hours',None),'prices':kw.pop('prices',None),
      'visit_duration_minutes':kw.pop('visit_duration_minutes',None),'visit_duration_text':kw.pop('visit_duration_text',None),
      'accessibility':kw.pop('accessibility',None),'facilities':kw.pop('facilities',None),
      'contact':kw.pop('contact',None),'booking_url':kw.pop('booking_url',None),
      'data_quality':{'status':kw.pop('status','source_linked'),'notes':kw.pop('notes',[])},
      'source_ids':source_ids}
    if kw: raise ValueError(f'unused extra fields {pid}: {kw}')
    places.append(record)

extra('amman-beit-sitti','Beit Sitti — cook and dine','Amman','Jabal Al Lweibdeh','experience',['food','cooking_class'],
 'A hands-on cooking-and-dining session in Jabal Al Lweibdeh: participants prepare a Levantine meal and share it together. The operator lists a breakfast menu and afternoon multi-course sessions.',
 ['beit_sitti'], visitor_activities=['Hands-on cooking class','Shared meal'], contact={'phone':'+962 7 7755 7744','email':'info@beitsitti.com'},
 booking_url='https://beitsitti.com/reservations/',
 prices=[{'kind':'experience','currency':'JOD','unit':'per participant/session','amount':None,'source_ids':['beit_sitti'],'checked_on':CHECKED,'is_live_quote':False,'notes':'The operator page has differing group afternoon prices in separate sections (30 and 35 JOD); confirm current price directly. Morning group session shown at 15 JOD.'}],
 notes=['Price page has an internal discrepancy; do not present a single afternoon price without reconfirmation.'])
extra('amman-hashem','Hashem Restaurant','Amman','Downtown Amman','restaurant',['restaurant','local_food'],
 'A downtown falafel and hummus restaurant featured in Royal Jordanian’s Amman food guide. The guide describes it as a long-running local food spot; verify the specific branch before routing.',
 ['rj_hashem'], contact={'phone':'+962 6 585 8101'}, status='source_linked_candidate',
 prominence={'label':'well_known','reason':'Featured by Royal Jordanian’s Amman food guide as a prominent long-running local food venue; no visitor-count ranking is claimed.'},
 notes=['The source gives Downtown as the area, not a precise street address. No hours or menu prices independently verified.'])
extra('amman-falafel-al-quds','Falafel Al-Quds','Amman','Rainbow Street / Jabal Amman','restaurant',['restaurant','local_food'],
 'Falafel restaurant on Rainbow Street listed by Royal Jordanian as a long-established place for a local falafel experience.',
 ['rj_falafel_quds','jtb_amman_food_map'], contact={'phone':'+962 7 9979 7737'},
 prominence={'label':'well_known','reason':'Named in both Royal Jordanian’s food listing and a Jordan Tourism Board Amman directory; no quantitative popularity ranking is claimed.'},
 notes=['Royal Jordanian gives Rainbow Street; the tourism board directory lists a Rainbow Street branch. Check hours and branch details before visiting.'])
extra('amman-habiba-downtown','Habiba Downtown','Amman','Downtown Amman','restaurant',['restaurant','dessert','local_food'],
 'Downtown sweets shop listed by Royal Jordanian for knafeh, a Levantine cheese pastry with syrup. This record refers to the Downtown listing, not every Habiba branch.',
 ['rj_habiba'], contact={'phone':'+962 6 553 8044'},
 prominence={'label':'well_known','reason':'Featured as a downtown sweets destination in Royal Jordanian’s Amman food guide; popularity is not quantified.'},
 notes=['Branch hours and current menu prices are not published in the consulted listing. Confirm current details.'])
extra('amman-shawarma-reem','Shawarma Reem','Amman','Jabal Amman','restaurant',['restaurant','local_food'],
 'Jabal Amman shawarma place listed by Royal Jordanian. The listing provides a phone number and neighborhood but no address or hours.',
 ['rj_shawarma_reem'], contact={'phone':'+962 7 9650 4584'},
 prominence={'label':'well_known','reason':'Included as a named Amman food stop in Royal Jordanian’s city guide; popularity is not quantified.'},
 notes=['No street address, hours or menu prices independently verified.'])
extra('amman-al-quds-restaurant','Al Quds Restaurant — 7th Circle listing','Amman','7th Circle','restaurant',['restaurant','local_food'],
 'A Middle Eastern restaurant listed by Royal Jordanian near the 7th Circle; the listing includes a business website and phone number.',
 ['rj_alquds'], contact={'phone':'+962 6 582 6606'}, booking_url='https://alquds-aljadeed.com',
 notes=['Do not confuse this 7th Circle restaurant with Falafel Al-Quds on Rainbow Street; verify current hours/menu directly.'])
extra('ajloun-summaga-cafe','Summaga Café','Ajloun','Ajloun','restaurant',['restaurant','local_food','community_agriculture'],
 'A café and restaurant run by Al Kifah Society, described by the Jordan Tourism Board as using produce from a cooperative of Ajloun-area organic farms, including local dairy, preserves, honey, herbs and foraged greens.',
 ['jtb_ajloun','jtb_meaningful'], contact={'phone':'+962 7 9702 3723'},
 booking_url='https://web.facebook.com/pg/SummagaCafe/about/',
 notes=['The tourism listing calls it an all-day café but gives no hours or prices. Call before travel.'])
extra('salt-gherbal-restaurant','Al Gherbal Restaurant','Balqa','As-Salt','restaurant',['restaurant','local_food','heritage'],
 'Restaurant in a heritage building in As-Salt, with interiors presenting the city’s neighborhoods and a menu of Salti and Jordanian dishes.',
 ['salt_story_gherbal'], opening_hours={'text_en':'12:00–00:00 (published listing; confirm before visiting)','source_ids':['salt_story_gherbal'],'checked_on':CHECKED},
 booking_url='https://www.facebook.com/', notes=['The source page copyright is 2020; current hours and booking link should be confirmed.'])
extra('salt-jalad-hills-restaurant','Jalad Hills Restaurant','Balqa','As-Salt','restaurant',['restaurant','local_food'],
 'The Jordan Restaurant Association lists local/Jordanian cuisine and group, family, indoor and outdoor dining facilities.',
 ['salt_jra_jalad'], opening_hours={'text_en':'08:00–00:00 (published listing; confirm before visiting)','source_ids':['salt_jra_jalad'],'checked_on':CHECKED},
 contact={'phone':'+962 7 9816 4798'},facilities=['indoor dining','outdoor dining','parking','family-friendly','groups'],
 notes=['Association page has no street address and no price value. Verify current details with the restaurant.'])
extra('amman-jordan-heritage-kitchen','Jordan Heritage Kitchen','Amman','Jabal Al-Weibdeh','restaurant',['restaurant','local_food','heritage_experience'],
 'A culinary experience featuring dishes associated with multiple Jordanian regions, including mansaf, maqluba, Salti basbasoan, Irbid makmora and Aqaba kushna. The listing describes indoor dining in a historic house and outdoor courtyard seating.',
 ['jordan_heritage_kitchen'], visitor_activities=['Explore a regional Jordanian menu'],
 visit_duration_minutes=60,visit_duration_text='Listed typical duration: 1 hour',facilities=['indoor dining','outdoor seating','family-friendly'],
 notes=['Source is a destination-experience listing; no prices, hours or direct contact details verified.'])
extra('umm-qais-baraka-beekeeping','Beekeeping at Baraka Destinations','Irbid','Umm Qais','experience',['cultural_experience','agritourism','nature'],
 'A seasonal guided beekeeping visit at Umm Qais: a beekeeper introduces visitors to the hives, with possible participation in a honey harvest when in season.',
 ['jtb_ummqais'], visitor_activities=['Beekeeping introduction','Seasonal honey harvest, by arrangement'],
 contact={'phone':'+962 77 666 7660','email':'reservations@barakadestinations.com'},booking_url='https://barakadestinations.com/',
 notes=['Harvest is seasonal; contact the operator to confirm dates, availability, price, safety requirements and accessibility.'])
extra('umm-qais-local-kitchen','Local Kitchen Experience at Umm Qais','Irbid','Umm Qais','experience',['food','home_cooking','cultural_experience'],
 'A hosted meal with a local chef featuring freshly prepared, farm-to-table dishes associated with northern Jordan.',
 ['jtb_ummqais'], visitor_activities=['Hosted local meal','Regional food experience'],
 contact={'phone':'+962 77 666 7660','email':'reservations@barakadestinations.com'},booking_url='https://barakadestinations.com/',
 notes=['Menu, available dates, price, dietary options, accessibility and precise meeting point must be confirmed with the operator.'])
extra('ajloun-roe-deer-trail','Roe Deer Trail — Ajloun Forest Reserve','Ajloun','Ajloun Forest Reserve','activity',['hiking','nature'],
 'A short circular trail starting at the reserve campsite and returning to the visitor center; the official tourism page notes a stone wine press and a chance to observe roe deer early in the morning.',
 ['jtb_ajloun'],visitor_activities=['Short circular hike','Wildlife observation'],
 notes=['No duration, grade, hours or price verified. Wildlife sightings are not guaranteed; check reserve status and trail booking before travel.'])
extra('ajloun-soap-house-trail','Soap House Trail — Ajloun Forest Reserve','Ajloun','Ajloun to Orjan village','activity',['guided_hike','nature','craft_experience'],
 'A forest hike from the reserve visitor center to the Soap House in Orjan, through woodland and past a wine press; the route reaches Eagle’s View Point and ends at a local olive-soap workshop.',
 ['jtb_ajloun'],visitor_activities=['Guided hike','Visit Orjan Soap House'],
 notes=['Route requires confirmation with the reserve; distance, duration, price and accessibility not established by consulted source.'])
extra('ajloun-houses-trail','Ajloun Houses Trail','Ajloun','Ajloun, Orjan and Rasun villages','activity',['guided_hike','cultural_experience','crafts'],
 'A guided hike connecting the Soap House and Biscuit House in Orjan with the House of Calligraphy in Rasun; the tourism listing describes local soap-making, biscuit production and an introductory calligraphy activity.',
 ['jtb_ajloun'],visitor_activities=['Guided hike','Soap and biscuit workshops','Introductory Arabic calligraphy'],
 notes=['Check activity availability, trail conditions, duration, price and transport with the reserve/operator.'])
extra('ajloun-orjan-village-trail','Orjan Village Trail','Ajloun','Orjan village','activity',['guided_hike','nature','food_culture'],
 'A guided woodland and orchard walk through Orjan, passing springs and old water mills; the official page describes a traditional meal in an orchard as part of the experience.',
 ['jtb_ajloun'],visitor_activities=['Guided hike','Orchard meal'],
 notes=['Meal inclusion, seasonal route, duration, price and accessibility must be confirmed before booking.'])
extra('ajloun-rockrose-trail','Rockrose Trail — Ajloun Forest Reserve','Ajloun','Ajloun Forest Reserve','activity',['guided_hike','nature'],
 'A guided loop through woodlands, orchards, farms and villages in and around the reserve; the tourism listing notes seasonal flowers and historic wine and olive presses.',
 ['jtb_ajloun'],visitor_activities=['Guided hike','Seasonal nature and heritage viewing'],
 notes=['No current distance, duration, price, hours or accessibility details verified. Check the operator before travel.'])
extra('ajloun-rasoun-olive-press-trail','Rasoun Olive Press Trail','Ajloun','Rasoun','activity',['hiking','heritage','food_culture'],
 'A locally made walking route from an olive press through Roman tombs to the village church; the Jordan Tourism Board lists it as a roughly two-hour hike that can be combined with local cuisine.',
 ['jtb_ajloun'],visitor_activities=['Village hike','See Roman tombs and old church','Optional local cuisine'],
 visit_duration_minutes=120,visit_duration_text='Approximately 2 hours (official tourism listing)',
 notes=['Contact/booking is listed through the Jordan Tour Guide Association; confirm guide, conditions, transport and price.'])
extra('jordan-trail-umm-qais-ajloun','Jordan Trail — Umm Qais to Ajloun section','Irbid','Umm Qais to Ajloun','activity',['long_distance_hiking','nature','community_tourism'],
 'A northern Jordan Trail section crossing green hills, canyons, villages, forests and Roman sites; the official listing gives 80 km and six hiking days, and notes community tourism in villages along the route.',
 ['jtb_ajloun'],visitor_activities=['Multi-day hike','Village stays and local meals where arranged'],
 visit_duration_text='80 km; six hiking days (published route listing)',
 notes=['This is a multi-day route, not a casual day visit. Confirm current waymarking, route conditions, accommodations, guide/logistics, safety and access.'])

# Second research pass: extend food and local-experience coverage beyond the
# capital and the initial source-rich areas. Directory items are discovery leads;
# booking, exact location and current availability still require confirmation.
extra('irbid-ferials-culinary-kitchen','Ferial’s Culinary Kitchen','Irbid','Irbid Governorate','experience',['gastronomy','cooking_class','local_food'],
 'A hosted cooking-and-dining experience in which visitors prepare traditional dishes such as makmoura, kushk and lazaqiyat with the host. The tourism listing describes a taboun oven and shared meal.',
 ['ferial_kitchen'],visitor_activities=['Cook traditional dishes','Share a meal'],visit_duration_text='Listed duration: 2–4 hours',accessibility={'family_suitability':'Listed as family friendly'},booking_url='https://www.traveljordanian.com/explore/history-and-cultural-tourism/ferial-s-cuilnary-kitchen?lang=en',
 notes=['Exact address, operating dates, price, language, dietary options and current booking availability not verified.'])
extra('irbid-cheesemaking-experience','Cheesemaking Experience','Irbid','Irbid Governorate','experience',['gastronomy','agritourism','food_craft'],
 'A hosted demonstration and hands-on introduction to fresh cheese production with a local cheesemaker; the listing describes the process from goat milking through cheese making.',
 ['cheesemaking_irbid'],visitor_activities=['Learn about cheese making','Observe or participate in production'],visit_duration_text='Listed duration: 1 hour',accessibility={'family_suitability':'Listed as family friendly'},booking_url='https://traveljordanian.com/explore/history-and-cultural-tourism/cheesemaking-experience?lang=en',
 notes=['Irbid Governorate is specified, but a town or meeting point is not. Confirm location, price and current availability.'])
extra('zarqa-durzi-food','Durzi Food','Zarqa','Azraq','experience',['gastronomy','cultural_experience','local_food'],
 'A hosted Druze food experience in Azraq with a cooking session and an introduction to traditional clothing, as described by the national tourism experience listing.',
 ['durzi_azraq'],visitor_activities=['Participate in cooking','Learn about Druze food and clothing traditions'],visit_duration_text='Listed duration: 1–2 hours',accessibility={'family_suitability':'Listed as family friendly'},booking_url='https://traveljordanian.com/explore/history-and-cultural-tourism/durzi-food?lang=en',
 notes=['Confirm host address, price, schedule, language and current availability directly through the listing.'])
extra('zarqa-khadeeja-chechen-home','Khadeeja’s Chechen Home','Zarqa','Azraq','experience',['gastronomy','cultural_experience','local_food'],
 'A locally listed food and cultural experience in Azraq associated with Chechen community heritage. The directory lists the experience but gives limited public operating detail.',
 ['traveljordanian_cultural_index'],status='directory_listing',
 notes=['Discovery listing only. Description, specific activities, address, dates, price, contact and booking terms not independently verified; confirm before travel.'])
extra('mafraq-walking-with-history','Walking with History','Mafraq','Mafraq Governorate','activity',['guided_walk','heritage','local_experience'],
 'A locally offered walking experience in Mafraq described in the national tourism directory as connecting visitors with local history.',
 ['walking_history_mafraq'],visitor_activities=['Guided walk'],booking_url='https://traveljordanian.com/explore/history-and-cultural-tourism/walking-with-history?lang=en',
 notes=['Exact route, duration, start point, schedule, price and organizer contact are not available in the reviewed listing.'])
extra('mafraq-um-al-jimal-women-heritage','Um Al-Jimal Women Heritage','Mafraq','Um Al-Jimal','experience',['heritage','community_tourism','handicrafts'],
 'A community heritage experience listed for Um Al-Jimal, featuring women’s heritage and local cultural interpretation.',
 ['traveljordanian_cultural_index'],status='directory_listing',
 notes=['Directory listing supports the experience name and location only; details, schedule, price, booking and current status require confirmation.'])
extra('jerash-beesan-beekeeping','Beesan Beekeeping','Jerash','Burma','experience',['agritourism','beekeeping','nature'],
 'A listed rural beekeeping experience in Burma, Jerash Governorate. The national tourism directory identifies the activity and locality.',
 ['beesan_beekeeping'],status='directory_listing',
 notes=['The directory listing does not provide verified dates, duration, price, address or booking contact. Confirm season and availability.'])
extra('jerash-bait-khairat-souf','Bait Khairat Souf','Jerash','Souf','restaurant',['restaurant','local_food','gastronomy'],
 'A community food venue listed in Souf, Jerash Governorate, in the national tourism experience directory.',
 ['traveljordanian_cultural_index'],status='directory_listing',
 notes=['Food service, menu, hours, prices, exact address and current operating status are not detailed in the consulted directory; confirm before visiting.'])
extra('jerash-jam-making-seham','Jam Making with Seham','Jerash','Jerash Governorate','experience',['gastronomy','food_craft','agritourism'],
 'A locally listed jam-making experience in Jerash Governorate, presented in the national tourism directory as a food and community activity.',
 ['traveljordanian_cultural_index'],status='directory_listing',
 notes=['The directory does not specify village, seasonal dates, duration, price, booking contact or current availability.'])
extra('karak-farm-to-table-ghor','Farm to Table - Ghor','Karak','Jordan Valley / Ghor area','experience',['gastronomy','agritourism','local_food'],
 'A farm-to-table food experience listed for the Ghor area of Karak Governorate, focused on rural produce and food.',
 ['traveljordanian_rural_index'],status='directory_listing',
 notes=['The source gives a broad area, not an exact farm or meeting point. Confirm menu, dates, price, transport and availability.'])
extra('karak-farmer-experience-abu-ashraf','Farmer Experience with Abu Ashraf','Karak','Karak Governorate','experience',['agritourism','farm_visit','local_experience'],
 'A rural farming experience listed in Karak Governorate by the national agri-tourism directory.',
 ['traveljordanian_rural_index'],status='directory_listing',
 notes=['Specific farm location, activities, season, duration, price and booking contact are not detailed in the listing.'])
extra('karak-straw-plates-barley-coffee','Straw Plates, Barley Coffee Roast Making and Gardening Experience','Karak','Karak','experience',['crafts','gastronomy','agritourism'],
 'A family-hosted activity in Karak where visitors can learn straw-plate making, roast barley coffee and gather seasonal produce, according to the Jordan Tourism Board listing.',
 ['straw_plates_karak'],visitor_activities=['Learn straw-plate making','Roast barley coffee','Gather seasonal produce'],booking_url='https://international.visitjordan.com/whattodo/eco-adventures/',
 notes=['The official page gives a general listing but no current dates, duration, fee or exact address. Confirm with the listed organizer before travel.'])
extra('tafileh-rural-life-dhana','Rural Life in Dhana','Tafilah','Dana (Dhana) area','experience',['rural_tourism','community_tourism','nature'],
 'A rural-life experience listed for the Dana area of Tafilah Governorate in the national agri-tourism directory.',
 ['traveljordanian_rural_index'],status='directory_listing',
 notes=['The directory listing does not establish exact venue, included activities, operating dates, price or booking contact.'])
extra('tafileh-cooking-dhana','Cooking Experience at Dhana','Tafilah','Dana (Dhana) area','experience',['gastronomy','cooking_class','local_food'],
 'A locally listed cooking experience associated with Dana in Tafilah Governorate.',
 ['traveljordanian_cultural_index'],status='directory_listing',
 notes=['Exact venue, menu, dates, duration, price, contact and current status were not provided in the consulted listing.'])
extra('maan-um-alis-cultural-kitchen','Um Ali’s Cultural Kitchen','Ma’an','Ma’an Governorate','experience',['gastronomy','local_food','cultural_experience'],
 'A cultural-kitchen experience listed in Ma’an Governorate by the national tourism experience directory.',
 ['traveljordanian_cultural_index'],status='directory_listing',
 notes=['Town, menu, schedule, fee, duration and booking contact are not detailed in the directory; confirm location and availability.'])
extra('maan-bait-al-alya','Bait Al-Alya','Ma’an','Ma’an Governorate','restaurant',['restaurant','local_food','gastronomy'],
 'A food venue listed in Ma’an Governorate in the national tourism experience directory.',
 ['traveljordanian_cultural_index'],status='directory_listing',
 notes=['Exact town/address, service type, menu, hours, prices and current operating status are not detailed in the source. Verify before routing.'])
extra('aqaba-sayadeyyeh-making','Sayadeyyeh Making','Aqaba','Aqaba','experience',['gastronomy','cooking_class','seafood'],
 'A hosted cooking lesson in Aqaba introducing visitors to sayadeyyeh, a local fish-and-rice dish; the listing describes preparing and sharing the meal with a local host.',
 ['sayadeyyeh_aqaba'],visitor_activities=['Prepare sayadeyyeh','Share a meal'],visit_duration_text='Listed duration: 1–2 hours',accessibility={'family_suitability':'Listed as family friendly'},booking_url='https://traveljordanian.com/explore/history-and-cultural-tourism/sayaddeyeh-making?lang=en',
 notes=['Confirm price, exact meeting point, date, dietary needs, language and booking availability.'])
extra('aqaba-by-locals','Aqaba by Locals','Aqaba','Aqaba','activity',['self_guided_tour','heritage','local_experience'],
 'A locally curated printed map and suggested routes for exploring heritage sites, markets and eateries in Aqaba.',
 ['aqaba_by_locals'],visitor_activities=['Follow suggested city routes','Explore local heritage and markets'],booking_url='https://traveljordanian.com/explore/history-and-cultural-tourism/aqaba-by-locals?lang=en',
 notes=['Duration unit is unspecified in the listing; do not interpret it as hours. Confirm map availability, price and route details.'])
extra('madaba-beit-al-beiruti','Beit Al-Beiruti','Madaba','Madaba','experience',['heritage','cultural_experience','food_craft'],
 'A hosted cultural experience in an old house that introduces visitors to Madaba’s history and sites and offers bookable activities such as cooking, henna, weaving and mosaic.',
 ['beit_beiruti_madaba'],visitor_activities=['Heritage introduction','Cooking, henna, weaving and mosaic activities by arrangement'],visit_duration_text='Listed duration: 1–2 hours',accessibility={'family_suitability':'Listed as family friendly'},booking_url='https://traveljordanian.com/explore/history-and-cultural-tourism/beit-al-beiruti?lang=en',
 notes=['Confirm which activities are operating, language, price, exact address and booking availability.'])
extra('madaba-mrah-salameh-culinary','Mrah Salameh Culinary Experience','Madaba','Madaba Governorate','experience',['gastronomy','local_food','cultural_experience'],
 'A culinary experience listed for Madaba by the national tourism directory.',
 ['mrah_salameh_madaba'],status='directory_listing',
 notes=['The consulted directory gives the listing name and governorate only; menu, address, schedule, duration, price and booking require confirmation.'])
extra('balqa-fatima-guesthouse-food','Fatima Guesthouse Traditional Food','Balqa','As-Salt','restaurant',['restaurant','local_food','heritage'],
 'Traditional food at a guesthouse in As-Salt, listed by the national tourism experience directory.',
 ['fatima_salt'],status='directory_listing',
 notes=['Confirm whether food service is open to non-guests, plus menu, schedule, prices, exact address and availability.'])
extra('balqa-salt-folklore-dancing','Al Salt Folklore Dancing Experience','Balqa','As-Salt','experience',['music_dance','folklore','cultural_experience'],
 'A folklore dance experience associated with As-Salt and listed in the national tourism experience directory.',
 ['salt_folklore'],status='directory_listing',
 notes=['This is a bookable-experience lead, not a fixed public performance calendar. Dates, venue, organizer, price and booking availability are not specified in the listing.'])
extra('jerash-festival-culture-arts','Jerash Festival for Culture and Arts','Jerash','Jerash archaeological city and other venues','event',['festival','music','arts','cultural_event'],
 'An annual cultural festival using venues in Jerash, with performances and cultural programming. The Jordan Tourism Board says it usually takes place at the end of July and start of August.',
 ['jerash_festival','jordan_official_events'],visitor_activities=['Music, dance, poetry, theatre, handicrafts and arts programming (program varies by edition)'],
 event_details={'recurrence':'Annual, historically recurring','typical_period':'Usually late July to early August; specific dates vary by year','dates_for_next_edition':'Not verified','venues':'Jerash venues; programme may use additional locations','organizer':'Jerash Festival for Culture and Arts; confirm current organizer/contact on official site','booking_url':'http://jerashfestival.jo/','date_variability':'Dates and programme vary by year; check official calendar and organizer'},
 booking_url='http://jerashfestival.jo/',status='recurring_event_dates_unverified',
 prominence={'label':'well_known','reason':'The Jordan Tourism Board presents this as a major national cultural festival; no attendance-based ranking is claimed.'},
 notes=['The cited tourism page supports typical timing and festival scope, not a specific upcoming edition. Do not show as currently scheduled without a current official event listing.'])
extra('maan-petra-by-night','Petra by Night','Ma’an','Petra Archaeological Park, Wadi Musa','event',['cultural_event','nighttime_experience','heritage'],
 'A ticketed evening visit following a candlelit route through the Siq to the Treasury, with an immersive presentation. The official Petra authority lists a Sunday–Thursday schedule; check the official page before travel.',
 ['petra_by_night_official'],visitor_activities=['Evening walk through the Siq','Attend the Treasury presentation'],
 prices=[{'kind':'event_ticket','currency':'JOD','unit':'per person','amount':30,'conditions_en':'Official event page lists children under 10 as no charge; a daytime Petra ticket is not included. Verify current entry requirements before purchase.','source_ids':['petra_by_night_official'],'checked_on':CHECKED,'is_live_quote':False}],
 opening_hours={'text_en':'Sunday–Thursday, 8:30 PM to around 10:30 PM (as published; reconfirm before travel)','source_ids':['petra_by_night_official'],'checked_on':CHECKED},
 event_details={'recurrence':'Weekly, currently listed schedule','typical_period':'Sunday through Thursday evenings','dates_for_next_edition':'Ongoing schedule listed; one-off date not applicable','venues':'Petra Siq and Treasury, Petra Archaeological Park','organizer':'Petra Development and Tourism Region Authority','booking_url':'https://visitpetra.jo/en/Event/25','date_variability':'Weekly schedule and prices can change; check official authority listing'},
 booking_url='https://visitpetra.jo/en/Event/25',status='official_schedule_checked',
 prominence={'label':'well_known','reason':'Listed as an official Petra visitor event by the regional tourism authority; this is not a visitor-count ranking.'},
 notes=['Checked against the official Petra authority event listing on 2026-11-20. Schedule and price are not guaranteed future availability.'])

# Expanded public-directory pass. These records preserve only what the source
# directory explicitly lists. No descriptive copy, reviews, photos, hours or
# availability are inferred from search snippets or social engagement.
def listing_entry(name, gov, locality, record_type, categories, source_ids, *, description=None,
                  address=None, contact=None, booking_url=None, opening_hours=None, prices=None,
                  facilities=None, accessibility=None, status='directory_listing', notes=None,
                  prominence=None, name_ar=None):
    def norm(value):
        value=value.lower().replace('’',"'").replace('cuilnary','culinary')
        return re.sub(r'[^a-z0-9]+','',value)
    if norm(name) in {norm(p['name_en']) for p in places}:
        return
    pid='listing-'+re.sub(r'[^a-z0-9]+','-',name.lower()).strip('-')
    places.append({'id':pid,'name_en':name,'name_ar':name_ar,'record_type':record_type,'categories':categories,
      'discovery_context':'public_directory_lead','prominence':prominence or {'label':'not_assessed','reason':'A public directory lists this item; comparative visitor or review data were not used to infer popularity.'},
      'event_details':None,'governorate':gov,'locality':locality,'address':address,'coordinates':None,
      'description':{'en':description,'ar':None,'content_status':'source_summarized' if description else 'not_provided'},
      'visitor_activities':None,'opening_hours':opening_hours,'prices':prices,'visit_duration_minutes':None,'visit_duration_text':None,
      'accessibility':accessibility,'facilities':facilities,'contact':contact,'booking_url':booking_url,
      'data_quality':{'status':status,'notes':notes or ['Directory discovery record. Confirm current operation, exact address, hours, fees and availability directly before visiting.']},
      'source_ids':source_ids})

# Additional local tourism experiences from the national directory.
for name,gov,locality,record_type,cats in [
 ('Myasar Hiary','Balqa','Balqa','experience',['agritourism','rural_experience']),
 ('Farm to Tent','Aqaba','Wadi Araba','experience',['agritourism','food_experience']),
 ('Planting in Al-Disi','Aqaba','Disi','activity',['agritourism','nature']),
 ('Shepherding Experience','Irbid','Irbid Governorate','experience',['agritourism','rural_experience']),
 ('Bait Al Taboun','Ajloun','Ajloun Governorate','experience',['agritourism','food_experience']),
 ('Yousef Honey - Beekeeping','Irbid','Umm Qais','experience',['agritourism','beekeeping']),
 ('Seed Bombs Making','Irbid','Umm Qais','activity',['agritourism','environmental_activity']),
 ('Carob House','Madaba','Madaba Governorate','experience',['agritourism','food_experience']),
 ('Al-Safi Kitchen','Karak','Ghor Al-Safi','experience',['gastronomy','local_food']),
 ('Dar Ne’meh','Ajloun','Ajloun Governorate','experience',['gastronomy','local_food']),
 ('Botanical Immersion','Ma’an','Wadi Musa','activity',['nature','botany']),
 ('Farm to Table at Wadi Rum','Aqaba','Wadi Rum','experience',['gastronomy','agritourism']),
 ('Greening the Desert Project','Balqa','Jordan Valley','experience',['agritourism','environmental_activity']),
 ('T Bottle','Amman','Amman','experience',['crafts','recycling']),
 ('Dar Ne’meh Souf','Jerash','Souf','experience',['crafts','local_culture']),
 ('The Craft House','Balqa','As-Salt','experience',['crafts','heritage']),
 ('Nebo’s Pearl','Madaba','Madaba','experience',['crafts','mosaic']),
 ('Aqabawi','Aqaba','Aqaba','experience',['crafts','local_culture']),
 ('Feynan Bedouin Family','Aqaba','Wadi Araba','experience',['crafts','bedouin_culture']),
 ('Bedouin Experience with Disi Women','Aqaba','Disi','experience',['crafts','bedouin_culture']),
 ('Faynan Heritage Women Association','Aqaba','Wadi Araba','experience',['crafts','community_tourism']),
 ('Dukan Salt','Balqa','As-Salt','experience',['crafts','heritage']),
 ('Embroidery and Tatrez','Jerash','Jerash','experience',['crafts','embroidery']),
 ('Silvermaking with Jana','Irbid','Irbid Governorate','experience',['crafts','silversmithing']),
 ('Muna’s Bazar','Irbid','Irbid Governorate','experience',['crafts','local_products']),
 ('Manal Straws','Irbid','Irbid Governorate','experience',['crafts','weaving']),
 ('Bayt Al-Mihbash','Ajloun','Ajloun','experience',['crafts','heritage']),
 ('Tatreez','Amman','Amman','experience',['crafts','embroidery']),
 ('Sanabel Crafts','Amman','Amman','experience',['crafts','handicrafts']),
 ('Qadeem Handicrafts','Amman','Amman','experience',['crafts','handicrafts']),
 ('Jabal Amman Photo Gallery','Amman','Jabal Amman','place',['art_gallery','arts']),
 ('Gilgamesh','Amman','Amman','experience',['crafts','handicrafts']),
 ('Fluid Art','Amman','Amman','experience',['arts','art_workshop']),
 ('Ceramic Making with Hala','Amman','Amman','experience',['crafts','pottery']),
 ('Bait Shocair','Amman','Amman','experience',['crafts','heritage']),
 ('Arabesque','Amman','Amman','experience',['crafts','handicrafts']),
 ('Safi Crafts','Karak','Ghor Al-Safi','experience',['crafts','local_heritage']),
 ('Tree of Life Workshop','Madaba','Madaba','experience',['crafts','handicrafts']),
 ('Peace Land Workshop','Madaba','Madaba','experience',['crafts','handicrafts']),
 ('Mosaic House & Local Handcrafts Center','Madaba','Madaba','experience',['crafts','mosaic']),
 ('Ma’iah Carpets Weaving','Madaba','Madaba Governorate','experience',['crafts','weaving']),
 ('Madaba Art Gallery','Madaba','Madaba','place',['art_gallery','arts']),
 ('La Storia Al Hakaya Museum Tour & Mosaic','Madaba','Madaba','experience',['museum','mosaic','heritage']),
 ('Jordan Jewel Art & Mosaic','Madaba','Madaba','experience',['crafts','mosaic']),
 ('Husam’s Workshop','Madaba','Madaba','experience',['crafts','handicrafts']),
 ('Henna in Madaba','Madaba','Madaba','experience',['crafts','henna']),
 ('Haret Jdoudna','Madaba','Madaba','experience',['heritage','local_food']),
 ('Green Land for Herbs and Eastern Souvenirs','Madaba','Madaba','place',['local_products','shopping']),
 ('Darb Mosaic Workshop','Madaba','Madaba','experience',['crafts','mosaic']),
 ('Artistic Imagination Workshop','Madaba','Madaba','experience',['arts','art_workshop']),
 ('Arabella Workshop for Mosaics','Madaba','Madaba','experience',['crafts','mosaic']),
 ('Nabatean Traditional Attire','Ma’an','Wadi Musa','experience',['crafts','heritage']),
 ('Henna in Wadi Musa','Ma’an','Wadi Musa','experience',['crafts','henna']),
 ('Ceramic & Pottery Making','Ma’an','Wadi Musa','experience',['crafts','pottery']),
 ('Wool Fluffing & Stitching','Karak','Karak Governorate','experience',['crafts','textiles']),
 ('Najd & Shahd: Eastern Handicrafts Workshop','Madaba','Madaba Governorate','experience',['crafts','handicrafts']),
 ('Madaba City Corner for Mosaic','Madaba','Madaba','experience',['crafts','mosaic']),
 ('Bani Hamida Women’s Weaving Project','Madaba','Madaba Governorate','experience',['crafts','weaving','community_tourism']),
 ('Sand Art in Jerash','Jerash','Jerash','experience',['crafts','sand_art']),
 ('Pottery Making Experience at Iraq Al Amir','Amman','Iraq Al Amir','experience',['crafts','pottery']),
 ('Ceramics & Pottery Making','Amman','Amman','experience',['crafts','pottery']),
 ('Mosaic Making Experience in Amman','Amman','Amman','experience',['crafts','mosaic']),
 ('Henna Making','Aqaba','Aqaba','experience',['crafts','henna']),
 ('Bottled Sand','Aqaba','Aqaba','experience',['crafts','sand_art']),
 ('Accessories Making','Aqaba','Aqaba','experience',['crafts','handicrafts']),
 ('Nabatean Ladies Silver Making','Ma’an','Wadi Musa','experience',['crafts','silversmithing']),
 ('Silver Making Experience','Ma’an','Wadi Musa','experience',['crafts','silversmithing']),
 ('Yarmouk Women Basket Weaving','Irbid','Umm Qais','experience',['crafts','basket_weaving']),
 ('Stone and Chisel','Irbid','Umm Qais','experience',['crafts','stone_carving']),
 ('Al Salt Photo Gallery','Balqa','As-Salt','place',['art_gallery','arts']),
 ('Traditional Costume Experience by Rozana','Balqa','As-Salt','experience',['crafts','traditional_clothing']),
 ('Soap Making & Basket Weaving','Balqa','As-Salt','experience',['crafts','soap_making','basket_weaving']),
 ('As-Saltos Ceramics Art Experience','Balqa','As-Salt','experience',['crafts','pottery']),
 ('Hadab Making','Balqa','As-Salt','experience',['crafts','traditional_craft']),
 ('Henna Art in Al-Salt','Balqa','As-Salt','experience',['crafts','henna']),
 ('Al-Mkawer Weaving','Madaba','Mukawir','experience',['crafts','weaving']),
 ('Dhana Traditional Clothing Photography','Tafileh','Dana (Dhana)','experience',['arts','traditional_clothing']),
 ('Busayrah Cultural Heritage Institute','Tafileh','Busayrah','place',['heritage','cultural_center']),
 ('Journey Through 1916','Aqaba','Aqaba / Wadi Rum','activity',['heritage','guided_tour']),
 ('Zara Cliff Walk','Madaba','Hammamat Ma’in','activity',['adventure','hiking']),
 ('Hike with Eisa','Ajloun','Ajloun Governorate','activity',['adventure','hiking']),
 ('Hop-On Experience Aqaba','Aqaba','Aqaba','activity',['city_tour','transport']),
 ('Off-Roading in Aqaba','Aqaba','Aqaba Governorate','activity',['adventure','off_road']),
 ('Aqaba Team Hunter','Aqaba','Aqaba','activity',['adventure','team_activity']),
 ('Cycling Rum','Aqaba','Wadi Rum','activity',['adventure','cycling']),
 ('Rise Adventure Park','Aqaba','Aqaba','activity',['adventure','family_activity']),
 ('Off-Roading in Beir Mathkour','Aqaba','Beir Mathkour','activity',['adventure','off_road']),
 ('Climbing Rum with Salameh','Aqaba','Wadi Rum','activity',['adventure','climbing']),
 ('Ayla Feather Trail - RSCN','Aqaba','Aqaba','activity',['nature','birdwatching']),
 ('Walk Through Al-Salt','Balqa','As-Salt','activity',['guided_walk','heritage']),
 ('Bait Shaker','Balqa','As-Salt','experience',['heritage','community_tourism']),
 ('Hike at Himet Abu Dableh','Irbid','Irbid Governorate','activity',['adventure','hiking']),
 ('Hike at Tal Sartaba','Irbid','Irbid Governorate','activity',['adventure','hiking']),
 ('Archaeological Tour Irbid','Irbid','Irbid Governorate','activity',['archaeology','guided_tour']),
 ('Nature Lovers Camp','Jerash','Jerash Governorate','activity',['nature','camping']),
 ('Gadara Aqueduct Experience','Irbid','Umm Qais','activity',['heritage','guided_tour']),
 ('Ziplining Ajloun’s Forest','Ajloun','Ajloun Forest Reserve','activity',['adventure','zipline']),
 ('Ghazaal Cabin','Ajloun','Ajloun Governorate','experience',['nature','outdoor_recreation']),
 ('Cycling Amman','Amman','Amman','activity',['adventure','cycling']),
 ('Horse Back Riding Experience','Ma’an','Wadi Rum','activity',['adventure','horseback_riding']),
 ('Rum Stables','Aqaba','Wadi Rum','activity',['adventure','horseback_riding']),
 ('Beit Al-Reef','Jerash','Jerash Governorate','activity',['nature','outdoor_recreation']),
 ('Frog Man Diving','Aqaba','Aqaba','activity',['adventure','scuba_diving']),
 ('Balloons over Rum','Aqaba','Wadi Rum','activity',['adventure','ballooning']),
 ('Cycling Jordan','Amman','Amman','activity',['adventure','cycling']),
 ('Gadara Cycling','Irbid','Umm Qais','activity',['adventure','cycling']),
 ('Adventure & Challenge Forest Camp','Jerash','Jerash Governorate','activity',['adventure','camping']),
 ('Hiking & Camping at Umm Qais','Irbid','Umm Qais','activity',['adventure','hiking','camping']),
 ('Off-Roading Aqaba','Aqaba','Aqaba','activity',['adventure','off_road']),
 ('Climbing in Rum','Aqaba','Wadi Rum','activity',['adventure','climbing']),
 ('Rum Sky','Aqaba','Wadi Rum','activity',['astronomy','stargazing']),
 ('Archeo Astronomy Tour of Petra','Ma’an','Petra','activity',['astronomy','heritage']),
 ('Aqaba Marine Folklore Dance & Music','Aqaba','Aqaba','experience',['music','dance','folklore']),
 ('Simsimiyya Music Experience','Aqaba','Aqaba','experience',['music','dance','folklore']),
 ('Henna Fantasia','Ma’an','Wadi Musa','experience',['music','dance','cultural_experience']),
 ('Chechen Experience','Zarqa','Azraq','experience',['music','dance','cultural_experience']),
 ('Bedouin Experience','Zarqa','Azraq','experience',['cultural_experience','local_heritage']),
 ('House of Nai','Amman','Amman','experience',['music','arts']),
 ('Bayt Al-Karam','Amman','Amman','experience',['music','dance','cultural_experience']),
 ('Disco Bakery','Ma’an','Wadi Musa','experience',['music','arts','local_experience']),
 ('Balqawi Wedding','Balqa','As-Salt','experience',['music','dance','cultural_experience']),
 ('Herbal & Medical Soap Making','Amman','Amman','experience',['crafts','soap_making']),
 ('Yoga with Mirna','Amman','Amman','activity',['wellness','yoga']),
]:
    listing_entry(name,gov,locality,record_type,cats,['traveljordanian_full_experiences'])

# Additional restaurant leads from official/local destination directories.
for name in ['Um Mutaz Kitchen','Manqosha Pastries','Lebanese House Restaurant','Reef Farm Restaurant',
             'Al Khayyam Al-Arabi Restaurant','Abu Ahmed Restaurant','Ya Hala Restaurant','Green Valley Restaurant',
             'Qasr Alsultan Restaurant',"Lo'Lo't Alrawda Restaurant",'Artemis Restaurant','Jerash Rest House',
             'Nowwara','Green Saloon Sweets','Beit al Aseelat']:
    listing_entry(name,'Jerash','Jerash','restaurant',['restaurant','local_food'],['jerash_where_to_eat'],
      notes=['Listed in Visit Jerash’s Where to Eat directory. Branch, current operation, address, hours, prices and accessibility were not verified.'])

for name,desc,area in [
 ('Al-Halabi Restaurant','Visit Karak describes a traditional restaurant near Karak Castle, with a long-running local dining history and local dishes.','Karak Castle area'),
 ('Al-Sallal Restaurant','Visit Karak describes a casual restaurant serving grilled, fast-food and traditional meals.','Al-Karak'),
 ('Saraya Al-Karak Tourist Restaurant','Visit Karak describes dining in a historic building near Karak Castle, with indoor and outdoor seating and a varied menu.','Near Karak Castle'),
 ('Karak Jameed House','Visit Karak describes a food and heritage venue where visitors can encounter local cuisine and jameed-making traditions.','Al-Marj'),
 ('Kir Heres Restaurant','Visit Karak lists this restaurant on Al-Qal’a Street and notes outdoor seating.','Al-Qal’a Street'),
 ('The Old Restaurant and Cafe','Listed by Visit Karak in its local restaurant directory.','Al-Karak'),
 ('Al-Ramsi Restaurant','Listed by Visit Karak; the page describes grilled food and rice dishes.','Al-Karak'),
 ('Moab Restaurant','Visit Karak describes a restaurant serving dishes, grilled meals, appetizers, coffee and drinks.','Al-Karak'),
 ('Al-Zumar Restaurant','Visit Karak lists outdoor seating and a fireplace.','Al-Karak'),
 ('Arnon Restaurant','Visit Karak places this casual burger and snack restaurant on University Street in Mu’tah.','Mu’tah, University Street'),
 ('Al Qal’a Hotel Restaurant','Visit Karak lists this restaurant near local landmarks.','Al-Karak'),
 ('Panorama Karak Castle','Visit Karak describes dining with views, indoor and outdoor seating, and an amphitheater used for events.','Al-Marj'),
 ('Fursan Al Madina Restaurant','Visit Karak lists the restaurant on Al-Maaita Street.','Al-Maaita Street'),
 ('Layali Al-Karak Restaurant','Visit Karak lists this Eastern cuisine restaurant in Al-Marj.','Al-Marj')]:
    listing_entry(name,'Karak',area,'restaurant',['restaurant','local_food'],['karak_restaurants_traditional','karak_restaurants_mixed'],
      description=desc,address=area,status='source_summarized',
      notes=['Paraphrased from the local Visit Karak directory, checked 2026-11-20. Confirm current hours, menu prices and operation directly.'])

# Aqaba tourism-guide restaurant directory. The guide’s publication date is not
# confirmed; preserve its published street/phone fields but flag them as stale-risk.
for name,street,phone in [
 ("Day'a Jdudna", "Al-Sa'ada Street", '+962 79 990 7267'),
 ('Rakwet Kanaan',"Al-Sa'ada Street",'+962 3 206 0090'),
 ('Baba Za’atar',"Al-Sa'ada Street",'+962 79 920 4006'),
 ('Captain’s Rest','Al-Nahda Street','+962 3 201 6905'),
 ('El-Beit Beitak',"Al-Sa'ada Street",'+962 3 203 2032'),
 ('Infinity Grill Terrace','DoubleTree by Hilton Aqaba','+962 3 209 3209'),
 ('Aqaba Kitchen','Berenice Beach Club','+962 79 889 9008'),
 ('Lawrence of Arabia Bedouin Tent & Restaurant','Berenice Beach Club','+962 79 889 9008'),
 ('Fawanees Haretna',"Al-Sa'ada Street",'+962 78 608 0620'),
 ('Al-Sham Palace Restaurant','Raghadan Street','+962 3 201 4788'),
 ('Al-Shami','Raghadan Street','+962 3 201 6107'),
 ('Chef Sherqawy Restaurant','Raghadan Street','+962 79 567 4447'),
 ('Al-Sufara','King Hussein Bin Talal Street','+962 79 571 3350'),
 ('Burj Al Hamam','InterContinental Aqaba Resort','+962 3 209 2222'),
 ('Marsa Saba','Prince Muhammad Street','+962 3 203 5196'),
 ('Al-Mabrouk Beach','Raghadan Street','+962 3 206 3304'),
 ('Najel All-Day Dining Restaurant','Mövenpick Resort & Spa Tala Bay Aqaba','+962 3 209 0300')]:
    listing_entry(name,'Aqaba','Aqaba','restaurant',['restaurant','local_food'],['aqaba_where_to_eat'],
      address=street,contact={'phone':phone},status='directory_listing_date_unclear',
      notes=['Published in the Visit Aqaba Where to Eat guide. Its publication/update date was not verified; street/contact may be outdated. Confirm directly before travel.'])

for pid,name,cats,description in [
 ('mafraq-bedouin-experience','Bedouin Experience at Umm Al-Jimal',['cultural_experience','bedouin_culture','local_heritage'],
  'A community-listed experience describes visiting a Bedouin tent, sharing Arabic coffee, and hearing about local customs and traditions.'),
 ('mafraq-basalt-stone-carving','Basalt Stone Carving Experience',['crafts','stone_carving','local_culture'],
  'A listed hands-on introduction to shaping basalt stone with guidance from a local trainer.'),
 ('mafraq-local-cuisine-umm-al-jimal','Local Cuisine with Hand by Hand Heritage',['gastronomy','local_food','community_tourism'],
  'A community-listed food experience featuring meals prepared by local families and a demonstration of cooking zarb underground.')]:
    extra(pid,name,'Mafraq','Umm Al-Jimal','experience',cats,description,
      ['joalive_local_attractions','hand_by_hand_facebook','ummaljimal_operator_site'],
      contact={'phone':'+962 79 708 8168','website':'https://www.ummaljimal.com','social_media':['https://www.facebook.com/HandbyHandHeritage']},
      booking_url='https://www.ummaljimal.com',status='source_linked_candidate',
      notes=['JoAlive lists the contact and public Facebook/website links. Verify the current operator, meeting point, dates, price and service status before relying on them.'])

# Additional restaurant/food-venue discovery from active local and traveler
# directories, to fill governorates with sparse fixed-venue coverage. Ratings
# and review text are deliberately not copied into the app dataset.
for name,ar,area in [
 ('Nassayem Restaurant','مطعم نسايم','Mafraq'),
 ('AlKhair Chicken','دجاج الخير','Mafraq'),
 ('Mashhour Hadramout Restaurant','مطعم مشهور حضر موت','Mafraq'),
 ('Lebnani Fruit','لبناني فروت','Mafraq'),
 ('Restaurant Karoom Homse','مطعم كروم الحمصي','Mafraq'),
 ('Lebanese Cuisine Restaurant','المأكولات الشامية','Mafraq'),
 ('Al-Duwairi Restaurant','مطعم الدويري','Mafraq'),
 ('Al-Waha Al-Khadra Restaurant','مطعم الواحة الخضراء','Mafraq')]:
    listing_entry(name,'Mafraq',area,'restaurant',['restaurant','local_food'],['paijes_mafraq_food'],name_ar=ar,
      notes=['Public directory listing checked 2026-11-20. Arabic name is transcribed from the directory; current operation, location details, hours and prices need confirmation.'])

for name,area in [
 ('Abu Akram Restaurant','Zarqa'),('Jasmine Sham Restaurant','Zarqa'),('Imran Alimat Restaurant','Zarqa'),
 ('Abu Younes Restaurants','Zarqa'),('Panorama Al Jabal Restaurant','Zarqa'),('Ocean Fresh Fish - New Zarqa','New Zarqa')]:
    listing_entry(name,'Zarqa',area,'restaurant',['restaurant','local_food'],['eatoutmap_zarqa_food'],
      notes=['Listed in the EatOutMap Zarqa directory. Directory details can be user/business supplied; confirm branch, operation, hours and contact before visiting.'])

for name,area in [
 ('Dana Restaurant and Rest House','Dana'),('Omsyat Coffee Shop','Tafilah'),('Kamal Restaurant','Tafilah'),
 ('Panorama Café','Tafilah'),('Zay Ma Bedak Cafe','Tafilah'),('Al Tanoor Restaurant','Tafilah')]:
    source=['paijes_dana_food'] if name=='Dana Restaurant and Rest House' else ['cybo_tafileh_food']
    listing_entry(name,'Tafileh',area,'restaurant',['restaurant','local_food'],source,
      notes=['Listed by a public local business directory, checked 2026-11-20. Verify exact branch, current operation, address, hours and prices directly.'])

for name in ['Pella Rest House','Arafa Restaurant','Grand Omaya Restaurant',
             'Umm Qais Resthouse','Yamama Umm Qais','Loof Restaurant','Cortina.D']:
    listing_entry(name,'Irbid','Irbid / Umm Qais / Pella','restaurant',['restaurant','local_food'],['tripadvisor_irbid_food'],
      notes=['Listed in Tripadvisor’s Irbid restaurant directory on the check date. No review scores were imported. Verify current location, opening status and direct contact before visiting.'])

listing_entry('Omar Abu Hilal Tourist Restaurant','Irbid','Irbid','restaurant',['restaurant','local_food'],['tripadvisor_omar_abu_hilal'],
  description='The listing describes a restaurant serving grilled meats and regional dishes, including mansaf.',
  address='35 toward Al-Hosn City, Abu-Helal Commercial Complex, next to Shahwan Outlet, Irbid',
  contact={'phone':'+962 7 9666 3899'},
  opening_hours={'text_en':'The profile listed 11:00–02:00; verify the current daily schedule directly.','source_ids':['tripadvisor_omar_abu_hilal'],'checked_on':CHECKED},
  status='third_party_profile_checked',
  notes=['Business-profile details checked on Tripadvisor 2026-11-20; hours and business claims are user/business supplied and may change.'])

for name in ['Fokar & Bhar','Ayola Cafe','Jaw Zaman Restaurant and Caffe','Medab']:
    listing_entry(name,'Madaba','Madaba','restaurant',['restaurant','local_food'],['tripadvisor_madaba_food'],
      notes=['Listed in Tripadvisor’s Madaba food directory on the check date. Do not treat ranking/reviews as verified quality; confirm current details directly.'])

for name in ['Al Wadi Restaurant','The Cave Bar','Falafel Time','Elan Restaurant','Beit Al-Barakah Restaurant',
             'Petra Kitchen','My Mom’s Recipe Restaurant','Reem Beladi Restaurant']:
    listing_entry(name,'Ma’an','Wadi Musa / Petra','restaurant',['restaurant','local_food'],['tripadvisor_petra_food'],
      notes=['Listed in Tripadvisor’s Petra/Wadi Musa restaurant directory on the check date. No ratings/reviews were copied; verify current details directly.'])

for name in ['Beit Khairat Ajloun','Young Restaurant','Panorama Ajloun Restaurant',
             'Castle View Restaurant and Cafe','Ajloun Huts','Oak Gardens Restaurant']:
    listing_entry(name,'Ajloun','Ajloun','restaurant',['restaurant','local_food'],['ajloun_toprated_food'],
      notes=['Public directory discovery lead. Confirm current operation, branch, hours and menu directly; no review scores were copied.'])

# Determine if the inherited 61 records are intact and additions deduplicated by id.
ids=[p['id'] for p in places]
if len(raw_places)!=61: raise SystemExit(f'Expected 61 existing places, parsed {len(raw_places)}')
if len(ids)!=len(set(ids)): raise SystemExit('Duplicate IDs in dataset')
gov_aliases={'Tafilah':'Tafileh','Tafila':'Tafileh','Ma\'an':'Ma’an','Maan':'Ma’an','Balqa Governorate':'Balqa'}
for rec in places:
    rec['governorate']=gov_aliases.get(rec['governorate'],rec['governorate'])
    rec.setdefault('prominence',{'label':'not_assessed','reason':'Popularity was not measured in the source research.'})
    rec.setdefault('event_details',None)
# Registry's hash-derived source IDs are unstable across Python processes; replace with stable slug IDs.
url_to_id={}
for sid,source in list(source_registry.items()):
    if sid.startswith('url_'):
        url_to_id[source['url']]=re.sub(r'[^a-z0-9]+','_',source['url'].lower()).strip('_')[:64]
for rec in places:
    remap=[]
    for sid in rec['source_ids']:
        remap.append(url_to_id.get(source_registry.get(sid,{}).get('url'),sid))
    rec['source_ids']=list(dict.fromkeys(remap))
    for factkey in ('opening_hours','coordinates'):
        obj=rec.get(factkey)
        if obj:
            obj['source_ids']=[url_to_id.get(source_registry[s]['url'],s) for s in obj.get('source_ids',[])]
    for price in rec.get('prices') or []:
        price['source_ids']=[url_to_id.get(source_registry[s]['url'],s) for s in price.get('source_ids',[])]
# Canonicalize stable public source ids and remove old hashed URL entries.
new_registry={k:v for k,v in source_registry.items() if not k.startswith('url_')}
for old,source in list(source_registry.items()):
    if old.startswith('url_'):
        sid=url_to_id[source['url']]
        new_registry[sid]={**source,'source_id':sid}
source_registry=new_registry

# Source review inventory documents all source families; source URLs linked to individual facts are also listed.
data={
 'dataset_id':'tourathi-jordan-discovery', 'schema_version':'1.1.0',
 'generated_on':CHECKED, 'country':'Jordan','currency':'JOD','language_codes':['en','ar'],
 'record_count':len(places), 'existing_project_catalog_count':61,
 'additional_source_linked_records':len(places)-61,
 'coverage':{'governorates_in_inherited_catalog':sorted({p['governorate'] for p in places if p['source_ids'] and p['id'] in {x[0] for x in raw_places}}),
             'governorates_with_records':sorted({p['governorate'] for p in places}),
             'categories':['heritage','archaeology','museums','nature','hiking','restaurants','food experiences','community tourism','cultural experiences','events','festivals'],
             'coverage_statement':'Broad but non-exhaustive discovery dataset; category depth varies by governorate and by source availability.'},
 'critical_data_rule':'Null means unknown or not verified. Never interpret null as free, open, accessible, unavailable, or a zero value. Generated/editorial summaries are not verified facts.',
 'source_registry':source_registry, 'places':places
}
OUT.parent.mkdir(parents=True,exist_ok=True)
OUT.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(f'Wrote {OUT}\nExisting={len(raw_places)} Added={len(places)-61} Total={len(places)} Sources={len(source_registry)} Governorates={len(data["coverage"]["governorates_in_inherited_catalog"])}')
