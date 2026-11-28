CURRENT AUDIT NOTICE (2026-11-24): The app now loads the conservative 25-record subset. The historical 4,268-record directory below is preserved in audit-2026-11-24/original.json; 4,243 candidates remain in review.json. See audit-2026-11-24/AUDIT_REPORT.txt for current counts, evidence and limitations.

# Jordan tourist directory: scope, source and limitations

## Output

`jordan_osm_open_directory.json` is a filtered OpenStreetMap-derived directory bundled at `assets/data/jordan_osm_open_directory.json` for the app. The 2026-11-20 build contains **4,268 deduplicated records** across all 12 governorates: 1,676 food venues, 1,015 attractions and heritage places, 1,482 activities, and 95 cultural or craft experiences. The counts are inferred from mapped tags; they do not mean that each place is currently open or suitable for every visitor.

Three records whose names explicitly identified a residential neighborhood were excluded. There are no remaining rows tagged as neighborhoods or suburbs. Existing locally bundled, attributed photos and additional open-licensed photos were connected only to matching POIs. Ten AI-generated illustrative images are also attached and clearly marked as non-documentary: **43 of 4,268 records** currently have an image. The other records keep the app's existing no-photo fallback until a suitable, redistributable photo or clearly labeled illustration is available; regional or category photos are not presented as images of a specific place.

| Governorate | Records | 300 target status |
|---|---:|---|
| Ajloun | 77 | 223 below |
| Amman | 1,321 | Met |
| Aqaba | 542 | Met |
| Balqa | 165 | 135 below |
| Irbid | 622 | Met |
| Jerash | 134 | 166 below |
| Karak | 191 | 109 below |
| Ma'an | 401 | Met |
| Madaba | 180 | 120 below |
| Mafraq | 291 | 9 below |
| Tafileh | 124 | 176 below |
| Zarqa | 220 | 80 below |

Every governorate has records, but only four meet the previously requested target of 300. The dataset was not padded with unrelated businesses or public services to meet the target.

## Scope and exclusions

The builder in `scripts/build_osm_jordan_directory.py` retains named map objects matching a tourism-relevant tag allow-list:

- **Food venues:** restaurants, cafes, fast food, food courts, ice cream, bakeries, confectionery and mapped specialty food shops.
- **Attractions and heritage:** tourism attractions, museums, viewpoints, galleries, zoos, aquariums, theme/water parks, artworks, archaeological sites, ruins, castles, monuments, memorials, tombs, gates and related historic features.
- **Activities and experiences:** parks, nature reserves, gardens, beaches/coastal recreation, camping/picnic places, selected sports and recreation facilities, markets, theatres, cinemas, arts/events venues and mapped craft/art/antique venues.

It excludes standalone settlements, residential neighborhoods, accommodation, generic worship buildings, fuel stations, pharmacies, schools, offices, and other everyday services. Neighborhood labels are filtered in English and Arabic even when another selected OSM tag also matches. A tag is only a candidate classification, so a mapped park or sports facility may still need human review before being presented as a recommended tourist activity.

## Sources and method

- **OpenStreetMap / Geofabrik Jordan extract:** source extract and mapped-object details checked on 2026-11-20. Each row preserves an OSM object ID and direct source URL.
- **geoBoundaries ADM1, Jordan:** administrative polygons checked on 2026-11-20 and used only to assign coordinates to the 12 governorates. Boundary geometry is not included in the output.
- The builder selects named OSM objects matching the explicit allow-list. It normalizes tag categories and maps them to `restaurant`, `activity`, `experience`, or `place` record types.
- Nodes use mapped coordinates. Ways use the mean of their mapped vertices as an approximate display point and for governorate assignment. Relations are not included.
- Near-identical node/way duplicates with the same normalized name and type within 20 metres are merged; separate nearby branches remain separate.
- Only data present in OSM is carried through. Names, opening hours, fees, contacts, access and facilities may be missing or outdated. The dataset does not invent descriptions, recommendations, ratings, prices, popularity labels or photos.

## Data dictionary

- `id`: OSM-derived stable identifier.
- `name_en`, `name_ar`: language-specific names when mapped; otherwise `null`.
- `image_asset`: local image path when a verified licensed photo or a generated illustration is assigned; otherwise absent. `image_attribution_file` points to the per-image license or generation manifest. AI-generated artwork is marked with `image_kind: ai_generated_illustrative` and `image_is_documentary_photo: false`.
- `name_native`: original OSM `name` value.
- `record_type`: inferred type: `place`, `restaurant`, `activity`, or `experience`.
- `categories`: selected OSM tag categories; cuisine and sport tags are retained when present.
- `governorate`, `locality`, `address`: boundary-assigned governorate and mapped locality/address details.
- `coordinates`: map point, precision description, and check date; way points are approximate.
- `description`, `visitor_activities`, `opening_hours`, `prices`, `fee_note`, `visit_duration_minutes`, `accessibility`, `facilities`, `contact`, `operator`, `booking_url`: mapped or source-backed values only; `null` means unavailable in the source, not that the detail does not exist.
- `source_url`, `osm_object`, `source_ids`, `source_tags`: object-level provenance and original selected tags.
- `data_quality`: community-map verification caveat.
- `license`: per-record ODbL notice.

## App integration and rebuild

The app loads `assets/data/jordan_osm_open_directory.json` from `lib/data/mock/jordan_place_seed.dart` and keeps the source record in each `Place.sourceData` map. `Place.imageUrl` uses `image_asset` where present, so existing Explore and detail image widgets render the assigned local image. Each mapped image has a corresponding `.source.json` manifest in `assets/images/places/`. AI-generated scenes are interpretations, not documentary photos or verified depictions of the exact site. Unmatched places retain the existing no-photo fallback; no unrelated image is substituted. The existing app category mapping is preserved; food and cultural discovery also recognizes mapped food, craft, market and cultural venue records.

Install `osmium` with `python -m pip install osmium`, then run `python scripts/build_osm_jordan_directory.py` from the project root with internet access. The script writes the same JSON to the docs and asset locations, and caches the public map extract and boundary source in the operating system's temporary directory.

## Licensing and limitations

The OpenStreetMap-derived database is under the **Open Database License 1.0 (ODbL-1.0)**. Attribute “© OpenStreetMap contributors” and link to the [OSM copyright page](https://www.openstreetmap.org/copyright). Redistribution of the database or a substantial derivative must follow ODbL attribution and share-alike requirements. geoBoundaries source and license metadata are included in the JSON source registry. Keeping this file separate avoids silently relicensing the independently sourced curated dataset.

This is a community-mapped candidate directory, not an exhaustive, individually verified travel guide. The build checks source structure and location assignment, not whether a listing is open, safe, accessible, bookable, or worth a visit. Confirm current details with the venue before relying on them. The dataset preserves source facts, but does not itself constitute a complete set of researched recommendations.

References: [Geofabrik Jordan extract](https://download.geofabrik.de/asia/jordan/), [OpenStreetMap attribution and license](https://www.openstreetmap.org/copyright), [OSM Foundation attribution guidelines](https://osmfoundation.org/wiki/Licence/Attribution_Guidelines), [geoBoundaries](https://www.geoboundaries.org/).
