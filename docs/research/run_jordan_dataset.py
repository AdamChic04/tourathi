from __future__ import annotations

import json
import sys
from pathlib import Path

DATA_FILE = Path(__file__).with_name("jordan_osm_open_directory.json")


def load_records() -> tuple[dict, list[dict]]:
    if not DATA_FILE.exists():
        raise FileNotFoundError(f"Could not find {DATA_FILE.name}. Keep the JSON dataset beside this Python file.")
    data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    records = data.get("places", [])
    if not isinstance(records, list):
        raise ValueError("Dataset format error: expected a 'places' list.")
    return data, records


def display_name(record: dict) -> str:
    return record.get("name_en") or record.get("name_native") or record.get("name_ar") or "Unnamed"


def show_summary(data: dict, records: list[dict]) -> None:
    print("\nJordan tourism, food and activity directory")
    print(f"Dataset date: {data.get('generated_on', 'not specified')}")
    print(f"Records loaded: {len(records):,}\n")
    print("Records by governorate:")
    for gov, info in sorted(data.get("coverage_by_governorate", {}).items()):
        print(f"  {gov}: {info.get('records', 0):,}")


def print_results(results: list[dict], limit: int = 50) -> None:
    if not results:
        print("No matching records found.")
        return
    print(f"\nShowing {min(len(results), limit)} of {len(results)} matching records:")
    for record in results[:limit]:
        locality = record.get("locality") or "area not listed"
        print(f"  {record.get('id', '?')} | {display_name(record)} | {record.get('record_type', 'uncategorized')} | {locality}")
    if len(results) > limit:
        print(f"  ... {len(results) - limit} more. Refine your search to narrow the results.")


def main() -> int:
    try:
        data, records = load_records()
    except (OSError, json.JSONDecodeError, ValueError) as error:
        print(f"Dataset error: {error}", file=sys.stderr)
        return 1
    show_summary(data, records)
    print("\nCommands: search <words> | governorate <name> | show <record-id> | help | quit")
    while True:
        try:
            command = input("\n> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nBye.")
            return 0
        if not command:
            continue
        action, _, argument = command.partition(" ")
        action, argument = action.casefold(), argument.strip()
        if action in {"q", "quit", "exit"}:
            return 0
        if action == "help":
            print("search <words>       Search names, areas, types and categories")
            print("governorate <name>   List records in one governorate")
            print("show <record-id>    Display all fields for a record")
            print("quit                 Exit")
        elif action == "search" and argument:
            query = argument.casefold()
            matches = []
            for record in records:
                categories = record.get("categories") or []
                searchable = " ".join([
                    str(record.get("name_en") or ""), str(record.get("name_ar") or ""),
                    str(record.get("name_native") or ""), str(record.get("governorate") or ""),
                    str(record.get("locality") or ""), str(record.get("record_type") or ""),
                    " ".join(str(value) for value in categories),
                ]).casefold()
                if query in searchable:
                    matches.append(record)
            print_results(matches)
        elif action == "governorate" and argument:
            matches = [r for r in records if (r.get("governorate") or "").casefold() == argument.casefold()]
            print_results(matches)
        elif action == "show" and argument:
            record = next((r for r in records if str(r.get("id")) == argument), None)
            print(json.dumps(record, ensure_ascii=False, indent=2) if record else f"No record with ID {argument!r}.")
        else:
            print("Unrecognized command. Type 'help' for examples.")


if __name__ == "__main__":
    raise SystemExit(main())
