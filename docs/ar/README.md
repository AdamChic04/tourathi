# Historical AR in TouRathi

**Automatic walk-through development branch:** [new visitor flow and validation status](AUTOMATIC_WALKTHROUGH.md) supersedes the manual-marking instructions below. The 37 monuments without shipped recognition maps now open as 3D previews. The four map-backed camera experiences remain unvalidated on devices and sites.

A visitor stands in front of a monument, opens **Explore in AR**, then **At a monument? Use the camera**, and sees a reconstruction drawn on the real ruins. **41 monuments at 27 of the app's 129 destinations** ship with the app, in 11 of the 12 governorates. [All monuments](MONUMENTS.md) lists each one with its evidence, position, files and sources.

| How the building is placed | Where |
|---|---|
| The camera recognises it | The Treasury, the Nymphaeum |
| The camera tries first; if it fails, the visitor marks four points | Temple of Hercules, Qasr al-Bint |
| The visitor marks four points of the ruin | The other 37 |

**Explore in AR** first shows 38 simulations on real photos, which play on any device and in a browser, for showing the idea without an AR phone. They are not live AR. The camera AR described here is behind the button **At a monument? Use the camera** at the top of the same screen.

Start here:

- [Completion report](COMPLETION_REPORT.md): what was done, what was tested and what still needs a phone or a visit
- [Quality report](quality/QUALITY_REPORT.md): scores, repairs, fit, colour and pictures before and after for each monument
- [Gallery](demo/gallery.html): pictures of every reconstruction, drawn from the app's own models. Works without a connection
- [Every destination and its status](progress/DESTINATIONS.md), and the [progress log](progress/PROGRESS.md) for picking the work up again
- [Research notes](research/): one file for each new monument, every number with its source
- Desktop demos of the [Great Temple](demo/ar-demo.html), the [Nymphaeum](demo/ar-demo-jerash.html), the [Temple of Hercules](demo/ar-demo-amman.html), [Qasr al-Bint](demo/ar-demo-qasr-al-bint.html), the [Barracks](demo/ar-demo-umm-al-jimal.html) and the [West Church](demo/ar-demo-umm-al-jimal-church.html): open in a browser to see the visitor's steps. They are simulations on still photos, not live AR, and need a connection for the photo. Rebuild them with `python tools/ar/build_demo.py`.
- [Audit](AUDIT.md): viewing angles, how "marking" works, markerless options, weaknesses, measured gains and roadmap
- [Possible AR sites](sites/README.md): 67 researched sites in all 12 governorates, with priorities
- [Architecture](ARCHITECTURE.md): audit of the old feature, options compared, and how the system works
- [Reconstruction evidence](RECONSTRUCTION_EVIDENCE.md): what is measured, inferred and hypothetical, with sources and credits
- [Material credits](MATERIAL_CREDITS.md): sources and licences of the stone, plaster, wood and marble surfaces
- [Test report](TEST_REPORT.md): what has been verified, what has not, and the on-site test plan

**Not yet verified: nobody has run this on a phone or at any of the monuments.** See the test report before promising accuracy to anyone.

## Build and run

Needs Flutter 3.38 and an [ARCore-supported](https://developers.google.com/ar/devices) Android phone. AR does not run on iPhone, in a browser or on phones without ARCore. Android phones without ARCore can open the 3D models.

```powershell
flutter pub get
flutter run -d <phone>
flutter build appbundle --release   # for Google Play
flutter build apk --release --split-per-abi   # to install directly
```

Use one of these two forms. A plain `flutter build apk --release` is about 224 MB because it packs the recognition library for two processor types. Release builds leave out the emulator-only x86_64 libraries, so use a debug build on an emulator.

Running `gradlew` directly needs a valid `JAVA_HOME`. Android Studio's own copy works:

```powershell
$env:JAVA_HOME = "C:\Program Files\Android\Android Studio\jbr"
cd android; .\gradlew :app:testDebugUnitTest
```

To try the camera screen away from Petra, open a monument, tap **Experience in AR**, then **Try the camera**. The screen is labelled as a test, because alignment has no meaning elsewhere. Marking any four posts spaced 5.03, 7.06 and 5.03 m apart gives a real alignment test at home.

To make a monument recognisable without marking: align it well, then choose **More > Teach this phone to recognise the site** and walk slowly along the front. The scan stays on that phone. To ship one to everyone, copy `files/ar_scans/<id>.json` from a debug build, check it at the site in different light, and add it to the package as `landmarks.json` with `calibration.landmarksFile`.

## Before publishing

1. **Background location.** The optional "Alert me near these monuments" switch uses `ACCESS_BACKGROUND_LOCATION`. Google Play requires a declaration and a short video for it. To avoid that, remove the permission, the receiver and the switch; everything else works without it.
2. **Privacy policy.** Mention camera use, Google Play Services for AR and optional background location.
3. **Credits.** Keep the credits in the History panel. The Treasury scan and the [photographs behind recognition](TREASURY_PHOTO_CREDITS.md) require them, and so do the photographs behind the [Nymphaeum](NYMPHAEUM_PHOTO_CREDITS.md), the [Temple of Hercules](HERCULES_PHOTO_CREDITS.md), [Qasr al-Bint](QASR_AL_BINT_PHOTO_CREDITS.md), the [Barracks](BARRACKS_PHOTO_CREDITS.md) and the [West Church](WEST_CHURCH_PHOTO_CREDITS.md). Several of the photographs are CC BY-SA; if the app will be sold, have someone check what that means for the recognition map.
4. **Release signing** is unchanged from the existing project.

## Add a monument

1. Choose something with published measurements and at least four surviving upright features, or a façade distinctive enough to recognise.
2. Make a GLB in metres: +Y up, +Z towards the visitor, +X to the visitor's right. List meshes from most to least detailed. If `evidenceLevels` is true, vertex colour alpha records the evidence: 255 measured, 170 inferred, 85 hypothetical, 40 surviving platform, 0 ground for the 3D viewer only. An optional `TEXCOORD_0` holds corner darkening and roughness. `tools/ar/build_great_temple.py` is a complete example. Shared parts: `solids.py` (niches, mouldings, columns), `church.py` and `basilica.py` (churches), `fort.py` and `plan.py` (forts and castles from a plan), `qaa.py` (palace halls), `nabataean.py` (temple fronts), `relief.py` (carved animals). `preview.py` draws a model from any viewpoint.
3. Write the English and Arabic texts in `tools/ar/content/<id>.py` and run `python -X utf8 tools/ar/catalogue.py <id>`. It checks the entry and writes it to `assets/ar/catalog.json`. Then run `monuments_doc.py`, `gallery.py <id>` and `progress.py`. `placeId` must be an existing destination. State the sources and what is uncertain; entries without them are rejected. `calibration.anchors` (at least three points) is required when there are no column marks; `parts` and `timeline` are optional. A part can be limited by height (`low`, `high`), distance from the middle (`inner`, `outer`) depth towards the visitor (`back`, `front`) and side (`side`: -1 left, 1 right); towers can have their own centre and turn (`x`, `z`, `turn`); the first match in the list wins. Set `calibration.marks` to `edges` when the marks are wall edges instead of columns; the on-screen instructions change to match. If the ground at the marks is hidden, name something else to put the level line on in `calibration.level` and give its height as that landmark's `y`.
   For a simulation, match a free photo to the model and put the photo, its credit and the solved camera in a folder, then run `add_simulation_photos.py <folder>` and `build_app_demo.py --cards <id>`, and add the id to `ArSimulation.ids`. Check it with `check_simulation.py <id>`.
4. **Built in:** put the files in `assets/ar/<id>/` and list the folder in `pubspec.yaml`.
   **Downloaded:** upload the files to HTTPS storage and insert the entry into `ar_experiences`, giving each file's size and SHA-256. Files are checked before use and kept on the phone.
5. Run the tests. `CatalogueTest`, `ModelTest` and `ar_test.dart` check every built-in monument, including simulated marking.
6. Follow the on-site plan in the test report before publishing.

The database table `ar_experiences` was created in the live project on 25 December 2026 and is empty. The app uses its built-in monuments; the table is only for adding one without an app update.
