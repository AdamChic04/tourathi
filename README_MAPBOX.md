# Mapbox integration

The tourist portal's Map tab, Explore shortcut and saved itinerary maps use flutter_map and the Mapbox Static Tiles and Directions APIs, not the native Mapbox SDK. This allows the same UI on Flutter web and mobile.

1. Create a public token (pk.) in https://account.mapbox.com/access-tokens/. Restrict it appropriately for the deployed platform. Do not commit a secret token or add a secret token to a Flutter client.
2. Run flutter pub get, flutter analyze, flutter test.
3. Run flutter run -d chrome --web-port=5173 --dart-define=MAPBOX_ACCESS_TOKEN=YOUR_PUBLIC_TOKEN
4. For Android use flutter run -d DEVICE_ID --dart-define=MAPBOX_ACCESS_TOKEN=YOUR_PUBLIC_TOKEN.
5. Production builds need the same dart define and applicable Mapbox attribution and token/billing configuration. Browser GPS requires localhost or HTTPS; native GPS is foreground-only, requested on demand.
6. Verify map loading, pin selection, category/search filtering, GPS denial, nearest sorting, driving routes, saved-plan days, offline fallback and dark mode on both a real phone and browser. Verify Mapbox logo/attribution compliance before public launch.

Missing token: directory and coordinate markers remain available, but base tiles and Directions are disabled. No offline base-map download or in-app voice/turn-by-turn navigation is provided. GPS uses a single requested fix; nearby distances are straight-line estimates. Directions previews are estimated driving routes, not live traffic guidance. External navigation opens Google Maps. Missing coordinates are not invented. Source coordinates may represent landmark centers, not verified visitor entrances.

AR is unchanged. Full production certification requires Flutter builds, device QA, and actual Mapbox credentials.
