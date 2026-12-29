# Automatic, world-locked historical AR — prototype

**Visitor experience:** open a supported site, point the camera toward the real monument, then walk on permitted paths. No tapping pillars, dragging, rotation or scale calibration. Until a sufficiently supported pose is established the camera remains unobstructed. If confidence drops, the model disappears and the camera searches again. A scan-again button is optional, not an alignment procedure. Past/Today/Compare remain available after alignment.

## Changes
- Reuse the current native ARCore 6DoF tracking, metric GLB meshes, SIFT/PnP recognition, two-agreeing-pose initial lock, anchor fusion and drift correction. No new game engine dependency.
- The visitor scene no longer runs the manual sighting loop or exposes manual adjustment, marking or site-teaching controls.
- A render gate requires camera tracking, a world pose, automatic confirmation, healthy anchors, no alignment doubt and a recognition reference. Existing front-only restrictions remain; these are not 360-degree survey models.
- A missing shipped reference map routes directly to the existing 3D viewer rather than requesting camera or location. Only map-backed monuments receive AR availability alerts.
- Existing evidence levels and the original reconstruction assets are unchanged.
- The four catalogue entries with reference maps are Petra Treasury, Jerash Nymphaeum, Amman Hercules and Petra Qasr al-Bint. The other 37 models are previews until reference maps are prepared. A shipped map is a candidate, **not an on-site approval**.

## New owner-supplied field photos
Four private WhatsApp archives contained 400 files, 321 exact unique photographs, 79 duplicates. A contact-sheet review selected 6 distinct Nymphaeum views and 25 other-monument controls for a held-out test. The same six Nymphaeum images occurred twice. No GPS metadata was present; calibration intrinsics are unavailable. The photos and labels remain private and are not committed to the public repository.

`tools/ar/field_photo_audit.py` prepares the holdout locally. It also includes a SIFT/PnP screen that sweeps plausible focal lengths for uncalibrated photos and reports positive/negative candidate matches. Preparation was run successfully (31 samples); OpenCV Python was not installable here, so pose matching was not run. Even a positive candidate pose does not prove live alignment or gravity, tracking stability, or on-site accuracy.

`tools/ar/blender_walkthrough.py` imports the existing Nymphaeum GLB into a separate Blender 4.3 review scene. The custom app shader attributes are stripped only from a temporary compatibility copy; evidence alpha is not rendered as transparency. The imported detailed mesh had 98,759 vertices and 106,147 triangles. Three eye-height viewpoints were rendered successfully. The scene is a visual review only, with approximate virtual ground and views, not an AR simulation of the actual camera pose or a surveyed safe route.

## Acceptance gates before release
1. Run the Flutter regression suite, Android unit tests and Android build in a checkout with the correct SDK; the new policy test requires every render condition. These were not executed in this environment.
2. Test the held-out owner photos using calibrated originals if possible; record failures and false matches, never train on the holdout or silently lower recognition thresholds.
3. At the Nymphaeum, start from different permitted locations and orientations; confirm model size and alignment on real stones. Log time to initial lock, reprojection error, relocalization and drift while walking, including a camera obstruction and app pause. Never instruct a visitor to mark a pillar.
4. Build and validate automatic landmark maps for Artemis, Zeus and the Umm Qais octagonal church; capture missing angles and independent geometry evidence as required. Mapping/calibration is a developer task, not a visitor task.
5. iOS is not implemented here. A future ARKit/AR Foundation bridge needs a matching cross-platform visual localization implementation and device tests; Unity by itself cannot recognize the historical site.
6. Review reconstruction interpretations with historical experts and site authorities. Do not ask users to enter closed ruins, climb or cross barriers.

Status: prototype branch; no live Android or iOS testing, no deployment, no guarantee of precision. Main remains unchanged.
