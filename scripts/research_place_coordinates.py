"""Research site coordinates from Wikipedia's published coordinate metadata.

Only explicitly reviewed article titles are queried. Coordinates must fall in
Jordan's mapped governorates. Review the resulting source links before release.
Run: python scripts/research_place_coordinates.py
"""
import json
import time
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
# These titles identify the named physical sites, including common aliases.
ARTICLES = {
    'amman-jordan-museum': 'Jordan Museum',
    'amman-darat-funun': 'Darat al Funun',
    'amman-iraq-al-amir': 'Iraq al-Amir',
    'balqa-as-salt': 'As-Salt',
    'zarqa-azraq-wetland': 'Azraq Wetland Reserve',
    'zarqa-shawmari': 'Shaumari Wildlife Reserve',
    'zarqa-qasr-amra': 'Quseir Amra',
    'zarqa-qasr-kharana': 'Qasr Kharana',
    'zarqa-qasr-azraq': 'Qasr al-Azraq',
    'irbid-umm-qais': 'Umm Qais',
    'irbid-pella': 'Pella, Jordan',
    'irbid-beit-arar': 'Arar Cultural House',
    'jerash-dibbeen': 'Dibbeen Forest Reserve',
    'ajloun-forest-reserve': 'Ajloun Forest Reserve',
    'ajloun-mar-elias': 'Tell Mar Elias',
    'mafraq-umm-qutayn': 'Umm al-Qutayn',
    'madaba-mosaic-map': 'Madaba Map',
    'madaba-mount-nebo': 'Mount Nebo (Jordan)',
    'madaba-umm-ar-rasas': 'Umm ar-Rasas',
    'madaba-mukawir': 'Machaerus',
    'madaba-ma-in': "Ma'in Hot Springs",
    'karak-wadi-bin-hammad': 'Wadi Ibn Hammad',
    'karak-dhiban': 'Dhiban, Jordan',
    'tafilah-dana': 'Dana Biosphere Reserve',
    'tafilah-afra': 'Afra Hot Springs',
    'tafilah-busaira': 'Busayra',
    'tafilah-wadi-hasa': 'Wadi Hasa',
    'maan-little-petra': 'Little Petra',
    'aqaba-fort': 'Aqaba Fortress',
    'aqaba-bird-observatory': 'Aqaba Bird Observatory',
    'amman-royal-automobile-museum': 'Royal Automobile Museum',
    'balqa-prophet-shuaib-shrine': "Prophet Shu'ayb Mosque",
    'amman-qasr-al-abd': 'Qasr al-Abd',
    'maan-wadi-rum': 'Wadi Rum',
}


def in_ring(lon, lat, ring):
    inside = False
    for a, b in zip(ring, ring[1:] + ring[:1]):
        if (a[1] > lat) != (b[1] > lat):
            if lon < (b[0] - a[0]) * (lat - a[1]) / (b[1] - a[1]) + a[0]:
                inside = not inside
    return inside


def in_geometry(lon, lat, geometry):
    polygons = geometry['coordinates']
    if geometry['type'] == 'Polygon':
        polygons = [polygons]
    return any(in_ring(lon, lat, p[0]) and
               not any(in_ring(lon, lat, hole) for hole in p[1:])
               for p in polygons)


def main():
    gis = json.loads((ROOT / 'assets/data/jordan_gis.geojson').read_text(encoding='utf8'))
    regions = [f['geometry'] for f in gis['features']
               if f['properties']['kind'] == 'governorate']
    session = requests.Session()
    session.headers['User-Agent'] = 'TourathiCoordinateResearch/1.0 (offline catalog research)'
    titles = list(dict.fromkeys(ARTICLES.values()))
    pages = {}
    for i in range(0, len(titles), 20):
        batch = titles[i:i + 20]
        response = session.get('https://en.wikipedia.org/w/api.php', params={
            'action': 'query', 'format': 'json', 'prop': 'coordinates|info|pageprops',
            'inprop': 'url', 'coprimary': 'primary', 'coglobe': 'earth',
            'titles': '|'.join(batch), 'redirects': 1,
        }, timeout=45)
        response.raise_for_status()
        query = response.json()['query']
        redirects = {r['from']: r['to'] for r in query.get('redirects', [])}
        normalized = {r['from']: r['to'] for r in query.get('normalized', [])}
        by_title = {p['title']: p for p in query['pages'].values()}
        for title in batch:
            resolved = normalized.get(title, title)
            for _ in range(5):
                if resolved not in redirects:
                    break
                resolved = redirects[resolved]
            pages[title] = by_title.get(resolved, {})
        time.sleep(1)
    # Some articles store coordinates only in Wikidata.
    ids = list(dict.fromkeys(p.get('pageprops', {}).get('wikibase_item')
                             for p in pages.values()
                             if not p.get('coordinates') and
                             p.get('pageprops', {}).get('wikibase_item')))
    entities = {}
    for i in range(0, len(ids), 25):
        response = session.get('https://www.wikidata.org/w/api.php', params={
            'action': 'wbgetentities', 'format': 'json', 'props': 'claims',
            'ids': '|'.join(ids[i:i + 25]),
        }, timeout=45)
        response.raise_for_status()
        entities.update(response.json()['entities'])
        time.sleep(1)
    result = {}
    for place_id, title in ARTICLES.items():
        page = pages.get(title, {})
        coords = page.get('coordinates', [])
        item = page.get('pageprops', {}).get('wikibase_item')
        source_url = page.get('fullurl')
        if not coords and item:
            claims = entities.get(item, {}).get('claims', {}).get('P625', [])
            for claim in claims:
                value = claim.get('mainsnak', {}).get('datavalue', {}).get('value', {})
                if value.get('globe') == 'http://www.wikidata.org/entity/Q2':
                    coords = [{'lat': value['latitude'], 'lon': value['longitude']}]
                    source_url = f'https://www.wikidata.org/wiki/{item}#P625'
                    break
        if not coords:
            print('No coordinates:', place_id, title)
            continue
        lat, lon = coords[0]['lat'], coords[0]['lon']
        if not any(in_geometry(lon, lat, region) for region in regions):
            print('Outside Jordan:', place_id, title)
            continue
        result[place_id] = {
            'latitude': lat, 'longitude': lon,
            'source_url': source_url, 'precision': 'article_site_reference',
            'article': page['title'],
        }
    # A named OSM feature and a published canyon start provide references for
    # sites without a suitable English Wikipedia coordinate.
    response = session.get(
        'https://api.openstreetmap.org/api/0.6/node/3907302486.json', timeout=30)
    response.raise_for_status()
    node = response.json()['elements'][0]
    if 'darat' not in str(node.get('tags', {})).lower():
        raise ValueError('Darat al Funun OSM node no longer matches')
    result['amman-darat-funun'] = {
        'latitude': node['lat'], 'longitude': node['lon'],
        'source_url': 'https://www.openstreetmap.org/node/3907302486',
        'precision': 'osm_node', 'article': 'Darat al Funun',
    }
    result['karak-wadi-bin-hammad'] = {
        'latitude': 31.3004, 'longitude': 35.6254,
        'source_url': 'https://www.opencanyon.org/en/canyon/6b6b4269-9633-4b5a-9443-f56eadd88189/pdf',
        'precision': 'canyon_start', 'article': 'Wadi Ibn Hammad canyon start',
    }
    # Reviewed OSM features with alternate names. Use the mean of distinct
    # way vertices as a site reference for mapped areas and buildings.
    for place_id, kind, osm_id, expected in [
        ('irbid-beit-arar', 'way', 1173930235, 'arar'),
        ('aqaba-bird-observatory', 'way', 93727476, 'aqaba'),
        ('tafilah-afra', 'node', 1546486304, 'afra'),
        ('amman-falafel-al-quds', 'way', 506714231, 'quds'),
        ('amman-jordan-heritage-kitchen', 'way', 232959122, 'jordan heritage'),
    ]:
        suffix = '/full' if kind == 'way' else ''
        response = session.get(
            f'https://api.openstreetmap.org/api/0.6/{kind}/{osm_id}{suffix}.json',
            timeout=30)
        response.raise_for_status()
        elements = response.json()['elements']
        feature = next(e for e in elements if e['type'] == kind and e['id'] == osm_id)
        if expected not in str(feature.get('tags', {})).lower():
            raise ValueError(f'Unexpected OSM feature for {place_id}')
        nodes = {e['id']: e for e in elements if e['type'] == 'node'}
        points = ([feature] if kind == 'node' else
                  [nodes[n] for n in dict.fromkeys(feature['nodes']) if n in nodes])
        result[place_id] = {
            'latitude': sum(p['lat'] for p in points) / len(points),
            'longitude': sum(p['lon'] for p in points) / len(points),
            'source_url': f'https://www.openstreetmap.org/{kind}/{osm_id}',
            'precision': f'osm_{kind}_reference', 'article': place_id,
        }
    result['mafraq-umm-qutayn'] = {
        'latitude': 32.31667, 'longitude': 36.63333,
        'source_url': 'https://www.geonames.org/246344/umm-al-qittayn.html',
        'precision': 'ruins_reference', 'article': 'Umm al Qittayn',
    }
    result['irbid-wadi-ziglab'] = {
        'latitude': 32 + 31 / 60, 'longitude': 35 + 37 / 60,
        'source_url': 'https://dgfo-articulata.de/downloads/articulata/articulata_29_2014/Articulata_29-1_Lehmann-Monnerat.pdf',
        'precision': 'published_survey_reference', 'article': 'Wadi Ziglab survey site',
    }
    result['amman-beit-sitti'] = {
        'latitude': 31.954239, 'longitude': 35.929383,
        'source_url': 'https://amman.clustermappinginitiative.org/node/132',
        'precision': 'operator_submitted_site', 'article': 'Beit Sitti',
    }
    output = ROOT / 'assets/data/tourathi_researched_coordinates.json'
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf8')
    print(f'Saved {len(result)} reviewed article references to {output}')


if __name__ == '__main__':
    main()
