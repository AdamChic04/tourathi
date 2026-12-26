"""Add researched heritage sites to the app's bundled destinations (used for AR sites that had no page).

Usage: python -X utf8 tools/add_destinations.py <id> <photo.jpg>
Changes assets/data (destinations, map points, location audit), assets/images/places and place_photo_credits.dart.
Running it again replaces the entry. It never touches the online database.
"""
import json
import sys
from pathlib import Path

import cv2

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'assets/data'
CHECKED = '2026-12-25'

SITES = {
    'zarqa-qasr-al-hallabat': {
        'en': 'Qasr al-Hallabat', 'ar': 'قصر الحلابات', 'governorate': 'Zarqa', 'point': (32.092842, 36.327939),
        'osm': 'https://www.openstreetmap.org/way/105359770',
        'text_en': 'Qasr al-Hallabat began as a Roman frontier fort, became a palace and monastery in the 6th century and was then an Umayyad residence in the 8th century. '
                   'The partly restored ruins, with walls of dark basalt and pale limestone, stand beside a small Umayyad mosque. '
                   'Hammam as-Sarah, the bathhouse of the same estate, lies about 3.5 km to the east. Confirm current access before travelling.',
        'text_ar': 'بدأ قصر الحلابات حصنًا رومانيًا على الحدود، ثم صار قصرًا وديرًا في القرن السادس، ثم مقرًا أمويًا في القرن الثامن. '
                   'تقف أطلاله المرممة جزئيًا، بجدرانها من البازلت الداكن والحجر الجيري الفاتح، بجانب مسجد أموي صغير. '
                   'ويقع حمام السراح، وهو حمام المجمع نفسه، على بعد نحو 3.5 كم إلى الشرق. تأكد من ترتيبات الدخول قبل الزيارة.',
        'sources': ['https://archnet.org/sites/2851', 'https://archive.aramcoworld.com/issue/199005/qasr.al-hallabat.htm',
                    'https://publication.doa.gov.jo/uploads/publications/15/SHAJ%20XII-35-61.pdf', 'https://publication.doa.gov.jo/uploads/publications/15/SHAJ%20XII-63-82.pdf'],
        'photo': {'page': 'https://commons.wikimedia.org/wiki/File:Qasr_Al-Hallabat_(Mosque).jpg', 'title': 'File:Qasr Al-Hallabat (Mosque).jpg', 'by': 'Bashar Tabbah',
                  'licence': 'CC BY-SA 4.0', 'url': 'https://creativecommons.org/licenses/by-sa/4.0', 'note': 'Shows the Umayyad mosque beside the palace.'},
    },
    'amman-qasr-al-mushatta': {
        'en': 'Qasr al-Mushatta', 'ar': 'قصر المشتى', 'governorate': 'Amman', 'point': (31.737942, 36.01022),
        'osm': 'https://www.openstreetmap.org/way/164106288',
        'text_en': 'Qasr al-Mushatta is a large Umayyad palace south of Amman, usually linked to the caliph al-Walid II (743–744) and never finished. '
                   'Its outer walls enclose a square of about 144 by 144 metres. Visitors can see the restored triple arch, the brick walls of the hall and throne room, and carved stones. '
                   'Most of the famous carved front has been in Berlin since 1903. Confirm current access before travelling.',
        'text_ar': 'قصر المشتى قصر أموي كبير جنوب عمّان، يُنسب عادةً إلى الخليفة الوليد الثاني (743–744) ولم يكتمل بناؤه. '
                   'يحيط سوره بمربع يقارب 144 في 144 مترًا. يمكن للزوار مشاهدة القوس الثلاثي المرمم وجدران الطوب في القاعة وقاعة العرش وحجارة منحوتة. '
                   'أما معظم واجهته المنحوتة الشهيرة فموجود في برلين منذ عام 1903. تأكد من ترتيبات الدخول قبل الزيارة.',
        'sources': ['https://www.smb.museum/en/whats-new/detail/after-extensive-restoration-the-umayyad-desert-palace-qasr-al-mushatta-will-be-handed-over-to-the-jordanian-authorities',
                    'https://muslimheritage.com/mshatta-palace-jordan-743-744-ce/'],
        'photo': {'page': 'https://commons.wikimedia.org/wiki/File:Palace_of_Mshatta_after_an_incomplete_restoration_06.jpg', 'title': 'File:Palace of Mshatta after an incomplete restoration 06.jpg', 'by': 'Mohammad hajeer',
                  'licence': 'CC BY-SA 4.0', 'url': 'https://creativecommons.org/licenses/by-sa/4.0', 'note': 'Shows the restored triple arch of the north wing.'},
    },
    'irbid-abila': {
        'en': 'Abila (Quwaylibah)', 'ar': 'أبيلا (قويلبة)', 'governorate': 'Irbid', 'point': (32.6820216, 35.8683074), 'precision': 'centre of the site outline in OpenStreetMap',
        'osm': 'https://www.openstreetmap.org/way/696147542',
        'text_en': 'Abila, today called Quwaylibah, lies north of Irbid and was one of the cities of the Decapolis. '
                   'Excavators have found five Byzantine churches here, and a strong earthquake struck the town in 749. '
                   'Rows of dark basalt columns still mark two of the churches. The ground is uneven. Confirm current access before travelling.',
        'text_ar': 'تقع أبيلا، المعروفة اليوم باسم قويلبة، شمال إربد، وكانت إحدى مدن الديكابولس. '
                   'كشف المنقبون فيها عن خمس كنائس بيزنطية، وضربها زلزال قوي عام 749. '
                   'وما زالت صفوف من أعمدة البازلت الداكنة تدل على كنيستين منها. الأرض غير مستوية. تأكد من ترتيبات الدخول قبل الزيارة.',
        'sources': ['https://publication.doa.gov.jo/uploads/publications/43/ADAJ_2018_59-649-661.pdf', 'https://publication.doa.gov.jo/uploads/publications/25/SHAJ_10-525-534.pdf',
                    'https://en.wikipedia.org/wiki/Abila_(Decapolis)'],
        'photo': {'page': 'https://commons.wikimedia.org/wiki/File:Quielbeh_35.jpg', 'title': 'File:Quielbeh 35.jpg', 'by': 'Mohammad hajeer',
                  'licence': 'CC BY-SA 4.0', 'url': 'https://creativecommons.org/licenses/by-sa/4.0', 'note': 'Cropped. Shows the columns of the church in Area E.'},
    },
}


def record(key, s):
    lat, lon = s['point']
    return {
        'id': key, 'name_en': s['en'], 'name_ar': s['ar'], 'record_type': 'place', 'categories': ['heritage', 'archaeology'], 'tourism_category': 'heritage',
        'discovery_context': 'source_verified_addition', 'prominence': {'label': 'not_assessed', 'reason': 'No comparative visitor-popularity data were used.'},
        'event_details': None, 'governorate': s['governorate'], 'locality': None, 'address': None,
        'coordinates': {'latitude': lat, 'longitude': lon, 'precision': s.get('precision', 'centre of the building outline in OpenStreetMap'), 'source_url': s['osm'], 'checked_on': CHECKED},
        'description': {'en': s['text_en'], 'ar': s['text_ar'], 'content_status': 'source_summarized'},
        'visitor_activities': None, 'opening_hours': None, 'prices': [], 'visit_duration_minutes': None, 'visit_duration_text': None, 'accessibility': None,
        'facilities': None, 'contact': None, 'booking_url': None,
        'data_quality': {'status': 'source_linked', 'notes': ['Added with its AR reconstruction; history and coordinates come from the listed sources.',
                                                              'Opening hours, prices, accessibility and facilities were not verified.',
                                                              'No Google Maps listing was matched; the map opens the OpenStreetMap point.']},
        'source_ids': ['openstreetmap'], 'source_tags': {}, 'source_url': s['sources'][0], 'description_source_urls': s['sources'],
        'image_asset': f'assets/images/places/{key}.webp', 'image_attribution_file': f'assets/images/places/{key}.source.json', 'image_kind': 'documentary_photo',
        'image_is_documentary_photo': True, 'google_maps_url': maps(s), 'location_verification_status': 'open_map_point', 'curated_discovery_tier': 'local',
        'google_maps_review_status': 'not_matched',
    }


def maps(s):
    return 'https://www.google.com/maps/search/?api=1&query={:.8f}%2C{:.8f}'.format(*s['point'])


def save(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf8', newline='\n')


def main(key, photo):
    s, credit = SITES[key], SITES[key]['photo']
    file = DATA / 'tourathi_curated_destinations.json'
    data = json.loads(file.read_text(encoding='utf8'))
    data['places'] = [p for p in data['places'] if p['id'] != key] + [record(key, s)]
    data['record_count'] = len(data['places'])
    save(file, data)
    lat, lon = s['point']
    file = DATA / 'tourathi_map_points.json'
    data = json.loads(file.read_text(encoding='utf8'))
    data['places'][key] = {'latitude': lat, 'longitude': lon, 'source_url': s['osm'], 'precision': 'osm_way_centre', 'match': 'reviewed_osm_link', 'osm_name': s['en']}
    save(file, data)
    file = DATA / 'tourathi_location_audit.json'
    data = json.loads(file.read_text(encoding='utf8'))
    data['places'][key] = {'name': s['en'], 'declared_governorate': s['governorate'], 'status': 'open_map_point', 'governorate': s['governorate'], 'candidate_governorate': s['governorate'],
                           'latitude': lat, 'longitude': lon, 'point_kind': 'site_reference', 'source_url': s['osm'], 'google_maps_url': maps(s)}
    save(file, data)
    image = cv2.imread(photo)
    height, width = image.shape[:2]
    image = cv2.resize(image, (1280, round(height * 1280 / width)), interpolation=cv2.INTER_AREA)
    images = ROOT / 'assets/images/places'
    (images / f'{key}.webp').write_bytes(cv2.imencode('.webp', image, [cv2.IMWRITE_WEBP_QUALITY, 78])[1].tobytes())
    save(images / f'{key}.source.json', {'id': key, 'name': s['en'], 'commonsTitle': credit['title'], 'sourceUrl': credit['page'], 'license': credit['licence'],
                                         'licenseUrl': credit['url'], 'creator': credit['by'], 'credit': 'Own work'})
    file = ROOT / 'lib/data/media/place_photo_credits.dart'
    text = file.read_text(encoding='utf8')
    if f"'{key}'" not in text:
        entry = (f"    '{key}': PlacePhotoCredit(\n      sourceUrl:\n          '{credit['page']}',\n      creator: '{credit['by']}',\n      license: '{credit['licence']}',\n"
                 f"      licenseUrl: '{credit['url']}',\n      note: '{credit['note']}',\n      isRepresentative: false,\n    ),\n")
        at = text.rindex('  };\n')
        file.write_text(text[:at] + entry + text[at:], encoding='utf8', newline='\n')
    print(key, 'added;', json.loads((DATA / 'tourathi_curated_destinations.json').read_text(encoding='utf8'))['record_count'], 'destinations')


if __name__ == '__main__':
    main(*sys.argv[1:3])
