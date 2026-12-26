# TouRathi application quality audit

## Scope and evidence

Project root is the existing Flutter repository. Android Studio was opened with Chrome selected and Run launched the Flutter web app. Chrome displayed the sign-in screen. The running session did not reach an authenticated portal during this audit. No live database mutations were made. Credentials are excluded from this report.

The source review covered the route map, role gate, tourist shell and home, sign-in, Discover, admin workspace and organizer workspace. Other feature routes were inventoried and their available automated tests were run. A complete manual click-through of every authenticated page and action remains outstanding.

## Changes

- Android explicitly applies the Kotlin Android Gradle plugin, fixing the unresolved compiler options in the debug build.
- The application frame now allows desktop and tablet layouts up to 1440 pixels. Previously it constrained every screen to 480 pixels.
- Sign-in uses a Petra image and brand panel on wide screens, with the existing form retained at smaller widths.
- Tourist navigation uses a persistent sidebar on wide screens and the existing bottom navigation on smaller screens. The wallet label now matches the destination.
- Organizer navigation uses the shared responsive workspace shell, with a sidebar on wide screens and a drawer on smaller screens. It retains the existing event, booking, account and marketplace actions.
- Organizer performance and tool grids adapt to narrow widths. Event empty states exclude marketplace events, and absent announcements no longer display as text.
- Discover view controls wrap on narrow screens. An automated 320-pixel check exposed a horizontal overflow before this change.
- The event date picker bounds its initial date to the supported date range. Profile sign-out checks the relevant context after the asynchronous operation.

## Portal and feature coverage

| Area | Source review | Automated or live evidence |
| --- | --- | --- |
| Sign-in, sign-up, password recovery and verification | Authentication screens and router inspected | Sign-in form rendering and empty-field validation tested at 360, 768, 1024 and 1440 pixels. Live login, logout and recovery still require account interaction. |
| Tourist home and navigation | Home, shell, menu and route destinations inspected | Navigation and Discover switch tested at 320, 768, 1024 and 1440 pixels. Existing shell back-navigation and home-link tests run. |
| Discover, places and maps | Discover controls, filters, place and map routes inventoried | Existing catalog, filtering, map coordinate and destination tests run. Live external map launch remains unverified. |
| Planner and saved plans | Planner and saved-plan routes inventoried | Existing wizard, itinerary, saved-plan and geographic safety tests run. Live persistence and AI services remain unverified. |
| Journal, rewards, passport and safety | Routes and menu entries inventoried | Journal privacy, sync and editing tests run. Live account-specific flows remain unverified. |
| Food, marketplace and activities | Routes and organizer discovery and workspace entry points inventoried | Existing food and workshop tests run. Live orders, reservations and payment-related behavior remain unverified. |
| AR and Time Traveler | Routes and AR entry points inventoried | Existing AR simulation, model asset and time-traveler tests run. Real-device camera tracking and location alignment remain unverified. |
| Community, chats and updates | Routes and menu entries inventoried | No live messaging, posting or notification delivery was verified. |
| Organizer | Home, events, bookings, account, marketplace, food host, insights and attendance entry points reviewed | Shared responsive frame tested at 360, 768, 1024 and 1440 pixels. Live organizer role, publishing, booking decisions and check-in remain unverified. |
| Admin | Overview, accounts, destinations, operations, reports and audit log reviewed | Shared frame and navigation tested at 360, 768, 1024 and 1440 pixels. Live administrative actions and backend permissions remain unverified. |
| Role access and backend | Router, role resolution and Supabase calls inspected | Client role checks are present. Server policies, role enforcement and deployed database configuration require independent live verification. |

## Remaining work

- Sign in with authorized test accounts for each role, including an organizer. Explore every page and inspect browser console output.
- Exercise create, update and moderation workflows only in a test environment with disposable records and appropriate authorization.
- Verify live database reads, row-level security, notification delivery, AI integrations and external links. Check role denial with separate test accounts.
- Review rendered screens at desktop, tablet and mobile sizes in Chrome. Test keyboard navigation and screen-reader behavior.
- Test native AR on a compatible physical phone at the relevant sites. Browser and widget tests cannot establish outdoor tracking accuracy.
- No before-and-after browser screenshots were saved because the available session was at sign-in and credentials must remain private.

## Files changed

- android/.gitignore
- android/app/build.gradle.kts
- lib/app.dart
- lib/core/widgets/workspace_frame.dart
- lib/features/auth/auth_screen.dart
- lib/features/account/account_screen.dart
- lib/features/explore/explore_screen.dart
- lib/features/home/home_screen.dart
- lib/features/portals/admin_portal.dart
- lib/features/portals/organizer_portal.dart
- lib/features/shell/main_shell.dart
- test/admin_workspace_frame_test.dart
- test/app_frame_test.dart
- test/auth_responsive_test.dart
- test/tourist_responsive_navigation_test.dart

## Verification results

- Flutter tests passed, 166 tests.
- Flutter analysis completed with no errors or warnings when informational findings were nonfatal. It reported 54 informational lint findings.
- The Android debug APK built successfully after the Kotlin plugin fix. The native Gradle test task passed all 61 tests across five suites. Gradle reported Java 8 source and target deprecation warnings and Gradle 10 compatibility warnings.
- The JavaScript web release build passed. An earlier WebAssembly dry run reported incompatibilities in the flutter_tts web dependency.
- The computer-use skill disallows automating user authentication dialogs. A user must complete sign-in in Chrome before interactive account testing can continue.

## Live Supabase read-only checks

The connected TouRathi project reported ACTIVE_HEALTHY. All 28 public tables reported RLS enabled. The live policy definitions for account roles, organizer events and organizer bookings were inspected. These checks establish that policies exist, and do not replace role-by-role authorization tests.

The project checks reported one security warning for disabled leaked-password protection, 17 RLS initialization-plan performance findings and 9 multiple-permissive-policy performance findings. Review the [password protection guidance](https://supabase.com/docs/guides/auth/password-security#password-strength-and-leaked-password-protection) and [RLS function guidance](https://supabase.com/docs/guides/database/postgres/row-level-security#call-functions-with-select). No live settings, policies or records were changed.
