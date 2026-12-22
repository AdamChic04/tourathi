"""Sync the Worker’s historical notes from Time Traveler. Use --check in CI."""
import ast
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "lib/features/time_traveler/time_traveler_screen.dart"
TARGET = ROOT / "workers/ai-planner/src/story_catalog.json"
NARRATIVES = ROOT / "assets/data/story_narratives.json"
FIELDS = ("id", "name", "nameAr", "period", "periodAr", "story", "storyAr",
          "detail", "detailAr", "historyUrl")


def build_catalog():
    source = SOURCE.read_text(encoding="utf-8")
    narratives = json.loads(NARRATIVES.read_text(encoding="utf-8"))
    blocks = re.findall(r"_TimeSite\((.*?)\n  \),", source, re.S)
    if not blocks:
        raise ValueError("No Time Traveler sites found")
    catalog = {}
    for block in blocks:
        item = {}
        for field in FIELDS:
            match = re.search(
                r"\b" + field + r''':\s*("(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*')''',
                block, re.S,
            )
            if not match:
                raise ValueError(f"Missing {field} in {block[:60]}")
            item[field] = ast.literal_eval(match.group(1))
        if item["id"] in catalog:
            raise ValueError(f"Duplicate site ID: {item['id']}")
        extended = narratives.get(item["id"])
        if not extended or any(not isinstance(extended.get(lang), list) or
                               not extended[lang] or
                               not all(isinstance(p, str) and p.strip() for p in extended[lang])
                               for lang in ("en", "ar")):
            raise ValueError(f"Missing or invalid narrative: {item['id']}")
        item["extended"] = extended
        catalog[item["id"]] = item
    if set(narratives) != set(catalog):
        raise ValueError("Narrative IDs do not match Time Traveler sites")
    return json.dumps(catalog, ensure_ascii=False, indent=2) + "\n"


if __name__ == "__main__":
    result = build_catalog()
    if "--check" in sys.argv:
        if not TARGET.exists() or TARGET.read_text(encoding="utf-8") != result:
            sys.exit("Story catalog is out of date. Run this script without --check.")
        print("Story catalog is current.")
    else:
        TARGET.write_text(result, encoding="utf-8")
