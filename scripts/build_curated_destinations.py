from pathlib import Path
import json, os, re
from urllib.parse import urlencode

ROOT = Path(__file__).resolve().parents[1]
def read(path):
    return json.loads((ROOT / path).read_text(encoding="utf8"))
def write(path, data):
    (ROOT / path).write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
def maps_url(name, region):
    return "https://www.google.com/maps/search/?" + urlencode({"api":"1","query":f"{name}, {region}, Jordan"})

original = read("assets/data/jordan_osm_open_directory.json")["places"]
points = read("assets/data/tourathi_map_points.json")["places"]
researched = read("assets/data/tourathi_researched_coordinates.json")
sites = read("scripts/curated_wikidata_sites.json")
reviews = {
    row["id"]: row["status"]
    for path in ("research/google_maps_original_review.json", "research/google_maps_added_review.json")
    for row in read(path)
}
famous_sites = {"Q12193567", "Q85114992", "Q22678667", "Q407451"}
arabic_regions = {"Amman":"عمّان", "Aqaba":"العقبة", "Ajloun":"عجلون",
    "Balqa":"البلقاء", "Irbid":"إربد", "Jerash":"جرش", "Karak":"الكرك",
    "Ma’an":"معان", "Madaba":"مادبا", "Mafraq":"المفرق", "Tafileh":"الطفيلة", "Zarqa":"الزرقاء"}
food = {"amman-beit-sitti", "amman-hashem", "amman-falafel-al-quds",
        "amman-jordan-heritage-kitchen", "listing-haret-jdoudna",
        "listing-petra-kitchen", "listing-nebo-s-pearl", "salt-gherbal-restaurant"}
famous = {"amman-roman-theatre", "amman-citadel", "amman-jordan-museum",
          "balqa-as-salt", "zarqa-qasr-amra", "zarqa-qasr-kharana",
          "zarqa-qasr-azraq", "irbid-umm-qais", "jerash-roman-city",
          "ajloun-castle", "mafraq-umm-al-jimal", "madaba-mosaic-map",
          "madaba-mount-nebo", "madaba-umm-ar-rasas", "karak-castle",
          "tafilah-dana", "maan-petra", "maan-little-petra",
          "maan-shobak-castle", "maan-wadi-rum", "aqaba-fort"}
curated = []
for row in original:
    ident = row["id"]
    coord = row.get("coordinates") or {}
    point = points.get(ident) or researched.get(ident)
    if not point and coord.get("precision") not in ("site_point",):
        continue
    if row.get("record_type") != "place" and ident not in food:
        continue
    if point:
        coord = {"latitude":point["latitude"], "longitude":point["longitude"],
                 "precision":"site_reference", "source_url":point.get("source_url")}
    if not isinstance(coord.get("latitude"), (int,float)) or not isinstance(coord.get("longitude"), (int,float)):
        continue
    if not (29 <= coord["latitude"] <= 34 and 34 <= coord["longitude"] <= 40):
        continue
    row = dict(row)
    row["coordinates"] = coord
    row["curated_discovery_tier"] = "famous" if ident in famous else "local"
    row["google_maps_review_status"] = reviews[ident]
    row["google_maps_search_url"] = maps_url(row.get("name_en") or row.get("name_native"), row["governorate"])
    curated.append(row)
for site in sites:
    q = site["id"]
    # These records could not be resolved confidently in the Maps review.
    if q in {"Q125497500", "Q3196178"}:
        continue
    kind = site["type"]
    natural = any(x in kind.lower() for x in ("reserve", "park", "forest"))
    museum = "museum" in kind.lower()
    category = "tourist_natural" if natural else "heritage"
    tag = "leisure:nature_reserve" if natural else "tourism:museum" if museum else "historic:attraction"
    region = site["region"].replace("Tafilah","Tafileh").replace("Ma'an", "Ma’an")
    url = f"https://www.wikidata.org/wiki/{q}"
    row = {"id":f"wikidata-{q}", "name_en":site["name"], "name_ar":site["name_ar"],
           "name_ar_status":"provisional_arabic_display_label",
           "record_type":"place", "categories":[tag], "tourism_category":category,
           "governorate":region, "locality":None,
           "coordinates":{"latitude":site["lat"], "longitude":site["lon"],
                          "precision":"site_reference", "source_url":url+"#P625"},
           "description":{"en":f"{site['name']} is a {kind} in {region} Governorate, Jordan.",
                          "ar":f"{site['name_ar']}، موقع في محافظة {arabic_regions[region]} بالأردن."},
           "source_url":url, "source_ids":[q],
           "curated_discovery_tier":"famous" if q in famous_sites else "local",
           "google_maps_review_status":reviews[f"wikidata-{q}"],
           "google_maps_search_url":maps_url(site["name"],region)}
    curated.append(row)
assert len({r["id"] for r in curated}) == len(curated)
audit_path = ROOT / "assets/data/tourathi_location_audit.json"
if not audit_path.exists():
    raise FileNotFoundError("Build the location audit before publishing destinations.")
if audit_path.exists():
    audit = read("assets/data/tourathi_location_audit.json")["places"]
    eligible = []
    for row in curated:
        location = audit.get(row["id"], {})
        url = location.get("google_maps_url")
        # Publish only specific listings; keep unresolved records in the audit.
        if (row["id"] in {"amman-iraq-al-amir", "mafraq-dayr-al-kahf"}
                or location.get("status") != "matched" or not isinstance(url, str)
                or not url.startswith("https://www.google.com/maps/place/")
                or not re.search(r"!(?:1s|16s|19s)", url)):
            continue
        eligible.append(row)
        row["location_verification_status"] = location["status"]
        row["google_maps_url"] = location["google_maps_url"]
        row.pop("google_maps_search_url", None)
        row["governorate"] = location["governorate"]
        if location["google_maps_url"]:
            row["coordinates"] = {
                "latitude": location["latitude"], "longitude": location["longitude"],
                "precision": location["point_kind"], "source_url": location["source_url"],
            }
        else:
            row["coordinates"] = {}
        if row["id"] == "maan-wadi-rum":
            row["name_en"] = "Wadi Rum Visitor Centre"
            row["name_ar"] = "مركز زوار وادي رم"
        if row["id"] == "madaba-mosaic-map":
            row["name_en"] = "Madaba Mosaic Map (St George’s Church)"
            row["name_ar"] = "خريطة مادبا الفسيفسائية (كنيسة القديس جورج)"
        if row["id"] == "maan-petra":
            row["locality"] = "Wadi Musa"
    curated = eligible
write("assets/data/tourathi_curated_destinations.json", {"record_count":len(curated),"places":curated})
print("Curated", len(curated), "destinations")
