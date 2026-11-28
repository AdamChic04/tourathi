import json
import hashlib
import sys
from pathlib import Path
from urllib.parse import urlparse


ROOT = Path(__file__).resolve().parents[1]
DATA_PATHS = [
    ROOT / "assets/data/jordan_osm_open_directory.json",
    ROOT / "docs/research/jordan_discovery_dataset.json",
    ROOT / "docs/research/audit-2026-11-24/cleaned.json",
]

patch_paths = [Path(arg) if Path(arg).is_absolute() else ROOT / arg for arg in sys.argv[1:]]
if not patch_paths:
    raise SystemExit("Usage: python scripts/add_new_place_records.py <patch.json> [<patch.json> ...]")

records = []
provided_sources = {}
for patch_path in patch_paths:
    patch = json.loads(patch_path.read_text(encoding="utf-8"))
    records.extend(patch.get("new_records", []))
    provided_sources.update(patch.get("source_registry", {}))
if not records:
    raise SystemExit("No new_records found in the supplied patches.")

ids = [record.get("id") for record in records]
if None in ids or len(ids) != len(set(ids)):
    raise SystemExit("Proposed records must have unique, non-empty IDs.")

for record in records:
    for field in ("id", "name_en", "name_ar", "governorate", "description", "categories", "tourism_category"):
        if field not in record:
            raise SystemExit(f"{record.get('id', '<missing id>')} lacks required field {field}.")
    image = record.get("image_asset")
    manifest = record.get("image_attribution_file")
    if not image or not manifest:
        raise SystemExit(f"{record['id']} must have an image and attribution manifest.")
    if not (ROOT / image).is_file() or not (ROOT / manifest).is_file():
        raise SystemExit(f"{record['id']} has a missing image or manifest.")

source_registry = dict(provided_sources)
for record in records:
    urls = record.get("description_source_urls", [])
    if record.get("source_url"):
        urls = list(dict.fromkeys([record["source_url"], *urls]))
    record_source_ids = list(record.get("source_ids", []))
    for url in urls:
        source_id = "source_url_" + hashlib.sha256(url.encode("utf-8")).hexdigest()[:12]
        source_registry.setdefault(
            source_id,
            {
                "publisher": urlparse(url).netloc,
                "url": url,
                "checked_on": "2026-11-24",
                "source_type": "website or tourism source",
                "reuse_note": "Factual details paraphrased from the linked source.",
            },
        )
        record_source_ids.append(source_id)
    record["source_ids"] = list(dict.fromkeys(record_source_ids))

loaded = [json.loads(path.read_text(encoding="utf-8")) for path in DATA_PATHS]
base_ids = {record["id"] for record in loaded[0]["places"]}
collisions = base_ids.intersection(ids)
if collisions:
    raise SystemExit(f"Proposed IDs already exist: {sorted(collisions)}")

for data in loaded:
    existing_ids = {record["id"] for record in data["places"]}
    if existing_ids != base_ids:
        raise SystemExit("Dataset mirrors have different record IDs; refusing to append.")
    for source_id, source in source_registry.items():
        prior = data.setdefault("source_registry", {}).get(source_id)
        if prior and prior != source:
            raise SystemExit(f"Conflicting source registry entry: {source_id}")
        data["source_registry"][source_id] = source
    data["places"].extend(records)
    data["record_count"] = len(data["places"])
    data["additional_source_linked_records"] = data.get("additional_source_linked_records", 0) + len(records)
    data["coverage"]["governorates_with_records"] = sorted(
        {record.get("governorate") for record in data["places"] if record.get("governorate")}
    )

for path, data in zip(DATA_PATHS, loaded):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

print(f"Added {len(records)} source-linked place record(s): {', '.join(ids)}")
