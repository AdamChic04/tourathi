> **State on 26 December 2026, 05:40: the quality phase is finished as far as a computer allows.** Three repair rounds, two scored reviews (second: 53.5 to 64.6 of 74, none approved) and a last check for new faults. Result: [QUALITY_REPORT.md](QUALITY_REPORT.md).
> Next: the phone test at home and at the sites (steps in [TEST_REPORT.md](../TEST_REPORT.md)), then the seven monuments listed in the report that need a visit or a missing source, and a review by an archaeologist. Everything below is history.

> **State on 26 December 2026, 04:50.** Second review finished for all 41 (`findings/review/`, 53.5 to 64.6 of 74, none approved). Third repair round: Petra, Jerash, south and north finished (`findings/repairs-round-3/`), Amman and Zarqa running. Four serious faults were repaired and still need a reviewer's look (`findings/final-check/`): Qasr al-Abd, Mar Elias, Dharih, St Theodore. Shared code improved: `finish.py` (no bright patches beside pillars, no blank strips or stray dashes beside windows), light limit 5, simulation page for any number of marks, `check_marks.py`.
> Next: rebuild all 40 (running), `catalogue.py`, `add_simulation_photos.py`, `build_app_demo.py`, `simulation_match.py --light`, final check, cards, gallery, before and after pictures, all tests, playback, builds, report, documents, backup.

> **State on 26 December 2026, evening of the second round.** Round 2 repairs are done for all 41 (`findings/repairs-round-2/`), all 40 generated models rebuilt with the final shared parts, catalogue, photo positions, light and simulation page updated; typical colour difference 1.25. First reviews are kept in `findings/review-round-1/`. Running: second independent review (brief `working/REVIEW2.md`, results in the scratch folder `qa/review2/`).
> Next: repair what can still be solved from the computer, copy the reviews to `findings/review/`, cards, gallery and documents, all tests, playback, builds, report, backup.

> **State on 26 December 2026, 03:00.** All 41 independent reviews are saved in `findings/review/` (52.6 to 63.4 of 74, none approved, 15 marked "repair first"). Eight agents are repairing; their brief is FIX2.md in the scratch folder `qa/`, results go to `qa/fixed2/<id>.json` and catalogue changes to `qa/patch2/<id>.json`.
> Shared changes made meanwhile: `monument.frag` (row heights vary, finer joints, calm plaster, brighter rooms), `finish.py` `lit()` (no dark strips under eaves), `solid()` and `apse()` (broken walls have a top, tile ribs on round roofs), `solids.scroll()` (real spirals), palette option `narrow`, Treasury notice from the side (`viewing.maxSideDegrees`, still to be set to 25 in the catalogue).
> Next: merge patches and captions (also into `simulation_texts.py`), rebuild all 40 models once, measure fit and light, second independent review of the monuments marked "repair first", all tests and builds, report, backup.

# Where the quality phase stopped, 26 December 2026

**Done:** 41 monuments inspected by specialists (`findings/inspection`), repaired (`findings/repairs`), rebuilt with new stone colours and with separate light for the ruin as it stands today. Fit and colour of all 38 simulations measured (`findings/measurements/match.json`).

**Not done, in this order:**
1. Done: all 60 Android tests pass (26 December).
2. Independent review of all 41 monuments. Four reviewers were started and stopped before any result. Brief: `working/REVIEW.md`; results go to `findings/review/<id>.json`. No monument is approved yet and there are no scores after the repairs.
3. Repair what the reviewers find, then review again.
4. Full Flutter tests, playback of all 38 simulations, web, debug and release builds. None of these was run after the repairs.
5. `python -X utf8 tools/ar/quality_report.py` writes QUALITY_REPORT.md; add before and after pictures; refresh cards (`build_app_demo.py --cards`), gallery, MONUMENTS.md, TEST_REPORT.md, COMPLETION_REPORT.md, RECONSTRUCTION_EVIDENCE.md; link MATERIAL_CREDITS.md.

The state before this phase is in `backups/tourathi_2026-12-25_after_all_simulations.zip`.
