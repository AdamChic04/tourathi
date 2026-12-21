"""Reconcile independently sourced site points with Maps listing checks and ADM1.

Google listing links are retained for navigation. Google map coordinates are
used transiently for comparison and are never stored as catalog coordinates.
"""
import json
import math
import re
from pathlib import Path
from urllib.parse import urlencode

ROOT = Path(__file__).resolve().parents[1]
def read(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8-sig"))
def write(path, value):
    (ROOT / path).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
def inside(x, y, ring):
    result = False
    for a, b in zip(ring, ring[1:] + ring[:1]):
        if (a[1] > y) != (b[1] > y) and x < (b[0]-a[0]) * (y-a[1]) / (b[1]-a[1]) + a[0]:
            result = not result
    return result
regions = [f for f in read("assets/data/jordan_gis.geojson")["features"]
           if f["properties"]["kind"] == "governorate"]
def canonical(name):
    return {"maan": "Ma’an", "tafilah": "Tafileh"}.get(
        re.sub("[^a-z]", "", name.lower()),
        next((r["properties"]["name"] for r in regions
              if re.sub("[^a-z]", "", r["properties"]["name"].lower()) ==
                 re.sub("[^a-z]", "", name.lower())), name))
def governorate(lat, lon):
    found = []
    for f in regions:
        polygons = f["geometry"]["coordinates"]
        if f["geometry"]["type"] == "Polygon":
            polygons = [polygons]
        if any(inside(lon, lat, p[0]) and not any(inside(lon, lat, h) for h in p[1:])
               for p in polygons):
            found.append(canonical(f["properties"]["name"]))
    return found[0] if len(found) == 1 else None
def distance(a, b, c, d):
    x, y = math.radians(c-a), math.radians(d-b)
    return 12742 * math.asin(math.sqrt(math.sin(x/2)**2 +
        math.cos(math.radians(a))*math.cos(math.radians(c))*math.sin(y/2)**2))

# Named, independently sourced visitor/site reference points.
overrides = {
    "maan-petra": (30+19/60+41.5/3600, 35+26/60+40.7/3600,
        "https://downloads.unido.org/ot/41/37/41345/UNIDO-GEF-7_Jordan_ProDoc-10605.pdf#page=44", "site_reference"),
    "maan-wadi-rum": (29.639233, 35.434445,
        "https://www.openstreetmap.org/node/10304711326", "visitor_center"),
    "tafilah-dana": (30.6974663, 35.5798729,
        "https://www.openstreetmap.org/node/4385814892", "visitor_center"),
    "zarqa-qasr-kharana": (31.728889, 36.462778,
        "https://www.wikidata.org/wiki/Q537641#P625", "site_reference"),
}
osm_evidence = read("research/osm_location_evidence.json")
# These named public sites have an independently checked OSM feature.
# Protected-area centroids and unconfirmed business branches are excluded.
osm_sites = {
    "amman-darat-funun", "zarqa-qasr-azraq", "irbid-beit-arar",
    "jerash-roman-city", "mafraq-umm-qutayn", "madaba-mukawir",
    "tafilah-afra", "osm-node-4788898321", "osm-way-1449540816",
    "amman-qasr-al-abd",
}
original = read("assets/data/jordan_osm_open_directory.json")["places"]
curated = read("assets/data/tourathi_curated_destinations.json")["places"]
points = read("assets/data/tourathi_map_points.json")["places"]
researched = read("assets/data/tourathi_researched_coordinates.json")
checks = {r["id"]: r for r in read("research/google_maps_location_checks.json")}
previous = {r["id"]: r for r in read("research/google_maps_original_review.json")}
curated_by_id = {p["id"]: p for p in curated}
sites = {p["id"]: p for p in read("scripts/curated_wikidata_sites.json")}
# Audit all historical Wikidata candidates, including unpublished records.
all_rows = original + [
    {"id": "wikidata-" + q, "name_en": site["name"], "governorate": site["region"]}
    for q, site in sites.items() if q not in {"Q125497500", "Q3196178"}
]
verified_listings = read("scripts/verified_maps_listings.json")
audit = {}
for p in all_rows:
    ident = p["id"]
    site = sites.get(ident.removeprefix("wikidata-")) if ident.startswith("wikidata-") else None
    source = ({"latitude": site["lat"], "longitude": site["lon"],
               "source_url": "https://www.wikidata.org/wiki/" + site["id"] + "#P625"}
              if site else points.get(ident) or researched.get(ident) or p.get("coordinates") or {})
    lat, lon = source.get("latitude"), source.get("longitude")
    source_url = source.get("source_url")
    point_kind = "site_reference"
    if ident in overrides:
        lat, lon, source_url, point_kind = overrides[ident]
    if ident in osm_sites:
        evidence = osm_evidence[ident]
        lat, lon = evidence["latitude"], evidence["longitude"]
        source_url = evidence["source_url"]
    valid = (isinstance(lat, (int,float)) and isinstance(lon, (int,float))
             and isinstance(source_url, str) and source_url.startswith("https://")
             and 29 <= lat <= 34 and 34 <= lon <= 40
             and "area" not in str(source.get("precision", "")).lower())
    region = governorate(lat, lon) if valid else None
    check = checks.get(ident, {})
    listing = check.get("listing_url")
    status = check.get("status", "unresolved")
    if not listing or status != "near_source":
        old = previous.get(ident, {}).get("listing_url")
        if old:
            listing, status = old, "near_source"
    match = re.search(r"!3d(-?[\d.]+)!4d(-?[\d.]+)", listing or "")
    gap = distance(lat, lon, float(match[1]), float(match[2])) if valid and match else None
    name = p.get("name_en") or p.get("name_native") or p.get("name_ar")
    limit = 3 if ident in {"jerash-dibbeen", "ajloun-forest-reserve", "zarqa-shawmari"} else 1
    approved = bool(region and gap is not None and gap <= limit and
                    (status == "near_source" or ident in previous and previous[ident].get("listing_url") == listing))
    if (ident in {"tafilah-dana", "zarqa-qasr-kharana"} or ident in osm_sites) and region:
        approved = True
        status = "source_point"
    manual = verified_listings.get(ident)
    if manual and region and valid:
        direct = manual["url"]
        m = re.search(r"!3d(-?[\d.]+)!4d(-?[\d.]+)", direct)
        if m and distance(lat, lon, float(m[1]), float(m[2])) <= limit:
            listing, status, approved = direct, "near_source", True
            gap = distance(lat, lon, float(m[1]), float(m[2]))
    maps_url = None
    if approved:
        maps_url = (listing if status != "source_point" else
                    "https://www.google.com/maps/search/?" + urlencode({"api":"1", "query":f"{lat},{lon}"}))
        status = "matched" if status != "source_point" else "source_point"
    elif not valid:
        status = "no_site_point"
    elif not region:
        status = "outside_or_boundary"
    elif gap is not None and gap > limit:
        status = "coordinate_conflict"
    elif status == "near_source":
        status = "unresolved"
    # Candidate listings remain review-only until the destination identity and
    # an independent site point have been established.
    candidate_url = listing if not approved and listing and match else None
    candidate_region = (governorate(float(match[1]), float(match[2]))
                        if candidate_url and match else None)
    audit[ident] = {
        "name": name, "declared_governorate": p.get("governorate"),
        "status": status, "governorate": region if approved else None,
        "candidate_governorate": region,
        "candidate_listing_url": candidate_url,
        "candidate_listing_governorate": candidate_region,
        "latitude": lat if approved else None, "longitude": lon if approved else None,
        "point_kind": point_kind if approved else None,
        "source_url": source_url if valid else None,
        "google_maps_url": maps_url,
        "listing_distance_km": round(gap, 2) if gap is not None else None,
    }
write("assets/data/tourathi_location_audit.json", {"places": audit})
print("Location audit", len(audit), "navigable", sum(bool(x["google_maps_url"]) for x in audit.values()))
