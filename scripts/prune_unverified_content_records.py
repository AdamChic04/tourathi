import json
from datetime import date
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATA_PATHS = [
    ROOT / "assets/data/jordan_osm_open_directory.json",
    ROOT / "docs/research/jordan_discovery_dataset.json",
    ROOT / "docs/research/audit-2026-11-24/cleaned.json",
]
REVIEW_PATH = ROOT / "docs/research/audit-2026-11-24/media-content-manual-review.json"

REASONS = {
    "amman-jabal-luweibdeh": "A broad arts district rather than a specific venue; the project requires visitor places to be named attractions, activities, or food venues.",
    "balqa-wadi-shuaib": "A broad valley label without a specific trail or visitor site. The separately verified Prophet Shu'ayb Shrine is now a named record.",
    "jerash-souf": "A broad forest/locality label without a specific verified visitor site. Source-backed Al Ma'wa and Al-Safsafeh Trail records now identify visitor destinations in the area.",
    "jerash-sakib": "A village label without a specific verified venue or activity. A source-backed Al-Safsafeh Dibeen Trail record identifies a visitor experience in the area.",
    "ajloun-rason": "A village label rather than a specific attraction. Source-backed Rasoun Tourist Camp and existing Rasoun trail records identify visitor experiences.",
    "tafilah-qadisiyah": "A broad highlands/locality label without a specific verified visitor route or attraction.",
    "listing-climbing-in-rum": "Possible duplicate of the more specific Climbing Rum with Salameh record; the operator and distinct route could not be confirmed.",
    "listing-henna-fantasia": "Source listings conflict about the venue/location; a visitor-ready place record cannot be confirmed.",
    "listing-green-saloon-sweets": "Conflicting branch/locality information prevents identifying which venue this record represents.",
    "listing-chef-sherqawy-restaurant": "Conflicting address details prevent confirming the restaurant's location in Aqaba.",
    "listing-dana-restaurant-and-rest-house": "The listing identity is ambiguous and may refer to a different Dana/RSCN guesthouse; exact venue not confirmed.",
    "listing-kamal-restaurant": "The name is non-unique and the specific Tafilah venue could not be identified reliably.",
    "listing-pella-rest-house": "The cited source reports a temporary closure and no current reopening status was verified.",
    "listing-oak-gardens-restaurant": "The specific venue identity and locality could not be confirmed from a reliable current source.",
}

loaded = [json.loads(path.read_text(encoding="utf-8")) for path in DATA_PATHS]
base_ids = {record["id"] for record in loaded[0]["places"]}
if any({record["id"] for record in data["places"]} != base_ids for data in loaded[1:]):
    raise SystemExit("Dataset mirrors have different record IDs; refusing to prune.")
missing = set(REASONS) - base_ids
if missing:
    raise SystemExit(f"Expected review IDs are missing: {sorted(missing)}")

prior_review = json.loads(REVIEW_PATH.read_text(encoding="utf-8")) if REVIEW_PATH.exists() else {"removed_on": str(date.today()), "records": []}
prior_by_id = {item["id"]: item for item in prior_review.get("records", [])}
for record in loaded[0]["places"]:
    if record["id"] in REASONS:
        prior_by_id[record["id"]] = {
            "id": record["id"],
            "name_en": record.get("name_en"),
            "name_ar": record.get("name_ar"),
            "governorate": record.get("governorate"),
            "reason": REASONS[record["id"]],
            "record": record,
        }

for data in loaded:
    data["places"] = [record for record in data["places"] if record["id"] not in REASONS]
    data["record_count"] = len(data["places"])
    data["existing_project_catalog_count"] = sum(
        "tourathi_seed" in record.get("source_ids", []) for record in data["places"]
    )
    data["additional_source_linked_records"] = data["record_count"] - data["existing_project_catalog_count"]
    data["coverage"]["governorates_with_records"] = sorted(
        {record.get("governorate") for record in data["places"] if record.get("governorate")}
    )
    data["coverage"]["categories"] = sorted(
        {record.get("tourism_category") for record in data["places"] if record.get("tourism_category")}
    )

for path, data in zip(DATA_PATHS, loaded):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

prior_review["records"] = sorted(prior_by_id.values(), key=lambda item: item["id"])
REVIEW_PATH.write_text(json.dumps(prior_review, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"Moved {len(REASONS)} broad or unresolved records to {REVIEW_PATH.name}; active dataset has {loaded[0]['record_count']} records.")
