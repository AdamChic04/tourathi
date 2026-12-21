"""Keep the supported 55 active and archive the remaining 268 locally.

Run from scripts/ using Python 3. --restore-all restores the pre-change files.
"""
import argparse
import copy
import hashlib
import json
import shutil
from collections import Counter, defaultdict
from pathlib import Path

root = Path(__file__).resolve().parents[1]
assets = root / "assets/data"
reserve = root / "research/destination_reserve_2026-12-18"
backup = reserve / "before_activation"
names = ("jordan_osm_open_directory.json", "tourathi_curated_destinations.json",
         "tourathi_location_audit.json")
parser = argparse.ArgumentParser()
parser.add_argument("--restore-all", action="store_true")
parser.add_argument("--check", action="store_true")
args = parser.parse_args()
def read(p):
    return json.loads(p.read_text(encoding="utf-8-sig"))
def write(p, value):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
if args.check:
    directory, catalog, audit = (read(assets/n) for n in names)
    archived = read(reserve/"unresolved_destinations.json")
    active_ids = {p["id"] for p in directory["places"]}
    archive_ids = {p["id"] for p in archived["places"]}
    assert len(active_ids) == directory["record_count"] == 55
    assert len(archive_ids) == archived["record_count"] == 268
    assert not active_ids & archive_ids
    assert {p["id"] for p in catalog["places"]} == active_ids
    assert set(audit["places"]) == active_ids
    assert all(a["status"] == "matched" and a.get("google_maps_url")
               and a.get("latitude") is not None and a.get("longitude") is not None
               for a in audit["places"].values())
    print("PASS: 55 active, 268 archived, disjoint IDs and matching catalog/audits.")
    raise SystemExit()
if args.restore_all:
    if not all((backup/n).is_file() for n in names):
        raise SystemExit("Activation backup is incomplete.")
    for n in names:
        shutil.copy2(backup/n, assets/n)
    print("Restored the three pre-activation asset files.")
    raise SystemExit()

ledger = read(root/"research/destination_verification_2026-12-18/verification_record.json")
supported = {r["original_id"] for r in ledger if r["status"] in ("VERIFIED", "CORRECTED")}
unresolved = {r["original_id"]:r for r in ledger if r["status"] == "UNRESOLVED"}
if len(supported) != 55 or len(unresolved) != 268:
    raise SystemExit("Unexpected verification counts; no files changed.")
if backup.exists():
    # Always derive from the original activation snapshot on repeat runs.
    if not all((backup/n).is_file() for n in names):
        raise SystemExit("Incomplete activation backup.")
else:
    directory = read(assets/names[0])
    if {p["id"] for p in directory["places"]} != supported | set(unresolved):
        raise SystemExit("Active directory does not match the reviewed 323 IDs.")
    backup.mkdir(parents=True)
    for n in names:
        shutil.copy2(assets/n, backup/n)
    write(backup/"sha256.json", {n:hashlib.sha256((backup/n).read_bytes()).hexdigest() for n in names})

directory, catalog, audit = (read(backup/n) for n in names)
all_places = directory["places"]
if {p["id"] for p in all_places} != supported | set(unresolved):
    raise SystemExit("Backup IDs differ from review; no assets changed.")
archived = [p for p in all_places if p["id"] in unresolved]
outside = [p for p in catalog["places"] if p["id"] not in supported and p["id"] not in unresolved]
write(reserve/"unresolved_destinations.json", {
    "record_count":len(archived), "places":archived,
    "review": [unresolved[p["id"]] for p in archived]})
write(reserve/"previous_catalog_outside_review.json", {"record_count":len(outside), "places":outside})
active = [p for p in all_places if p["id"] in supported]
previous_catalog = {p["id"]:p for p in catalog["places"]}
for p in active:
    a = audit["places"].get(p["id"], {})
    if a.get("status") != "matched" or not a.get("google_maps_url") or a.get("latitude") is None:
        raise SystemExit("Missing supported audit: " + p["id"])
    previous = previous_catalog.get(p["id"], {})
    p["curated_discovery_tier"] = previous.get("curated_discovery_tier") or (
        "famous" if p.get("discovery_context") == "famous" else "local")
    p["google_maps_review_status"] = "supported_by_review"
directory.update(places=active, record_count=len(active), existing_project_catalog_count=len(active),
                 additional_source_linked_records=0,
                 coverage_statement="55 supported destinations. Unresolved records are held in the local reserve.")
govs = sorted({p["governorate"] for p in active if p.get("governorate")})
directory["coverage"]["governorates_with_records"] = govs
directory["coverage"]["coverage_statement"] = directory["coverage_statement"]
by_gov = defaultdict(Counter)
for p in active:
    by_gov[p.get("governorate") or "Unknown"][p.get("tourism_category") or "unknown"] += 1
directory["coverage_by_governorate"] = {
    g:{"records":sum(c.values()), "categories":dict(c)} for g,c in sorted(by_gov.items())}
catalog["places"] = copy.deepcopy(active)
catalog["record_count"] = len(active)
audit["places"] = {p["id"]:audit["places"][p["id"]] for p in active}
for n, value in zip(names, (directory, catalog, audit)):
    write(assets/n, value)
print(f"Active {len(active)}; archived unresolved {len(archived)}; prior catalog outside review {len(outside)}.")
