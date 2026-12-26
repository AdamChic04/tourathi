# Restaurant image review

> Superseded on 27 December 2026: all AI illustrations were replaced with licensed photographs. Venues without a free photo show a dish, a craft, the activity or the area, and the app labels them so. See `assets/images/places/ATTRIBUTION.md`.

The [per-record audit](restaurant-image-audit.json) covers all 41 food-category records in the live TouRathi `places` table. Of these, 34 are dining venues or culinary experiences and seven are area or other food experiences. All 31 restaurant records in the local source directory are represented in the curated catalogue. The live `food_meals` table contained zero records at review time. The app uses Supabase and bundled assets; no Firebase integration was found in the Flutter project.

## Results

The 34 dining records each already had a distinct AI illustration. All 41 bundled images decoded successfully and were reviewed as thumbnails. The seven other records use attributed photographs of their respective areas or activities. Image dimensions and hashes are recorded in the audit. These checks establish file integrity and visual suitability for illustration, and do not establish that generated interiors, food, or people depict the actual businesses.

Searches used English and Arabic names with location terms, including official sites, dining directories, tourism sites and social sources. Search leads are recorded per venue. Public visibility alone did not establish permission to redistribute the photographs found. No new third-party photographs were added. The existing illustrations were retained, with no new AI images generated.

## Changes

The app now identifies bundled `-ai.webp` illustrations when places are loaded from Supabase, and retains the database row in the place model. A regression test covers this path. The live database and image files remain unchanged.

## Remaining verification

Authenticity of the 34 illustrated venues and their current menus remains unverified. Confirm individual branches and obtain reusable photo rights before replacing illustrations with documentary photographs. Search leads in the audit are research pointers and carry no reuse permission. Existing photograph licenses and source links are in the corresponding `assets/images/places/*.source.json` manifests.
