import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "assets/data/jordan_osm_open_directory.json"
INDEX_PATH = ROOT / "assets/images/places/ATTRIBUTION.md"
data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
rows = []
errors = []


def cell(value):
    return str(value or "").replace("|", "\\|").replace("\n", " ").strip()


for place in data["places"]:
    asset = place.get("image_asset")
    manifest_rel = place.get("image_attribution_file")
    if not asset or not manifest_rel:
        errors.append(f"{place['id']}: missing image or manifest reference")
        continue
    manifest_path = ROOT / manifest_rel
    if not (ROOT / asset).is_file() or not manifest_path.is_file():
        errors.append(f"{place['id']}: missing image or manifest file")
        continue
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    source_url = (
        manifest.get("sourceUrl")
        or manifest.get("source_url")
        or manifest.get("source")
        or manifest.get("url")
        or ""
    )
    if place.get("image_kind") == "ai_generated_illustrative":
        source = manifest.get("source") or "OpenAI built-in image generation"
        creator = manifest.get("creator") or "OpenAI image generation"
        license_text = "AI-generated illustration; see per-image manifest"
        note = manifest.get("notice") or "Illustrative only; not a documentary photo or exact reconstruction."
    else:
        source = f"[{manifest.get('title') or manifest.get('commonsTitle') or 'Source'}]({source_url})" if source_url else "See per-image manifest"
        creator = manifest.get("creator") or manifest.get("author") or manifest.get("credit") or "See per-image manifest"
        license_text = manifest.get("license") or manifest.get("license_name") or "See per-image manifest"
        license_url = manifest.get("licenseUrl") or manifest.get("license_url")
        if license_url and "http" in str(license_url):
            license_text = f"[{license_text}]({license_url})"
        note = manifest.get("matchQuality") or manifest.get("reuse_note") or "Documentary image; see per-image manifest."
    rows.append(
        "| `{}` | `{}` | {} | {} | {} | {} |".format(
            cell(place["id"]),
            cell(Path(asset).name),
            cell(source),
            cell(creator),
            cell(license_text),
            cell(note),
        )
    )

if errors:
    raise SystemExit("\n".join(errors))

content = [
    "# Image attribution",
    "",
    f"This index covers the {len(rows)} active records in `assets/data/jordan_osm_open_directory.json`. Each row links to an image asset and its per-image manifest. AI-generated illustrations are explicitly marked and are not documentary photographs or exact reconstructions.",
    "",
    "| Dataset ID | Asset | Source / manifest | Creator | License / status | Match notes |",
    "|---|---|---|---|---|---|",
    *rows,
    "",
]
INDEX_PATH.write_text("\n".join(content), encoding="utf-8")
print(f"Rebuilt image attribution index with {len(rows)} active record mappings.")
