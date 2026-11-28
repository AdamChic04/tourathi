# Jordan discovery dataset data dictionary

The import file is `jordan_discovery_dataset.json`. It contains the existing TouRathi catalog of 61 places plus 261 additional source-linked records (322 total): 66 places, 104 restaurants/food venues, 45 activities, 105 experiences and 2 events. It covers all 12 governorates, with at least 3 restaurant/food-venue listings per governorate. It is broad but non-exhaustive, and is not wired into Flutter screens or the Supabase schema.

A separate `jordan_osm_open_directory.json` contains OpenStreetMap-derived map listings. It is **not merged** into the curated file because it has ODbL share-alike terms. See [OSM_OPEN_DIRECTORY_METHOD.md](OSM_OPEN_DIRECTORY_METHOD.md) for its schema, source, license, coverage and the 300-per-governorate progress table.

## Top-level fields

| Field | Meaning |
|---|---|
| `dataset_id` | Stable dataset identifier. |
| `schema_version` | Semantic schema version. |
| `generated_on` | Date the research package was compiled (ISO `YYYY-MM-DD`). |
| `country`, `currency`, `language_codes` | Dataset context; JOD is used for Jordanian dinar. |
| `record_count` | Number of records in `places`. |
| `existing_project_catalog_count` | Count of inherited records retained from the project. |
| `additional_source_linked_records` | Records added during the research passes. |
| `coverage` | Declared governorate coverage and broad category coverage. |
| `critical_data_rule` | Null/verification policy intended for AI and import consumers. |
| `source_registry` | Source ID to publisher, URL, checked date and reuse note. |
| `source_type` | Normalized kind of source, such as government tourism portal, official event calendar, operator, association or destination portal. |
| `places` | Importable place and experience records. |

## Place record fields

| Field | Meaning |
|---|---|
| `id` | Stable unique record key. |
| `name_en`, `name_ar` | Place name. Arabic names are null where no Arabic spelling was verified in the source addition. |
| `record_type` | `place`, `restaurant`, `experience`, `activity`, or `event`. |
| `categories` | One or more normalized category tags. |
| `discovery_context` | Context inherited from the project or a label for a newly researched record. |
| `prominence` | Qualitative discovery label and rationale. `well_known` is source-contextual and not a measured ranking; `lesser_known_candidate` means a local/community experience surfaced outside headline attractions; `not_assessed` means sources did not support a careful label. |
| `governorate`, `locality`, `address` | Administrative and location information. Unknown exact localities/addresses stay null. |
| `coordinates` | `{latitude, longitude, precision, source_ids, checked_on}` or null. Precision distinguishes site points from broader reference points. |
| `description` | English/Arabic summary plus a `content_status`. Existing summaries are explicitly unverified; new summaries are concise paraphrases of cited sources. |
| `visitor_activities` | Sourced activities or null if no activity list was verified. |
| `opening_hours` | Published hours as text with source IDs and check date, or null. Seasonal/ambiguous caveats remain in the source text. |
| `prices` | Array of price records with currency, audience categories, unit, conditions, source IDs, checked date and live-quote flag; null means no sourced fee. |
| `visit_duration_minutes`, `visit_duration_text` | Sourced duration when given; otherwise null. |
| `accessibility`, `facilities`, `contact`, `booking_url` | Sourced visitor details. Unverified information remains null. |
| `event_details` | For event records: recurrence, usual period, confirmed/unknown next dates, venue, organizer, booking URL and date variability. Not applicable records are null. |
| `data_quality` | Overall source status and user-facing caution notes. |
| `source_ids` | Source registry references related to the record. Field-specific sources also appear on coordinates, hours and price items. |

## Null and trust rules

- `null` means unknown or not independently verified. It does **not** mean zero cost, free entry, open, closed, inaccessible, unavailable, or no facilities.
- Keep each source's `checked_on` date. A checked date means the page was reviewed, not that the business/site guaranteed its details for that date.
- The inherited 61-place names, categories and governorates come from the project owner's catalog. Their descriptions are existing draft editorial summaries and are marked `existing_editorial_summary_unverified`.
- New descriptions use concise paraphrase. Do not present marketing superlatives as objective facts.
- `source_linked_candidate` means the cited page supports discovery of the business/experience, but the visitor must still confirm branch, service, schedule or availability when the record says so.
- Prices and hours are not real-time quotes. AI output should show the recorded source and date or state that the current detail is unknown.

# Research method and limitations

## Method

1. Inspected the existing Tourathi 61-place catalog, editorial guide file, and source-attributed visitor-facts seed. The 61 owner-supplied place records were preserved without replacement.
2. Carried across only coordinates, schedules and admission references already tied to explicit source URLs in the project's visitor-facts seed. Their original check dates are preserved.
3. Added 261 records across food venues, culinary/rural experiences, hikes, crafts, community activities and events. Sources include Jordan Tourism Board, Royal Jordanian, the Jordan Restaurant Association, Travel Jordanian, local destination portals, Petra's regional authority, public business/review directories, and Jordan's official events calendar.
4. Used the national Travel Jordanian experiences directory to identify public community, activity, food and craft listings across governorates. Where it supplied only a name, area and category, the dataset keeps only those details and leaves descriptions and operations unknown.
5. Expanded food-venue coverage using Visit Jerash's Where to Eat directory, Visit Karak restaurant listings, Visit Aqaba's public food guide, a Ministry of Tourism restaurant register, and public local directories/review-platform listings for Zarqa, Mafraq, Tafilah, Irbid, Madaba, Ajloun and Petra/Wadi Musa. Directory records do not imply current operation.
6. Added three public social links when a discovery source linked an operator page. Social posts, photos, captions, review text and follower counts were not copied; the links are leads, not proof of a currently active or controlled account.
7. Deduplicated by normalized record ID/name and kept separately bookable experiences distinct from the larger destination they occur within (for example, Ajloun trails vs. Ajloun Forest Reserve).
8. Used short, original summaries where sources supported them. No third-party descriptions, photos, menus or reviews were reproduced.
9. Recorded the review date as **2026-11-20**. Visitor facts inherited from the project research remain dated **2026-11-11** where indicated.

## Source coverage

- **Jordan Tourism Board / Department of Antiquities eTickets:** archaeological site schedules, admission references, place descriptions, official destination pages, reserve information, local-food and community tourism listings, and some trails.
- **Royal Jordanian:** Amman restaurant discovery listings with selected phone numbers and neighborhood/address details.
- **Jordan Restaurant Association:** current association listing fields for Jalad Hills Restaurant in As-Salt.
- **Business or destination listings:** Beit Sitti's own cook-and-dine page; As-Salt Story's Gherbal Restaurant page; Travel Jordanian's Jordan Heritage Kitchen experience listing.
- **National experience directory:** Travel Jordanian category/profile pages for culinary, rural, craft and community listings. A category listing verifies that an item was listed, not that a service remains open; entries with only a directory citation are marked as leads requiring organizer confirmation.
- **Local and public discovery sources:** JoAlive (including a linked Hand by Hand Heritage public page), Visit Jerash, Visit Karak, Visit Aqaba and the Ministry of Tourism restaurant register. The Aqaba guide/register may contain older business details; confirm with each venue.
- **Public business and review directories:** Paijes, EatOutMap, Cybo and Tripadvisor listings were used to discover locally named food venues. Ratings, review text, photographs and popularity statistics were not imported. Treat directory details as leads and confirm with the business.
- **Online platforms and social:** public listings were used for discovery, but platform ratings/reviews and popularity rankings were not copied. A social URL appears only when a source directory linked a public operator account; verify it before using it as current contact information.
- **Events:** Jordan Tourism Board's Jerash destination page and official calendar, and Petra Development and Tourism Region Authority's Petra by Night page. Jerash Festival's usual season is not treated as a confirmed upcoming date; Petra by Night schedule/price reflect the official page reviewed on the check date and can change.
- **Project sources:** the owner-supplied 61-place catalog and existing source-attributed visitor-facts seed.

## Limitations and next steps

- This is a broad, non-exhaustive discovery dataset, not a complete gazetteer or live events calendar. It contains 104 restaurant/food-venue records, 45 activities, 105 experiences and 2 events; detail and verification quality vary by governorate.
- Many additions are directory-only discovery leads. Exact address, service, current operating status, dates, contact and price must be checked with the organizer before navigation or booking. The 322-record count does not mean every listing is active or every field verified.
- Event coverage is selective. This release includes a recurring festival with no next-edition dates verified and a recurring Petra event with an official schedule reviewed on the check date. It does not claim to be a complete annual calendar.
- Arabic spellings are null for supplemental records when an Arabic name was not verified from a source (253 records in this release). Do not generate an official Arabic name from transliteration without review.
- Prominence is a qualitative discovery aid, not a ranking by visitor counts or business popularity. Existing catalog records are `not_assessed` unless better evidence was available.
- Many exact street addresses, coordinates, hours, prices, visit duration, accessibility, facilities and event organizer details are intentionally blank. Ask operators or use authoritative location-specific pages before filling these fields.
- Some source pages are directory or destination pages whose publication date is not stated. The access/check date is recorded, and older sources are called out in record notes.
- Visitor schedules and prices can change. The inherited visitor facts are not live and some carry caveats about source discrepancies, grouped fees or site-reference coordinates.
- The existing 61 short English and Arabic descriptions have not been independently fact-checked in this task. They remain available to the app but are labeled unverified and must not be treated as factual AI grounding.
- Accessibility data is sparse. Null accessibility must never be interpreted as accessible or inaccessible.

## Licensing and reuse

The dataset stores factual metadata and brief independently written summaries with source links; it does not include third-party photos or bulk copied prose. Source URLs and publisher names are attribution aids, not a grant of rights. Respect each publisher's copyright, trademarks, database terms and API terms before distributing source text, logos, or media. The bundled Tourathi image assets remain governed by `assets/images/places/ATTRIBUTION.md` and its respective source/license terms.

## Safe AI usage

- Retrieve records by category, region and visitor intent using normalized IDs/tags.
- Use only fields with explicit source metadata as verified operational facts.
- Treat a missing field as unknown. Do not invent hours, fees, accessibility, coordinates, availability or address details.
- Present a source/check date for operational claims and encourage confirming near-term changes with the operator.
- Do not turn an editorial summary into a historical/archaeological claim unless separately source-verified.
