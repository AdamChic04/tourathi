"""Publish the locally reviewed coordinates while retaining the original reserve."""
import argparse
import collections
import copy
import json
import pathlib
import shutil
from urllib.parse import urlparse

parser = argparse.ArgumentParser()
parser.add_argument("project", type=pathlib.Path)
parser.add_argument("review", type=pathlib.Path)
args = parser.parse_args()
root = args.project.resolve()
folder = root / "research" / "destination_reviewed_local"
backup = folder / "original"
backup.mkdir(parents=True, exist_ok=True)
assets = [
    "assets/data/jordan_osm_open_directory.json",
    "assets/data/tourathi_curated_destinations.json",
    "assets/data/tourathi_location_audit.json",
    "lib/data/repositories/location_audit_repository.dart",
]
for relative in assets:
    dest = backup / relative
    if not dest.exists():
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(root / relative, dest)

def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))

def write(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

review_path = folder / "reviewed_coordinates.json"
if args.review.resolve() != review_path.resolve():
    shutil.copy2(args.review, review_path)
review = read(review_path)
archive = read(root / "research/destination_reserve_2026-12-18/unresolved_destinations.json")
reserve = {row["id"]: row for row in archive["places"]}
directory, catalog, audit = [read(backup / path) for path in assets[:3]]
existing = {row["id"] for row in catalog["places"]}
assert len(existing) == 55 and len(review) == 71
assert len({row["id"] for row in review}) == 71
assert not existing.intersection(row["id"] for row in review)

for item in review:
    ident = item["id"]
    row = copy.deepcopy(reserve[ident])
    lat, lon = item["latitude"], item["longitude"]
    assert 29 <= lat <= 34 and 34 <= lon <= 40
    def normalize_region(value):
        return value.replace("’", "'").replace("Tafilah", "Tafileh")
    assert normalize_region(item["point_governorate"]) == normalize_region(item["declared_governorate"])
    maps_url = item["maps_coordinate_url"]
    assert urlparse(maps_url).hostname == "www.google.com"
    precision = ("plus_code_area_center" if item["method"] == "plus_code_recovered"
                 else "user_supplied_point")
    row["coordinates"] = {
        "latitude": lat, "longitude": lon, "precision": precision,
        "source_url": maps_url, "source_type": "user_review",
        "input": item["user_input"],
    }
    row["google_maps_url"] = maps_url
    row["curated_discovery_tier"] = (
        "famous" if row.get("discovery_context") == "famous" else "local"
    )
    row["location_verification_status"] = "user_supplied"
    row["google_maps_review_status"] = "user_supplied"
    row.setdefault("data_quality", {}).setdefault("notes", []).append(
        "Coordinates supplied during owner review. Exact Google Maps listing identity has not been independently confirmed."
    )
    if not row.get("source_url"):
        row["source_url"] = maps_url
    catalog["places"].append(row)
    directory["places"].append(copy.deepcopy(row))
    audit["places"][ident] = {
        "name": row["name_en"], "declared_governorate": row["governorate"],
        "status": "user_supplied", "governorate": row["governorate"],
        "candidate_governorate": item["point_governorate"],
        "latitude": lat, "longitude": lon, "point_kind": precision,
        "source_url": maps_url, "google_maps_url": maps_url,
        "evidence_type": item["method"], "user_input": item["user_input"],
    }
    if "reference_source" in item:
        audit["places"][ident]["reference_source"] = item["reference_source"]

catalog["record_count"] = directory["record_count"] = len(catalog["places"])
directory["existing_project_catalog_count"] = len(catalog["places"])
directory["coverage_statement"] = (
    "126 local destinations. 55 have matched listing evidence and 71 use owner-reviewed coordinates. "
    "Other original records remain in the local reserve."
)
coverage = {}
for row in directory["places"]:
    region = coverage.setdefault(row["governorate"], {"records": 0, "categories": {}})
    region["records"] += 1
    category = row.get("tourism_category", "other")
    region["categories"][category] = region["categories"].get(category, 0) + 1
directory["coverage_by_governorate"] = dict(sorted(coverage.items()))
directory["coverage"]["governorates_with_records"] = sorted(coverage)
directory["coverage"]["coverage_statement"] = directory["coverage_statement"]
for relative, data in zip(assets[:3], (directory, catalog, audit)):
    write(root / relative, data)

images = collections.Counter()
for row in catalog["places"]:
    path = root / (row.get("image_asset") or "")
    kind = ("missing_asset" if not path.is_file() else
            "documentary_photo" if row.get("image_is_documentary_photo") is True else
            "illustration_or_unclassified")
    images[kind] += 1
print("Published:", len(catalog["places"]), "Image classification:", dict(images))
