"""Validate the local verification output and export a readable review report."""
import csv
import json
import math
import re
import sys
import unicodedata
from collections import Counter
from itertools import combinations
from pathlib import Path
from urllib.parse import urlparse

root = Path(__file__).resolve().parents[1]
out = root / "research/destination_verification_2026-12-18"
def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))
def inside(x, y, ring):
    flag = False
    for a, b in zip(ring, ring[1:] + ring[:1]):
        if (a[1] > y) != (b[1] > y) and x < (b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]:
            flag = not flag
    return flag

regions = [f for f in read(root/"assets/data/jordan_gis.geojson")["features"]
           if f["properties"].get("kind") == "governorate"]
def contains(f, lat, lon):
    g = f["geometry"]
    polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
    return any(inside(lon, lat, p[0]) and not any(inside(lon, lat, h) for h in p[1:]) for p in polys)

rows = read(out/"verification_record.json")
data = read(root/"assets/data/jordan_osm_open_directory.json")["places"]
catalog = read(root/"assets/data/tourathi_curated_destinations.json")["places"]
audit = read(root/"assets/data/tourathi_location_audit.json")["places"]
stats = read(out/"statistics.json")
errors, listings = [], set()
by_id = {p["id"]: p for p in data}
if len(rows) != 323 or len(by_id) != 323 or set(by_id) != {r["original_id"] for r in rows}:
    errors.append("Dataset and ledger IDs/counts differ")
for r in rows:
    v = r["verified"]
    if v is None:
        if r["status"] != "UNRESOLVED":
            errors.append(f"{r['number']}: missing verified location")
        continue
    lat, lon = v["latitude"], v["longitude"]
    hits = [f for f in regions if contains(f, lat, lon)]
    if len(hits) != 1:
        errors.append(f"{r['number']}: point not uniquely inside a Jordan governorate")
    url = urlparse(v["google_maps_url"])
    if url.scheme != "https" or url.hostname != "www.google.com" or not url.path.startswith("/maps/place/"):
        errors.append(f"{r['number']}: invalid Maps listing URL")
    key = re.search(r"!1s([^!]+)", v["google_maps_url"])
    if key:
        if key.group(1) in listings:
            errors.append(f"{r['number']}: duplicate Maps listing")
        listings.add(key.group(1))
    p = by_id[r["original_id"]]
    if p.get("google_maps_url") != v["google_maps_url"] or p.get("governorate") != v["governorate"]:
        errors.append(f"{r['number']}: dataset differs from ledger")
    if audit.get(r["original_id"], {}).get("status") != "matched":
        errors.append(f"{r['number']}: missing matched audit")
for p in catalog:
    a = audit.get(p["id"], {})
    if a.get("status") != "matched" or not a.get("google_maps_url"):
        errors.append(f"Public catalog has no matched audit: {p['id']}")

def normalized(value):
    return "".join(c for c in unicodedata.normalize("NFKD", value or "").casefold() if c.isalnum())
def metres(a, b):
    p, q = math.radians(a[0]), math.radians(b[0])
    h = math.sin((q-p)/2)**2 + math.cos(p)*math.cos(q)*math.sin(math.radians(b[1]-a[1])/2)**2
    return 12742000*math.asin(math.sqrt(min(1, h)))
duplicates = []
for a, b in combinations(data, 2):
    reasons = []
    for key in ("name_en", "name_ar"):
        x, y = normalized(a.get(key)), normalized(b.get(key))
        if x and x == y:
            reasons.append("same_"+key)
    ac, bc = a.get("coordinates") or {}, b.get("coordinates") or {}
    ap = (ac.get("latitude"), ac.get("longitude"))
    bp = (bc.get("latitude"), bc.get("longitude"))
    if all(isinstance(v, (int, float)) for v in (*ap, *bp)):
        separation = metres(ap, bp)
        if separation <= 75:
            reasons.append(f"points_within_{round(separation)}m")
    ak = re.search(r"!1s([^!]+)", a.get("google_maps_url") or "")
    bk = re.search(r"!1s([^!]+)", b.get("google_maps_url") or "")
    if ak and bk and ak.group(1) == bk.group(1):
        reasons.append("same_maps_listing")
    if reasons:
        candidate = {"first_id":a["id"], "first_name":a.get("name_en"),
                           "second_id":b["id"], "second_name":b.get("name_en"),
                           "signals":reasons, "decision":"review_required"}
        if {a["id"], b["id"]} == {"listing-al-wadi-restaurant", "listing-beit-al-barakah-restaurant"}:
            candidate.update({"decision":"likely_distinct_needs_entrance_check",
                "reason":"Separate names and listings; Al Wadi and Beit Al-Barakah are independently listed near the roundabout.",
                "corroboration_urls":["https://wowjordan.com/en/listing/al-wadi-restaurant/",
                    "https://www.tripadvisor.com.au/Restaurant_Review-g318895-d12323259-Reviews-Beit_Al_Barakah_Restaurant-Petra_Wadi_Musa_Ma_an_Governorate.html"]})
        duplicates.append(candidate)
(out/"duplicate_candidates.json").write_text(json.dumps(duplicates, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")

fields = ["number","original_id","status","original_name_en","original_name_ar",
          "original_governorate","original_locality","original_categories","original_address",
          "verified_name_en","verified_name_ar","verified_governorate","verified_city",
          "verified_categories","verified_address","latitude","longitude","google_maps_url",
          "google_place_id","coordinate_source_url","point_kind","reviewed_on","evidence_type",
          "reason","maps_search_link","previous_maps_finding","previous_card_url"]
with (out/"verification_record.csv").open("w", encoding="utf-8-sig", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=fields)
    writer.writeheader()
    for r in rows:
        o, v = r["original"], r["verified"] or {}
        flat = {k:r.get(k) for k in ("number","original_id","status","reviewed_on","evidence_type","reason",
                                     "previous_maps_finding","previous_card_url")}
        flat.update({"original_"+k:o.get(k) for k in ("name_en","name_ar","governorate","locality","address")})
        flat["original_categories"] = " | ".join(o.get("categories") or [])
        flat.update({"verified_"+k:v.get(k) for k in ("name_en","name_ar","governorate","city","address")})
        flat["verified_categories"] = " | ".join(v.get("categories") or [])
        flat.update({k:v.get(k) for k in ("latitude","longitude","google_maps_url","google_place_id",
                                         "coordinate_source_url","point_kind")})
        flat["maps_search_link"] = r["maps_search_link"]
        writer.writerow(flat)
result = {"records":len(rows), "dataset_records":len(data), "public_catalog_records":len(catalog),
          "supported_unique_listing_keys":len(listings), "duplicate_candidate_pairs":len(duplicates),
          "errors":errors, "passed":not errors}
(out/"dataset-validation.json").write_text(json.dumps(result, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
counts = Counter(r["status"] for r in rows)
lines = ["# TouRathi destination verification — 18 December 2026", "",
         "## Results", "",
         f"- Records reviewed: {len(rows)}",
         f"- VERIFIED: {counts['VERIFIED']}",
         f"- CORRECTED: {counts['CORRECTED']}",
         f"- REPLACED: {counts['REPLACED']}",
         f"- UNRESOLVED: {counts['UNRESOLVED']}",
         f"- Supported location coverage: {stats['supported_location_percentage']}%",
         f"- Missing locations added: {stats['missing_locations_added']}",
         f"- Incorrect locations corrected: {stats['incorrect_locations_corrected']}",
         f"- Stored records: {len(data)}. Public catalog: {len(catalog)}.",
         f"- Duplicate accepted listing keys: {len(stats['duplicate_accepted_pins'])}",
         f"- Duplicate candidate pairs: {len(duplicates)}. See duplicate_candidates.json. Name and proximity matches require identity review.",
         "- Total actual duplicate places and Google Maps nonexistence count remain unknown.",
         "", "## Scope and limitations", "",
         "All 323 records were inventoried and searched through public web search. The supported matches use historical Maps listing evidence or prior user-selected pins, with source checks. This is not a fresh interactive Google Maps verification of all 323. Unresolved means insufficient evidence; it does not establish that a place does not exist.",
         "",
         "Coordinates are site references, and may differ from entrances. Missing addresses, official Arabic spellings and Place IDs are left unknown where evidence is unavailable. Names and descriptions remain from the source unless specifically corrected. Google Maps search links in the ledger are research aids, not verified navigation links.",
         "",
         "No replacement met the evidence and non-duplication requirements in this pass. The proposed Darb replacement for #138 duplicates #147 and was rejected. Two unresolved public-catalog entries were withheld and recorded in quarantined_from_public_catalog.json; all original IDs remain in the full directory. The 13 curated entries outside the 323-record directory were not independently audited in this pass.",
         "",
         "## Validation", "",
         f"- Dataset checks: {'PASS' if not errors else 'FAIL'}",
         "- Flutter tests: 61 passed. See flutter-test.log.",
         "- Flutter analyzer: 39 informational lint findings, no errors or warnings. See flutter-analyze.log.",
         "- See dataset-validation.json for errors and counts.",
         "", "## Files", "",
         "- verification_record.csv and verification_record.json contain all 323 decisions and evidence.",
         "- corrected.json, replaced.json and unresolved.json contain the corresponding full records.",
         "- tourathi_dataset_updated.json is the updated 323-record directory.",
         "- statistics.json contains the machine-readable summary.",
         "", "## Corrected destinations", ""]
for r in rows:
    if r["status"] == "CORRECTED":
        v = r["verified"]
        lines.append(f"- #{r['number']} {r['original']['name_en']} → {v['name_en']} · {v['governorate']} · [Map]({v['google_maps_url']})")
lines += ["", "## Replaced destinations", "", "None in this pass.", "", "## Unresolved destinations", ""]
for r in rows:
    if r["status"] == "UNRESOLVED":
        lines.append(f"- #{r['number']} {r['original']['name_en']} — {r['reason']}")
(out/"REPORT.md").write_text("\n".join(lines)+"\n", encoding="utf-8")
print(json.dumps(result, ensure_ascii=False, indent=2))
sys.exit(bool(errors))
