# Tourathi project scan, 25 December 2026

Three independent agents read the project: one for the app, one for security and release, one for AR and data. Nothing was changed, nothing was run on a phone, and the live Supabase database was not contacted.

**How sure is each point?**
- **Checked**: found by an agent, then confirmed a second time in the code or data.
- **Agent**: found by one agent and traced to the code, but not confirmed a second time.
- **Suspected**: looks likely, but nobody could prove it here.

## Update, later on 25 December 2026: what has been fixed

The tables below describe the project as it was scanned. Since then, "Fix before a demo" and "AR" have been worked through. Nothing here has been tried on a phone or at a site. Only the journal photo rule has been applied to the live database.

| Item | Now |
|---|---|
| AI-made pictures | Labelled "AI-made picture" on place pages, cards, plans and the map. The community page uses real photos |
| No internet | A tourist whose account was confirmed on that phone before can open the app. Organizer, seller and admin tools still need the server |
| Planner prices | Asks who is travelling: visitors from abroad, day visitors, Jordanians or residents. One type applies to the whole group |
| "Plan a trip" on a place page | The chosen place is always in day 1, or the planner says the budget is too low for it |
| Arabic | Splash, sign-in, sign-up, password and email-check screens, with a language button on sign-in |
| Placeholders | Group planner and travel groups removed from the menu. The passport is now an honest personal tick list. The seller portal says its tools are not available yet. `lib/features/extra_features/` is no longer used but was kept |
| Marking messages | They name the right order, and say so when marks are thrown away |
| "8 big steps" | 3, 5 or 8 normal steps depending on the size of the place, only if safe, watching the ground and away from edges |
| Accuracy shown | "Usually to within X cm", true in 89% of simulated runs (worst monument and distance: 64 of 80). Simulation assumes careful aiming and a correct model |
| Far monuments | A notice with its own directions on the destination page. This also covers the Treasury, 950 m from Petra's map point, which the scan missed |
| Labels | Mar Elias: "Mostly hypothetical above the columns". Temple of Hercules: no longer claims exact places |
| Fine adjustment, camera taken by another app | Both corrected in the code; neither can be tested without a phone |

| Database files | `supabase/rebuild_new_project.sql` builds the whole database for a new project. Three tables made by hand in the live project were copied from their live definitions, and the files were compared with the live project on 25 December 2026 (they match; see `supabase/README.md`). Tested in a temporary local PostgreSQL, not on Supabase |
| Journal photos | Wider than the scan said: anyone could open a private photo by writing a shared entry with its address. The rule is fixed in `supabase/migrations/20261225180000_journal_photo_privacy.sql`, which was run on the live project on 25 December 2026 and checked there. The app also gives a photo a new, unguessable address when its entry is made private, and deletes the old one. This does not reach photos that were made private before this version, or copies somebody already saved |

Tests now: 132 Flutter and 41 Android tests pass, and 52 database checks. New ones: `test/scan_fixes_test.dart`, `test/journal_photo_privacy_test.dart`, `tools/database/local_test.py`.

**Still open:** the other points under "Security and database", everything under "Other app problems", "Destination data" and "Before Google Play", and the outdated `README.md`.

## Summary

Tourathi is a real, working app, not a mock-up. It suits a graduation demo once the first few fixes below are done. It is not ready for Google Play.

| Area | State |
|---|---|
| Flutter tests | 102 of 102 pass |
| Analyzer | 0 errors, 0 warnings, 42 style notes |
| Critical security problems | None found |
| Leaked secret keys | None found |
| Destinations | 126 in 12 governorates |
| AR | 26 reconstructions at 23 destinations at the time of the scan, 41 at 27 since that evening; never tested on a phone or on site |

## Fix before a demo

| # | Problem | Effect | Where | Sure? |
|---|---|---|---|---|
| 1 | 71 of 126 destination pictures are AI-made and not labelled: all 31 restaurants, 17 experiences, 15 activities, the event and 7 places | Visitors take invented pictures for real photos | `lib/features/place_details/place_details_screen.dart:147, 1001` | Checked |
| 2 | The app does not open without internet, even for a signed-in user | Saved plans, places and Emergency can't be reached; only Retry and Sign out show | `lib/features/portals/role_portal.dart:29-69` | Checked |
| 3 | The planner treats everyone as a foreign visitor | Jordanians get prices that are too high | `lib/features/ai_planner/ai_planner_screen.dart:237` | Checked |
| 4 | "Plan a trip" on a place page opens an empty planner | The chosen place is lost | `place_details_screen.dart:644` | Checked |
| 5 | The splash, sign-in, sign-up and password screens are English only | Arabic users meet English first | `lib/features/auth/`, `lib/features/splash/` | Checked |
| 6 | Some features are placeholders: the seller portal, group planner (always the same Petra, Wadi Rum and Dead Sea plan), travel groups (invented member numbers) and passport (tap to collect) | Looks unfinished if someone tries them. The group planner, groups and passport do carry a small demo note | `role_portal.dart:104`, `lib/features/extra_features/feature_screens.dart` | Checked |

## AR

| Problem | Effect | Where | Sure? |
|---|---|---|---|
| After a failed marking, the app says "go left to right", which is the wrong order at 9 monuments: Umm Qais, Mount Nebo, Mukawir, Pella, Wadi Rum, Jabal Haroun, Mar Elias, Darat al Funun, Umm ar-Rasas | A visitor who obeys fails again | `MonumentArActivity.kt:336` | Checked |
| Some failed markings restart at step 1 with no explanation | Confusing | `ArScene.kt:367` | Checked |
| "Walk about 8 big steps to one side" is shown everywhere | Unsafe or impossible at Mukawir (hill edge, cistern) and in the small courts at Karak and Shobak | `MonumentArActivity.kt:352-354` | Text checked; site effect from agent |
| The accuracy shown is too hopeful. Example: Great Temple says about 12 cm, but 9 in 10 simulated tries were within 44 cm | False confidence | `MonumentArActivity.kt:367-378` | Agent (simulated) |
| AR sites far from the app's map pin: Khirbet et-Tannur 10.0 km, Wadi Rum temple 7.1 km, Khirbet edh-Dharih 3.2 km, Umm Qais church 1.0 km. The destination page doesn't mention it | Visitors may go to the wrong spot | `assets/ar/catalog.json` | Checked |
| Mar Elias is labelled "Hypothetical colours", but everything above its columns is a guess | Understates the guesswork | `lib/features/ar/ar_widgets.dart:125` | Checked |
| Temple of Hercules text says the missing parts stand "on the exact places of the real ones" | A claim nobody has checked on site | `assets/ar/catalog.json` | Checked |
| Fine adjustment may be applied twice after automatic recognition | Reconstruction could shift | `ArScene.kt:222, 388` | Suspected |
| Possible crash after another app takes the camera | AR could close | `MonumentArActivity.kt:450` | Suspected |

## Security and database

No way was found for a tourist to become an organizer or admin. Every table created in the project has access rules, and the only key in the code is Supabase's public one.

| Level | Problem | Where | Sure? |
|---|---|---|---|
| High | The project files can't rebuild the database: `content_reports` and `user_saved_places` are used but never created, and one migration needs a function kept outside the migrations | `supabase/` | Checked |
| Medium | A journal photo may stay visible after it is made private, if someone saved its address while it was shared | `20261119_create_travel_journal.sql:69-73` | Rule checked, not tried live |
| Medium | Organizers can change the price or date after people have booked, and the booking keeps no copy | `organizer_portal_setup.sql:15-32` | Checked |
| Medium | If the online AI planner is switched on, it needs no login and sends accessibility and diet details to Cloudflare without a notice. It appears to be off | `workers/ai-planner/` | Agent |
| Medium | Maps and routes use free public servers not meant for a published app | `lib/features/map/` | Agent |
| Low | An organizer whose listing was restricted can post it again as a new one | `20261217113152_tourathi_admin_control_center.sql:45` | Checked |

## Other app problems

| Problem | Sure? |
|---|---|
| A journal entry deleted offline comes back at the next sync, and a shared one stays public. The app does say the cloud deletion failed | Checked |
| Journal hearts always start empty, so tapping one can remove your own like | Checked |
| Organizer announcements are never shown to tourists | Checked |
| Reports about wrong place details are saved, but no screen shows them to an admin | Checked |
| The Notifications switch in the account screen does nothing | Checked |
| "New plan" throws away an unsaved plan without asking | Agent |
| The planner never asks for date, start city, mobility or diet, although the code supports them | Agent |
| Wallet bookings leave out the date and place | Agent |
| Group chat shows everyone else as "Traveler" | Agent |
| Several forms reject Arabic digits | Agent |

**Tests:** none cover sign-in, roles, organizer, admin, bookings, marketplace, rewards or chat.
**Code:** two files are around 2,000 lines, and some old screens are no longer used.

## Destination data

- No duplicate names, no missing descriptions or pictures, and every point is inside its stated governorate.
- 107 of 126 have no opening hours and 96 have no price.
- 71 coordinates came from the owner's list and were not matched to a Google Maps entry.
- `amman-qasr-al-abd` and `amman-iraq-al-amir` are 3 m apart and describe the same palace (agent).

## Before Google Play

| Item | State |
|---|---|
| Account deletion | Missing |
| Privacy policy | Missing |
| Report, block and remove for stories, journals and chats | Missing (only meals can be reported) |
| Release signing key | Missing; the release file can't be installed as it is |
| Own app icon | Missing; still Flutter's default |
| Background location form for Google | Needed, or remove the arrival alerts |
| Credits in the app for three photos | Missing (they are in `ATTRIBUTION.md`) |
| Download size | 166 MB for modern phones; large |

## Corrections to earlier documents

- `README.md` still says 61 destinations and lists AR, portals and bookings as not built.
- `docs/ar/COMPLETION_REPORT.md` says "marks lie on real stone". The test only shows that marks touch parts of the model that are labelled as real. It proves nothing about the site.
- `docs/ar/COMPLETION_REPORT.md` says every monument was tested opening "from its destination". The test opens them from the AR screen, not from the destination page.
- `docs/ar/COMPLETION_REPORT.md` mentions only the two Wadi Hasa sites as far from their pin. Wadi Rum and Umm Qais are too.
- `docs/ar/MONUMENTS.md` prints "None°" for the Treasury, and its longest viewing distances are too generous for marking (agent, simulated).

## What is good

- Access rules are enforced in the database, not only in the app.
- Meal bookings are well protected: the server sets prices and checks capacity.
- The AR is real tracking and recognition code, not a fake, and the models separate found, inferred and guessed parts.
- All 26 models open correctly and have English and Arabic text.
- Loading, error and retry states are consistent.

## Not checked

- Anything on a phone: AR tracking, speed, crashes, alerts, layout.
- Whether the live database matches the project files, and the Supabase dashboard settings.
- Historical accuracy, current prices and opening hours, and the quality of the Arabic.
- Known weaknesses in the libraries the app uses.

## Suggested order

1. Label the AI pictures.
2. Let the app open offline.
3. Fix the planner: visitor type, and the chosen place.
4. Correct the AR marking messages, the walking advice, the distances and the two labels.
5. Translate the sign-in screens, and hide the unfinished features.
6. Save the full database structure in the project and fix the journal photo rule.
7. Do the home test on an ARCore phone.
8. Only then work through the Google Play list.
