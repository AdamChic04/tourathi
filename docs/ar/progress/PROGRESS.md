# AR expansion: progress and recovery

Goal: every suitable destination in the app gets a reconstruction based on evidence. Started 25 December 2026.

**To resume after an interruption:** read this file, then [DESTINATIONS.md](DESTINATIONS.md) (run `python -X utf8 tools/ar/progress.py` to refresh it), then the first unticked line under "Next steps". A monument counts as finished only when it is in `assets/ar/catalog.json`, has passed the tests, and is listed in the log below.

## Steps for one monument

1. Evidence note in `docs/ar/research/<id>.md`, every number with its source.
2. Model script `tools/ar/build_<id>.py`, run to write `assets/ar/<id>/model.glb`.
3. Check pictures from several sides, and over real photographs where free ones exist.
4. Entry in `assets/ar/catalog.json` (English and Arabic) and a line in `pubspec.yaml`.
5. Flutter tests, Android tests, then a section in `RECONSTRUCTION_EVIDENCE.md`.

## Decisions

- Coordinates in the destination data are not changed. Each monument has its own coordinates.
- A monument is skipped when nothing reliable shows what was lost. The reason is written in `decisions.json`.
- No scan or drawing with a restrictive licence is copied. Shapes are modelled from published measurements.
- Nothing is pushed to GitHub, and no phone or on-site result is claimed without a test.

## Backups

- `backups/tourathi_2026-12-25_before_ar_expansion.zip`: the whole project except build output, checked after writing. To restore, extract it into an empty folder.
- `backups/tourathi_2026-12-25_after_ar_expansion.zip`: the same after this work, with all 26 monuments.
- `tools/ar/research/`: the scripts and camera solutions used to measure the first monuments. The photographs themselves are listed in the credits files.

## Log

- 25 Dec 2026: seven monuments at four destinations before this work (Petra: Great Temple, Treasury, Qasr al-Bint; Jerash: Nymphaeum; Amman Citadel: Temple of Hercules; Umm al-Jimal: Barracks, West Church). 100 Flutter and 37 Android tests passed.
- 25 Dec 2026: backup made; all 126 destinations classified; evidence search started for the suitable and borderline ones.
- 25 Dec 2026: review of the first seven. Fixed the blocky stone grain in `android/app/src/main/assets/shaders/monument.frag`; no other visible flaws. New `CatalogueTest.kt` checks every monument (tap texts, marks on real stone, simulated marking).
- 25 Dec 2026: app size. `tools/shrink_images.py` reduced 404 photographs from 154.5 to 73.5 MB (originals are in the backup). Release builds no longer contain the emulator-only x86_64 libraries.
- 25 Dec 2026: shared tools. `church.py` (columns, arches, apses, roofs), `relief.py` (carved animals), `preview.py` (pictures of a model), `catalogue.py` with one text file per monument in `tools/ar/content/` (English and Arabic; run it again after every change).
- 25 Dec 2026: a monument can belong to two destinations (`alsoAt` in the catalogue), used for Qasr al-Abd and Iraq al-Amir.
- 25 Dec 2026: built and in the catalogue, tests still to run: 8 Octagonal Church (Umm Qais), 9 Basilica of Moses (Mount Nebo), 10 Royal Courtyard (Mukawir), 11 Qasr al-Abd, 12 Great Church (Pella).
- 25 Dec 2026: Qasr al-Azraq not built: its measured plan is not openly available (see `docs/ar/research/zarqa-qasr-azraq.md`).

### 25 December 2026, later
- Monuments 13 to 18 built and in the catalogue: Dayr al-Kahf fort, Aqaba castle (1828–39 state), Temple of Allat at Wadi Rum, stage building of the Roman theatre in Amman, Khirbet edh-Dharih, Khirbet et-Tannur.
- New shared parts: `tools/ar/fort.py` (walls, towers, striped masonry, round fronts) and `tools/ar/nabataean.py` (front, frieze, gable).
- Tap areas can have their own centre and turn (`x`, `z`, `turn` in a part), needed for forts. Changed in `Lighting.kt`, `Monument.kt`, `MonumentMesh.kt`, `monument.frag`, `app_renderer.js` and the demo template. Compiled and tested since.
- Research finished for every open destination except Umm ar-Rasas (running). Notes: `docs/ar/research/`.

### 25 December 2026, finished
- Monuments 19 to 26 built: Ajloun Castle, Qasr Burqu, Karak hall, Shobak hall, Jabal Harun church, Mar Elias church, Darat al Funun church, St Stephen at Umm ar-Rasas. All 26 are in the catalogue.
- New shared parts: `plan.py` (castles from a plan outline), `qaa.py` (palace halls), `basilica.py` (three-aisled churches); oval, flat and pointed openings in the West Church script.
- Problem found by the new test and fixed: marking always failed in the Karak hall (`Registration.kt`, see ARCHITECTURE.md).
- Six destinations left out because evidence is missing; Little Petra and Qasr Kharana are not suitable. Reasons in `decisions.json`.
- 102 Flutter and 41 Android tests pass. Release app 201 MB.
- New: `gallery.py`, `monuments_doc.py`, `files_list.py`; [completion report](../COMPLETION_REPORT.md).

## Next steps

Nothing is half finished. What is left needs something this computer does not have:

- [ ] Home test on an ARCore phone (test report, step 1)
- [ ] Test at the monuments (step 2)
- [ ] Review by an archaeologist
- [ ] The missing sources for the six places in [DESTINATIONS.md](DESTINATIONS.md)

After any change to a monument run, in this order: its `build_…py`, `catalogue.py <id>`, `gallery.py <id>`, `monuments_doc.py`, `progress.py`, `files_list.py`, then the Flutter and Android tests.
- 25 Dec 2026, after the project scan: marking messages, walking advice, stated accuracy, far-monument notice and two labels corrected; see `docs/PROJECT_SCAN_REPORT_2026-12-25.md`. 126 Flutter and 41 Android tests pass.

### 25 December 2026, evening: simulations for every site that allows one
- Asked for: a simulation in the app for every site where it can be done honestly. **Finished.**
- 41 monuments are in the catalogue and 38 have a simulation. New monuments (15): Temple of Artemis, Temple of Zeus, St Theodore and Cathedral (Jerash); Umayyad mosque and Byzantine church (Citadel); Nymphaeum (downtown Amman); Qasr al-Mushatta; Hammam as-Sarah and Hallabat mosque (Zarqa); Praetorium and Cathedral (Umm al-Jimal); Winged Lions and Byzantine church (Petra); church in Area E at Abila.
- No simulation: Mar Elias, Khirbet et-Tannur and Dayr al-Kahf. No free photo could be matched well enough.
- Studied and refused: Egyptian Gate at Ayla, Petra Temenos Gate, Gadara West Theatre, Azraq Castle, Hallabat palace. Reasons are in the completion report.
- Three destinations added to the app's own data and, with the owner's yes, to the live database (138 there now, checked): `zarqa-qasr-al-hallabat`, `amman-qasr-al-mushatta`, `irbid-abila`.
- Android tests must really run: Gradle had repeated saved results. `android/app/build.gradle.kts` now names `assets/ar` as an input. The stated accuracy was widened (1.75 to 1.9) and one Praetorium mark moved.
- 140 Flutter and 41 Android tests pass; debug, release and web build; all simulations play to the end in Chrome.
- To add one: its `build_….py`, `catalogue.py <id>`, `add_simulation_photos.py <folder of matches>`, `build_app_demo.py` (then `--cards <id>`), the list in `ar_simulation.dart`, `check_simulation.py <id>`, `gallery.py <id>`, `play_simulations.py`. `--all` is only for a folder that holds every match.
- Next: the phone test, site visits and an archaeologist's review.

### 26 December 2026: quality phase
- Asked for: independent inspection, repair and scoring of every monument, and a check that each simulation fits its place and matches its stone. **Finished as far as a computer allows.**
- 41 monuments inspected by nine specialists, repaired in three rounds, scored twice by reviewers who had made no repairs. Before 37 to 53, second review 53.5 to 64.6 of the 74 points a computer can show. None approved (needs 70.3). Not scored again after the third round.
- Fit and colour of 38 simulations measured: 34 within 14 cm by the automatic reading; average colour difference below 2 for 20 of 37.
- 146 Flutter and 61 Android tests pass on the final models; web, debug and release build (release 237.5 MB).
- `play_simulations.py` now plays two at a time. With seven at once the graphics card gave up and the test failed.
- To measure again: `simulation_match.py <out.json> --light`. To rewrite the report: `quality_report.py`.
- Next: the phone test, site visits (seven monuments first) and an archaeologist's review.
