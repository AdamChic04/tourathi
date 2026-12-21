"""Inventory bundled images without treating illustrations as photographs."""
import csv
import json
import pathlib
import re
import sys
from collections import Counter

root = pathlib.Path(sys.argv[1]).resolve()
catalog = json.loads((root / "assets/data/tourathi_curated_destinations.json").read_text(encoding="utf8"))
credit_text = (root / "lib/data/media/place_photo_credits.dart").read_text(encoding="utf8")
credits = dict(re.findall(r"'([^']+)': PlacePhotoCredit\((.*?)\n    \),", credit_text, re.S))
out = root / "research/destination_reviewed_local/photo_inventory.csv"
counts = Counter()
with out.open("w", encoding="utf-8-sig", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=[
        "id", "name_en", "governorate", "image_status", "image_asset",
        "attribution_file", "source_url", "source_note",
    ])
    writer.writeheader()
    for row in catalog["places"]:
        image = row.get("image_asset") or ""
        attribution = row.get("image_attribution_file") or ""
        manifest = json.loads((root / attribution).read_text(encoding="utf8")) if (root / attribution).is_file() else {}
        credit = credits.get(row["id"], "")
        note = manifest.get("note", "")
        if not note:
            match = re.search(r"note: '([^']*)'", credit)
            note = match.group(1) if match else ""
        if not (root / image).is_file():
            status = "missing image file"
        elif row.get("image_is_documentary_photo") is not True:
            status = "illustration only"
        elif "isRepresentative: true" in credit or re.search(
            r"representative|not a specific|not a second|not found", note, re.I
        ):
            status = "representative photo"
        else:
            status = "photo labeled documentary"
        counts[status] += 1
        writer.writerow({
            "id": row["id"], "name_en": row["name_en"],
            "governorate": row["governorate"], "image_status": status,
            "image_asset": image, "attribution_file": attribution,
            "source_url": manifest.get("sourceUrl", ""), "source_note": note,
        })
print(dict(counts))
