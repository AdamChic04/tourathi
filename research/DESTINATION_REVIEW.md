# Destination location review

The original 323 records remain in `assets/data/jordan_osm_open_directory.json`. The location audit is in `assets/data/tourathi_location_audit.json`. It records the original governorate, reviewed status, accepted governorate and site reference, source, and direct Maps link. Candidate listings are review-only.

## Current coverage

Of the 323 original records, 44 have a Google listing matched against a sourced site point, and 12 have a separately sourced site or visitor-centre point. Twenty-three need further identity or coordinate review and 244 lack a usable independent site point. The app's existing curated selection also contains 35 additional records, of which 2 are currently navigable. The resulting public catalog contains 58 destinations across 12 governorates. The remaining records are retained for review.

A site reference can be inside a large attraction and may differ from its entrance. Where a specific Google listing could not be matched, a sourced coordinate opens a pin in Maps. Unresolved records are excluded from public navigation and filtering until reviewed. Candidate listing links in the desktop review page can refer to a different business or branch.

Governorates are calculated from the sourced point using the Jordan governorate polygons in `assets/data/jordan_gis.geojson`. Boundary and identity ambiguities remain pending. Petra is in Ma’an Governorate, near Wadi Musa. Qasr Kharana and Umm ar-Rasas were corrected to Amman Governorate.

## Rebuilding

Run `python scripts/build_location_audit.py` followed by `python scripts/build_curated_destinations.py`. The audit uses the checked-in Google Maps listing checks, independent site evidence, and GIS boundaries. Google listing coordinates are used for comparison, while accepted catalog points come from independent sources. The scripts do not require a paid API.

The desktop review page preserves the original record numbers and supports marking and exporting removals. Marking a record does not change the app.
