# TouRathi GP1 implementation and release review

The original GP1 report, including section 2.3, the actor descriptions and the design chapter, was reviewed against the local Flutter and Supabase project. The app uses Supabase for authentication, database and storage. Firebase and Firestore are not configured in this project.

The project is **not yet ready for production launch**. The checklist records implementation evidence and outstanding verification. A local test run cannot establish live service behavior.

## Changes made

- Saved itineraries now use account-specific storage. The old shared storage key remains on the device for recovery. Its contents are not assigned automatically because ownership cannot be established.
- Marketplace loading now handles an expired or missing session.
- The AI Worker limits the actual streamed request body and uses the Cloudflare client address for rate limiting.
- The web release script accepts the AI endpoint from the environment.
- Android release signing accepts production keystore settings from environment variables. Without them, a distribution signing key must be supplied before release.
- Added a test for local session isolation.
- Added Arabic and English story narration using the device speech engine. Device voice availability needs testing.

## Experience and booking improvements

- Activities now opens the published organizer catalog from both the main tab and the route. The experience browser uses a responsive landscape header, destination and date badges, clear booking actions, and a request history view.
- Tickets opens the travel wallet with real booking records from both the main tab and the route. Catalog and wallet tabs load on first use.
- Home includes Travel Updates, which shows the current status of the signed in user's bookings and orders.
- These screens require a signed in Supabase account and published organizer records. They do not collect payments or deliver push notifications.

## Connected database review

The TouRathi project was reachable. Its public tables include organizer events, bookings, marketplace products and orders. Row security is enabled on the listed tables. The advisor reported disabled leaked password protection, 11 unindexed foreign keys, 17 policies with repeated auth evaluation, and 9 tables with multiple permissive policies.

A local migration adds indexes for the 11 flagged foreign keys. It has not been applied to the connected database. Review the policy advisories with permission tests before changing policies. Enable leaked password protection in the authentication settings if available for the project plan.

Security guidance: https://supabase.com/docs/guides/auth/password-security#password-strength-and-leaked-password-protection

## Requirements checklist

Statuses reflect local code evidence. Partial and missing items require acceptance testing before completion.

| Functional requirement | Status | Evidence or remaining work |
|---|---:|---|
| Registration and login | Partial / unverified | Supabase authentication code and migrations exist. Production email links and session flows need live verification. |
| Search tourist attractions | Implemented locally | Search and filtering implemented in Explore and map. |
| Personalized AI plans | Partial / unverified | Local planner works; remote AI requires configuration and can fall back silently to local generation. |
| Interactive map | Implemented locally | Map pins, GIS layers and route display implemented and locally tested. |
| AR historical reconstruction | Missing | Camera-based AR and 3D reconstruction are explicitly unconfigured. |
| Book events and activities | Partial / unverified | Demo tickets exist alongside Supabase organizer booking workflows. Live end-to-end fulfillment remains unverified. |
| Favorites | Implemented locally | Local favorites are persisted with an account-specific key. |
| Trip history and saved plans | Partial / unverified | Plans now use separate local keys per account. Cloud synchronization remains open. |
| Share travel posts | Partial / unverified | Community interfaces and backend calls exist; multi-user deployment and moderation need verification. |
| Recommendations and notifications | Partial / unverified | Recommendations exist. Notification preference is stored locally; push delivery was not demonstrated. |
| AI storytelling and voice narration | Partial / unverified | Time Traveler now offers a bilingual story card, curated offline stories, optional Worker-generated narratives based on 14 catalog entries, and device speech playback. Worker deployment, live model output and device voices need verification. |
| Admin user management | Partial / unverified | Admin screens and database migrations exist; deployed role enforcement needs verification. |
| Admin attractions and events | Partial / unverified | Content and organizer controls exist; deployed permissions and end-to-end changes need testing. |
| Admin marketplace and services | Partial / unverified | Management workflows exist; customer demo checkout is not connected to fulfillment. |
| Admin monitoring | Partial / unverified | Dashboard exists; operational monitoring and production metrics need validation. |
| Automatic AI recommendations | Partial / unverified | Local recommendations and optional worker exist; live AI configuration is unverified. |
| Emergency assistance | Partial / unverified | Safety screen and location services exist; contact accuracy and live emergency integrations need validation. |

| Nonfunctional requirement | Status | Evidence or remaining work |
|---|---:|---|
| Performance | Partial / unverified | No representative device benchmarks. |
| Security and privacy | Partial / unverified | RLS migrations exist; live authorization and cross-account isolation require testing. |
| Scalability | Missing | No load-test evidence found. |
| Reliability | Partial / unverified | Local fallbacks exist; remote failure and availability testing is incomplete. |
| Usability | Partial / unverified | Bilingual themed screens exist; no acceptance usability study found. |
| Android and iOS | Partial / unverified | Flutter targets exist. See build results below; no physical-device iOS test performed. |
| Real-time sync and notifications | Partial / unverified | Some chat polling and backend reads exist; push notifications unverified. |
| Responsive layouts | Partial / unverified | Layouts and widget tests exist; broad device coverage is unverified. |
| External API integration | Partial / unverified | Supabase, routing and optional AI integrations exist; deployment configuration needs verification. |
| Maintainability | Partial / unverified | Tests and CI exist; documentation is stale and integration coverage is limited. |


## Remaining launch blockers

- Camera based AR requires tracked 3D reconstructions, platform integration and testing on supported devices. The current screen is a visual preview.
- Narration uses the device speech engine and needs device verification. The historical story Worker endpoint needs deployment and live validation. Push notifications remain open.
- Verify booking and fulfillment against real services. Payment processing remains unconnected. Legacy demo screens remain in the source tree; the Activities and Tickets tabs now use the Supabase workflows.
- Configure the Supabase project, apply all required migrations and standalone setup scripts, and test role permissions with separate accounts.
- Configure the AI Worker origin allowlist and endpoint, then test the deployed Worker. The Worker changes have not been deployed or verified at the edge.
- Test authentication email links, private storage, journal synchronization and recovery against staging.
- Provide production signing credentials and validate store distribution. iOS builds and physical devices remain untested.
- Run accessibility, load, performance and failure testing. Confirm production routing provider capacity and map attribution.

## Maps

The 126 destination coordinates were preserved. Local map tests cover markers and link construction. Actual Google Maps navigation and real world location accuracy require device and site checks.

## Modified files from the first release review

- android/app/build.gradle.kts
- android/app/src/main/AndroidManifest.xml
- android/settings.gradle.kts
- lib/features/ai_planner/saved_plans_store.dart
- lib/features/portals/marketplace_workspace.dart
- lib/features/time_traveler/time_traveler_screen.dart
- pubspec.lock
- pubspec.yaml
- scripts/vercel-build.sh
- test/saved_plan_titles_test.dart
- workers/ai-planner/src/index.ts
- lib/features/time_traveler/story_narration.dart
- docs/GP1_RELEASE_REVIEW.md

## Additional files in this iteration

- lib/core/router/app_router.dart
- lib/features/home/home_screen.dart
- lib/features/portals/organizer_discovery_screen.dart
- lib/features/portals/booking_services.dart
- lib/features/shell/main_shell.dart
- lib/features/travel_updates/travel_updates_screen.dart
- supabase/migrations/20261222160000_add_foreign_key_indexes.sql
- docs/GP1_RELEASE_REVIEW.md

## Verification

- Flutter tests passed, 64 total after the experience and travel update changes.
- Android release APK built successfully. Signature verification failed because no production keystore was configured. The APK is unsigned and cannot be distributed as a signed release.
- Flutter web release build succeeded.
- Flutter analysis reported 43 informational findings and returned a nonzero exit code. No errors or warnings were reported.
- Device speech, live authentication, bookings, routing, database permissions and Worker deployment still need end to end verification.
- Android build emitted Kotlin compatibility and Java source version warnings.

## Release configuration

Set TOURATHI_KEYSTORE_PATH, TOURATHI_KEYSTORE_PASSWORD, TOURATHI_KEY_ALIAS and TOURATHI_KEY_PASSWORD in the build environment to sign Android releases. Keep the keystore and passwords outside version control. Set AI_PLANNER_API_URL for the web build and configure the Worker origin allowlist for the deployed site. Native builds can pass the endpoint using the AI_PLANNER_API_URL Dart define.
