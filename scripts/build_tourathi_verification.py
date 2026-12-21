"""Build the local verification ledger. No network requests or Git operations.

Run from the project root with --backup <snapshot> [--apply].
The snapshot is the immutable input, making repeated runs deterministic.
"""
import argparse
import copy
import csv
import json
import math
import re
from collections import Counter
from datetime import date
from pathlib import Path
from urllib.parse import urlencode, unquote

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument("--backup", required=True, type=Path)
parser.add_argument("--apply", action="store_true")
args = parser.parse_args()
BASE = args.backup.resolve()
OUT = ROOT / "research" / "destination_verification_2026-12-18"
OUT.mkdir(parents=True, exist_ok=True)

def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))

def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

def norm(s):
    return re.sub(r"[^\w]+", "", (s or "").casefold())

def point(url):
    m = re.search(r"!3d(-?[\d.]+)!4d(-?[\d.]+)", url or "")
    return tuple(map(float, m.groups())) if m else None

def distance(a, b):
    x, y = (math.radians(b[i]-a[i]) for i in (0, 1))
    p, q = map(math.radians, (a[0], b[0]))
    return 12742 * math.asin(math.sqrt(min(1, math.sin(x/2)**2 + math.cos(p)*math.cos(q)*math.sin(y/2)**2)))

def inside(x, y, ring):
    flag = False
    for a, b in zip(ring, ring[1:] + ring[:1]):
        if (a[1] > y) != (b[1] > y) and x < (b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]:
            flag = not flag
    return flag

regions = [f for f in read(BASE/"assets/data/jordan_gis.geojson")["features"]
           if f["properties"].get("kind") == "governorate"]

def region(pt):
    if not pt or not (-90 <= pt[0] <= 90 and -180 <= pt[1] <= 180):
        return None
    hits = []
    for f in regions:
        polys = f["geometry"]["coordinates"]
        if f["geometry"]["type"] == "Polygon":
            polys = [polys]
        if any(inside(pt[1], pt[0], p[0]) and not any(inside(pt[1], pt[0], h) for h in p[1:]) for p in polys):
            hits.append(f["properties"]["name"])
    if len(hits) != 1:
        return None
    return {"Ma'an": "Ma’an", "Tafilah": "Tafileh"}.get(hits[0], hits[0])

original = read(BASE/"assets/data/jordan_osm_open_directory.json")
updated = copy.deepcopy(original)
review = read(BASE/"research/google_maps_review_323_2026-12-18.json")
audit = read(BASE/"assets/data/tourathi_location_audit.json")
catalog = read(BASE/"assets/data/tourathi_curated_destinations.json")
decisions = {d["id"]: d for d in read(BASE/"research/activity_review_decisions.json")["decisions"]}
leads = {r["id"]: r for r in read(ROOT/"research/tourathi_public_search_leads.json")}
by_id = {r["id"]: r for r in updated["places"]}
assert len(by_id) == len(review) == 323 and set(by_id) == {r["id"] for r in review}

# Manually screened historical Maps matches. Broad city pins, unnamed tours,
# and candidates with unresolved operator identity are deliberately omitted.
screened = {1,2,3,4,8,11,12,13,14,15,16,18,21,23,24,25,27,31,32,33,34,35,37,38,
            45,46,47,48,50,52,53,145,226,230,250,276,296,299,300,301,302,303,
            309,310,311,313,318}
user_selected = {"listing-bait-shocair", "listing-arabesque", "listing-safi-crafts",
                 "listing-peace-land-workshop"}
special_sources = {
    13: "https://www.wikidata.org/wiki/Q537641#P625",
    33: "https://whc.unesco.org/document/167063",
}
# Historical Maps cards independently matched to open geographic features.
supplemental = {
    10: ((31.83377, 36.82129), "https://www.openstreetmap.org/node/1095589279"),
    17: ((32.5578, 35.84802), "https://www.openstreetmap.org/way/696141881"),
    42: ((30.96773, 35.64224), "https://www.openstreetmap.org/node/1546486304"),
}
ledger = []
verified_ids = set()
for r in sorted(review, key=lambda v: v["number"]):
    ident, number = r["id"], r["number"]
    obj = by_id[ident]
    old = copy.deepcopy(obj)
    previous = audit["places"].get(ident, {})
    decision = decisions.get(ident, {})
    coords = old.get("coordinates") or {}
    old_pt = (coords.get("latitude"), coords.get("longitude"))
    if not all(isinstance(v, (int, float)) for v in old_pt):
        old_pt = None
    status, reason, selected = "UNRESOLVED", "", None
    source, url, addr, pt, gov, kind = None, None, None, None, None, None
    if number in supplemental:
        pt, source = supplemental[number]
        url = r.get("card_url")
        if region(pt) and point(url) and distance(pt, point(url)) < 0.5:
            gov, kind = region(pt), "site_reference"
            selected = "historical_maps_card_with_openstreetmap_match"
        else:
            pt = None
            reason = "Historical card and open geographic feature do not agree."
    elif number in screened:
        url = previous.get("google_maps_url")
        pt = (previous.get("latitude"), previous.get("longitude"))
        source = special_sources.get(number, previous.get("source_url"))
        mp = point(url)
        if (previous.get("status") == "matched" and mp and all(isinstance(v, (int,float)) for v in pt)
            and source and not re.search(r"google\.", source, re.I)
            and url.startswith("https://www.google.com/maps/place/")
            and region(pt) and distance(pt, mp) <= (2.5 if number in {11,24,27,38,45,46,48,50} else 0.8)):
            gov, kind = region(pt), previous.get("point_kind", "site_reference")
            selected = "historical_maps_match_with_independent_point"
        else:
            pt = None
            reason = "Historical listing or independent point failed the location consistency checks."
    elif ident in user_selected or ident == "listing-darb-mosaic-workshop":
        d = decisions.get("listing-mosaic-house-local-handcrafts-center", {}) if ident == "listing-darb-mosaic-workshop" else decision
        pt = (d.get("latitude"), d.get("longitude"))
        if not all(isinstance(v, (int, float)) for v in pt):
            pt = point(d.get("maps_url")) or (None, None)
        url, addr = d.get("maps_url"), d.get("maps_address")
        source = d.get("address_source") or d.get("source_url") or next(iter(old.get("description_source_urls") or []), None)
        if not addr:
            addr = {"listing-bait-shocair": "38 Khirfan Street, Jabal Amman"}.get(ident)
        if all(isinstance(v, (int,float)) for v in pt) and region(pt) and point(url) and source:
            gov, kind = region(pt), "site_reference"
            selected = "prior_user_selected_pin_with_source"
        else:
            pt = None
            reason = "User-selected listing lacks a complete location or source."
    if ident == "listing-mosaic-house-local-handcrafts-center":
        reason = ("Original John Farhat workshop lacks a confirmed unique pin. The earlier Darb "
                  "replacement proposal duplicates existing #147, so it was not applied.")
    if not selected:
        if not reason:
            if decision.get("decision") == "remove_from_activities":
                reason = "Earlier review excluded this from activities; a unique visitor location is unconfirmed."
            elif r["finding"].startswith("Multiple"):
                reason = "Multiple historical Maps candidates; no unique identity and independent point confirmed."
            elif r["finding"].startswith("Navigation"):
                reason = "Historical Maps navigation failed; no confirmed place pin."
            else:
                reason = "No sufficiently supported unique Maps listing and independent point in the reviewed evidence."
        url, addr, pt, gov, kind = None, None, None, None, None
        # Retain original research fields, while explicitly marking them
        # unverified so consumers cannot mistake them for approved locations.
        obj["location_verification_status"] = "unresolved"
    else:
        verified_ids.add(ident)
        correct = bool(old_pt and region(old_pt) and norm(region(old_pt)) == norm(gov)
                       and distance(old_pt, pt) <= 0.25 and norm(old.get("governorate")) == norm(gov))
        status = "VERIFIED" if correct else "CORRECTED"
        reason = ("Existing location agrees with the reviewed listing." if correct else
                  "Added a missing location." if not old_pt else
                  "Corrected the location or governorate using the reviewed site reference.")
        if not correct:
            obj["coordinates"] = {"latitude": pt[0], "longitude": pt[1], "precision": kind,
                                  "source_url": source, "checked_on": date.today().isoformat()}
        else:
            # Preserve the original independently sourced point when it agrees.
            pt = old_pt
        obj["governorate"] = gov
        if addr:
            obj["address"] = addr
        obj["google_maps_url"] = url
        obj["location_verification_status"] = "matched"
        if ident == "listing-darb-mosaic-workshop":
            obj["name_en"] = "Darb Madaba Mosaic Workshop"
            obj["name_ar"] = "ورشة درب مادبا للفسيفساء"
            obj["name_ar_status"] = "provisional_arabic_display_label"
            obj["source_url"] = source
    search = "https://www.google.com/maps/search/?" + urlencode({
        "api": "1", "query": f"{old.get('name_en','')} {old.get('name_ar','')} {old.get('governorate','')} Jordan"})
    place_id = re.search(r"!19s(ChI[A-Za-z0-9_-]+)", url or "")
    current = None if not selected else {
        "name_en": obj.get("name_en"), "name_ar": obj.get("name_ar"), "governorate": gov,
        "city": obj.get("locality"), "address": addr, "categories": obj.get("categories"),
        "tourism_category": obj.get("tourism_category"), "record_type": obj.get("record_type"),
        "description": obj.get("description"), "name_ar_status": obj.get("name_ar_status"),
        "latitude": pt[0], "longitude": pt[1], "google_maps_url": url,
        "google_place_id": place_id.group(1) if place_id else None,
        "coordinate_source_url": source, "point_kind": kind}
    ledger.append({
        "number": number, "original_id": ident, "original": {
            k: old.get(k) for k in ("name_en","name_ar","governorate","locality","address","record_type",
                                      "categories","tourism_category","description","coordinates","google_maps_url")},
        "verified": current, "status": status, "reason": reason, "reviewed_on": date.today().isoformat(),
        "evidence_type": selected, "previous_maps_finding": r["finding"],
        "maps_search_link": search, "previous_maps_candidates": [
            {"name": c.get("name"), "url": c.get("url")} for c in r.get("candidates", [])],
        "previous_card_url": r.get("card_url"), "public_search_leads_unverified": leads.get(ident, {}).get("leads", []),
        "prior_review_decision": decision.get("decision"),
        "missing_location_added": bool(selected and not old_pt),
        "incorrect_location_corrected": bool(selected and old_pt and status == "CORRECTED"),
    })

assert len(ledger) == 323
keys = {}
for row in ledger:
    if row["verified"]:
        u = row["verified"]["google_maps_url"]
        key = re.search(r"!1s([^!]+)", u)
        if key:
            keys.setdefault(key.group(1), []).append(row["number"])
duplicates = [v for v in keys.values() if len(v) > 1]
if duplicates:
    raise ValueError(f"Duplicate accepted Maps listings: {duplicates}")

write(OUT/"verification_record.json", ledger)
write(OUT/"tourathi_dataset_updated.json", updated)
for status in ("CORRECTED", "REPLACED", "UNRESOLVED"):
    write(OUT/(status.lower()+".json"), [r for r in ledger if r["status"] == status])

counts = Counter(r["status"] for r in ledger)
summary = {
    "reviewed_records": len(ledger), "status_counts": dict(counts),
    "original_found_with_supported_location": len(verified_ids),
    "original_not_verified": len(ledger)-len(verified_ids),
    "original_not_found": "unknown; unresolved does not establish nonexistence",
    "already_correct_location": counts["VERIFIED"],
    "missing_locations_added": sum(r["missing_location_added"] for r in ledger),
    "incorrect_locations_corrected": sum(r["incorrect_location_corrected"] for r in ledger),
    "replacement_count": counts["REPLACED"], "duplicate_accepted_pins": duplicates,
    "rejected_duplicate_replacement": {"original_number": 138, "existing_number": 147},
    "final_stored_records": len(updated["places"]),
    "supported_location_percentage": round(100*len(verified_ids)/len(ledger), 2),
    "scope": "Historical Maps evidence and user-selected pins plus public-source searches; not a fresh live Maps verification of every row.",
}
write(OUT/"statistics.json", summary)

if args.apply:
    # Only supported records are propagated. Unresolved records remain in the
    # full directory and are explicitly quarantined from the public curated set.
    ledger_by_id = {r["original_id"]: r for r in ledger}
    quarantined = []
    kept = []
    for row in catalog["places"]:
        ident = row["id"]
        if ident not in ledger_by_id:
            kept.append(row)
        elif ident not in verified_ids:
            quarantined.append({"id": ident, "name": row.get("name_en"),
                                "reason": ledger_by_id[ident]["reason"]})
        else:
            src = by_id[ident]
            rec = ledger_by_id[ident]["verified"]
            for k in ("name_en","name_ar","governorate","locality","address","coordinates","google_maps_url"):
                row[k] = copy.deepcopy(src.get(k))
            row["location_verification_status"] = "matched"
            row.pop("google_maps_search_url", None)
            kept.append(row)
    catalog["places"] = kept
    catalog["record_count"] = len(kept)
    for ident in verified_ids:
        row = ledger_by_id[ident]["verified"]
        prior = audit["places"].get(ident, {})
        audit["places"][ident] = {**prior, "name": row["name_en"], "status": "matched",
            "governorate": row["governorate"], "latitude": row["latitude"], "longitude": row["longitude"],
            "point_kind": row["point_kind"], "source_url": row["coordinate_source_url"],
            "google_maps_url": row["google_maps_url"]}
    for ident, row in ledger_by_id.items():
        if ident in verified_ids:
            continue
        prior = audit["places"].get(ident, {})
        audit["places"][ident] = {**prior, "status": "unresolved",
            "latitude": None, "longitude": None, "point_kind": None,
            "source_url": None, "google_maps_url": None,
            "verification_reason": row["reason"]}
    write(ROOT/"assets/data/jordan_osm_open_directory.json", updated)
    write(ROOT/"assets/data/tourathi_curated_destinations.json", catalog)
    write(ROOT/"assets/data/tourathi_location_audit.json", audit)
    write(OUT/"quarantined_from_public_catalog.json", quarantined)
    summary["public_catalog_count"] = len(kept)
    summary["quarantined_original_public_records"] = len(quarantined)
    write(OUT/"statistics.json", summary)

print(json.dumps(summary, ensure_ascii=False, indent=2))
