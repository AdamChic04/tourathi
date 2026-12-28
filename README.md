# TouRathi — Flutter UI milestone

This repository contains **only the TouRathi screens developed so far**, not the unfinished screens supplied by the original demo project.

**Historical AR:** see [docs/ar](docs/ar/README.md).

## Implemented

- Animated centered TouRathi splash / compass symbol, then automatic Home transition.
- Clean Home screen with four automatically sliding destination visuals, search shortcut, destination cards and favorites.
- Redesigned Explore Jordan screen with search, categories, sorting, favorites, and an illustrative (non-live) map overview.
- Simple destination-details screen and working Home / Explore navigation.
- Adventure Rewards with signed-in-user-scoped local points, a QR loyalty card, sample rewards, and completed-trip journaling.
- English and Arabic labels, light / dark theme foundations.

The catalog contains 61 destinations in 12 governorates, with 61 bundled licensed images. Image sources and reuse terms are documented in [image attributions](assets/images/places/ATTRIBUTION.md); some are regional representative images, not exact-site photographs. Place descriptions are prototype text, and ratings are unavailable. Favorites currently last only while the app is running.

## Place catalog and Supabase

The project's 61 owner-supplied destinations are stored in the `public.places` table, with protected read access to authenticated users. Home, Explore and the existing itinerary planner read the same in-memory catalog after it refreshes from Supabase; the matching bundled data and images work as a fallback when offline. Supabase migrations and an idempotent seed SQL file are in `supabase/`.

Real-time map navigation, verified opening hours, prices, coordinates, and public visitor ratings are not supplied by this dataset.

## Destination details (new)

Every one of the 61 destinations now has an English/Arabic editorial overview, a full-bleed photo hero with pinch-to-zoom viewer, visible photo creator/license/source attribution, same-governorate suggestions, and a Google Maps search/directions shortcut.

Hours appear **only** where a source record exists (currently Petra). Published price references show their source and check date; they are not live ticket prices, and some refer to guided activities rather than site entry. No price is invented for unverified locations.

The current photo set has **one image per destination**, not a multi-image gallery. Some photos are representative of the wider region, which the UI labels explicitly. Directions launch Google Maps using a place-name search: the catalog does not have validated coordinates, so users must verify the map result.

The 61 editorial descriptions are marked unverified in Supabase; official visitor details must be confirmed before travel.

## Research-backed visitor facts

Each of the 61 destinations has a record in `public.place_visit_facts`, with nullable, independently source-linked coordinates, published hours, admission fee categories and check dates.

As of 2026-11-11, **10** have published source coordinates (5 site points, 5 UNESCO heritage property reference points), **15** have source-based schedules, and **28** have admission/entrance fee references. All other fields are **unknown, not free / not open**. Some published rates are from older operator sheets or grouped government schedules, and conditions must be checked before traveling.

The app loads researched facts from Supabase after sign-in. The destination page prefers researched details, showing direct source links and check dates. Only destinations with site-point coordinates use coordinates for Google Maps; UNESCO area reference points and all other places use a name search.

See [visitor research notes](RESEARCH_VISIT_FACTS.md) and the SQL migration and repeatable seed in `supabase/`.

## AI itinerary planner — complete catalog eligibility

The existing wizard, saved plans, local itinerary generator, and optional Cloudflare Workers AI integration now consider **every matching destination in the 61-place catalog**, not just places with published admission prices.

- Known per-person admission fees prefer Supabase `place_visit_facts`; the local source-based catalog is the offline fallback. Vehicle admission cannot be treated as a per-person charge.
- Missing prices remain **unknown**, never free. The itinerary presents known-price **subtotals** plus a prominent warning and count of unpriced stops. Such plans cannot claim that the trip fits the user's budget.
- The AI Worker accepts nullable price fields and explicitly warns the model not to invent costs. **Redeploy** the Worker after pulling these updates if you use cloud AI; otherwise the on-device planner remains usable.
- Saved plans retain the IDs of unpriced stops and show the same incomplete-cost warning when reopened.
- Published Supabase hours are preferred for individual itinerary stops; live opening status, actual routes, and travel times still require verification.

See [the AI Planner Worker README](workers/ai-planner/README.md) for deployment details.

## All 61 destinations, images, and locations

**Home** now retains four curated large hero photos but the "All Jordan destinations" list includes all 61 photos and places. Tap **See all 61** to open **Explore**, where the default grid displays every one of the 61 place cards with its bundled photograph. Category, search and saved-only filters narrow the current selection.

The **Locations** view in Explore replaces a broken illustrative map whose outdated IDs never matched the dataset. It groups the full collection by Jordan's 12 governorates with photos and individual **Google Maps** actions. Where a government-published **site point** is available it can be sent to Google Maps; otherwise Maps searches by place and governorate. UNESCO heritage-area reference points are *not* visitor entrance points. Exact location data is not yet verified for all 61 entries, so this is a directory with real map links, not an interactive 61-pin map. Do not claim otherwise.

**Image transparency:** 61 JPEG assets are bundled in `assets/images/places/`, one per destination, with [attribution](assets/images/places/ATTRIBUTION.md). Some photos illustrate a region rather than the exact landmark. A partial Supabase catalog response cannot overwrite the full bundled list.

To update an existing checkout, run `git pull origin main`, `flutter pub get`, and `flutter run -d chrome --web-port=5173`. Save/commit any local changes before pulling. Use a hard refresh (Ctrl+Shift+R) if your browser has cached a previous Flutter web build.

## Rebuild in AR — Temple of Artemis, Jerash

**More → Explore in AR** opens the simulations and the Temple of Artemis viewer. The Jerash destination page also links directly to the temple. The Temple of Artemis viewer uses ARKit on iPhone and ARCore on Android. The Android monument catalogue and camera are available under **At a monument? Use the camera**. See the [AR test report](docs/ar/TEST_REPORT.md) for the scope of the simulations and remaining field checks.

- **At the temple:** the visitor stands at the foot of the front steps and taps the ground. A blue outline of the standing columns appears; they drag and twist it onto the real columns (Raise/Lower fix the height), then tap **Done**. The missing parts appear at full size. It needs no internet or GPS.
- **Anywhere:** a 1:100 tabletop model to pinch, turn and walk around.
- A **Today ↔ Rebuilt** slider, toggles for the never-built colonnade, the sacred courtyard and the "today" outline, tappable labels, and a guide figure that narrates the temple's story in English or Arabic using the phone's own voice.

The model is built in **Blender** and has five layers, one Blender collection each: **standing today**, **built, now lost** (12th column, upper walls, entablature, flat terrace roof, stairs, altar, statue), **planned, never built** (the rest of the 32-column peristyle), the **sacred courtyard** (approximate) and the **guide**. Walls and podium are ashlar blocks with ragged ruined tops; columns have Attic bases, plain drum shafts and Corinthian capitals; stone colour and baked ambient occlusion are stored as vertex colours.

- Rebuild everything: `pip install bpy pillow`, then `python3 scripts/ar/build_artemis_blender.py --render` (about 10 minutes on two CPU cores: geometry, Cycles bake, export, then-and-now renders).
- Edit by hand: open `ar_source/jerash-artemis.blend` in Blender 5.x, keep meshes in the five collections (colour attribute `Col`), save, then `python3 scripts/ar/export_ar_model.py ar_source/jerash-artemis.blend`.
- Facts shared by both scripts (dimensions, labels, narration, sources, assumptions) are in `scripts/ar/artemis_site.py`.

The app reads `assets/ar/jerash-artemis/` (`model.json` with labels, narration, sources and assumptions; `model.bin` with geometry). Both native viewers read the same files, so another site needs a new Blender model, not new native code. See the assumptions in `model.json` before presenting the reconstruction as authoritative; the porch layout should be checked against a published plan.

## Not implemented yet

Organizer/seller/admin portals, AI image/video generator, location-anchored AR, full maps/navigation, marketplace, group chat, bookings, and a server-side rewards/partner fulfillment backend. Authentication and the secure user profile/role tables are connected to Supabase. Adventure Rewards currently stores balances locally per signed-in user on each installation; it does not sync between devices and sample redemptions are not partner-fulfilled.

## Run

Install the Flutter SDK, then from the repository root:

```bash
flutter pub get
flutter run -d chrome
```

The animated splash opens Login for signed-out visitors and Home for signed-in users. See [Authentication setup](README_AUTH.md) for email link configuration.

## Project structure

- `lib/features/splash/`: opening animation
- `lib/features/home/`: Home
- `lib/features/explore/`: Explore Jordan
- `lib/features/place_details/`: destination preview
- `lib/features/rewards/`: Adventure Rewards catalog, models, screen and local repository
- `lib/features/social_journal/`: completed-trip journal used for earning points
- `lib/features/coming_soon/`: honest placeholders
- `lib/core/`: routing, theme and session state
- `lib/data/`: small sample destination model and records

**Milestone:** Flutter UI plus Supabase email/password authentication. There is not yet a role-specific admin or organizer portal. Flutter build and device testing should be performed on the developer's computer.


## Background brand watermark

TouRathi reuses its **existing animated splash compass mark and TouRathi
wordmark** as a static, 9%-opacity watermark across app screens, including
auth, Home, Explore, destination pages, and the itinerary planner. This is
implemented in `lib/core/widgets/tourathi_brand_mark.dart` and applied by
the `MaterialApp.router` builder in `lib/app.dart`.

The watermark is non-interactive (`IgnorePointer`) and ignored by accessibility
semantics (`ExcludeSemantics`), while the splash keeps its original entrance
animation. **It does not require an external logo image or change the brand
mark**. No separate official PNG/SVG logo is stored in this repository.

## Taste of Jordan — Food & Culture page

The **Food** tab is a new functional Flutter screen, also accessible through the
Home shortcut and `/food`. It introduces six well-known dishes enjoyed in
Jordan (Mansaf, Maqluba, Falafel, Knafeh, Zarb, and Galayet Bandora).

Below the dish highlights, visitors can search and filter **seven existing**
`category: food` entries from the 61-place catalog: Downtown Amman markets,
Jabal Al Lweibdeh, Iraq Al Amir women's cooperative, Sakib, Rasoun,
Madaba mosaic workshops, and Disi village/farms. The app displays their existing
bundled photos, Arabic/English names and descriptions, governorate,
session-only favorites, and links to the existing destination detail pages.

These seven entries represent a **mix of markets, neighborhoods, villages,
farms, and craft/community experiences**; they are *not* seven restaurants.
No unverified dining establishments, bookings, menus, prices, or opening
hours are asserted. Cuisine highlights are educational cards, not restaurant
listings. Existing source/attribution notes remain in
`assets/images/places/ATTRIBUTION.md`.

## Guests, community, home cooks and travel tools (28 December 2026)

- **No forced sign-in.** `SignInGate` (`lib/core/auth/sign_in_gate.dart`) lists the pages that need an account. Everything else opens for guests, who read only published data.
- **Community.** One profile, posts, stories with photos, comments, likes, follows, private chats, blocks and reports: `lib/features/social/`. The old Community and Journal feeds are gone; the journal keeps private memories.
- **Home cooks.** Anyone can apply at `/home-cook`; an administrator approves them in Food host approvals. `lib/features/food/home_cooks.dart`.
- **Travel tools.** Jordan Pass, Near me now, offline pack and trips, trail maps, road trip, fair prices, menu guide.
- **Data.** `assets/data/jordan_restaurants.json`, `road_trips.json`, `cash_machines.json`, `trail_maps.json` and `place_access.json` come from OpenStreetMap (ODbL 1.0) through `scripts/build_restaurants.py` and `scripts/build_travel_maps.py`.
- **Database.** Run `supabase/migrations/20261228200000_social_home_cooks_and_accounts.sql` once in the SQL Editor. Until then the new community and cook pages say that they are not switched on yet, and guests see only what comes with the app.
