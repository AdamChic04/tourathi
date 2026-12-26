# Quality report, 26 December 2026

**Read this first.** No monument is approved, and none reached the goal of 95 out of 100. 26 of the 100 points can only be earned with a phone at the real monument, and nobody has done that yet. On the 74 points that a computer can show, the monuments rose from 37 to 53 before the work to 53.5 to 64.6 at the second review. Approval needs 70.3 (95%). No archaeologist has reviewed the models.

## How the work was done

1. Nine specialists inspected all 41 monuments: history (three), geometry, alignment, tracking, visual quality, performance and visitor experience. They changed nothing.
2. Repair agents corrected the faults, each with its own monuments.
3. Four reviewers who had made no repairs scored every monument, twice, with a repair round after each review.
4. After the third repair round the reviewers looked again at the four serious faults that could be solved on a computer. All four are solved: the cornice of Qasr al-Abd, the strips at Mar Elias, a marking point at Khirbet edh-Dharih and the plaster ring at St Theodore.
5. They also looked for new faults at 40 monuments. (The Treasury had not changed.) The third round had caused three serious new ones: stray half-tubes on the broken arch of Qasr al-Bint, open wall ends at the Byzantine Church in Petra and a black tower face at Ajloun Castle. All three were corrected and confirmed by the reviewer who found them.

The monuments were **not scored again** after the third round, so the scores below are those of the second review.

## Does the rebuilt place fit the original, and does its colour match?

All 38 simulations were measured against their photo. One photo cannot prove a 100% fit: it says nothing about depth, and nothing was measured at a site.

| | Result |
|---|---|
| Fit, automatic reading | 34 of 38 within 14 cm, 30 of them within 7.5 cm |
| Weaker fit | Treasury 24 cm (its lower columns are about 6% too tall), Qasr al-Bint 18 cm (the reviewer measured 6 to 9 cm, and 17 at the stairs), Ajloun Castle 16 cm (the reviewer found its gate corner right) |
| Reading not usable | Great Temple, Petra: rubble and stairs mislead the program. It looks right by eye, and the reviewer measured 6 to 10 cm, and 25 at the east wall |
| Colour, average over all kinds of stone | 20 of 37 differ by less than 2, which the eye hardly sees; 15 by 2 to 5; 2 by more than 5. The Treasury uses a photo as its surface and is not in this count |
| Weakest colour | St Theodore's Church (6.9) and Jabal Harun (6.6, few pixels in a photo from 200 m): both are darker than their photo |

The light of each photo is worked out first and applied to the model, so this compares the stone and not the weather. Values for every monument: `findings/measurements/match.json`.

Where the tables below give another figure for fit, it is the reviewer's own measurement at the second review.

## Changes that reach many monuments

- Stone, plaster, wood and marble were drawn new from freely licensed material photos ([credits](../MATERIAL_CREDITS.md)), and stone colours were set from photos of each site.
- Light and shade in corners, under roofs and in rooms; separate light for the ruin as it stands today.
- Closed walls and roofs, carved capitals, rounded roof tiles, wooden doors, window grilles, joints that follow the rows of stone.
- Evidence labels corrected wherever a guess was shown as measured.
- Marks: six instead of four at Khirbet edh-Dharih. In simulation a mark that is 1 m wrong is now accepted in at most 1% of runs instead of 25%. Five simulations no longer show marks that the photo cannot show.

## What stays open

- **Every monument:** a test with a phone at the site, and a review by an archaeologist.
- **Seven monuments** have a serious fault that needs a visit, a phone or a missing source: Mar Elias, Dayr al-Kahf and Khirbet et-Tannur (no photo fits the model), the Temple of Allat (its marks and exact place), the halls of Karak and Shobak (published plans differ by 15%) and Machaerus (weak marks).
- **Small faults known after the last check:** jagged leaf edges on capitals seen from close up; faint streaks on shaded plaster at Machaerus, Pella and the Umayyad mosque; a pale patch and two dark cuts at Darat al-Funun; an uneven row of stone above the niche at Hallabat; a clumsy foot on the lion of Qasr al-Abd; a brown stone end beside the door of the Temple of Allat; brown teeth in the side cornice of Qasr al-Bint; a scroll that sticks out of a corner pier at Dharih; a gap at the open end of the tower wall of Dayr al-Kahf.
- At Khirbet edh-Dharih a visitor in the middle has to walk about 4 m to the side to see the sixth mark, and no mark can be skipped.

## All monuments

41 monuments. Approved digitally: 0. Improved, not approved: 41, of which 0 have a serious fault that can be solved on a computer and is not confirmed as solved, and 7 have one that needs a visit, a phone or a missing source. Tested with a phone at the site: 0.

The inspectors recorded 910 problems: 14 critical, 410 major, 486 minor. The same problem can be counted by more than one inspector.

Scores are out of the 74 points that can be shown on a computer. Fit is the typical distance between the standing parts of the model and the real stone in one photo. Colour is the average difference between each kind of stone in the model and the same stone in the photo (CIE Lab); below about 2 it cannot be seen, and above 5 it is clear.

| Monument | Governorate | Before /74 | First review | Second review | Fit (cm) | Colour difference | Status |
|---|---|---:|---:|---:|---:|---:|---|
| [Great Temple, Petra](#petra-great-temple) | Ma'an | 41.1 | 61.5 | 63 | 6-10; 25 at the east wall | 2.1 | Improved, not approved |
| [The Treasury, Petra](#petra-treasury) | Ma'an | 38.8 | 54.5 | 57.5 | 24; recognition median 26, worst tenth of the photos 41 | – | Improved, not approved |
| [The Nymphaeum, Jerash](#jerash-nymphaeum) | Jerash | 49.8 | 61 | 63 | 5-10 | 1.5 | Improved, not approved |
| [Temple of Hercules, Amman Citadel](#amman-temple-of-hercules) | Amman | 48.2 | 63 | 64.5 | 16 | 1.1 | Improved, not approved |
| [Qasr al-Bint, Petra](#petra-qasr-al-bint) | Ma'an | 44.8 | 61.5 | 63.5 | 6-9; 17 at the stairs | 2.2 | Improved, not approved |
| [The Barracks, Umm al-Jimal](#mafraq-umm-al-jimal-barracks) | Mafraq | 43.2 | 58.6 | 61.1 | 4 | 1.5 | Improved, not approved |
| [The West Church, Umm al-Jimal](#mafraq-umm-al-jimal-west-church) | Mafraq | 46 | 59.8 | 61.4 | 7 | 3.4 | Improved, not approved |
| [The Octagonal Church, Umm Qais](#irbid-gadara-octagonal-church) | Irbid | 42.3 | 59.2 | 60.7 | 4 | 4.4 | Improved, not approved |
| [The Basilica of Moses, Mount Nebo](#madaba-mount-nebo-basilica) | Madaba | 45.7 | 60.5 | 61.5 | 3 | 2.4 | Improved, not approved |
| [Royal Courtyard of Machaerus, Mukawir](#madaba-machaerus-royal-courtyard) | Madaba | 46.9 | 53.5 | 55 | 3 | 2.4 | Improved, not approved |
| [Qasr al-Abd, Iraq al-Amir](#amman-qasr-al-abd) | Amman | 48.1 | 54.5 | 57.5 | 16 | 3.7 | Improved, not approved |
| [The Great Church of Pella](#irbid-pella-civic-complex-church) | Irbid | 46.5 | 63.4 | 64.6 | 2 | 1.8 | Improved, not approved |
| [Roman Fort of Dayr al-Kahf](#mafraq-dayr-al-kahf-fort) | Mafraq | 38.8 | 53.4 | 54 | no photo | – | Improved, not approved |
| [Aqaba Castle](#aqaba-mamluk-castle) | Aqaba | 41.1 | 55 | 57 | 4 | 0.9 | Improved, not approved |
| [Nabataean Temple of Allat, Wadi Rum](#aqaba-wadi-ramm-temple-of-allat) | Aqaba | 39.7 | 56.5 | 57.5 | 10 | 0.8 | Improved, not approved |
| [Roman Theatre: the stage building](#amman-roman-theatre-stage) | Amman | 46.6 | 61 | 62 | 13 | 2.6 | Improved, not approved |
| [Nabataean Temple, Khirbet edh-Dharih](#tafilah-khirbet-edh-dharih-temple) | Tafilah | 44.9 | 55 | 57 | 4 | 2.5 | Improved, not approved |
| [Nabataean Hilltop Temple, Khirbet et-Tannur](#tafilah-khirbet-et-tannur-temple) | Tafilah | 38.3 | 53 | 54 | no photo | – | Improved, not approved |
| [Ajloun Castle](#ajloun-castle) | Ajloun | 49 | 60.5 | 61.1 | 16 | 1.9 | Improved, not approved |
| [Qasr Burqu](#mafraq-qasr-burqu) | Mafraq | 42.9 | 56 | 59 | 4 | 1.9 | Improved, not approved |
| [Palace Reception Hall, Karak Castle](#karak-castle-reception-hall) | Karak | 50 | 57.5 | 59 | 3 | 1.7 | Improved, not approved |
| [Ayyubid Reception Hall, Shobak Castle](#maan-shobak-reception-hall) | Ma'an | 47.4 | 61 | 61.5 | 2 | 1.3 | Improved, not approved |
| [Monastery Church on Jabal Harun](#maan-jabal-haroun-church) | Ma'an | 41.7 | 54.5 | 58 | 18-45 | 6.6 | Improved, not approved |
| [The Great Church of Mar Elias](#ajloun-mar-elias-church) | Ajloun | 39.3 | 52.6 | 53.5 | no photo | – | Improved, not approved |
| [Byzantine Church, Darat al Funun](#amman-darat-al-funun-church) | Amman | 44.7 | 56.5 | 57.5 | 8 | 2.2 | Improved, not approved |
| [Church of St Stephen, Umm ar-Rasas](#madaba-umm-ar-rasas-st-stephen) | Madaba | 46.8 | 56.5 | 59 | 8 | 1.9 | Improved, not approved |
| [Temple of Artemis, Jerash](#jerash-temple-of-artemis) | Jerash | 51.6 | 61.5 | 63 | 5-11; up to 27 | 2.7 | Improved, not approved |
| [Hammam as-Sarah](#zarqa-hammam-as-sarah) | Zarqa | 53.3 | 61.5 | 63 | 20 | 0.9 | Improved, not approved |
| [Throne Hall, Qasr al-Mushatta](#amman-qasr-mushatta) | Amman | 49 | 60 | 62 | 8 | 2 | Improved, not approved |
| [Mosque of Qasr al-Hallabat](#zarqa-hallabat-mosque) | Zarqa | 51.1 | 61 | 63 | 5 | 2.7 | Improved, not approved |
| [The Praetorium, Umm al-Jimal](#mafraq-umm-al-jimal-praetorium) | Mafraq | 49.7 | 63.1 | 64.4 | 1 | 1.1 | Improved, not approved |
| [Temple of Zeus, Jerash](#jerash-temple-of-zeus) | Jerash | 42.9 | 59 | 61 | 3-14 | 1.8 | Improved, not approved |
| [Temple of the Winged Lions, Petra](#maan-petra-temple-winged-lions) | Ma'an | 40.4 | 61 | 61.5 | 5-15, up to 25 | 1.4 | Improved, not approved |
| [Byzantine Church, Petra](#maan-petra-byzantine-church) | Ma'an | 47.9 | 58 | 61.5 | 1-3 near, about 5 at the steps | 2.1 | Improved, not approved |
| [Nymphaeum of Amman](#amman-nymphaeum) | Amman | 37 | 59 | 60.5 | 60 | 1.9 | Improved, not approved |
| [Umayyad Mosque, Amman Citadel](#amman-citadel-umayyad-mosque) | Amman | 51 | 60 | 60.5 | 5 | 1.3 | Improved, not approved |
| [Church of St Theodore, Jerash](#jerash-church-of-st-theodore) | Jerash | 45.9 | 59 | 59.5 | 3-7, up to 15 | 6.9 | Improved, not approved |
| [Cathedral of Jerash](#jerash-cathedral) | Jerash | 42.4 | 59 | 59.5 | 5-9, up to 12 | 3.9 | Improved, not approved |
| [Byzantine Church, Amman Citadel](#amman-citadel-byzantine-church) | Amman | 51.8 | 61 | 62.5 | 4 | 1.9 | Improved, not approved |
| [The Cathedral, Umm al-Jimal](#mafraq-umm-al-jimal-cathedral) | Mafraq | 51.3 | 62.6 | 63.4 | 2 | 0.7 | Improved, not approved |
| [Church with five aisles, Abila](#irbid-abila-area-e-church) | Irbid | 43 | 61.9 | 62.9 | 7 | 3.7 | Improved, not approved |

## Each monument

<a id="petra-great-temple"></a>
### Great Temple, Petra

Destination `maan-petra` · Ma'an · **Improved, not approved**

Inspected before by: alignment, experience, geometry, history2, performance, tracking, visual. Reviewed after by: R1.

| | Historical /20 | Alignment /15 | Tracking /8 | Geometry /15 | Look /10 | Performance /6 | Total /74 |
|---|---|---|---|---|---|---|---|
| Before | 11 | 11.5 | 4 | 7 | 3 | 4.6 | **41.1** |
| First review | 17.5 | 13 | 6 | 12.5 | 7.5 | 5 | **61.5** |
| Second review | 18 | 13 | 6 | 13 | 8 | 5 | **63** |

| Before | After |
|---|---|
| ![before](pictures/petra-great-temple-before.jpg) | ![after](pictures/petra-great-temple-after.jpg) |

**Historical accuracy: problems and corrections**

- Done: Shafts labelled measured to 13.25 m. Bare drums measured to 2.33 m, rest inferred; plaster inferred
- Done: Porch free of its side walls. SHAJ 10 plan: columns between outer antae; walls start in the column line
- Done: Capitals crude. Two-drum capital after the published description: 16 leaves, stems, vines, fruit, scrolls
- Done: Interior missing, open at the back. Side and rear columns, inner antae, theatre, walls with doors, from the scaled plan
- Done: Both antae 3.52 m. 2.12 m east, 3.52 m west, and moved to the inner antae where they belong
- Done: Corridor painting missing. Published Munsell colours; pattern hypothetical

**Look: problems and corrections**

- Done: Interior missing, open at the back. Side and rear columns, inner antae, theatre, walls with doors, from the scaled plan
- Done: Walls blank. Standing part in coursed stone, plaster above, doors, painted panels
- Done: Stone colour. palette

**Shape of the model: problems and corrections**

- Done: Porch free of its side walls. SHAJ 10 plan: columns between outer antae; walls start in the column line
- Done: Capitals crude. Two-drum capital after the published description: 16 leaves, stems, vines, fruit, scrolls
- Done: Interior missing, open at the back. Side and rear columns, inner antae, theatre, walls with doors, from the scaled plan
- Done: Beam does not reach the side walls; roof ends in the air; no tiles. Closed moulding round the building, tiled roof and both gables, hypothetical

**Alignment and tracking: problems and corrections**

- Done: Shafts labelled measured to 13.25 m. Bare drums measured to 2.33 m, rest inferred; plaster inferred
- Done: Stored point 4.9 m off. patch
- Done: Marks on one line. Kept (published to the centimetre); distance limited to 20 m
- Done: Anchors close together. Two anchors at the wall ends
- Not done by the repairer: A mark beside the right stone is not noticed. ArScene.kt, not mine

**Performance and use: problems and corrections**

- Done: Source links slow. Added the SHAJ article, which opens
- Not done by the repairer: Simulation caption says only beam and gable are guesses. The caption is in shared files: use "The upper walls, the beam, the gable and the roof are guesses, so visitors can hide them." / "أعالي الجدران والعارضة والجملون والسقف افتراضية، لذلك يمكن إخفاؤها."

**Repairs after the first review**

- Not done: Scrolls are flat discs off the bell. Set closer to the bell on larger stalks; the spiral itself is solids.scroll (shared)
- Done: Side walls end in the air beside the platform. Bare-stone foot to the forecourt, HYPOTHETICAL
- Done: Gilded knobs without source. Removed
- Done: Source text of the position wrong. qa/patch2; checked on imagery, point unchanged
- Done: Four Brown links do not open. qa/patch2: archive copies, all four open

**Repairs after the second review (not scored again)**

- Done: Behind the porch platform the side wall still ends at floor level above empty air. foot rises in three steps to z -17.6, HYPOTHETICAL
- Not done: Very large empty plaster walls at the sides. no source for more
- Not done: Marks look alike and stand in one line. needs a visit

**Second review**

- Historical: Sizes, porch and paint as checked before; the unsourced gilded knobs are gone and the position text and links are right.
- Alignment: Four front stumps, two inner stumps and both corner stumps lie on the stone within 1-2 px in the new check picture; camera, marks and point unchanged.
- Tracking: Four marks in one line that look alike, counted from the left; the check after marking helps. Never used on a phone.
- Geometry: Real spirals on the capitals now, stone foot under the side walls; leaves still coarse from close by.
- Visual: Calmer plaster, stone colour 2.1, room brighter; the side walls stay large and empty.
- Performance: About 110,000 and 31,000 triangles, 4.5 MB; texts clear in both languages.
- Fit in the photo: 1-2 at the stumps, up to 5 at the east wall px, 6-10; 25 at the east wall cm. start of the east wall; the 134 cm of m.json is a false pairing with rubble (score .07 against .09)
- Colour: 2.1 (was 1.5): model a little lighter and more tan than the weathered drums; not visible as a fault.

**Open at the second review** (see the later repairs above)

- Minor: Behind the porch platform the side wall still ends at floor level above empty air
- Minor: Very large empty plaster walls at the sides
- Minor: Marks look alike and stand in one line

Still needed: a test with a phone at the monument.

<a id="petra-treasury"></a>
### The Treasury, Petra

Destination `maan-petra` · Ma'an · **Improved, not approved**

Inspected before by: alignment, experience, geometry, history2, performance, tracking, visual. Reviewed after by: R1.

| | Historical /20 | Alignment /15 | Tracking /8 | Geometry /15 | Look /10 | Performance /6 | Total /74 |
|---|---|---|---|---|---|---|---|
| Before | 11 | 10 | 5.5 | 4 | 4 | 4.3 | **38.8** |
| First review | 17 | 10 | 5.5 | 9 | 8 | 5 | **54.5** |
| Second review | 17 | 11.5 | 6.5 | 9.5 | 8 | 5 | **57.5** |

| Before | After |
|---|---|
| ![before](pictures/petra-treasury-before.jpg) | ![after](pictures/petra-treasury-after.jpg) |

**Historical accuracy: problems and corrections**

- Done: Wing figures painted as birds. Real photograph of the worn figures; named in the note
- Done: Central figure repaired. Real photograph; Isis emblem explained
- Done: Vivid gold, red, blue cannot be switched off. No gold; light red and blue over the real stone. A switch between stone and colour needs shared code (textured models have no evidence levels)
- Done: Scale 2.6 %. Stated as about 3 %, not rescaled
- Done: Date. patch

**Look: problems and corrections**

- Done: Torn sheet without sides. Clean outline, straight base, 0.9 m side
- Done: Vivid gold, red, blue cannot be switched off. No gold; light red and blue over the real stone. A switch between stone and colour needs shared code (textured models have no evidence levels)
- Not done by the repairer: Melted when seen from the side. The scan is a relief, and the recognition map lies on it. A modelled facade would no longer be the measured one. Limit the viewing angle to about 25 degrees in the app
- Done: Baked sunlight. Photograph in even shade

**Shape of the model: problems and corrections**

- Done: Torn sheet without sides. Clean outline, straight base, 0.9 m side
- Not done by the repairer: Melted when seen from the side. The scan is a relief, and the recognition map lies on it. A modelled facade would no longer be the measured one. Limit the viewing angle to about 25 degrees in the app
- Done: No simple level. 10,698 triangles
- Done: Black patch at the urn. Real rock

**Alignment and tracking: problems and corrections**

- Done: Bearing missing. 70 in the patch
- Done: Lower columns 6 % too tall. Width and height of the bent scan corrected with the photograph; depth unchanged
- Done: Scale 2.6 %. Stated as about 3 %, not rescaled
- Not done by the repairer: Recognition file as text; agreement limits. Kotlin, not mine

**Performance and use: problems and corrections**

- Done: No simple level. 10,698 triangles
- Done: Hint without distance. patch
- Done: Wording and photo link. patch
- Not done by the repairer: Recognition file as text; agreement limits. Kotlin, not mine

**Repairs after the first review**

- Done: Recognition map and model describe different shapes. Points moved with straighten() (median .34 m, max 1.05), then with a smooth shift learned from 30 visitor photos (median .28 m, max 1.9), descriptors unchanged. On 57 photos by photographers not used for that: model beside real stone .55 m before, .40 with straighten() alone, .26 now; recognised 33, 30, 31; reprojection 1.8, 2.6, 2.9 px. 109 other pictures: no false recognition. Old file: qa/r2fix/petra/tr/landmarks.before_straighten.json; straighten() alone: moved.json there
- Not done: Flat when seen from the side. Message handled by the main session
- Not done: Guessed colour cannot be hidden. Needs a second texture and a switch in the app
- Not done: Scale uncertain by 3 %. Needs a laser measurement on site

**Repairs after the second review (not scored again)**

- Not done: 0.26 m left between model and stone after recognition. touches recognition data and calibration, which stay as they are
- Not done: Reprojection error rose from 1.8 to 2.7 px of 960. touches recognition data and calibration, which stay as they are; line for TEST_REPORT.md: reprojection error 2.7 px of 960, limit 3.75
- Not done: Guessed colour cannot be hidden. needs a second texture and a change in the app
- Not done: Scale uncertain by 3 %. needs a visit
- Not done: Recognition through a live camera never tried. needs a visit

**Second review**

- Historical: Model and texts unchanged; the 2,000-point relief is the real stone, paint stays told as a guess.
- Alignment: Recognition now puts the model a median 0.26 m from the real stone instead of 0.53 m on photographers never used for the shift; I repeated it with the two groups swapped and got 0.25 m.
- Tracking: Shift test is sound, no false recognition in 109 other pictures (my own run), 31 instead of 33 photos; side warning is in the code with a flicker guard and a unit test; no phone.
- Geometry: Same one-sided relief: good from the front, columns smear from the side; the visitor is now sent back in front.
- Visual: Real photo texture; guessed paint cannot be switched off.
- Performance: 39,452 and 10,698 triangles, 1.1 MB plus 0.6 MB texture; new message clear in both languages.
- Fit in the photo: 4 (overlay in the check photo); about 5 px in a 960 px photo after recognition px, 24; recognition median 26, worst tenth of the photos 41 cm. edges of the upper storey; every point of the façade after recognition
- Colour: Texture is the stone itself; no stone figure exists for it.

**Open at the second review** (see the later repairs above)

- Minor: 0.26 m left between model and stone after recognition
- Minor: Reprojection error rose from 1.8 to 2.7 px of 960
- Minor: Guessed colour cannot be hidden
- Minor: Scale uncertain by 3 %
- Minor: Recognition through a live camera never tried
- Not confirmed: '57 photos by photographers not used': true for the shift only. TEST_REPORT.md line 264 says the shipped descriptors were made from both groups, so 31 of 57 is not a recognition rate for unseen visitors

Still needed: a test with a phone at the monument.

<a id="jerash-nymphaeum"></a>
### The Nymphaeum, Jerash

Destination `jerash-roman-city` · Jerash · **Improved, not approved**

Inspected before by: alignment, experience, geometry, history3, performance, tracking, visual. Reviewed after by: R1.

| | Historical /20 | Alignment /15 | Tracking /8 | Geometry /15 | Look /10 | Performance /6 | Total /74 |
|---|---|---|---|---|---|---|---|
| Before | 14 | 10 | 6.5 | 9 | 6 | 4.3 | **49.8** |
| First review | 16.5 | 12.5 | 6.5 | 12.5 | 8 | 5 | **61** |
| Second review | 17 | 13 | 6.5 | 13 | 8.5 | 5 | **63** |

| Before | After |
|---|---|
| ![before](pictures/jerash-nymphaeum-before.jpg) | ![after](pictures/jerash-nymphaeum-after.jpg) |

**Historical accuracy: problems and corrections**

- Done: Published exedra diameter 8.8 m not mentioned, model recess 11.0 m. Explained in docs/ar/research/jerash-nymphaeum.md: 9.2 m between the recess columns, 10.8 m between piers, 21.6-22.0 m front. Published figures would need -4 % to +9 %; the 8 % statement stays, text now says the figures disagree
- Done: Two of four smaller porch columns missing, side roofs missing. Four columns and two roofed wings; outer columns: place inferred, height hypothetical; wings hypothetical; middle open
- Done: Cipollino too dark. New colour in the palette, slabs of .9 m
- Done: Inlets 17 x 22 cm missing. Drawn in all nine lower niches, INFERRED (not MEASURED as suggested), because the marble round them is gone

**Look: problems and corrections**

- Done: Stone colour. Palette
- Done: Bowl colour. Palette
- Done: Porch gable blank. Blocks under the sloping cornice
- Done: Marble wall one dark band. Lighter marble with slabs

**Shape of the model: problems and corrections**

- Done: Porch open from below. check_one: 0.5 m2 in total seen only from behind (16 before)
- Done: Small gables are loose slabs. Fields below the broken slopes filled; whole gables already closed
- Not done by the repairer: Statues crude. Left plain on purpose: nothing is known of them, hypothetical and hidden with guesses
- Not done by the repairer: Triangles under the ground, slivers. Harmless; hidden by the real paving

**Alignment and tracking: problems and corrections**

- Done: Right end pier and right upper beam marked measured though fallen. Checked on photographs 30 and 68: measured up to 6.9 m, above it inferred; right upper entablature inferred
- Not done by the repairer: Overall size only estimated. Needs one tape measurement on site
- Not done by the repairer: Porch column leans. Two solved photographs disagree (.08 and .31 m), so not modelled; the text says that some columns lean
- Not done by the repairer: No recognition error shown; edge refinement. App code, not mine

**Performance and use: problems and corrections**

- Not done by the repairer: Four passes, loose file, 16-bit indices, text landmarks. Shared code, not mine; draw ranges are already written by write_glb

**Repairs after the first review**

- Done: Far right pier standing only to below its capital. Measured to 8.04 m, the top of the capital. Shaft ends at 6.56 m (was drawn to 6.90 m, so .34 m too high as shaft). The leaves are not drawn, because the capital was set back 3 m too low; the text says so
- Done: Stored point about 2 m too far north. Checked on Esri zoom 19: 1.9 m south, .3 m west. New 32.280562, 35.892214 (patch2). Older images differ by up to 2 m, so stated as good to 3 m
- Done: 8 % size doubt. Own reading 21.3 m on the satellite picture, 21.3 m in the model; sentence added in both languages, 8 % kept
- Not done: Capitals are discs and tongues when near. Shared function solids.round_capital(), being changed by the main session
- Done: Tall shafts more golden. SHAFT 214,184,146 -> 226,194,151; difference to the photo 2.4 -> 1.0

**Repairs after the second review (not scored again)**

- Done: Wall piers and end piers hang above the ground beside the basin when seen from the side. note in both languages, no foot: the real ledge stands there. Text in Q/patch3/jerash-nymphaeum.json
- Not done: Size good to 3-8 %. needs a visit
- Not done: Recognition never tried live. needs a visit

**Second review**

- Historical: Text now says that a satellite picture agrees within 3 % and keeps the 8 % doubt; the lowered capital on the right end pier is explained instead of copied.
- Alignment: Columns, piers, both beams within 2-4 px, the right end pier now to its top; the point is on the feet of the four tall columns.
- Tracking: Façade recognition unchanged, points a median 0.14 m from the model; never on a phone.
- Geometry: Real capitals with spirals and leaves; from the sides the wall piers stand behind the basin on nothing, where real masonry stands.
- Visual: Shafts golden as in the photo, marble, plaster and water convincing; statues still simple.
- Performance: About 106,000 and 33,000 triangles, 4.9 MB: at the upper end.
- Fit in the photo: 2-4 px, 5-10 cm. right edge of the end pier about 3 px (8 cm)
- Colour: 1.6 (was 1.9): shafts and walls right.

**Open at the second review** (see the later repairs above)

- Minor: Wall piers and end piers hang above the ground beside the basin when seen from the side
- Minor: Size good to 3-8 %
- Minor: Recognition never tried live
- Not confirmed: Overall size in metres: supported by satellite, still not taped

Still needed: a test with a phone at the monument.

<a id="amman-temple-of-hercules"></a>
### Temple of Hercules, Amman Citadel

Destination `amman-citadel` · Amman · **Improved, not approved**

Inspected before by: alignment, experience, geometry, history1, performance, tracking, visual. Reviewed after by: R2.

| | Historical /20 | Alignment /15 | Tracking /8 | Geometry /15 | Look /10 | Performance /6 | Total /74 |
|---|---|---|---|---|---|---|---|
| Before | 16 | 12.5 | 4.5 | 8 | 4 | 3.2 | **48.2** |
| First review | 18.5 | 13 | 5 | 13 | 8.5 | 5 | **63** |
| Second review | 19 | 13 | 5 | 13.5 | 9 | 5 | **64.5** |

| Before | After |
|---|---|
| ![before](pictures/amman-temple-of-hercules-before.jpg) | ![after](pictures/amman-temple-of-hercules-after.jpg) |

**Historical accuracy: problems and corrections**

- Done: The Greek dedication on the front beam is missing although it is the best-known find of the temple; the architrave is bare.. two lines of letters after the edition IGLS XXI 2 no. 18, placed after Russell's drawing; only the four letters visible in a photograph are measured, read letters inferred, restored letters hypothetical, gap left empty
- Done: Text says 'The closed room held the god's statue' as a fact.. patch: "may have held a statue of the temple's god"; summary says the name Hercules is not proven
- Done: Capitals are generic: real ones are cut in two blocks, with vegetal scrolls on the abacus, one with a bust of a deity in place of the abacus flower.. joint between the two capital blocks and cut leaves (shared round_capital); the capital with a bust lies loose, its column is unknown, so it is told in the text and not drawn
- Done: Sloping cornice has no dentils and the frieze no joint between its two courses.. tooth row on both slopes, frieze in two courses with a joint
- Done: Finds that tell the story are absent: colossal marble hand and elbow, colonnade of the sacred court.. text note on hand and elbow; court colonnade not drawn, no plan of it was seen

**Look: problems and corrections**

- Done: Long cella walls and platform have no masonry at all. shader masonry .60 x 1.2 m on room walls and platform; shafts, steps and mouldings without block rows
- Done: Stone colour is off: too bright, nearly white in sun; standing shafts are a warm grey. palette
- Done: Gable is an empty triangle. raking cornice in four steps with tooth row; field plain, as only one block of it is known
- Done: Roof and door are one-colour sheets. tile and wood classes, door panels were there already

**Shape of the model: problems and corrections**

- Done: Dark hole and notch where the wide porch roof steps down to the narrow cella roof.. closing wall behind the wide porch roof, and the beam now turns back from the side columns to the room
- Done: The rear gable is a plain triangle without any moulding.. three stepped mouldings on the rear gable, continuing those of the sides
- Done: Capitals too simple for 10 m columns and open underneath.. new shared capital, closed underneath, cut leaves
- Done: 5540 m2 of hidden duplicate faces and 40% triangles seen from nowhere.. 18 boxes per side removed, joints are drawn by the shader; steps without hidden boxes

**Alignment and tracking: problems and corrections**

- Done: Marks are on one line. maxMetres 30; a mark on the column behind was simulated too (.25 instead of .30 m) but not used: the app test and the simulation photo expect the four front columns
- Not done by the repairer: A mark set beside the right stone is not noticed; the building appears in the wrong place with the text "Aligned, usually to within ...". shared code (writer, renderer, app), not in this monument's files
- Done: The usual viewing distance is too far for the marks.. patch viewing.maxMetres 60 -> 30: simulated error at the middle distance .68 -> .30 m (9 in 10)

**Performance and use: problems and corrections**

- Done: English hint: "From the right side, the two tall columns joined by a beam are on your right." "Right side" means correct side here, but it reads as a direction and sends the visitor to the wrong place.. patch viewing.hint
- Not done by the repairer: In the simulation tour the part "Inscribed beam" is labelled "Evidence: found or still standing at the site.", but most of it is not.. label is typed in build_app_demo.py (shared)
- Done: The summary ends with "This has not been checked at the site", which is true of every monument but written only here.. sentence removed from the summary
- Done: Triangles that can never be seen.. each step is now one tread and one riser
- Not done by the repairer: The whole detailed model is sent to the GPU four times for every picture.. shared code (writer, renderer, app), not in this monument's files
- Not done by the repairer: The simulation draws a picture far larger than the phone screen.. shared code (writer, renderer, app), not in this monument's files
- Not done by the repairer: The recognition map is text and larger than the 3D model in the app.. shared code (writer, renderer, app), not in this monument's files
- Not done by the repairer: The file is stored loosely.. shared code (writer, renderer, app), not in this monument's files

**Repairs after the first review**

- Not done: Left front column 9 cm too far right. Not changed: its base fits and the shift grows from 0 at the foot to about 0.15 m at the top of the photograph, but in the point cloud from 59 visitors' photographs the axis stands at x -7.31 to -7.34 from 1.3 to 7.6 m height (model -7.32).
- Done: Broken columns open at the top. Closed with MEASURED faces in column().
- Done: Bottom drum of the right front column is a modern copy, text silent. Sentence in English and Arabic in qa/patch2/amman-temple-of-hercules.json, field parts; the main session has to merge it.
- Done: Dark small carved parts 5 too light. CARVED (155,140,121), two thirds of the way.
- Not done: Underside of the beam about 5 px low. The published column height of 13.37 m is kept.
- Not done: Volutes are flat discs. Shared code, see needsShared.

**Repairs after the second review (not scored again)**

- Done: Thin dark slits between capital leaves. Main cause was in build_amman_hercules.py, not in solids.py: a dark ring at .52 to .535 of the capital height for the joint between its two blocks. The leaves cut it into short slits. Ring removed; the text still tells of the two blocks. A second, weaker cause is in solids.py: see needsShared.
- Not done: Lean of the left front column. Needs the site.
- Not done: Beam underside about 5 px low. Needs the site.
- Not done: Never tested on a phone or on site. Needs the site.

**Second review**

- Historical: The modern drum is now named in both languages
- Alignment: Column feet 1 to 2 px; left front column 8 to 9 px off at the top because it leans; beam underside about 5 px low
- Tracking: Mark method unchanged; simulated error only, 9 in 10 marks: 0.16 m at 12 m, 0.66 m at 29 m. That test is older than the rebuilt model. Never tested on a phone or on site.
- Geometry: Column tops closed, real spirals on the capitals; the lean is not modelled
- Visual: Convincing; thin dark slits between capital leaves from near by
- Performance: 95,162 triangles, 4.33 MB. Never run on a phone.
- Fit in the photo: 9 px, 16 cm. top of the left front column (it leans); its foot fits
- Colour: Mean 1.0: good; dark mouldings 3 too light.

**Open at the second review** (see the later repairs above)

- Minor: Lean of the left front column is not modelled
- Minor: Beam underside about 5 px (9 cm) low
- Minor: Thin dark slits between capital leaves
- Minor: Never tested on a phone or on site

Still needed: a test with a phone at the monument.

<a id="petra-qasr-al-bint"></a>
### Qasr al-Bint, Petra

Destination `maan-petra` · Ma'an · **Improved, not approved**

Inspected before by: alignment, experience, geometry, history2, performance, tracking, visual. Reviewed after by: R1.

| | Historical /20 | Alignment /15 | Tracking /8 | Geometry /15 | Look /10 | Performance /6 | Total /74 |
|---|---|---|---|---|---|---|---|
| Before | 14 | 12 | 3.5 | 8 | 4 | 3.3 | **44.8** |
| First review | 17 | 12.5 | 6.5 | 13 | 7.5 | 5 | **61.5** |
| Second review | 17.5 | 13.5 | 6.5 | 13 | 8 | 5 | **63.5** |

| Before | After |
|---|---|
| ![before](pictures/petra-qasr-al-bint-before.jpg) | ![after](pictures/petra-qasr-al-bint-after.jpg) |

**Historical accuracy: problems and corrections**

- Done: Shaft 1.48 m marked measured. Core 1.30 m measured, stucco inferred. 2.00 m not adopted: the stumps do not show it and the 2003 report was not seen
- Done: Marble stair marked measured. Stone core measured, slabs inferred
- Done: Empty interior. Hall and three-part sanctuary from the board plan; heights hypothetical
- Done: Busts in the frieze. Hypothetical
- Not done by the repairer: Altar missing. No open source for its measured place and size

**Look: problems and corrections**

- Done: Stone colour. Palette, and bare stone where it stands
- Done: Side and back walls blank. Beam slot, ledges round the back, window, coursed stone; stucco panels only where photographs show them

**Shape of the model: problems and corrections**

- Done: Walk roof inside out. New hipped tiled roof
- Done: Back of the roof open. Back gable, closed edges
- Done: No tiles. Tiles 0.45 m apart

**Alignment and tracking: problems and corrections**

- Done: Marks weak from far away. Greatest distance 80 -> 30 m in the patch
- Not done by the repairer: Wrong mark not noticed; limits in ArScene.kt. Kotlin, not mine

**Performance and use: problems and corrections**

- Done: Dead link. patch
- Done: Stairs drawn as 27 full boxes. Tread and riser only
- Done: Feet of the stumps hidden. Hint
- Done: Arabic wording. patch

**Repairs after the first review**

- Done: Stored point 5.5 m too far south. Checked on Esri imagery; 30.329616, 35.440180 in qa/patch2; about 2 m
- Not done: Blocks jump between light and dark. Palette already uses the finest setting; spread is in monument.frag (tone * 0.26) - shared
- Done: Thicker columns in one publication not mentioned. Note in English and Arabic, qa/patch2

**Repairs after the second review (not scored again)**

- Done: A dark half-round hole at the top right of the porch wall, against the sky; not in the photo. It was already there in my first review and I missed it. fifth arch left out of the standing wall only; simple version brought below 35 %
- Not done: Orange light on the inner walls seen through the door is missing. nothing to do
- Not done: Point and marks to be tried. needs a visit

**Check of the serious fault by R1:** solved. The eight half-round tubes that stood on top of the broken big arch are gone, seen from inside the porch, from the visitor's place and close to the right-hand wall top, with only the standing parts shown. The beam holes now sit only in the wall to the left and right of the arch, the arch top is clean, and the old dark hole at the right end has not come back.

**Second review**

- Historical: The visitor now reads that one publication gives 2 m thick columns; everything else as checked before.
- Alignment: Arch, broken wall tops, piers and four stumps within 2-3 px; the point now stands where the porch front is on the satellite picture.
- Tracking: Four stumps of clearly different height, named by features; in one line; no phone.
- Geometry: Closed, tiled, frieze and spirals clean; one leftover dark hole at the top of the right wall.
- Visual: Blocks no longer jump between light and dark, rain streaks look natural, room readable; inside still sober and even.
- Performance: About 96,000 and 34,000 triangles, 4.9 MB, largest of the group.
- Fit in the photo: 2-3; up to 6 at the stairs px, 6-9; 17 at the stairs cm. left end of the stairs, where rubble covers the real ones
- Colour: 2.2 (was 2.1): hue right.

**Open at the second review** (see the later repairs above)

- Minor: A dark half-round hole at the top right of the porch wall, against the sky; not in the photo. It was already there in my first review and I missed it
- Minor: Orange light on the inner walls seen through the door is missing
- Minor: Point and marks to be tried

Still needed: a test with a phone at the monument.

<a id="mafraq-umm-al-jimal-barracks"></a>
### The Barracks, Umm al-Jimal

Destination `mafraq-umm-al-jimal` · Mafraq · **Improved, not approved**

Inspected before by: alignment, experience, geometry, history3, performance, tracking, visual. Reviewed after by: R3.

| | Historical /20 | Alignment /15 | Tracking /8 | Geometry /15 | Look /10 | Performance /6 | Total /74 |
|---|---|---|---|---|---|---|---|
| Before | 13 | 10.5 | 3.5 | 9 | 2.5 | 4.7 | **43.2** |
| First review | 17 | 11.6 | 4.8 | 12.7 | 7.4 | 5.1 | **58.6** |
| Second review | 17.4 | 12.7 | 4.8 | 13.4 | 7.6 | 5.2 | **61.1** |

| Before | After |
|---|---|
| ![before](pictures/mafraq-umm-al-jimal-barracks-before.jpg) | ![after](pictures/mafraq-umm-al-jimal-barracks-after.jpg) |

**Historical accuracy: problems and corrections**

- Done: The chapel has no inside. Butler gives a full plan with sizes and says that three arches (chancel, prothesis and the one from there to the south aisle) still stand. This is the best documented room of the building.. chapel() rebuilt inside from Butler plan ill. 144 and section ill. 170: piers, nave arches, chancel arch, two prothesis arches, north room, slab roof on corbels, plaster, open doors and windows. INFERRED: his heights are too tall and were scaled by .79, the plaster is a lost finish
- Done: Everything is covered in one yellow plaster, labelled inferred. Butler attests plaster everywhere, but of two kinds: ordinary (nearly gone) and a hard white kind in bands and discs on smooth stone, probably for painting. He and de Vries call the smooth, polished-looking masonry of tower and west block the special quality of the place, and it is now invisible.. walls are basalt masonry; the tower above the ledge and the west block are fine cut stone; the two pale bands stay (they are still there, MEASURED); plaster only inside the chapel; text says that the walls were plastered and that the colour is unknown
- Done: The four boxes at the top of the tower carried a large cross and the name of an archangel each (Michael, Gabriel, Raphael, Uriel). Only the cross is there, and the app has no note about any part of this building.. names cut on the boxes, INFERRED; side of each read in Littmann 1913 nos. 245-248 (Gabriel east, Michael west, Uriel north; Raphael south). Also his lines 249-253 on the tower. The app did have notes for this building, so that half of the finding is wrong
- Done: North side rooms and the big south-east room had wide girder arches; only one arch opening is built in the yard, the rest is flat wall with small doors.. said in the note "Rooms around the yard"; the arches lie inside closed rooms and are not modelled
- Not done by the repairer: Evidence document says that Butler gives 33.5 x 55.5 m. His text gives 33.75 x 55 m; the other figure is on his plan.. docs/ar/RECONSTRUCTION_EVIDENCE.md is not mine: write 33.75 x 55 m (text), 33.50 x 55.50 m (plan). Both figures are in the new research note

**Look: problems and corrections**

- Done: All walls are plastered from ground to top, although only traces of plaster were found, and neither its extent nor its colour is known; the basalt masonry, the character of the place, disappears. as 1
- Done: Without joints the 50 m walls have no scale. as 9
- Done: Stone colour is off: must equal the other three Umm al-Jimal buildings. palette: BASALT 115,106,97 as in the other three; smooth stone 124,115,103
- Done: Court is bare. the balcony goes on over the stair as on the photographs of 1905 and today, doors are open, slab ends run along the fronts. The yard itself stays empty: nothing in it is recorded

**Shape of the model: problems and corrections**

- Done: Outer walls and towers have no stone joints at all; the building reads as smooth plaster.. shader joints on all walls
- Done: Windows are bare square holes and the string course a flat dark strip.. ledges are boxes 7-8 cm proud. No iron grilles and no window frames: the photographs show plain square openings, no source has a grille
- Done: The defence boxes are plain blocks.. they stood on two brackets with the floor open between them already; cross and name added
- Not done by the repairer: Only 17% of the triangles can be seen from the visitor area.. the unseen part is mostly the court and its rooms, which the 3D viewer and the simulation show; the whole model has 46,902 triangles

**Alignment and tracking: problems and corrections**

- Done: Mark 1 "the right-hand edge of the tall tower" points to two different edges. patch: "the front right corner of the tall tower, the edge nearest to you"
- Done: Surviving top of the chapel front is drawn too high. CHAPEL_EAST and the end of the north side lowered as measured
- Done: Marking error is large at the usual distance. patch: maxMetres 40, hint 30 to 40 metres
- Not done by the repairer: A mark set beside the right stone is not noticed; the building appears in the wrong place with the text "Aligned, usually to within ...". ArScene.kt (app code): not mine. The names of the marks were made clearer where they could be mixed up.

**Performance and use: problems and corrections**

- Not done by the repairer: The 3D viewer can never show the whole fort on an upright phone.. framing of the 3D viewer is app code
- Done: The file is stored loosely.. solved by the new write_glb (packed file)

**Repairs after the first review**

- Done: Measured window in the chapel front is solid wall. removed
- Done: Side wall of the chapel .7 m too high, .5 m too long. all chapel walls redrawn from the full-size photo; its long walls run at a slant of 1.2 m on 13.3 m (photo, Butler width, OSM)
- Done: Three windows 25-45 cm too far left. the wall is the south wall of the chapel seen from inside; windows, door and slanted reveals read again
- Not done: Map position, two sources differ by 3.5 m. as told: only a reading on site decides
- Done: Joints like modern blocks. tone and width are shared (done by main session); here rows .48 m, chapel .33 m, rough, uneven
- Done: Standing walls were thin sheets when guesses are hidden (found here). back faces and broken tops

**Repairs after the second review (not scored again)**

- Done: Blocks twice as long as the real ones in the chapel front. mean length .75 -> .45 m for the chapel (LATER) only; marks and tower edge untouched
- Not done: Marking error stays large (9 in 10 within .54 m). needs a test on site
- Not done: Map position: two sources differ by 3.5 m. needs a reading on site
- Not done: Never tried on a phone or at the monument. needs a visit

**Second review**

- Historical: Text tells which chapel walls stand and what fell; EN and AR agree.
- Alignment: Chapel, its three windows and the tower fit within 1-4 px; map sources still differ by 3.5 m.
- Tracking: Unchanged: 0.31 m median, 0.54 m for 9 in 10, the weakest of the group.
- Geometry: Chapel redrawn, standing walls closed; no floating parts found in the yard.
- Visual: Colour within 1.5; blocks longer and more even than the real ones.
- Performance: 2.3 MB, 51,000 triangles.
- Fit in the photo: 2 px, 4 cm. chapel front, broken edge and side wall 0-4 px; windows 1-3 px; tower corner 1-3 px
- Colour: Weighted 1.5.

**Open at the second review** (see the later repairs above)

- Minor: Marking error stays large (9 in 10 within 0.54 m)
- Minor: Map position: two sources differ by 3.5 m
- Minor: Blocks are about twice as long as the real ones, which are nearly square in the chapel front
- Minor: Never tried on a phone or at the monument

Still needed: a test with a phone at the monument.

<a id="mafraq-umm-al-jimal-west-church"></a>
### The West Church, Umm al-Jimal

Destination `mafraq-umm-al-jimal` · Mafraq · **Improved, not approved**

Inspected before by: alignment, experience, geometry, history3, performance, tracking, visual. Reviewed after by: R3.

| | Historical /20 | Alignment /15 | Tracking /8 | Geometry /15 | Look /10 | Performance /6 | Total /74 |
|---|---|---|---|---|---|---|---|
| Before | 15 | 11.5 | 4 | 7 | 4 | 4.5 | **46** |
| First review | 16.6 | 12.7 | 5.3 | 13 | 7.2 | 5 | **59.8** |
| Second review | 17.3 | 13.1 | 5.3 | 13.4 | 7.2 | 5.1 | **61.4** |

| Before | After |
|---|---|
| ![before](pictures/mafraq-umm-al-jimal-west-church-before.jpg) | ![after](pictures/mafraq-umm-al-jimal-west-church-after.jpg) |

**Historical accuracy: problems and corrections**

- Done: Carved crosses: the same black cross in a disc sits at the foot of all eight arches of the standing row and counts as measured. Butler says that only some arches have them and that the signs differ; the evidence document admits that the design is simplified. The fine crosses on the doors beside the apse are missing.. only the cross Butler shows (last arch before the apse, side facing the west door, ill. 164) is MEASURED, the others INFERRED; raised cross in a ring in the colour of the stone; two more on the doorways beside the apse (de Vries p. 31). Butler calls them discs with a cross "and other Christian emblems": said in the note
- Done: The altar area is empty: no altar, no screen, while the Cathedral of the same town, by the same project, has both. The church had a raised apse with bench, so the two are safe as types.. altar and low screen, HYPOTHETICAL, same parts as in the Cathedral
- Done: The three steps are the same light colour as the floor and cannot be seen; stone of this church is basalt.. steps in basalt colour
- Done: No notes on the parts and no word that a tomb and a sarcophagus stood by the porch, that the apse was later walled off, or that Butler saw cement patches in the old mosaic.. the notes did exist, with tomb and sarcophagus; added: apse walled off later, cement patches
- Done: Main roof has bright orange tiles; the document says that no remains were reported. It is rightly a guess but the strongest colour of the picture.. duller tile colour, HYPOTHETICAL

**Look: problems and corrections**

- Done: Stone colour is off: too dark: in sun the real wall is a warm mid grey-brown. palette 115,106,97
- Done: Every stone has the same tone; the real wall changes from grey to brown from stone to stone. masonry shader changes tone from stone to stone
- Done: Doors and windows have no frames that stand out. lintels and posts 3.5 cm proud at the doors; the small windows of Butler ill. 164-165 have no frames
- Done: Orange roof fights with the dark walls. as 4

**Shape of the model: problems and corrections**

- Done: Dark vertical strips at wall ends and corners.. shared fix, rebuilt
- Done: The shipped model is out of date: joint lines stop .35 m from every opening.. rebuilt
- Not done by the repairer: Towers and the aisle top are open boxes seen from above, and the roof of the east apse is missing.. finding is not right: towers have a slab roof 0.5 m below the parapet, aisles and apse have flat slab roofs; Butler's section shows a flat terrace over the apse, no half cone. Seen from above in fix_wc.png
- Done: The door is a flat black slab and the windows are blank squares.. doors are planks with iron (HYPOTHETICAL in the text). Windows are real openings; no grilles, none is reported
- Not done by the repairer: 47% of the triangles are seen from nowhere.. the unseen part is the inside, which the 3D viewer shows; 49,070 triangles

**Alignment and tracking: problems and corrections**

- Done: Openings and arch edges lie up to 10 px to the right of the real ones. camera solved again from 31 points in three photographs; arches, pillars and windows corrected, edges within 3 px
- Done: The three pillar marks need a side that is clear only at the top. patch: "at the height where the arch begins"
- Not done by the repairer: A mark set beside the right stone is not noticed; the building appears in the wrong place with the text "Aligned, usually to within ...". ArScene.kt (app code): not mine. The names of the marks were made clearer where they could be mixed up.

**Performance and use: problems and corrections**

- Not done by the repairer: In the simulation tour the part "Upper windows" is labelled "Evidence: found or still standing at the site.", but most of it is not.. build_app_demo.py is not mine: set the evidence of "Upper windows" to about 0.6
- Not done by the repairer: The caption promises walls "around the row of arches that still stands", but the new outer wall hides those arches completely.. build_app_demo.py line 68 is not mine. EN: "The outer walls, roofs and towers return. The arches that still stand are now inside, behind the wall." AR: "تعود الجدران الخارجية والسقوف والأبراج، وتصبح الأقواس القائمة اليوم في الداخل خلف الجدار."
- Done: Geometry spent on thin joint lines, which are smaller than a pixel from far away.. joint geometry removed; the shader draws the joints
- Not done by the repairer: The simulation draws a picture far larger than the phone screen.. page of the simulation: not mine
- Done: The file is stored loosely.. solved by the new write_glb (packed file)

**Repairs after the first review**

- Done: North-west corner marked measured, gone in 2025. inferred now; measured only up to z -9.0 (3.9 m) and a foot of .5 m beyond; north side wall measured only at its east end
- Done: Main basalt 4-5 levels too dark. (121,111,101) -> (131,120,108); now 1.8 too dark, whole photo 1.0
- Done: Upper wall drawn as neat blocks. own tone above the slab ledge, rows .35 m, rough
- Not done: Interior very dark. shared light, main session

**Repairs after the second review (not scored again)**

- Done: Main basalt 4.7 levels too dark. three basalt tones 4-5 levels lighter; difference 3.2 -> 2.2
- Not done: Upper wall squarer and more even than the rubble in the photo. measured: real rows .36 m, stones about .5 m; shorter stones (.38, .43) tried and further from the photo. Uneven outlines need the shared stone pattern, already at 'rough'
- Not done: Map position: two sources differ by 3.5 m. needs a reading on site
- Not done: Never tried on a phone or at the monument. needs a visit

**Second review**

- Historical: The lost north corner is told in the text and no longer marked as standing.
- Alignment: Arches, ledge, front and east end fit within 1-4 px.
- Tracking: Unchanged: 0.19 m median, 0.34 m for 9 in 10.
- Geometry: Closed and complete; light line under the west door sill.
- Visual: Main basalt still 4.7 too dark; hall dark but arches and floor can be read.
- Performance: 2.6 MB, 52,000 triangles.
- Fit in the photo: 2 px, 7 cm. arches 1-3 px, upper wall steps 1-4 px, west front door and windows 1-3 px
- Colour: Weighted 3.5: main basalt (131,120,108) 4.7 too dark on 1,871 patches with the new light; the repairer measured 1.8 with the old light.

**Open at the second review** (see the later repairs above)

- Minor: Main basalt 4.7 levels too dark
- Minor: Upper wall still squarer and more even than the rubble in the photo
- Minor: Map position: two sources differ by 3.5 m
- Minor: Never tried on a phone or at the monument
- Not confirmed: Main basalt too dark: not gone after the new light

Still needed: a test with a phone at the monument.

<a id="irbid-gadara-octagonal-church"></a>
### The Octagonal Church, Umm Qais

Destination `irbid-umm-qais` · Irbid · **Improved, not approved**

Inspected before by: alignment, experience, geometry, history3, performance, tracking, visual. Reviewed after by: R3.

| | Historical /20 | Alignment /15 | Tracking /8 | Geometry /15 | Look /10 | Performance /6 | Total /74 |
|---|---|---|---|---|---|---|---|
| Before | 10 | 13 | 3.5 | 9 | 4 | 2.8 | **42.3** |
| First review | 17 | 12.7 | 5.3 | 12 | 7.6 | 4.6 | **59.2** |
| Second review | 17.8 | 12.9 | 5.3 | 12.8 | 7.3 | 4.6 | **60.7** |

| Before | After |
|---|---|
| ![before](pictures/irbid-gadara-octagonal-church-before.jpg) | ![after](pictures/irbid-gadara-octagonal-church-after.jpg) |

**Historical accuracy: problems and corrections**

- Done: Stepped half circle turned by 180 degrees. Rebuilt as a small masonry apse that bulges east to the pale pillar, open to the west, two steps inside (levels 0, 30, 54 cm on the plan)
- Done: Invented wheel pattern on the floor. Fields of tiles read off the plan; measured only where drawn
- Done: Objects of the eastern recesses missing. Reliquary, graves, hexagonal pillar, step, sill, screens, partition; graves and pillar inferred because their layout or width is not published
- Done: Low walls too thin and labelled wrongly. 0.94 m wide, 0.20 m measured, rest hypothetical
- Done: Labels: bases B7/B8, cross painted red, basalt courses. Base blocks B7/B8 inferred, the standing shafts stay measured; cross cut into the stone; courses measured only on the west wall
- Done: Marble facing and wall mosaic. Marble to 2 m and a mosaic band in the recesses, hypothetical, named in the text

**Look: problems and corrections**

- Not done by the repairer: Main view is a long wall that hides the ring. The building did have closed walls. Hiding guesses now lowers them to 2.4 m or less and shows the ring; a cut-away or a start point inside is a matter of the shared viewer
- Not done by the repairer: Basalt and limestone play reduced to a dark foot. Only two basalt courses under limestone are recorded; more would be invented. Threshold and door frames are basalt
- Done: Windows without grille, sky under doors, stone colour, block size. Grilles hypothetical, thresholds added, measured colours used

**Shape of the model: problems and corrections**

- Done: Wall tops poke through the roof. Outer walls and upper walls end 0.16 m lower; the roof runs into the upper wall
- Done: Shipped model out of date; floor pieces face down. Rebuilt; surfaces seen only from behind: 1.7 m2 in slivers at window edges
- Done: Windows without grille, sky under doors, stone colour, block size. Grilles hypothetical, thresholds added, measured colours used

**Alignment and tracking: problems and corrections**

- Not done by the repairer: Wrong mark not noticed; accuracy text; four passes; file packing. Shared app code, not mine

**Performance and use: problems and corrections**

- Done: Text says as fact that arches stood there. Summary corrected EN and AR. The simulation caption is not in my files: use the wording proposed in experience.json
- Done: Outer walls stand at full height when guesses are hidden. Everything above 2.70 m is hypothetical
- Done: Foot of the level mark hidden from the standing place. Level taken from the back column; hint now 14 to 18 m from the middle
- Not done by the repairer: Wrong mark not noticed; accuracy text; four passes; file packing. Shared app code, not mine

**Repairs after the first review**

- Done: Western recesses open at the foot; standing basalt pokes through plaster and marble of the south-west recess. Half round floor laid in both; basalt pieces end just under the marble and are 12 cm thinner over their last 30 cm behind the recess (shots/r4/oct_before.png, oct_a.png)
- Done: East wall labelled measured where only an overgrown slope is seen. Inferred up to 2.7 m, hypothetical above; note and part text EN/AR corrected
- Done: Simulation caption out of date. New EN/AR text in patch2/irbid-gadara-octagonal-church.captions.json, to be merged
- Not done: South wall 0.5 m above the blocks. Checked by projection: the band 0 to .45 m lies on the row of blocks along x -11 to 9; only their feet lie up to .3 m lower (match/fix/r4/o3.jpg). Not changed
- Done: Low walls are thin skins. Tops from the shared solid(); backs, ends and tops of the recess walls in the script, measured
- Done: Reddish hairlines beside the recesses. Neighbouring plaster ended 3 cm before the corner; now 5.30 instead of 5.25 and the slanting plaster 3.90
- Not done: Basalt 8 levels too light in this photo. Second photo shows middle grey basalt; needs simulation_match.py --light, main session

**Repairs after the second review (not scored again)**

- Done: Limestone 7 too dark, basalt 6 too light in the simulation. limestone (210,190,161) -> (215,195,166). Basalt unchanged: the sunlit second photograph shows middle grey, it is near black only in this one
- Done: Standing wall left of the west door twice as thick as real, .4 m too far left. only the inner row (.39 m) is measured, the rest inferred; steps and ends read again, now within 2-3 px
- Done: Light hairline between plaster edge and stone in the south-west recess. plaster and stone shared the same 2 cm; the edge is stone now
- Not done: Wall height, arches and windows: final report of 2015 not seen. source needed
- Not done: Never tried on a phone or at the monument. needs a visit

**Second review**

- Historical: East wall is no longer called measured, note and caption say what is a guess, EN and AR agree.
- Alignment: Columns, west door and low walls lie on the stone within 1-3 px; wall beside the west door is drawn too thick.
- Tracking: Unchanged: 0.18 m median, 0.41 m for 9 in 10.
- Geometry: Recesses have a floor and nothing pokes through; low walls have tops and ends.
- Visual: Limestone is now 7 levels too dark and basalt 6 too light in the photo; hall is readable.
- Performance: 5.1 MB, 98,000 triangles.
- Fit in the photo: 2 px, 4 cm. columns 0-2 px; low south wall on its row of blocks; wall left of the west door about 20 px (0.4 m) too thick
- Colour: Weighted 5.5: limestone (210,190,161) 7.3 too dark, basalt 6.2 too light, door blocks 7.2 too light.

**Open at the second review** (see the later repairs above)

- Minor: Colours in the simulation: limestone 7 too dark, basalt 6 too light after the new light
- Minor: The standing wall left of the west door is about twice as thick as the blocks that stand there and sticks out 0.4 m to the left
- Minor: Light hairline between plaster edge and stone seat in the south-west recess
- Minor: Wall height, arches and windows: final report of 2015 not seen
- Minor: Never tried on a phone or at the monument

Still needed: a test with a phone at the monument.

<a id="madaba-mount-nebo-basilica"></a>
### The Basilica of Moses, Mount Nebo

Destination `madaba-mount-nebo` · Madaba · **Improved, not approved**

Inspected before by: alignment, experience, geometry, history1, performance, tracking, visual. Reviewed after by: R4.

| | Historical /20 | Alignment /15 | Tracking /8 | Geometry /15 | Look /10 | Performance /6 | Total /74 |
|---|---|---|---|---|---|---|---|
| Before | 11 | 12 | 5.5 | 10 | 3.5 | 3.7 | **45.7** |
| First review | 17.5 | 13.5 | 6.5 | 12.5 | 7 | 3.5 | **60.5** |
| Second review | 17.5 | 13.5 | 6.5 | 13 | 7.5 | 3.5 | **61.5** |

| Before | After |
|---|---|
| ![before](pictures/madaba-mount-nebo-basilica-before.jpg) | ![after](pictures/madaba-mount-nebo-basilica-after.jpg) |

**Historical accuracy: problems and corrections**

- Done: North hall note contradicts the stage shown. note now says that the mosaic of 530/531 was already buried about a metre below
- Done: Aisle mosaics are an invented net. drawn after Bianchi 2021, fig. 14: vine and double key borders, four fields, panels between the columns; simplified, INFERRED. The note says so
- Done: Capitals are plain baskets tagged measured. Corinthian, INFERRED on all columns
- Done: Nave floor and side rooms have plain slabs labelled inferred. nave floor HYPOTHETICAL with the key band whose pieces were found; font and two round inscriptions in the baptistery, INFERRED, without readable text
- Done: Pulpit and painted letters not mentioned. six-sided pulpit base at its place on the plan, body INFERRED; painted Syriac letters in the note
- Done: Sky shows through the clergy steps and the north hall. closed; also under the apse floor and the side doors

**Look: problems and corrections**

- Not done by the repairer: Nave is dull grey. indoor light of the app and gallery: not my file. Plaster and floor of the model are pale now
- Done: Continuous red dado. removed: only loose bits are reported, the note says so
- Done: Mosaics are an example pattern. see above
- Done: No glass mosaic in the apse. plain gold half-dome, HYPOTHETICAL
- Done: Stone colour too yellow. palette from the photo measurement

**Shape of the model: problems and corrections**

- Done: Light lines between nave wall and aisle roof. aisle roof runs .15 m into the wall
- Done: Shipped model out of date. rebuilt
- Done: Apse shows flat facets. more steps, shared church.py
- Done: No joints on some walls. joints come from the stone material

**Alignment and tracking: problems and corrections**

- Done: Marks repeat at the spacing of the columns. fourth mark is now the old column on the right of the apse, which occurs once
- Done: Stored point 13 m from the origin. 31.767999, 35.725567 with source
- Done: Apse, side walls and west wall tagged as found plaster. the standing walls are bare stone in the photo: now stone, MEASURED, with a separate skin of plaster, INFERRED
- Done: Clergy steps tagged measured although the middle is gone. INFERRED; only two broken ends stand
- Not done by the repairer: A mark set beside the stone is not noticed. ArScene.kt / Registration.kt: not my file
- Done: Anchors close together. two more anchors 14 m into the church

**Performance and use: problems and corrections**

- Done: Egeria reads as a Muslim pilgrim. changed
- Done: Summary does not say what is a proposal. changed in both languages
- Not done by the repairer: Four passes, loose file, demo canvas. not my file

**Repairs after the first review**

- Done: Apse wall drawn at one height. South end now 0.42 m higher, from 58 degrees off the axis on, as in the photo (plan: 2.96 to 3.40 m).
- Done: Clergy steps end about 0.5 m too far in. Tread 0.28 m instead of 0.36: broken ends on the north side fit within 2 px. The south ends are still about 0.4 m off (the stones there may have been set up again).
- Done: Thin line of sky between porch floor and west wall. Outer walls now reach down to the ground, 0.14 m below the floors.
- Not done: Heavy model. Triangles 103,453 -> 97,171 (4.65 MB), within the budget of 110,000. Most of the rest are the 16 capitals in shared code.
- Done: Shafts a little greyer than the real ones. WARM (184,165,137) -> (188,165,131); colour difference 1.8 -> 1.0.
- Not done: Two nearest shaft tops about 5 cm above the broken edge. Heights are the plan's; the other shafts fit within 1-4 px. Not bent for one photo.
- Not done: Plaster looks dirty. Shared surface code, handled by the main session.
- Not done: 25% of 0.5 m marking mistakes pass. Needs a phone.

**Repairs after the second review (not scored again)**

- Done: Thin plaster wall slip stands free between the roofs at the north chancel corner. Roof and outer wall over the side recesses go on to the wall between aisle and sanctuary, on both sides; the wall no longer stands free between the roofs.
- Done: Heavy model. 97,171 to 94,725 triangles, 4.75 to 4.60 MB: the two columns in the corners of the apse. The 16 capitals of the nave stay: they are seen from nave and aisle.

**Second review**

- Historical: Unchanged since the first review: plan and OSM outline agree, rebuilt parts labelled.
- Alignment: Shafts 1-4 px on the photo, apse now stepped as in the photo; the two nearest shaft tops stay 8-12 px off.
- Tracking: Marking rerun: median 0.05 m, 9 in 10 below 0.11 m, 25% of 0.5 m mistakes pass. Never tried on a phone.
- Geometry: Porch floor closed, apse stepped, round-headed windows; one wall slip and hairlines remain.
- Visual: Plaster is clearly calmer and warmer, room brighter; still flat, stone benches dark.
- Performance: 97,200 triangles, 4.75 MB.
- Fit in the photo: 3 px, 3 cm. shafts 1-4 px, two nearest tops 8-12 px (5 cm), raised south end of the apse 1-4 px
- Colour: My patches on five shafts: hue within 3 steps, lightness -6 to +4 (light in the photo changes from column to column); numbers 2.0 and 3.0. The nearest right shaft is yellower in the photo.

**Open at the second review** (see the later repairs above)

- Minor: Thin plaster wall slip stands free between the roofs at the north chancel corner
- Minor: Heavy model
- Minor: 25% of 0.5 m marking mistakes pass; never tried on a phone

Still needed: a test with a phone at the monument.

<a id="madaba-machaerus-royal-courtyard"></a>
### Royal Courtyard of Machaerus, Mukawir

Destination `madaba-mukawir` · Madaba · **Improved, not approved**

Inspected before by: alignment, experience, geometry, history1, performance, tracking, visual. Reviewed after by: R4.

| | Historical /20 | Alignment /15 | Tracking /8 | Geometry /15 | Look /10 | Performance /6 | Total /74 |
|---|---|---|---|---|---|---|---|
| Before | 15 | 10.5 | 4.5 | 9 | 4.5 | 3.4 | **46.9** |
| First review | 16 | 11 | 5 | 11.5 | 6.5 | 3.5 | **53.5** |
| Second review | 16 | 11.5 | 5 | 12 | 7 | 3.5 | **55** |

| Before | After |
|---|---|
| ![before](pictures/madaba-machaerus-royal-courtyard-before.jpg) | ![after](pictures/madaba-machaerus-royal-courtyard-after.jpg) |

**Historical accuracy: problems and corrections**

- Done: Text says the wall colours are not published. note now names the more than 300 painted pieces and 500 plaster mouldings. The colours themselves (book Machaerus III) could not be read, so the band stays an example
- Done: Published plaster ornament absent. framed panels with four-petal flowers, HYPOTHETICAL, and told in the note
- Done: Fluted plaster of the standing column tagged measured. the column is now seven bare drums, MEASURED; the white plaster in front of it is INFERRED
- Done: Doric or Ionic not told. one sentence in the note on the columns

**Look: problems and corrections**

- Done: Visitor starts behind two smooth grey shafts. the shafts have the same white fluted plaster as the others; they look grey in the first view because they stand in shade. The hint asks for 4 to 6 m distance, because that column is the best mark
- Done: Dark red wall band. (112, 82, 70), HYPOTHETICAL
- Done: Back walls blank. panels, see above
- Done: Stone colour. palette from the photo measurement

**Shape of the model: problems and corrections**

- Done: Four outer corners open. walls closed at the corners; check_one.py: 47 -> 0.0 m2
- Done: Two of four roof slopes without ribs. shared roof_face draws them on all four now
- Done: Outer walls blank, doors without leaves. stone with joints outside, plank doors, both HYPOTHETICAL
- Done: Throne niche is a box outside. half-round shell with a low roof

**Alignment and tracking: problems and corrections**

- Done: Marks give a poor position. minMetres 4. The second standing column cannot be used before its place is measured on site
- Done: Capital too wide and high. worn capital 0.80 m wide, top 3.70 m, read from the photo; whole capital in plaster INFERRED at 3.80 m
- Done: Walls tagged measured to 0.5 m where the photo shows only a line of stones. found up to 0.15 m, 0.5 m only beside the niche
- Done: Paving of the court tagged measured although it is modern. INFERRED
- Done: White feet of nine columns tagged measured. only their marks on the paving are MEASURED now
- Not done by the repairer: A mark set beside the stone is not noticed; uncertainty at the origin. ArScene.kt / Registration.kt: not my file

**Performance and use: problems and corrections**

- Done: Marks ask for the middle of edges. marks: edges; "the middle of" only in the name of the column
- Done: Summary does not say what is left. one sentence in both languages
- Done: Arabic words. changed as asked
- Not done by the repairer: Four passes, loose file. write_glb, MonumentMesh: not my file

**Repairs after the first review**

- Not done: Three of four marks are corners of low walls 20-24 m away. No better mark in the evidence at hand. The second standing column is not placed well enough (published section and photographs differ by 0.6-2.3 m across the court), stands behind the place where the visitor marks, and in the marking calculation it would not help: 9 in 10 within 0.26-0.30 m instead of 0.32, and accepted 0.5 m mistakes rise from 62% to 98%. Needs a measurement at the site: second column, original base, niche corners.
- Done: Framed panels and flowers read as cracks. Mouldings 0.06 m deep with sloping sides, flowers 1.5 times larger and twice as deep; still hypothetical.
- Done: Strip under the columns MEASURED along whole sides. Found only where prints or the base were found: north-west row, first half of the north-east row, 1.2 m round the standing column.
- Done: Dark band a strong invented accent. (112,82,70) -> (172,144,124), stays hypothetical.
- Done: Standing column one even tone. Drums 1 and 4 and the capital redder, as in the photo; colour difference 1.5.
- Not done: Visitor starts behind two shafts. The published spacing is 2.07 m; from the only place with a view of the standing column two columns stand in front. Not a fault of the model.

**Repairs after the second review (not scored again)**

- Done: Brown band still dominates and is invented. The painted band is now close to the colour of the plaster (205,190,168); it stays hypothetical and no longer reads as a finding.
- Done: Flowers in the panels look like crossed blades. Six rounded petals and a button instead of four sharp blades; hypothetical as before. Triangles 87,311 to 77,857, 3.37 to 3.11 MB.

**Second review**

- Historical: Unchanged; found strips are now limited to the places where prints were found, which is more honest.
- Alignment: Standing column 1-3 px all round; the wall feet behind it cannot be confirmed, position good to 20-30 m.
- Tracking: Marking rerun: median 0.14 m, 9 in 10 below 0.32 m, 59% of 0.5 m mistakes accepted. I accept the repairer's calculation that the second column would not help from this standing place. Never tried on a phone.
- Geometry: Frames of the panels are real mouldings now; the flowers in them read as crossed blades.
- Visual: Standing column has the redder drums of the photo; calmer plaster. The brown band stays strong.
- Performance: 3.4 MB, about 87,000 triangles.
- Fit in the photo: 2 px, 3 cm. standing column 1-3 px; joints of the drums 0-3 px; low walls behind lie on loose stones, no clear edge within 20 px
- Colour: Weighted 2.3: drums 1 and 4 match; the real shaft has brown repair patches which are not drawn (correct to leave out).

**Open at the second review** (see the later repairs above)

- Major: Three of the four marks are weak low corners 20-24 m away; half-metre mistakes often pass
- Minor: Brown band still dominates and is invented
- Minor: Flowers in the panels look like crossed blades
- Minor: Position only good to 20-30 m
- Not confirmed: Dark band: colour value was lightened, but on the shaded wall it still reads as the darkest thing in the court (ma_1.png)

Still needed: a test with a phone at the monument.

<a id="amman-qasr-al-abd"></a>
### Qasr al-Abd, Iraq al-Amir

Destination `amman-qasr-al-abd` · Amman · **Improved, not approved**

Inspected before by: alignment, experience, geometry, history1, performance, tracking, visual. Reviewed after by: R2.

| | Historical /20 | Alignment /15 | Tracking /8 | Geometry /15 | Look /10 | Performance /6 | Total /74 |
|---|---|---|---|---|---|---|---|
| Before | 14 | 12 | 4 | 10 | 5 | 3.1 | **48.1** |
| First review | 16 | 12.5 | 5 | 10.5 | 6 | 4.5 | **54.5** |
| Second review | 16.5 | 13 | 5 | 11.5 | 7 | 4.5 | **57.5** |

| Before | After |
|---|---|
| ![before](pictures/amman-qasr-al-abd-before.jpg) | ![after](pictures/amman-qasr-al-abd-after.jpg) |

**Historical accuracy: problems and corrections**

- Done: Panther drawn as a lion with a mane. Own shape: spotted, no mane, open mouth, raised paw; place from the photo
- Done: All large animals the same lion. Lion at each corner with one head for two bodies, lioness with cub beside him; measured only where they stand
- Done: Capitals drawn as plain baskets, labelled measured. The standing ones really are uncut blocks: drawn like the photo, not carved
- Done: Lion course wholly measured. Only the pieces that stand
- Done: Painted stucco in the south hall. Shown as inferred, pattern marked as a guess in the texts

**Look: problems and corrections**

- Done: Stone far too orange. Palette; dE 5.0 for the wall, 1.6 for dressed stone
- Done: Faces of the great blocks flat. Raised faces and real joints where the photo shows them; the other sides repeat them as inferred
- Done: Painted stucco in the south hall. Shown as inferred, pattern marked as a guess in the texts

**Shape of the model: problems and corrections**

- Done: Corner roofs cut off; animals with stepped outlines. Roofs reach the back wall; own carving function with smooth outline
- Done: Patchwork roof, thin triangles. Low edge round the flat roof; joint strips now real joints

**Alignment and tracking: problems and corrections**

- Not done by the repairer: Mark beside the right stone not noticed. ArScene.kt is shared code
- Done: Corner lions and relief blocks beside the real ones. Moved to the real places; largest distance 1.4
- Done: Coordinates, viewing distance. Model origin; 12 to 25 m
- Done: Two more anchors. Two ground points 14 m to each side; their height is read off the photo on the west side and estimated on the east side

**Performance and use: problems and corrections**

- Done: Marks ask for the middle of an edge. marks = edges, own level text in both languages
- Done: Lake told in two ways. Summary and timeline say 'probably surrounded by an artificial lake'
- Not done by the repairer: Tour label of the part Lions. build_app_demo.py is shared code
- Not done by the repairer: Model sent four times per picture. Shared code; this script only keeps the budget
- Not done by the repairer: File stored loosely, 16-bit indices. Shared code

**Repairs after the first review**

- Done: Corner lions look like toys. All animals carved again as closed shapes in build_amman_qasr_al_abd.py (lion_body, corner_head, lioness, panther, eagle); no loose ears or balls. Looked at in renders with and without the rebuilt parts.
- Done: Complete lion head labelled as found where the photo shows a broken block. Heads are INFERRED at all four corners. The rough lumps at the north-west and south-west corners are MEASURED, size read from two photographs; the broken chest behind the head is shown.
- Done: West cornice 0.15 to 0.2 m too low near the corner. Checked against a second photograph (Carole Raddato, 38573870064): top 6.15 to 6.38 m, mean 6.25. The published 6.25 m stays, so the match photograph still shows about 8 px there.
- Done: Wall colour too dark. (199,184,145) to (207,191,149), two thirds of the way; mean colour difference in the photograph 0.8. Browner and paler blocks added.
- Done: Upper posts of the south side float in the check view. The course below the standing posts is MEASURED. On the south-east block only stumps stand, so those posts are INFERRED.
- Not done: Brown stains and pale streaks missing. Differs block by block now; stains inside a block need the shared shader.
- Done: Lioness of the west wall stood 0.5 m too far south (found during repair). Moved after two photographs.

**Repairs after the second review (not scored again)**

- Done: About 18 m of cornice with teeth hung over lost wall on the east side. East wall read again in two photographs. Cornice bands and teeth between z -31.3 and -9.4 are INFERRED; the east lion and lioness end where their slabs end. Rendered with --min .9 from all four sides: no measured band hangs over lost wall.
- Done: Lion bodies smooth and complete; real rock higher than the measured lump. The whole body is INFERRED, with a worn low relief inside it MEASURED; the lump at the north-west corner is about 0.4 m higher, after its outline in the match photograph.
- Done: Front stones too even. Paler blocks at the left end, browner ones at the right, as in the match photograph; new shaft colour.
- Not done: West cornice about 8 px low near the corner. Needs the site. Larche's published 6.25 m kept.
- Not done: Never tested on a phone or on site. Needs the site.

**Check of the serious fault by R2:** solved. In my own renders of the rebuilt model with guesses hidden, the measured cornice and teeth stop where the east wall is lost; no long stretch hangs in the air any more. The west cornice (about 8 px, roughly 0.16 m, low) and the total height (12 or 14 m) are still open but not serious: the first is small and needs a tape at the site, the second only touches guessed parts and the visitor text says so in both languages.

**Second review**

- Historical: Lion heads are now honestly called rebuilt, in model and text; but a cornice is still labelled measured where the wall is lost
- Alignment: Walls and joints 1 to 4 px; west cornice still about 8 px low near the corner
- Tracking: Mark method unchanged; simulated error only, 9 in 10 marks: 0.16 m at 12 m, 0.42 m at 24 m. That test is older than the rebuilt model. Never tested on a phone or on site.
- Geometry: Heads and lump corrected; 18 m of cornice hang in the air on the east side when guesses are hidden; measured lion bodies are more complete than the worn relief
- Visual: Heads now read as carved lions; the stone still lacks its strong patchwork of pale and brown blocks
- Performance: 105,435 triangles, 4.23 MB. Never run on a phone.
- Fit in the photo: 8 px, 16 cm. west cornice near the north-west corner; walls and joints 1 to 4 px
- Colour: Sun and shade, not a wrong stone colour. The number for (207,191,149) takes one middle value over a sunny west wall (photo brightness about 74) and a dim north front (about 56). Compared patch by patch on the same wall it differs by only +1.3 on the north front and +0.8 on the west. (199,184,147) differs by -0.7 on the sunny west wall; its 6.7 comes from patches in the porch and under the cornice, where the photo is 7 to 17 darker than the model: the shade is too weak. Real stone differences are single blocks in the same light: the far left of the front is 9 to 10 paler in the photo, some blocks on the right of the front are 2 to 4 browner, the columns are about 5 paler. Do not recolour the whole stone from the 5.7.

**Open at the second review** (see the later repairs above)

- Major: About 18 m of cornice with teeth hang in the air along the east side when guesses are hidden, which is also what the app shows right after marking. Older than this repair round: I missed it in my first review
- Minor: Measured lion bodies are smooth and complete with full legs; the photo shows broken, worn relief, and the real rock stands higher than the measured lump
- Minor: Front stones too even: pale blocks at the far left, brown ones at the right
- Minor: West cornice about 8 px low near the corner
- Minor: Never tested on a phone or on site
- Not confirmed: West cornice height: the repairers rely on a second photo; I cannot settle it from the pictures

Still needed: a test with a phone at the monument.

<a id="irbid-pella-civic-complex-church"></a>
### The Great Church of Pella

Destination `irbid-pella` · Irbid · **Improved, not approved**

Inspected before by: alignment, experience, geometry, history3, performance, tracking, visual. Reviewed after by: R3.

| | Historical /20 | Alignment /15 | Tracking /8 | Geometry /15 | Look /10 | Performance /6 | Total /74 |
|---|---|---|---|---|---|---|---|
| Before | 14 | 10.5 | 5 | 10 | 3.5 | 3.5 | **46.5** |
| First review | 17.5 | 13.7 | 6.7 | 13.2 | 7.4 | 4.9 | **63.4** |
| Second review | 17.7 | 13.8 | 6.7 | 13.6 | 7.9 | 4.9 | **64.6** |

| Before | After |
|---|---|
| ![before](pictures/irbid-pella-civic-complex-church-before.jpg) | ![after](pictures/irbid-pella-civic-complex-church-after.jpg) |

**Historical accuracy: problems and corrections**

- Done: Column feet labelled measured although never found. Measured only where a photograph shows them (south 1-8, north 1-9); others, west row of the court and one porch column inferred
- Done: Benches of the presbyters missing. Built, 0.45 m high, behind the side screens
- Done: South aisle floor is not a floret pattern; nave walls bare. Floret mosaic; stone tiles hypothetical; marble facing also on the west wall. No wall mosaic drawn: its place and design are unknown
- Done: Dado stops at the west wall; third north door; corner screens; altar holes; summary; position. All done

**Look: problems and corrections**

- Done: Inside dark, end wall brown. Plaster inside; the light itself is shared code
- Done: Nave floor reads as blue tiles. White marble; veins from the marble material
- Done: Stone colours. Values of the palette file are used

**Shape of the model: problems and corrections**

- Done: Old model shipped, simple version loses colours. Rebuilt; the simple version keeps floors, bands and roof ribs
- Not done by the repairer: Blind arches on the blank end wall. No source
- Not done by the repairer: Roof of the apse without tiles. church.apse is shared code

**Alignment and tracking: problems and corrections**

- Done: Capitals too high, northern bases drawn too low. Three photographs solved together: capitals 5.22 m, northern bases 0.28 m above the southern ones, door sill 0.20 m; broken shafts at their real heights; pose fitted again (median 3 px at 1280 px)
- Not done by the repairer: A mark beside the right stone is not noticed. ArScene.kt, shared
- Done: Dado stops at the west wall; third north door; corner screens; altar holes; summary; position. All done

**Performance and use: problems and corrections**

- Done: Marks ask for the middle of an edge. marks = edges; the two columns are named 'the middle of the fourth column'
- Done: Dado stops at the west wall; third north door; corner screens; altar holes; summary; position. All done

**Repairs after the first review**

- Done: Standing low walls about 8 levels too dark and grey. Real cause: walls built with inside=False, seen from behind in the photo. Inner faces added; stone colour unchanged: 8.5 -> 1.2. Rows .36 m, joints tight
- Done: Corner scrolls labelled measured but broken off. worn_capital(): leaves and core measured and narrower, slab, scrolls and corners inferred; colour darker 8.9 -> 3.3
- Done: Apse roof without tiles. Shared apse(), rebuilt
- Done: Walls without a top. Shared solid() plus closed stumps, recesses and wall ends in the script
- Not done: No published wall, arch or roof height. Pella of the Decapolis 2 or a survey needed
- Not done: Pier in the north wall is a smooth box over a broken recess. Outline right within 4 px; rubble not modelled

**Repairs after the second review (not scored again)**

- Done: Square feet of the two nearest right columns 11-16 px off at one side. read again: the fourth is broken off at the back (.59 m left), the fifth lies 7 cm further west, both bases .20 instead of .28 m high; corners now within 2-3 px
- Done: Broken niche in the north wall drawn as closed regular masonry. it is a beam hole in the side of the first north door, now cut .3 m deep; the broken inner edge of the door beside it is open too and completed only in the rebuilt view
- Not done: No published wall, arch or roof height. source needed
- Not done: Never tried on a phone or at the monument. needs a visit

**Second review**

- Historical: Texts now separate the standing core of the carved tops from their lost corners, EN and AR agree.
- Alignment: Columns, bases and walls fit within 1-5 px; two near bases are up to 16 px too wide.
- Tracking: Unchanged and good: 0.05 m median, 0.09 m for 9 in 10.
- Geometry: Walls closed, apse roof tiled, windows with round heads; rubble niche in the north wall is a smooth box.
- Visual: Low walls agree with the stone now (1.3); blocks still very regular.
- Performance: 4.8 MB, 87,000 triangles.
- Fit in the photo: 2 px, 2 cm. columns and walls 1-5 px; square foot of the second right column 16 px (about 15 cm) too wide on its right side
- Colour: Weighted 1.3; low walls 0.9-1.2.

**Open at the second review** (see the later repairs above)

- Minor: Square feet of the two nearest right columns are 11-16 px off at one side
- Minor: Broken niche in the north wall is drawn as closed regular masonry
- Minor: No published wall, arch or roof height
- Minor: Never tried on a phone or at the monument

Still needed: a test with a phone at the monument.

<a id="mafraq-dayr-al-kahf-fort"></a>
### Roman Fort of Dayr al-Kahf

Destination `mafraq-dayr-al-kahf` · Mafraq · **Improved, not approved**

Inspected before by: alignment, experience, geometry, history3, performance, tracking, visual. Reviewed after by: R3.

| | Historical /20 | Alignment /15 | Tracking /8 | Geometry /15 | Look /10 | Performance /6 | Total /74 |
|---|---|---|---|---|---|---|---|
| Before | 11 | 6.5 | 3.5 | 10 | 4 | 3.8 | **38.8** |
| First review | 15.8 | 8.2 | 5.2 | 12.4 | 6.8 | 5 | **53.4** |
| Second review | 15.8 | 8.2 | 5.2 | 12.8 | 7 | 5 | **54** |

| Before | After |
|---|---|
| ![before](pictures/mafraq-dayr-al-kahf-fort-before.jpg) | ![after](pictures/mafraq-dayr-al-kahf-fort-after.jpg) |

**Historical accuracy: problems and corrections**

- Done: The plan has two greys: dark for walls that exist and light, dotted, for walls that its author restored. Nearly all barrack fronts to the yard on the north, west, south and north-east are light. The model labels their lowest 0.5 m as measured, and towers and outer walls up to 1.2 and 0.6 m although no height is known.. only the foot (5 cm) of walls that the plan draws as standing is MEASURED; restored ones are INFERRED
- Done: Water supply is missing. The cistern in the south-west outside the wall (6.00 m wide inside, reached by a passage 2.75 m wide next to the tower) and the older one in the yard (about 6.5 x 5.5 m, slab ceiling on two square pillars) are drawn with sizes. In a desert fort they are the main point; in the south-west corner now stands an unbroken wall.. tank in the yard built (outline measured, height and cover INFERRED); outer tank of 348/349 is later and only told in the note "Water"
- Done: The gate text says "The arch shown is a guess". A reused gravestone was recorded by Butler on the right side in the arch of the entrance, so an arch existed. Only its height is a guess.. "It had an arch. Its height is a guess."; arch INFERRED with wedge stones
- Done: The rooms of the east side and the towers had cross arches of stone that carried the slabs; one stands to this day and is the best known sight of the ruin. Only outer shells are built, with solid roof surfaces, so the arch is not explained.. cross arches, room walls and stone ceiling in the ranges; note "Arches"
- Done: The east wall mixes two kinds of stonework: fine, narrow joints from the small fort of about AD 200 and coarse blocks of 306. The model has one kind all round.. fine masonry colour FINE in the south-east; note "Outer wall"
- Done: Every loophole and the battlements are guesses and labelled so, but the rows of slits are the first thing one sees. No source mentions any.. slits removed; one framed window per tower after the real one, HYPOTHETICAL

**Look: problems and corrections**

- Done: Stone colour is off: far too brown: model 1.35/.71, photos 1.04-1.16 / .80-.87. palette 96,93,87
- Done: Even brick-like courses; the real wall has uneven rough blocks and small stones in the gaps. rough joints, smaller blocks (0.36 x 0.5 m); really uneven rows need a shared masonry kind
- Done: Neat battlements are a guess drawn as strongly as the tower. stay HYPOTHETICAL, named so in text and note
- Done: Doors and slits lack stone frames. lintels on doors, stone frames on windows

**Shape of the model: problems and corrections**

- Done: The shipped model is out of date.. rebuilt
- Not done by the repairer: The main gate is plain: no frame, pivots, bands or lintel relief.. no frame, pivots or relief are recorded; wedge stones and iron bands on the leaves (HYPOTHETICAL) added
- Done: Inner walls have no joints.. masonry shader
- Done: Door leaves hang .04 m above the ground.. leaves 5 mm above the ground

**Alignment and tracking: problems and corrections**

- Done: Stored point is 44 m from the model origin. latitude 32.281336, longitude 36.838369 with its source
- Not done by the repairer: No simulation and no solved photo. tried again (Commons, Openverse, Flickr): one usable photo, but only the north-east tower fits. Said in confidenceNote EN and AR
- Not done by the repairer: Mark 2 is a narrow opening low in the tower side, 2.7 m from the corner. kept: it occurs once and is measured. No photograph shows that the end of the long wall stands
- Not done by the repairer: A mark set beside the right stone is not noticed; the building appears in the wrong place with the text "Aligned, usually to within ...". ArScene.kt (app code): not mine. The names of the marks were made clearer where they could be mixed up.
- Done: The anchors sit close together compared with the size of the building, so small anchor movements swing its far end.. calibration.anchors with two points along the walls
- Not done by the repairer: The stated accuracy assumes that ARCore measures the steps between the two spots perfectly.. ArScene.kt (app code): not mine. The names of the marks were made clearer where they could be mixed up.

**Performance and use: problems and corrections**

- Not done by the repairer: The notes about the parts can only be opened in live AR at the site.. ArScene.kt (app code): not mine. The names of the marks were made clearer where they could be mixed up.
- Not done by the repairer: The fort never fits on an upright phone in the 3D viewer.. ArScene.kt (app code): not mine. The names of the marks were made clearer where they could be mixed up.
- Done: "الشرفات الدفاعية" is read as balconies.. "الشرّافات المسننة"
- Done: Geometry spent on thin joint lines, which are smaller than a pixel from far away.. joint geometry removed; the shader draws the joints
- Done: The whole detailed model is sent to the GPU four times for every picture.. solved by the new write_glb (packed file)
- Not done by the repairer: Triangles that can never be seen.. closed tower rooms keep their inner sides; tower() in fort.py has no switch. Minor
- Done: Too many vertices for 16-bit indices in one draw.. solved by the new write_glb (packed file)
- Done: The file is stored loosely.. solved by the new write_glb (packed file)

**Repairs after the first review**

- Not done: No photo matched. needs a sharp photo of the north-east tower; the text says that the model was not compared with a photo
- Done: Wide black joints, painted brick. joints are shared (done by main session); rows .37 m, stones about .6 m, varied
- Done: Strips in the air at the south-east corner. roof, ceiling and floor behind that corner are guesses now, like its walls; foot of the walls is a closed strip
- Not done: All marks on one tower. needs a photo that shows a second tower standing

**Repairs after the second review (not scored again)**

- Not done: No photo has been matched. needs a sharp photo of the north-east tower with measured distances
- Done: Older wall south of the east gate shows no joints. joint strength of FINE tight -> normal, also on narrow pieces
- Not done: All marks lie on one tower. needs a photo or a visit
- Not done: Never tried on a phone or at the monument. needs a visit

**Second review**

- Historical: Text unchanged and honest about what comes from Qasr Bshir.
- Alignment: No photo fits; at most 9 points possible.
- Tracking: Unchanged: 0.20 m median, 0.38 m for 9 in 10; all marks on one tower.
- Geometry: Strips in the air gone, walls closed.
- Visual: Joints finer and stones varied; the older south-east stretch looks like plain plaster.
- Performance: 2.4 MB, 46,000 triangles.
- Fit in the photo: None px, None cm. no photo of the site could be matched
- Colour: No simulation photo, not measured.

**Open at the second review** (see the later repairs above)

- Major: No photo has been matched, so the fit of the tower and marks is unknown
- Minor: The older wall stretch south of the east gate shows no joints from the visitor side and looks plastered, although its colour stands for closely fitted blocks
- Minor: All marks lie on one tower
- Minor: Never tried on a phone or at the monument
- Not confirmed: No photo matched

Still needed: a test with a phone at the monument.

<a id="aqaba-mamluk-castle"></a>
### Aqaba Castle

Destination `aqaba-fort` · Aqaba · **Improved, not approved**

Inspected before by: alignment, experience, geometry, history2, performance, tracking, visual. Reviewed after by: R4.

| | Historical /20 | Alignment /15 | Tracking /8 | Geometry /15 | Look /10 | Performance /6 | Total /74 |
|---|---|---|---|---|---|---|---|
| Before | 13 | 9.5 | 4.5 | 6 | 4 | 4.1 | **41.1** |
| First review | 16.5 | 12 | 5 | 11.5 | 7 | 3 | **55** |
| Second review | 16.5 | 13 | 5 | 12 | 7.5 | 3 | **57** |

| Before | After |
|---|---|
| ![before](pictures/aqaba-mamluk-castle-before.jpg) | ![after](pictures/aqaba-mamluk-castle-after.jpg) |

**Historical accuracy: problems and corrections**

- Done: Inscriptions missing. a raised band without writing on both sides of the hall (INFERRED) and a plain disc on each turret. The discs can be seen in photo 14 and are placed from it (MEASURED). Names and dates in the note
- Done: Barrel vaults instead of cross vault and dome. cross vault over the hall, low dome of 1.55 m radius on corner triangles behind it, INFERRED
- Done: Reason for the unequal turrets not told. was already in the note "Gate turrets"
- Done: Benches and prayer niche not built. benches .45 m, simple niche in the middle of the south range, INFERRED

**Look: problems and corrections**

- Done: Regular red stripes. single stones of .25-.5 m, about one in three left out, INFERRED
- Done: Stone colour. palette from the photo measurement
- Done: Joints on the turrets bend. rows .37, blocks .50 m
- Done: Coat of arms and panel. note says that the coat of arms came after 1917 and is left out

**Shape of the model: problems and corrections**

- Done: Gate turrets and corner towers are inside out. all skin() calls give the outer side; check_one.py: 868 -> under 3 m2 (seams)
- Done: Red stones disappear in the simple level. in both levels
- Done: Turrets have no joints. joints come from the stone material now, rows .37 m on turrets and walls
- Done: Box over the gate is plain and covers the window. three slits added (HYPOTHETICAL). The window stays: its sill is on the slab in the photographs, so it was the way into the box. No open floor: the slab is there today
- Not done by the repairer: Arrow slits are flat. still flat dark sheets
- Not done by the repairer: Most triangles cannot be seen from the gate. the yard and the rear can be visited; total is 88,808

**Alignment and tracking: problems and corrections**

- Done: Arrow slits labelled measured are in the wrong place. seven slits read off photo 14 through the solved camera and one (far left) taken from the review; they land on the real ones in the overlay. My upper right slit is 0.4 m higher than the number in the review, because photo 14 shows it so. One small slit beside the gate added
- Done: Both turrets too wide. 3.85 and 3.5 m; right one 0.2 m towards the gate; both edges fit in the photo
- Done: Stored point 33 m from the origin. 29.521681, 35.002052 with source
- Done: Pale top of the left turret is modern. measured only up to the edge of the old stone (6.1 to 6.3 m); above it worked out. Said in the note
- Done: Right turret drawn whole although it is broken off. found only up to the real stepped edge (7.7 m by the gate, 5.5 m outside); above it worked out
- Done: Wall behind the left turret too high. the front now stands to three heights: 5.9, 8.8 and 5.5 m
- Done: Anchors close together. two more anchors 14 m left and right at the foot of the walls
- Not done by the repairer: A mark set beside the stone is not noticed. ArScene.kt / Registration.kt: not my file

**Performance and use: problems and corrections**

- Done: Surfaces inside out (culling). same fix
- Done: Tour label "found" for the part Gate. evidence number .7 in the texts file; working it out from the model is for build_app_demo.py
- Not done by the repairer: Castle does not fit in the 3D viewer. not my file
- Done: Joint lines as geometry. replaced by the material
- Not done by the repairer: Four passes, 16-bit indices, loose file. write_glb, MonumentMesh: not my file

**Repairs after the first review**

- Done: Position 16-20 m south of the real gate, stated as good to 2 m. checked independently: survey plan laid on two Esri pictures, shift of these pictures against Sentinel-2 measured, OSM gate node, two placed photographs with solved cameras. Now 29.5218, 35.00208, good to about 5 m (13.5 m north of the old value). NOT the reviewer's 29.521843, 35.002083: that is the roof edge, which leans about 4 m north in the picture. In content file, so catalogue.py must be joined
- Done: Yard arches and windows closed by blank sheets. walls between the rooms, dark stone inside, plain room behind the opening over the gate
- Done: Small dark spikes in the arch at the yard end of the passage. cause: solid() leaves a corner where the line of what stands crosses the curve of an arch; cut added there
- Done: Left edge of the wall between the turrets 0.18 m too far right. starts at the turret, 31.93 m on the plan
- Done: Colour: wall between the turrets pinker, red stones too red and even. own colour above the gate; faded red stones at the top of the arch and among the rows
- Done: Yard walls look like small dark brick; pale upright strips without joints beside arches. rows 0.29 m, normal joints, narrow: true
- Done: Hall was plastered in the model, dressed stone in the photo (found here). stone and paving after File:Aqaba Fortress Interior.jpg
- Not done: All four marks lie on one line. nothing else upright and certain can be seen from the paved square: the east tower is a 19th century rebuild and its place is only known to 0.3 m from a small plan. Needs a survey on site

**Repairs after the second review (not scored again)**

- Done: Inside the gate opening the measured parts show masonry in the upper 28 px and a free piece on the left, where the photo shows a palm tree and bright yard. Yard fronts, yard arch and south wall are INFERRED now: heights never published, and the photograph shows palm, pale wall and an opening about 0.35 m wider on the left. Doorway of the photograph is clean now. Ends of the standing walls closed with measured faces.
- Done: Heavy model. 93,029 to 68,063 triangles, 4.35 to 3.56 MB: larger pieces in flat walls, fewer corners on the small windows of the three outer sides. Pictures before and after are the same.

**Second review**

- Historical: Unchanged.
- Alignment: Position is now right within about 3 m on two of three satellite pictures; front of the gate 1-4 px on the photo.
- Tracking: Marking rerun: median 0.12 m, 9 in 10 below 0.21 m; 0.5 m mistakes on the two outer marks pass in about 7 of 10 runs, 1 m never. Marks stand on one line. Never tried on a phone.
- Geometry: Yard arches are deep and dark, windows real openings, passage clean. Measured pieces of the yard hang in the doorway of the photo.
- Visual: Warmer, calmer stone; the red rows of the real wall are only drawn in the rebuilt state.
- Performance: 4.35 MB, 93,029 triangles.
- Fit in the photo: 3 px, 4 cm. turrets, upper front, window, door 1-4 px; inner stonework seen through the door does not fit
- Colour: Main stones 0.3 and 2.4, light stones 5-7; agrees by eye.

**Open at the second review** (see the later repairs above)

- Minor: Inside the gate opening the measured parts show masonry in the upper 28 px and a free piece on the left, where the photo shows a palm tree and bright yard
- Minor: All marks on one line, outer marks let 0.5 m mistakes pass
- Minor: Heavy model
- Minor: Never tried on a phone; position about 3-5 m

Still needed: a test with a phone at the monument.

<a id="aqaba-wadi-ramm-temple-of-allat"></a>
### Nabataean Temple of Allat, Wadi Rum

Destination `maan-wadi-rum` · Aqaba · **Improved, not approved**

Inspected before by: alignment, experience, geometry, history2, performance, tracking, visual. Reviewed after by: R4.

| | Historical /20 | Alignment /15 | Tracking /8 | Geometry /15 | Look /10 | Performance /6 | Total /74 |
|---|---|---|---|---|---|---|---|
| Before | 12 | 9.5 | 4 | 6 | 5 | 3.2 | **39.7** |
| First review | 16.5 | 12 | 5 | 11.5 | 7.5 | 4 | **56.5** |
| Second review | 16.5 | 12.5 | 5 | 12 | 7.5 | 4 | **57.5** |

| Before | After |
|---|---|
| ![before](pictures/aqaba-wadi-ramm-temple-of-allat-before.jpg) | ![after](pictures/aqaba-wadi-ramm-temple-of-allat-after.jpg) |

**Historical accuracy: problems and corrections**

- Done: Paint bands labelled measured. stumps are now bare sandstone MEASURED; plaster and paint are a 6 mm skin of their own, HYPOTHETICAL; check() refuses measured paint or plaster
- Done: Fourteen columns stated as fact, Florence counts twelve. note "Columns" gives both counts; the front row is inferred at the foot and hypothetical above, nothing of it measured
- Done: Side columns measured without a source. heights of nine stumps read from photo 18 with its solved camera (0.15 m); three on the right went from 1.2 m to 1.8, 1.3 and 0.5 m
- Done: Cistern left of the room missing. 0.8 x 0.8 x 0.5 m recess, HYPOTHETICAL in size and exact place, explained in the note "Paving"
- Done: Statue, sacred stones and older inscription not mentioned. note "Sacred room"

**Look: problems and corrections**

- Done: Bright columns in front of blank grey walls. red and blue softened; the walls stay plain, because no paint on them is reported for the first phase
- Done: Stone colour too orange. palette: measured hue, sandstone class, blocks 0.28 m high as in the photograph
- Done: Paint pattern unknown. said in text, HYPOTHETICAL

**Shape of the model: problems and corrections**

- Done: Side walls of the shrine end open. all wall ends are closed; 0.3 m2 seen from behind, all of it hairline overlap at edges
- Done: Shrine roof edge flickers. the walls have no cap under the roof slab any more
- Done: Simple level changes colour. floor colours and drums kept in the simple level
- Not done by the repairer: Columns and capitals plain. 32 sides now; no drawing of the capitals was opened, so the plain horned type stays

**Alignment and tracking: problems and corrections**

- Done: Heights of the standing stumps on the left are wrong. 2.45, 2.3 and 2.0 m, as measured by the alignment check and by me (0.1 m)
- Done: Marking order jumps. left to right
- Not done by the repairer: Mark set beside the stone is not noticed. ArScene.kt, not in my files
- Not done by the repairer: Stated accuracy assumes perfect steps. ArScene.kt

**Performance and use: problems and corrections**

- Done: Level mark hidden behind the small room. the marks now run from left to right and the level is taken at the second column of the left row, whose foot is free from the middle line (plan) and in photo 18
- Done: Simulation text says the colours can be hidden, but they stayed. paint is hypothetical now, so it disappears; new caption in poses/<id>.texts.json
- Done: Part "Sacred room" called found or standing. evidence number in texts.json set to 0.4; working it out from the model is in build_app_demo.py (shared)
- Done: Surfaces inside out at the room. the open ends of the side walls were not closed; closed now with outward faces
- Done: Summary did not say what is left; spelling of Petra. both languages

**Repairs after the first review**

- Done: Stumps too pale and pink. own colour for the columns, two thirds of the way to the photo
- Done: Near right stump 0.1 m too low. 0.61 m, read again from the photo
- Done: Right wall of the room 0.15 m too far out. standing stones now at 2.13 m in two heights; the unseen front end is no longer called measured; the rebuilt wall keeps the plan
- Done: Stumps are smooth cylinders. drum joints about every 0.45 m
- Not done: Feet of the 2nd and 3rd left columns 6-8 px off. tops fit; the plan is not bent to one photo
- Not done: No second photo, no survey point. needs a visit

**Repairs after the second review (not scored again)**

- Done: Loose block and low left wall of the room do not lie on the real stones. The block belongs to no wall (it lies askew in front of the right wing): left out. The front wall is now the real row of white stones (z 6.28 m, 0.17 m high), the left wall ends where the stones end, one stone of the left wing is shown. All within about 4 px in the fit picture.
- Done: Column feet 6-8 px off. The round base starts at the paving; the square foot is level with it and INFERRED because sand covers it. Heights of the stumps unchanged. The shaft of the second left column stays about 8 px to the right: moving it would bend the plan to one photograph.

**Second review**

- Historical: Unchanged.
- Alignment: Column shafts and near stump 1-6 px, right room wall 3-6 px; low left wall and loose block 20-40 px off; only one photo.
- Tracking: Marking rerun: median 0.12 m, 9 in 10 below 0.24 m, 23% of 1 m mistakes accepted. Never tried on a phone.
- Geometry: Drum joints are cut in, right wall in two heights; no holes in the full model.
- Visual: Stumps now have the brown sandstone colour of the photo; the sand floor is a flat even sheet.
- Performance: 1.85 MB.
- Fit in the photo: 6 px, 10 cm. columns 1-6 px, near stump 2-5 px, right room wall 3-6 px; loose block about 37 px too wide; low left wall 20-30 px
- Colour: Shafts and floor 0.2-2.5; one stone (173,142,114) 7 too dark on 407 patches, not visible as a fault to my eye.

**Open at the second review** (see the later repairs above)

- Minor: Loose block and low left wall of the room do not lie on the real stones
- Minor: Column feet 6-8 px off
- Major: Marks accept 1 m mistakes in 23% of runs (error 0.8 m); position two sources 4.5 m apart; one photo only

Still needed: a test with a phone at the monument.

<a id="amman-roman-theatre-stage"></a>
### Roman Theatre: the stage building

Destination `amman-roman-theatre` · Amman · **Improved, not approved**

Inspected before by: alignment, experience, geometry, history1, performance, tracking, visual. Reviewed after by: R2.

| | Historical /20 | Alignment /15 | Tracking /8 | Geometry /15 | Look /10 | Performance /6 | Total /74 |
|---|---|---|---|---|---|---|---|
| Before | 14 | 13 | 4.5 | 8 | 5 | 2.1 | **46.6** |
| First review | 17 | 13 | 5 | 13 | 8 | 5 | **61** |
| Second review | 17 | 13 | 5 | 13.5 | 8.5 | 5 | **62** |

| Before | After |
|---|---|
| ![before](pictures/amman-roman-theatre-stage-before.jpg) | ![after](pictures/amman-roman-theatre-stage-after.jpg) |

**Historical accuracy: problems and corrections**

- Done: Text says the niches are empty 'because no statues are recorded in the sources used'; two Antonine statues from the theatre are published.. text corrected. The article names the two statues for Roman Amman but does not say in so many words that they came from the theatre, so the text says "from Roman Amman", not "from the theatre"; no figures drawn
- Done: The portico in front of the theatre, of which 8 Corinthian columns stand, is missing.. eight columns with beam added. Place and height were read again in the solved photo Amman Amphitheater 15: first column at x -30.6, underside of the beam 7.0 m above the stage. The proposed 8.8 m and the pedestal .98 were wrong for these columns: photographs show a low block under the base
- Done: Date 'begun or built under Antoninus Pius' hides a dispute.. timeline: built or restored, some scholars 1st century; colonnade 189-190 added
- Done: Height of the re-erected columns rests only on the project's own photo measurement (5.5 m); a published value is 6.9 m.. both heights in the note on the lower columns; capitals of the lower order that are lost are inferred

**Look: problems and corrections**

- Done: Stone colour is off: back wall must be clearly warmer than the columns. palette
- Done: Main stage wall lacks the colour contrast that a Roman stage front had. wall reddish, columns pale; no marble added
- Done: Niches and doors are empty. plain statue bases, hypothetical; doors closed
- Done: Stage planks are a plain brown field. boards of .25 m with joints

**Shape of the model: problems and corrections**

- Done: Side wings are open shells: ragged edge at the side door and a white gap at the foot.. wings are closed blocks that run into the stage wall and down below the orchestra floor
- Done: The stage doors have no leaves and show sky.. double plank doors in the three stage doors, the wing doors and the rear doors, hypothetical
- Done: Niche heads and the round stage front are faceted.. 24 pieces per half circle in platform, niches and round tops
- Not done by the repairer: Upper capitals use the simple form although the visitor looks at them.. full capitals in the second storey would add about 30,000 triangles and break the budget; first storey capitals got the detail
- Done: Other-colour faces 0 mm apart at the wing doors.. joint strips removed and rear frames rebuilt; share of flickering picture from the visitor place 0

**Alignment and tracking: problems and corrections**

- Not done by the repairer: Scale rests on a cavea diameter. needs a tape measure on site
- Not done by the repairer: A mark set beside the right stone is not noticed; the building appears in the wrong place with the text "Aligned, usually to within ...". shared code (writer, renderer, app), not in this monument's files
- Not done by the repairer: The uncertainty handed to the filter belongs to the model origin, not to the pivot.. shared code (writer, renderer, app), not in this monument's files

**Performance and use: problems and corrections**

- Done: The level instruction reads "Put the level line where the middle of the complete column just right of the central door; its foot is on the platform meets the ground". It cannot be understood, and "the ground" is 2 metres below the point the app needs.. calibration.level added, landmark names shortened (EN and AR)
- Not done by the repairer: "Everything above the first storey is a guess": the summary says only "a proposal shows how high it may have risen".. nothing to change in my files: the summary already says "a proposal"; the simulation caption is in shared simulation_texts.py
- Not done by the repairer: The whole detailed model is sent to the GPU four times for every picture.. shared code (writer, renderer, app), not in this monument's files
- Done: Geometry spent on thin joint lines, which are smaller than a pixel from far away.. joint strips removed, the shader draws the courses
- Not done by the repairer: Too many vertices for 16-bit indices in one draw.. shared code (writer, renderer, app), not in this monument's files
- Not done by the repairer: The file is stored loosely.. shared code (writer, renderer, app), not in this monument's files

**Repairs after the first review**

- Done: Carved door frames are plain slabs. door_frame(): pilasters, thin band, block with worn carving, moulded lintel; read in the match photograph, lines lie on the stone.
- Done: Back wall too even. 220 stones in three further colours at the places read in the photograph, with about half of the measured contrast.
- Done: Coping 9.3 too light. COPING, SLABS, CARVED and SHAFT two thirds of the way; mean colour difference 1.0.
- Done: Gap in the top of the column platform at the return (found during repair). Closed in platform(). The six small niches are MEASURED now, because they stand.
- Not done: Lower columns 5.5 m here, 6.9 m in the proposal. Needs one column measured at the site.
- Not done: Portico column at the left edge 5 px off. Its place comes from the plan of 2024; not moved for one photograph.

**Repairs after the second review (not scored again)**

- Done: Half columns too orange, coping too light. Half columns paler. The front edge of the coping has its own darker colour. The top of the coping is not too light: photograph (162, 148, 139), model (129, 108, 95); not changed.
- Done: Side walls simple. Both side walls stand about 6.5 m high with a round-headed doorway. Read in three solved photographs, about 0.25 m either way: middle 3.35 m, width 2.9 m, springing 3.1 m in the east and 2.8 m in the west (corrected after the final check). Now MEASURED up to 6.5 m, with frame, joints and own colour. The column platform ends at the door frame, 0.38 m shorter than before.
- Not done: Lower column height 5.5 or 6.9 m. Needs the site.
- Not done: Never tested on a phone or on site. Needs the site.

**Second review**

- Historical: Text now explains the worn door carving; column height remains one of two proposals and is said so
- Alignment: 1 to 4 px; one portico column at the left edge about 5 px
- Tracking: Mark method unchanged; simulated error only, 9 in 10 marks: 0.13 m at 9 m, 0.27 m at 18 m. That test is older than the rebuilt model. Never tested on a phone or on site.
- Geometry: Door frames have pilasters, band and moulded lintel; side walls simple
- Visual: Back wall is a believable patchwork; small half columns too orange, coping too light
- Performance: 94,630 triangles, 5.0 MB. Never run on a phone.
- Fit in the photo: 5 px, 13 cm. portico column at the left edge; elsewhere 1 to 4 px
- Colour: Mean 2.4 (the repairers said 1.0); wall coping (180,163,146) 5 to 6 too light.

**Open at the second review** (see the later repairs above)

- Minor: Half columns of the stage front too orange, coping too light
- Minor: Side walls simple
- Minor: Lower column height 5.5 or 6.9 m
- Minor: Never tested on a phone or on site
- Not confirmed: The repairers' colour figure of 1.0: the new measurement gives 2.4

Still needed: a test with a phone at the monument.

<a id="tafilah-khirbet-edh-dharih-temple"></a>
### Nabataean Temple, Khirbet edh-Dharih

Destination `tafilah-wadi-hasa` · Tafilah · **Improved, not approved**

Inspected before by: alignment, experience, geometry, history2, performance, tracking, visual. Reviewed after by: R4.

| | Historical /20 | Alignment /15 | Tracking /8 | Geometry /15 | Look /10 | Performance /6 | Total /74 |
|---|---|---|---|---|---|---|---|
| Before | 13 | 11.5 | 4 | 8 | 4.5 | 3.9 | **44.9** |
| First review | 16.5 | 12 | 5.5 | 11.5 | 6.5 | 3 | **55** |
| Second review | 16.5 | 12.5 | 5.5 | 12.5 | 7 | 3 | **57** |

| Before | After |
|---|---|
| ![before](pictures/tafilah-khirbet-edh-dharih-temple-before.jpg) | ![after](pictures/tafilah-khirbet-edh-dharih-temple-after.jpg) |

**Historical accuracy: problems and corrections**

- Done: Platform columns carry a thin beam. columns 4.8 m and a wall of 2.7 m with pilasters and stepped top, INFERRED after fig. 33 (error .3 m); figures between the pilasters are HYPOTHETICAL because the drawing does not name them
- Done: Frieze figures look like snowmen. 12 busts in the order of the zodiac with their signs and 11 Victories; Taurus, Gemini, Cancer and the Victories INFERRED (fig. 34), the other nine HYPOTHETICAL
- Done: Vine scrolls, Medusa heads and sea-centaurs are missing. scroll band without animals, a head at each end, two sea-centaurs beside the arch, INFERRED. Flying Victories left out: no room between arch and gable edge; the note says so
- Done: Sacred stones missing. middle slab with rectangular and two small round holes, one stone. NOT three: the source says that two more holes were cut in a later phase
- Done: Moulding and pilasters inside. moulding at 7.4 m and two pilasters, INFERRED (fig. 33)

**Look: problems and corrections**

- Done: No colour on the front. muted red ground of the frieze only, HYPOTHETICAL. Not on the door frame: painted stucco is reported for the inside (research note), not for the front
- Done: Stone colour. palette from the photo measurement
- Done: Statue bases stand empty. kept empty, with moulded tops, as asked
- Done: Joints .55 instead of .48 m. palette: rows .48, blocks 1.05 m

**Shape of the model: problems and corrections**

- Not done by the repairer: Gable looks like a stage set from the side. no roof added: the published drawing (fig. 33) shows the first room open to the sky and the gable standing free. Back and ends of the wall are closed and jointed
- Done: Windows open onto the sky. wooden grilles, HYPOTHETICAL
- Done: Door is an empty hole. plank door, HYPOTHETICAL
- Done: Reliefs coarse, stepped outline. own relief function with smooth outlines

**Alignment and tracking: problems and corrections**

- Done: Door jambs tagged measured up to 4.4 and 5.4 m. found in the photo at x 415-690 px: grey strips above the ruin. Now measured only up to the standing wall. This is the "measured tops above the real stone" of the review; the platform columns themselves fit within a few pixels
- Done: Stored point 14.7 m from the origin. 30.907534, 35.70286 with source
- Not done by the repairer: A mark set beside the stone is not noticed. ArScene.kt / Registration.kt: not my files

**Performance and use: problems and corrections**

- Done: "the middle of" is asked for corners. marks: edges; "the middle of" only in the names of the half-columns
- Done: Arabic word for the zodiac. changed
- Not done by the repairer: Hidden wall backs. they can be seen from the open first room and the side rooms
- Not done by the repairer: Four passes / loose file. not my files

**Repairs after the first review**

- Done: Outer front columns drawn as free half-columns. Each corner is now one body: pier with a quarter column and one round foot round both. Centre from plan (-7.38/+7.22) and photo (-7.47/+7.32): model -7.43/+7.28. Reviewer's -7.2 on the left is not supported by plan or photo. Square plinths of all four front columns removed (photo: round foot only).
- Done: Victories of the frieze read as insects. Drawn again after the blocks in the Jordan Museum (Commons photo): belted dress with overfold, long skirt, closed wings, wreath, globe. Faces of the busts got eyes, hair and a cleaner cloak.
- Done: 0.5 m marking mistakes pass with 1.1 m error. Left outer corner replaced by the left edge of the tall pillar 13 m behind the front. Own calculation: 9 in 10 within 0.21 m (was 0.31), error of an accepted 0.5 m mistake about 0.6 m (was 1.1); such mistakes still pass in about 40% of runs.
- Not done: Heavy model. 104,878 triangles (97,054 before, limit 110,000): drawn joint lines and hidden pieces removed, but the finer faces and corner feet cost more.
- Done: Pale line between paving and steps (found by me). Hidden strip under the walls rose 3 cm above the paving; replaced by one that ends under it.

**Repairs after the second review (not scored again)**

- Done: New: marking mistakes of 1 to 2 m on the new back-pillar mark are accepted in about one of five runs, none before. Six marks: both outer corners and both half-columns of the front, the tall south-west pillar of the platform (left edge) and the low carved south-east pillar (left round edge, x 2.50, z -13.55; plan 2.54, photograph of 2021 about 2.43). Checked with the reviewer's own port of the app's solver, 2000 runs: median/9 in 10 0.10/0.17 m (three front marks and pillar 0.12/0.23, first version 0.16/0.32). 1 m mistake accepted 0.2 % (before 25 %, first version 0.1 %), 2 m 0 % (before 20 %). 0.5 m still passes in 48 % but moves the model only 0.30 m (0.57 before, 1.12 first version). The reviewer's point (3.03, 4) does not exist in stone: that pillar stands only to 3.4 m. The hint asks for a few steps to the left when a pillar is hidden. No text says four marks.
- Done: Side walls end about 0.55 m above the ground, the building hovers when seen from the side. Side and back walls go on 0.7 m below the paving as INFERRED.
- Done: Heavy model. 104,878 to 90,770 triangles, 3.94 to 3.49 MB. Frieze untouched (a coarser grid was tried and looked worse); saved in flat walls and in the leaves of the four capitals at the back of the dark hall. Pictures before and after are the same.

**Check of the serious fault by R4:** solved. All six marks lie on the stone their name describes in the matched photo (within about 5 px of 1280) and none is hidden there. In my own run of the marking calculation a 1 m mistake on any single mark now passes in 0-1% of cases and a 2 m mistake never (before, on the back pillar, 100% and 78%); swapping the two back pillars is never accepted.

**Second review**

- Historical: Unchanged; corners now follow the real ones.
- Alignment: Front columns, bases and corners 2-6 px; side and back walls on rubble cannot be checked closer than 10-20 px; position moved 14.7 m and confirmed in the first round, still about 5 m.
- Tracking: Marking rerun: median 0.14 m, 9 in 10 below 0.24 m (before 0.18 and 0.31). But 1 m mistakes now pass in 25% and 2 m mistakes in 18% of the runs; before none passed. Never tried on a phone.
- Geometry: Quarter columns joined to the piers with one running base: right. The side walls end in the air.
- Visual: Winged women of the frieze now read as people with wing and arm; faces still rough. Paving a little pale.
- Performance: 3.9 MB and 104,878 triangles, more than before.
- Fit in the photo: 5 px, 4 cm. four front columns and bases 2-6 px, back columns on the platform 2-5 px, side wall tops 5-15 px on rubble
- Colour: Stone 1.4-2.6, paving 5.3 too light; the paving stands out as a clean pale strip in front of the building.

**Open at the second review** (see the later repairs above)

- Major: New: marking mistakes of 1 to 2 m on the new back-pillar mark are accepted in about one of five runs, none before
- Minor: Side walls end about 0.55 m above the ground, the building hovers when seen from the side
- Minor: Heavy model
- Minor: Position about 5 m, never tried on a phone
- Not confirmed: Repairer states 9 in 10 below 0.21 m; my rerun gives 0.24 m

Still needed: a test with a phone at the monument.

<a id="tafilah-khirbet-et-tannur-temple"></a>
### Nabataean Hilltop Temple, Khirbet et-Tannur

Destination `tafilah-wadi-hasa` · Tafilah · **Improved, not approved**

Inspected before by: alignment, experience, geometry, history2, performance, tracking, visual. Reviewed after by: R4.

| | Historical /20 | Alignment /15 | Tracking /8 | Geometry /15 | Look /10 | Performance /6 | Total /74 |
|---|---|---|---|---|---|---|---|
| Before | 10 | 7.5 | 5 | 8 | 4 | 3.8 | **38.3** |
| First review | 17 | 8 | 6 | 12 | 7 | 3 | **53** |
| Second review | 17 | 8 | 6 | 12.5 | 7.5 | 3 | **54** |

| Before | After |
|---|---|
| ![before](pictures/tafilah-khirbet-et-tannur-temple-before.jpg) | ![after](pictures/tafilah-khirbet-et-tannur-temple-after.jpg) |

**Historical accuracy: problems and corrections**

- Done: Altar shows a flat dark patch instead of the niche with the gods. niche with god (two bull calves), goddess (two lions), Victory with zodiac ring, corner pilasters with vine panels, frieze with scrolls; places and sizes measured on fig. 27 (p. 19); INFERRED, own simplified shapes; niche depth .5 m is not published and the note says so; the shell in the frieze is left out
- Done: Two eagles inside the gable. removed; one eagle .64 m high on a base on the point of the gable (fig. 19), INFERRED
- Done: Entrance front of the court is a plain wall. half-columns at 1.78 m, pilasters at 4.5 m (plan fig. 17), door pilasters with a bust of a city goddess and a god with a sceptre (p. 14); heights HYPOTHETICAL
- Done: Goddess over the door has no leaves. own relief: face with leaves, leaf-covered chest, flowers and figs around; field raised to 4.66 m as measured on fig. 19
- Done: Colonnades may be of Period 3. only the two found feet are MEASURED, everything else HYPOTHETICAL; note says that they belong perhaps to a later rebuilding
- Done: No leaf collars and no flutes on the inner quarter columns. both added, INFERRED

**Look: problems and corrections**

- Done: Sculpture missing or reduced. see reliefs
- Done: No paint. muted red ground behind the busts, HYPOTHETICAL; the note calls it a guess; yellow left out because no source names the colours
- Done: Stone colour. values from the photo measurement are in the palette
- Done: Court colonnade is a dark strip. horned capitals and roof beam ends

**Shape of the model: problems and corrections**

- Done: Open slits at the corners of the court. walls run to the outer corners
- Done: Attic is a loose thin wall. 1 m thick with closed ends and a coping on all sides; no return walls, because no source shows them
- Done: Flat, crude reliefs. new figures worked out on a grid of 1.5-3.6 cm: 12 busts, 11 Victories, goddess, eagle, altar group
- Done: Shipped model out of date. rebuilt
- Done: No door leaf. plank door, HYPOTHETICAL

**Alignment and tracking: problems and corrections**

- Not done by the repairer: No solved photo. tried again: Openverse and Commons hold one open photo of the site (B. Tabbah). It shows two column feet and one stepped edge, too few points with known places for a solution. The evidence text says in both languages that the model has not been compared with a photograph
- Done: Marks 3 and 4 lie one behind the other. mark 4 is now the left side of the only doorway, which occurs once. The corner of the court wall was not taken: from the visitor it lies behind the inner building
- Not done by the repairer: A mark set beside the stone is not noticed. android ArScene.kt / Registration.kt: not my file

**Performance and use: problems and corrections**

- Not done by the repairer: Notes about parts only in live AR. viewer code, not my file
- Not done by the repairer: One source did not answer. not checked again
- Not done by the repairer: Whole model sent to the GPU four times / loose file. write_glb and MonumentMesh: not my files

**Repairs after the first review**

- Not done: Never compared with a photo, position only good to 10-20 m. No photo with enough known points exists; no fit was invented. Needs a GPS point at the middle of the inner door and four photos of the inner building.
- Done: God and goddess stand like posts. Made new after the published drawing (booklet fig. 27): lap and knees about 0.13 m in front of the chest, seat on both sides, his raised hand and branch, her crown and hands in the lap; bulls and lions beside them.
- Done: Statues mottled lumps. Finer grid and a smooth, slightly lighter stone (FIGURE) for all carved figures. The stone colour is not known.
- Done: Victory with the zodiac ring. She now holds up a ring with twelve signs and a bust inside.
- Done: Goddess over the door. Face, parted hair and flowers readable from the court.

**Repairs after the second review (not scored again)**

- Done: Animals beside the seats read as torn slabs, feet end in spikes. Gods, arms, feet, bulls and lions are round bodies now instead of a deep relief with torn sides; same subjects, places and height after the published drawing, INFERRED as before.
- Done: Heavy model for an empty hilltop. About 103,700 to 100,320 triangles although the figures are richer; frieze busts 2.55 instead of 2.2 cm grid, larger light grid. Pictures before and after are the same. 3.68 MB.

**Second review**

- Historical: Unchanged; altar group and goddess now follow the booklet better.
- Alignment: No photograph was compared and the position is 10-20 m; cannot be scored above 9.
- Tracking: Marking rerun: median 0.07 m, 9 in 10 below 0.13 m; mistakes of 0.5 m pass in 2%. Never tried on a phone.
- Geometry: No holes or floating parts in seven views; figures seated.
- Visual: Goddess over the door and altar group readable, smoother; animals beside the seats are still ragged slabs.
- Performance: 3.7 MB, about 103,000 triangles.
- Fit in the photo: None px, None cm. no simulation photo, not measured
- Colour: No comparison possible; warm pale stone is plausible.

**Open at the second review** (see the later repairs above)

- Major: Position good only to 10-20 m and no photo comparison
- Minor: Animals beside the seats read as torn slabs, feet end in spikes
- Minor: Heavy model for an empty hilltop

Still needed: a test with a phone at the monument.

<a id="ajloun-castle"></a>
### Ajloun Castle

Destination `ajloun-castle` · Ajloun · **Improved, not approved**

Inspected before by: alignment, experience, geometry, history1, performance, tracking, visual. Reviewed after by: R3.

| | Historical /20 | Alignment /15 | Tracking /8 | Geometry /15 | Look /10 | Performance /6 | Total /74 |
|---|---|---|---|---|---|---|---|
| Before | 15 | 13 | 3.5 | 9 | 5 | 3.5 | **49** |
| First review | 17 | 12.8 | 5.3 | 13 | 7.8 | 4.6 | **60.5** |
| Second review | 17.2 | 12.9 | 5.3 | 13.2 | 7.9 | 4.6 | **61.1** |

| Before | After |
|---|---|
| ![before](pictures/ajloun-castle-before.jpg) | ![after](pictures/ajloun-castle-after.jpg) |

**Historical accuracy: problems and corrections**

- Done: Brackets over the arch marked measured. Photo 33: two of five over the arch stand, on the side four of six; the rest INFERRED. Text says so
- Done: Inscription missing. Framed stone without text, INFERRED. Johns p. 27 says half-way up, not upper third as the finding says
- Done: Openings of the gallery. Four in front, five at the side
- Done: Birds in relief. In the text; that gate is not modelled
- Done: Repair of 1250-1260. Timeline

**Look: problems and corrections**

- Done: Flat walls without rough blocks. Blocks as geometry on all sides visitors see
- Done: Base floats beside the gate. See rock
- Done: Stone colour and grey blocks. Palette, three tones

**Shape of the model: problems and corrections**

- Done: Two spikes under the gate. The real masonry reaches down there; now a proper tongue cut at the line
- Done: Gate without door, hole in the floor. Wooden leaves and floor, INFERRED
- Done: Walls hang over ditch and ramp, coarse ground. Rock apron, finer rock; the rock also hides what is behind it
- Done: Gallery is a plain box. Dark openings, slits (front ones HYPOTHETICAL)
- Done: Triangles under the ground. Cut at the foot line

**Alignment and tracking: problems and corrections**

- Not done by the repairer: Mark beside the right stone not noticed. App code, not mine
- Done: Marks 2 and 3 in one direction from below. Hint: opposite the gate

**Performance and use: problems and corrections**

- Done: Joint lines take 40% of the triangles. Lines gone; the blocks use about as many now
- Not done by the repairer: Tour label of the gate tower. build_app_demo.py, not mine
- Done: Caption: seven towers. ajloun-castle.texts.json and summary
- Done: Southern wards. Southern halls
- Done: Arabic for battlements. شرّافات مسننة
- Not done by the repairer: Drawing passes, 16-bit indices, packing. Shared code

**Repairs after the first review**

- Done: Standing walls are thin sheets in the compare step. standing(): back at 2 m, top along the break, free ends; gallery piece has a back
- Done: Gate tower corner 30 cm too far right, peak 30 cm too high. Enlarged photo 26: the real corner lay .3-.35 m to the RIGHT of the model, photo 2 agrees in direction. Moved .3 m; peak 19.5 -> 19.0 m
- Done: Top of the south tower up to 60 cm too low. Tops read again as steps on two photographs
- Done: Smooth patches look like missing stones, rows too regular. Flat-dressed blocks, uneven rows, lengths .6-1.9 m
- Done: Upper wall greyer in the photo. Weathered grey blocks near the tops, gallery and margin tones darker; margins and broken ends still 7.8 too light
- Done: Caption states full height. patch2/ajloun-castle.captions.json
- Not done: Heights, lean of the south tower, 5 m position. Need a measurement at the site

**Repairs after the second review (not scored again)**

- Done: Broken gallery right of the gate tower drawn as a smooth curved blade, up to 18 px too wide. It is the left wall of the split tower 8 (side (8,3)). Read again on photographs 26 and 2 in steps; now 0-5 px off in 26 (was 10-18). In photograph 2 it stays about 8 px off: the two photographs disagree by .9 m there. Automatic shift of the whole picture 36 -> 16 cm
- Done: Inner ends of the broken walls are flat slabs without joints. new stone CORE (172,157,129) with rows of .4 m on all broken ends and tops; blocks at the edge are cut instead of vanishing
- Not done: Heights, lean and map position not measured. needs a measurement at the castle
- Not done: Never tried on a phone. needs a visit

**Check of the serious fault by R3:** solved. With only the standing parts shown, the broken inner side of the right piece of tower 8 is now stone with joints in normal shade; the nearly black slab is gone. I saw this in my own pictures of the rebuilt model from the earlier views, and two views with everything shown look right.

**Second review**

- Historical: Evidence and caption now say that the tower heights are what we think, in both languages; no change in the sources.
- Alignment: The disputed gate tower corner now lies within 1-3 px of the real one, tops of the south tower lie on the skyline; the broken gallery beside the gate tower is still 0.5-0.8 m off.
- Tracking: Unchanged: simulated error 0.20 m median, 0.36 m for 9 in 10; no phone test.
- Geometry: Standing walls have backs and tops now; the inner ends of the broken walls are flat slabs.
- Visual: Rows and stone lengths vary and some blocks are grey; the flat margins and broken ends have no joints and are 8.5 levels too light.
- Performance: 4.9 MB and 108,000 triangles, unchanged.
- Fit in the photo: 3 px, 16 cm. gate tower corner 1-3 px, south tower corner and tops 1-4 px; exception: broken gallery right of the gate tower 9-18 px (0.5-0.8 m)
- Colour: Weighted 2.3. Blocks 0.7-2; margins and broken ends (179,162,131) 8.5 too light on 126 patches.

**Open at the second review** (see the later repairs above)

- Minor: The broken gallery right of the gate tower is drawn as a smooth curved blade that covers part of the real dark doorway, up to 18 px (0.8 m) too wide at the bottom and 9 px too high at the top
- Minor: Inner ends of the broken walls beside it are one flat slab without joints, where the photo shows rows of blocks
- Minor: Heights, lean of the south tower and the 5 m of the map position are not measured
- Minor: Never tried on a phone or at the monument
- Not confirmed: Upper wall greyer: only partly, the broken ends are still too light

Still needed: a test with a phone at the monument.

<a id="mafraq-qasr-burqu"></a>
### Qasr Burqu

Destination `osm-way-1449540816` · Mafraq · **Improved, not approved**

Inspected before by: alignment, experience, geometry, history3, performance, tracking, visual. Reviewed after by: R4.

| | Historical /20 | Alignment /15 | Tracking /8 | Geometry /15 | Look /10 | Performance /6 | Total /74 |
|---|---|---|---|---|---|---|---|
| Before | 12 | 10.5 | 4.5 | 8 | 3 | 4.9 | **42.9** |
| First review | 16.5 | 12 | 5.5 | 11.5 | 5.5 | 5 | **56** |
| Second review | 16.5 | 13 | 5.5 | 12.5 | 6.5 | 5 | **59** |

| Before | After |
|---|---|
| ![before](pictures/mafraq-qasr-burqu-before.jpg) | ![after](pictures/mafraq-qasr-burqu-after.jpg) |

**Historical accuracy: problems and corrections**

- Done: All rooms, the round room and the apse are labelled measured up to 2 m, and the tower door is measured 1.35 m high. The note says that both figures are guesses.. MEASURED only below 0.1 m; rooms INFERRED to 2 m, guess above; door height INFERRED
- Done: The model claims the year 700 but builds corner room 8, which Gaube puts into the last stage with rooms 1 and 12, which are left out. In that last stage room 8 had two floors and stood above everything else; the model shows it low. So it fits neither time.. room 8 removed, plain corner of the outer wall
- Done: The outside stair on the court front, between the doors of rooms 3 and 5, up to the roof terrace is attested and missing. It would explain the roofs with their 1 m walls.. stair with 15 steps and a gap in the parapet, INFERRED
- Done: Tower inside is one empty shaft below a lid. Gaube describes three ground floor rooms, an arch and wooden upper floors; the app promises "two floors above".. note "Tower": "The inside is not shown."
- Done: Rooms and outer wall seem to have the same regular block pattern as the tower. In reality the tower has well-cut rows and the rooms rough faces with small stones.. rooms: rough masonry 0.32 x 0.42 m; tower: regular rows
- Done: The dam and the old water basin are the reason for the place (German team, 2022-2023) and are not mentioned. The basin south of the tower (5.9 x 7.3 m on the plan) is not shown.. basin with a low bank (INFERRED) and note "Water"

**Look: problems and corrections**

- Done: At the nearest allowed place the picture is almost all black. viewing distance 6 to 11 m, hint 7 to 11 m
- Done: Enclosure rooms are bare dark boxes without joints. masonry shader
- Done: Stone colour is off: too grey-violet, the stone weathers brown. palette 110,100,84
- Done: Through-stone courses every fifth row are not visible. six rows of through-stones

**Shape of the model: problems and corrections**

- Done: Dark ends and corners on the enclosing walls.. wall ends closed
- Done: One corner of the tower hangs over the falling ground.. all four sides start 0.9 m below ground
- Done: From the visitor's place the tower shows no door or window.. true to the building: the only door faces the lake. The hint says so
- Done: Walls reach 1.8 m under the ground.. 0.6 m now

**Alignment and tracking: problems and corrections**

- Done: Heights are not independently checked. second photograph (from the lake, 2013) measured with the plan widths only: tall corner 4.7 m above the band, model 4.5 m. Said in confidenceNote
- Done: Feet of marks 2 and 4 are covered by fallen stones. "aim at the edge of the wall, not at the loose stones"
- Not done by the repairer: A mark set beside the right stone is not noticed; the building appears in the wrong place with the text "Aligned, usually to within ...". ArScene.kt (app code): not mine. The names of the marks were made clearer where they could be mixed up.

**Performance and use: problems and corrections**

- Not done by the repairer: In the simulation tour the part "Tower" is labelled "Evidence: found or still standing at the site.", but most of it is not.. in build_app_demo.py: "Tower" needs the value 0.6 (46% measured, 46% worked out)
- Done: The summary does not say what is left.. sentence added EN and AR
- Done: "The top of the tower" is called a guess, yet the tower stays at 12 m when guesses are hidden; what "top" means is not said.. "how the tower ended at the top" / "شكل نهاية البرج العليا"
- Done: Geometry spent on thin joint lines, which are smaller than a pixel from far away.. joint geometry removed; the shader draws the joints
- Done: The file is stored loosely.. solved by the new write_glb (packed file)

**Repairs after the first review**

- Done: Smooth joint-free bands round the tower, marked measured. removed; rows 0.319 m below and 0.286 m above the band; the band is made of single stones and stands out 5 cm (was 14), read off the photo
- Done: Measured tower starts 0.9 m below the real ground. foot line read off the photo for the south and east side; everything below it is inferred and hidden while comparing. Foot of the front corner now within about 3 px (was 43)
- Done: Joints of the rooms thick and black, blocks too regular. normal joints, rows 0.29 m, outer wall 0.34 m with its own tone. The shader knows only one row height per colour, so rows inside one wall stay equal
- Done: Basin bank is a ribbon. two slopes, closed against the tower
- Done: Open wall tops when only standing stones are shown (found here). closed, measured

**Repairs after the second review (not scored again)**

- Done: Gaps between the stones of the projecting row show as bright or black lines. stones touch, drawn joint 12 mm in stone colour; the bright upright line through the whole tower was a 25 mm sliver without joints, also gone (shots/r3_bq0.png, r3_bq1.png)
- Done: Inside of the breach is a measured smooth wall where the photo shows rubble. what one saw was the back of the far outer walls; a heap of fallen blocks now fills the tower up to the line in the photo (match/r3b_lit)
- Done: First review: outer wall by the lake too dark and neat blocks. what stands is a heap of field stones (116,108,90); rebuilt wall (114,106,88) with short rough blocks, two thirds of the way to the suggested value
- Done: First review: short wall right of the tower ends in a clean box. low heap that runs out at both ends; the rebuilt wall over it is hypothetical
- Done: First review: rubble in the breach missing, one looks under the east wall. heap below the foot line of the east wall and in the breach, hidden inside the rebuilt wall
- Not done: One photo only, never tried on a phone. needs a visit

**Second review**

- Historical: Unchanged; invented bands are gone and the English and Arabic notes agree.
- Alignment: Tower edges, broken top and foot line 1-4 px on the photo; one photo only.
- Tracking: Marking rerun: median 0.09 m, 9 in 10 below 0.18 m; 0.5 m mistakes pass in 21%. Never tried on a phone.
- Geometry: Foot follows the real ground, wall tops closed, bank solid. Hairlines in the projecting row.
- Visual: Joints calmer; walls still smoother than the real basalt.
- Performance: 0.8 MB, 13,935 triangles.
- Fit in the photo: 3 px, 4 cm. tower corners, top and foot 1-4 px; rubble heap inside the breach is drawn as a smooth wall
- Colour: Main basalt 0.6; one stone (98,89,75) 10 off on only 124 patches; agrees by eye.

**Open at the second review** (see the later repairs above)

- Minor: New: gaps between the stones of the projecting row show as thin bright or black upright lines
- Minor: Inside of the breach is a MEASURED smooth wall where the photo shows only rubble
- Minor: One photo only, never tried on a phone

Still needed: a test with a phone at the monument.

<a id="karak-castle-reception-hall"></a>
### Palace Reception Hall, Karak Castle

Destination `karak-castle` · Karak · **Improved, not approved**

Inspected before by: alignment, experience, geometry, history2, performance, tracking, visual. Reviewed after by: R4.

| | Historical /20 | Alignment /15 | Tracking /8 | Geometry /15 | Look /10 | Performance /6 | Total /74 |
|---|---|---|---|---|---|---|---|
| Before | 14 | 11.5 | 5.5 | 10 | 4 | 5 | **50** |
| First review | 16 | 12 | 6.5 | 12 | 6.5 | 4.5 | **57.5** |
| Second review | 16.5 | 12 | 6.5 | 12.5 | 7 | 4.5 | **59** |

| Before | After |
|---|---|
| ![before](pictures/karak-castle-reception-hall-before.jpg) | ![after](pictures/karak-castle-reception-hall-after.jpg) |

**Historical accuracy: problems and corrections**

- Done: Quoins and nine big wedge stones tagged measured. quoins and stone lintels removed; the arches have 17 and 21 small wedge stones, INFERRED, on the bare stone under the plaster
- Done: Plaster tagged measured. stone core MEASURED up to the standing height, plaster as a separate shell of 14 mm, INFERRED (HYPOTHETICAL above the standing wall). Hiding inferred parts shows the bare stone
- Done: Niche vaults tagged measured. INFERRED
- Not done by the repairer: Second plan is 15% smaller. told in the evidence text; only a measurement of the court width on site (model 5.70 m) can decide: first on the site list
- Done: Probable fountain not mentioned. in the note, and a low rim 1.24 m wide marks a possible place, HYPOTHETICAL (Brown 2016, p. 552)

**Look: problems and corrections**

- Done: Yellow saw-tooth frames. removed
- Not done by the repairer: Plaster hides the uneven masonry. the lost plaster is what the model brings back; Brown 2013 (p. 317) says the rough masonry was hidden. Bare patches would be an invention. The stones now appear when inferred parts are hidden
- Done: Door boards too large. planks of .19 m with two iron bands, HYPOTHETICAL; no nail heads
- Done: Court is empty. rim, see above

**Shape of the model: problems and corrections**

- Done: Jamb stones float. removed
- Not done by the repairer: Lower wall without skirting. the excavator found no trace of ornament; no source for a skirting or painted band
- Done: Outside is a closed box. the outer face carries rubble masonry now

**Alignment and tracking: problems and corrections**

- Not done by the repairer: Lower door sides up to .13 m outside. to be confirmed with a tape, as the review asks
- Not done by the repairer: Position cannot be checked. phone position on site needed
- Not done by the repairer: Uncertainty at the origin. Registration.kt: not my file

**Performance and use: problems and corrections**

- Done: Arabic word for vaulted. معقودتان in summary and part name
- Not done by the repairer: Demo canvas too large, loose file. page.html, write_glb: not my files

**Repairs after the first review**

- Not done: Two published plans differ by 15 percent. size left as it is; needs a tape across the court (model 5.70 m). confidenceNote and the note on the court now say it plainly in both languages
- Done: Vaults still stand but were inferred. stone vaults now measured, height named as an estimate; light no longer falls through the joints
- Done: North steps too large and called measured. both inside the doorway, read from the photo; only the visible upper one is measured
- Not done: Four narrow doors open though filled today. kept open, the note tells it: a filling that is always drawn would close the rebuilt doors
- Done: Standing stone too even. single yellow, pink and dark grey stones on the four court walls, shares from the photo. The rows are still equally high (shader)
- Not done: Near right side of the wide doorway 5-7 cm off. plan not bent to one photo; same tape

**Repairs after the second review (not scored again)**

- Not done: Light of the bright court is cut off at 3.0, therefore the court is 6-12 steps too dark and too yellow in the simulation. Solved by the main session (light limit); nothing changed here.
- Done: Outer sides and flat top of the vaulted halls are MEASURED although nobody saw them. Flat top and outer sides of the vaulted halls are INFERRED. So that no hole and no sunlight comes through when guesses are hidden, the standing walls and vaults (halls and tall niches) have a back of their own, 0.5 m thick, 0.35 m over the vault; that thickness is not published and is told so in the research file. Pictures without guesses: closed, only a hairline of one pixel in the corner of the east niche, as before.
- Not done: Rows of stone in the measured walls are perfectly regular, the real wall is rubble with plaster remains. Needs rows of changing height in the shared masonry shader; single stones of other colours are already there. Drawing every rubble stone would be invented.

**Second review**

- Historical: The size conflict is now said plainly in both languages; vaults that still stand are shown as standing.
- Alignment: Far wall, gate and arch 2-5 px; near right side of the doorway still 10-15 px (5-7 cm) off; narrow doors drawn open where they are filled today.
- Tracking: Marking rerun: median 0.04 m, 9 in 10 below 0.08 m, no wrong mark accepted. Never tried on a phone.
- Geometry: Steps now fit the doorway; hidden outer sides and flat top of the hall count as measured.
- Visual: Single yellow, pink and grey stones help; rows still too regular and the bright court is too dark and yellow in the simulation.
- Performance: Under 1 MB.
- Fit in the photo: 5 px, 3 cm. far wall, its gate and step 2-5 px; wide arch 2-5 px; near right side 10-15 px
- Colour: The 13.7 is not a wrong stone. The light of the court in the simulation is stuck at its upper limit (3.0 for red, green and blue), so the whole court wall is 6 to 12 steps too dark in my patches, and the upper wall 11 steps too yellow because the limit also blocks a colour of the light. Dark single stones show it most.

**Open at the second review** (see the later repairs above)

- Major: Size: two published plans differ by 15%
- Minor: Light of the bright court is cut off at 3.0, therefore the court is 6-12 steps too dark and too yellow in the simulation
- Minor: Outer sides and flat top of the vaulted halls are MEASURED although nobody saw them
- Minor: Rows of stone in the measured walls are perfectly regular, the real wall is rubble with plaster remains

Still needed: a test with a phone at the monument.

<a id="maan-shobak-reception-hall"></a>
### Ayyubid Reception Hall, Shobak Castle

Destination `maan-shobak-castle` · Ma'an · **Improved, not approved**

Inspected before by: alignment, experience, geometry, history2, performance, tracking, visual. Reviewed after by: R4.

| | Historical /20 | Alignment /15 | Tracking /8 | Geometry /15 | Look /10 | Performance /6 | Total /74 |
|---|---|---|---|---|---|---|---|
| Before | 14 | 10.5 | 5 | 8 | 5 | 4.9 | **47.4** |
| First review | 16.5 | 13 | 6.5 | 13 | 7.5 | 4.5 | **61** |
| Second review | 16.5 | 13 | 6.5 | 13 | 8 | 4.5 | **61.5** |

| Before | After |
|---|---|
| ![before](pictures/maan-shobak-reception-hall-before.jpg) | ![after](pictures/maan-shobak-reception-hall-after.jpg) |

**Historical accuracy: problems and corrections**

- Done: Tall arches look half round. Low point fitted to the photo within 2 cm; the smaller arches behind stay round because the photo shows them round
- Done: Hall is empty: pool, wall fountain. Both added as hypothetical, with notes that nothing was found
- Done: Heights of the walls carry 5 to 10 percent error. Already said in the note on certainty
- Done: 17 m way not explained. Sentence in the note on the entrance hall

**Look: problems and corrections**

- Done: Rows of stone too high. 0.285 and 0.277 m, at the real levels
- Done: Stone too orange. Palette
- Done: Plain floor. Slabs; the seven that still lie there are measured
- Not done by the repairer: Upper wall edge a straight cut. The rebuilt wall is complete, so its edge is level; the real broken outline is not measured

**Shape of the model: problems and corrections**

- Done: Slit of sky in the side passage. Side walls of the entrance hall have closed ends
- Done: Door leaves cut off below the arch. Boards follow the arch; one closed door, so no line between leaves
- Done: Wall edges stick up at the back. Walls of the entrance hall have full thickness and tops

**Alignment and tracking: problems and corrections**

- Not done by the repairer: Published plans differ by 15 percent. Needs one measurement on site: tall arch 1.955 m in the model. Said in the note on certainty
- Not done by the repairer: Scale of the walk between the two spots. Kotlin, shared code

**Performance and use: problems and corrections**

- Done: Triangles spent on joint lines. Rows drawn by the material; 18,276 triangles
- Done: Summary says nothing about today. Both languages
- Not done by the repairer: Loose packing. Shared code

**Repairs after the first review**

- Not done: Scale not proved: two plans differ by 15 percent. size left as it is; needs a tape across the tall arch (model 1.955 m). confidenceNote now says it plainly in both languages
- Done: Bright hairline in the floor at the tall arch. bedding runs under slabs and piers
- Done: Joints dark and equal, stones too even. three more stone tones on the court fronts, shares from the photo. Thinnest joint of the shared code is already used
- Not done: Rear edge of the tall arch 0.1 m too high, right corner of the court 3-4 cm off. plan not bent to one photo
- Not done: Accuracy text assumes a perfect side step. text belongs to the app, not to this monument

**Repairs after the second review (not scored again)**

- Done: Rear edge of the tall arch about 0.1 m too high. Ten points of the rear edge read in the photograph: 0.09-0.13 m below the front edge, 0.15-0.20 m at the right end. The underside falls 0.11 m to the back; fit picture now within about 3 px, 8 px at the right end.
- Done: Joints of the arch stones run a few cm past the arch ring onto the wall and look like scratches. Stones of equal size along the curve and a joint round the outside of every ring; no joint ends in the wall any more.

**Second review**

- Historical: Unchanged; the 15% size conflict is now told plainly in both languages.
- Alignment: Openings, arches and corners 1-4 px on the photo; rear edge of the tall arch still about 10 px high.
- Tracking: Marking rerun: median 0.03 m, 9 in 10 below 0.07 m, no wrong mark accepted. Never tried on a phone.
- Geometry: No holes or cracks seen in seven views; arches made of separate stones.
- Visual: Mixed stone tones look like the real wall; joints calmer.
- Performance: About 1 MB.
- Fit in the photo: 3 px, 2 cm. tall arch, side arches, wall corners 1-4 px; rear edge of the tall arch about 10 px high; right corner about 6 px (3-4 cm)
- Colour: The two stones about 6 too dark are not a wrong stone. In my patches the upper wall is 3-5 steps too dark and the front of the piers 3-5 steps too light, hue equal: the real light falls from above, the model has one light for all. The spread from dark to light stones is the same as in the photo. Do not change the stone colours.

**Open at the second review** (see the later repairs above)

- Major: Size: two published plans differ by 15%
- Minor: Rear edge of the tall arch about 0.1 m too high
- Minor: Joints of the arch stones run a few cm past the arch ring onto the wall and look like scratches

Still needed: a test with a phone at the monument.

<a id="maan-jabal-haroun-church"></a>
### Monastery Church on Jabal Harun

Destination `maan-jabal-haroun` · Ma'an · **Improved, not approved**

Inspected before by: alignment, experience, geometry, history2, performance, tracking, visual. Reviewed after by: R1.

| | Historical /20 | Alignment /15 | Tracking /8 | Geometry /15 | Look /10 | Performance /6 | Total /74 |
|---|---|---|---|---|---|---|---|
| Before | 13 | 8.5 | 5.5 | 9 | 2.5 | 3.2 | **41.7** |
| First review | 15.5 | 11.5 | 5 | 11.5 | 6 | 5 | **54.5** |
| Second review | 16 | 12.5 | 5 | 12.5 | 7 | 5 | **58** |

| Before | After |
|---|---|
| ![before](pictures/maan-jabal-haroun-church-before.jpg) | ![after](pictures/maan-jabal-haroun-church-after.jpg) |

**Historical accuracy: problems and corrections**

- Done: No raised sanctuary, screen or altar. Outline from the phase plan, marble inferred, height and altar guesses
- Done: Font only a flat cross. Basin .89 x .92 m, .6 m deep, eight-sided rim
- Done: Cupboards beside the chapel apse. Place and depth from the plan
- Done: Chequer floor. One colour with joints
- Done: Wrong path in the script. Corrected

**Look: problems and corrections**

- Done: No raised sanctuary, screen or altar. Outline from the phase plan, marble inferred, height and altar guesses
- Done: Empty grey room, blank floor. Cupboards, font, altar, step, beams, joints of the slabs, warmer marble
- Done: Stone colour too red. Palette
- Not done by the repairer: Door leaves flat triangles. No door leaves are drawn: none are attested; what was seen were the old beams

**Shape of the model: problems and corrections**

- Done: Beam ends poke through the nave roof. Beams end inside the wall and below the boards; rafters in the aisles
- Done: Inside of the gable stone coloured. lining=PLASTER

**Alignment and tracking: problems and corrections**

- Done: Four marks a small repeating group, not proved. far-left and far-right replaced by the two edges of the chapel apse (stands about 1.1 and 1.2 m in the photo; stone-by-stone plan agrees within .1 m across). All four checked on that plan and in the photo
- Not done by the repairer: Stored point perhaps 16 m off. Only known to 6 m, left as advised
- Not done by the repairer: Anchors close together, packing. Shared code

**Performance and use: problems and corrections**

- Done: Marks are later columns that the model does not show. Said in the hint, both languages
- Done: Inner plaster stays at full height when guesses are hidden. Plaster above the standing height is hypothetical now
- Not done by the repairer: Tour label says the columns were found. build_app_demo.py; three of fourteen are measured
- Done: Caption and summary. New captions in sm/poses/maan-jabal-haroun-church.texts.json, sentence on the state today
- Not done by the repairer: Anchors close together, packing. Shared code

**Repairs after the first review**

- Not done: Standing walls about 20 levels too dark. Light solved again (only this entry of simulation_light.json changed, less than 2 %): walls still 17 too dark, so the old camera was not the cause. The light is solved on the marble floor, where the photo shows sand. Solved on the walls alone it is neutral daylight, and the walls come out at 167,137,115 against 169,139,115 with the stone colour unchanged. Needs a change in the shared solver, see needsShared. Palette not touched
- Done: Stored point about 15 m off. Checked with the fence, gate and posts of the summit photo, which fall 2 to 4 m from the fence in the satellite picture. Reviewer's point adopted: 30.317172, 35.404286; real uncertainty about 5 m
- Not done: Mark near-right has 1.5 cm to spare. Kept. The proposed door edge is filled in and hidden behind a later pier; no picture shows it free. The short column is easy to recognise and lies within .1 m of the plan
- Done: Slab grid jumps beside the font. One grid, cut exactly round the font
- Done: Wooden cupboard shelves (found here). Photo of January 2026 shows thick sandstone slabs in place; two lower heights from it, the third a guess
- Done: Hollow beside both apses and at the font when guesses are hidden (found here). Closed with measured masonry up to the standing height

**Repairs after the second review (not scored again)**

- Not done: Near-right mark passes the mark test by 1.5 cm only. needs a visit
- Done: Inside, altar and apse hardly separate from the wall. whiter marble for both altars; no painted band without a source; shelves already clear, unchanged
- Not done: Point good to about 5 m, no recorded site visit. needs a visit

**Second review**

- Historical: As checked in the published report; stone shelves in place of invented wooden ones is one guess less. Heights above the ruin are the excavators' drawing and labelled so.
- Alignment: East front, apse shoulders, side walls and three columns within 2-5 px of 8.9 cm; the point is now on the chapel, about 2 to 5 m.
- Tracking: Unchanged: two of four marks are later columns the model does not contain, one with 1.5 cm to spare in the mark test; cliffs, no second view, no phone.
- Geometry: One slab grid cut round the font, hollows beside the apses closed, only-measured view clean.
- Visual: Standing walls now look like the real ones beside them; inside still one grey-brown tone and the altar hardly stands out.
- Performance: About 44,000 and 18,000 triangles, 2.5 MB; hint warns of the walk and names the later columns, both languages.
- Fit in the photo: 2-5 px, 18-45 cm. south wall and the shared wall with its rubble top; the later cross walls in the photo are rightly not in the model
- Colour: 6.6 on only 20 wall patches (walls 20.0 before). By eye right: same tan as the ruin, slightly greyer. The white floor in the check picture is correct: the real marble lies under sand.

**Open at the second review** (see the later repairs above)

- Minor: Near-right mark passes the mark test by 1.5 cm only
- Minor: Inside, altar and apse hardly separate from the wall
- Minor: Point good to about 5 m, no recorded site visit
- Not confirmed: 6.6 rests on 20 patches; the repairer's 1.5 for walls alone was not reproduced by m.json

Still needed: a test with a phone at the monument.

<a id="ajloun-mar-elias-church"></a>
### The Great Church of Mar Elias

Destination `ajloun-mar-elias` · Ajloun · **Improved, not approved**

Inspected before by: alignment, experience, geometry, history3, performance, tracking, visual. Reviewed after by: R3.

| | Historical /20 | Alignment /15 | Tracking /8 | Geometry /15 | Look /10 | Performance /6 | Total /74 |
|---|---|---|---|---|---|---|---|
| Before | 12 | 5.5 | 4.5 | 10 | 4 | 3.3 | **39.3** |
| First review | 15.2 | 8.2 | 6 | 11.6 | 6.9 | 4.7 | **52.6** |
| Second review | 16.2 | 8.2 | 6 | 11.7 | 6.7 | 4.7 | **53.5** |

| Before | After |
|---|---|
| ![before](pictures/ajloun-mar-elias-church-before.jpg) | ![after](pictures/ajloun-mar-elias-church-after.jpg) |

**Historical accuracy: problems and corrections**

- Done: Published mosaics not shown. All panels of Nassar and Sabbagh 2016, 531-553, drawn in simplified form; panel with the date
- Done: Invented pattern inferred, paving measured. Measured only where the plan draws mosaic, otherwise inferred; entrance hall hypothetical
- Done: Five-aisle state and baptistery not mentioned. Notes EN and AR
- Done: Basket of pomegranates and room floors. Built after figs 37 and 38

**Look: problems and corrections**

- Done: Mosaic of the nave replaced by diamonds. Three published borders; middle plain because it is mostly destroyed
- Not done by the repairer: Dull grey interior. Plaster is plain and pale; the indoor light is in the shared renderer
- Done: Stone and mosaic colours. Palette with the measured values

**Shape of the model: problems and corrections**

- Done: Chancel side walls one-sided, turned the wrong way. Closed with both sides and ends; not on the plan, so now hypothetical
- Not done by the repairer: Side apse roofs without tiles. church.apse() is shared
- Done: Side windows are empty holes. Bars, hypothetical
- Not done by the repairer: Simple level changes colour. Floor borders become plain bands there; not measured again

**Alignment and tracking: problems and corrections**

- Not done by the repairer: Scale comes from a plan without a usable scale bar. Needs a tape measurement on site; warning kept in the evidence text (EN, AR)
- Done: Marks give a poor position from close by. minMetres 5 -> 9. The apse ends stay: sharp corners of a straight wall, within about .1 m of the plan (south recess .2 to .4); the far aisle corners are .25 m off the plan and not clear in any photo
- Not done by the repairer: No simulation and no solved photo. Tried again (Dosseman 1106, 20 points, also with other plan width, skew and lens distortion): median .32 m, worst 1.6 m on the ground. Not good enough to show; said in the evidence text EN and AR
- Not done by the repairer: A mark beside the right stone is not noticed. App code (ArScene.kt)
- Not done by the repairer: Uncertainty at the origin instead of the pivot. App code

**Performance and use: problems and corrections**

- Done: Order of the marks jumps. Left recess, apse left, apse right, right recess; floorLandmark 3
- Not done by the repairer: Part notes only in live AR. App code
- Not done by the repairer: Wrong form of the verb in the Arabic level sentence. App code
- Done: Summary does not say how little stands. Added EN and AR
- Not done by the repairer: Model drawn four times per picture. write_glb, app code
- Done: Joint lines as geometry. Removed, joints from the shader
- Not done by the repairer: Too many vertices for 16-bit indices. write_glb
- Not done by the repairer: File stored loosely. write_glb

**Repairs after the first review**

- Done: Guessed plaster walls 8-12 m high stay visible when guesses are hidden. Evidence came from two places: the script (plaster of the west wall, solid(..., None, INFERRED)) and basilica.py side() lining and sanctuary() last box, both INFERRED; not church.py. New function honest() in the script: every stone or plaster wall face above .85 m is hypothetical (shots/r4/eli_before.png, eli_a.png)
- Not done: No photo of the site fits. Needs a photograph with taped distances from the site; no fit invented; stated in the evidence text
- Done: 11 m2 of wall seen from behind. It was a hole: the high nave wall was missing beside the apse. Built on both sides. behind.py 11.4 -> .2 m2
- Done: Low walls without tops and ends. Tops from solid(), ends beside the doors in the script; standing parts are bare stone, the plaster is a guess over it
- Not done: Plaster grey-green, hall dim. Plaster warmer (234,222,199); the light indoors is shared

**Repairs after the second review (not scored again)**

- Done: Smooth strips without joints at every aisle window. the corrected shared finish.py joins the wall pieces; "narrow": true for the stone gives joints to the last 28 narrow pieces (strips: 60 before, 0 now). courses=.5 was not needed; the 1 mm wall shift tried first is taken out again
- Not done: No photo of the site could be matched. still open: no free photo fits the model, and nobody has compared it at the site
- Not done: Scale about 3 percent unsure. needs a tape at the site
- Not done: Never tried on a phone. needs a visit

**Check of the serious fault by R3:** solved. On both long sides the block courses and joints now run on above, below and beside the aisle windows I looked at; the smooth strips from ground to eaves are gone. I saw this in my own pictures of the rebuilt model, from the two earlier places and from other places outside, and compared them with my pictures from before the repair.

**Second review**

- Historical: Walls and plaster above the standing rows are hypothetical now and the text names the bad fit honestly, EN and AR agree.
- Alignment: No photo fits; one test point is 1.6 m off; at most 9 points possible.
- Tracking: Unchanged: 0.13 m median, 0.24 m for 9 in 10.
- Geometry: Missing high wall beside the apse added; all side windows stand in strips without masonry.
- Visual: Hall warmer and lighter than before; outside the bare strips spoil both long sides.
- Performance: 5.0 MB, 82,000 triangles.
- Fit in the photo: None px, None cm. no photo of the site could be matched
- Colour: No simulation photo, not measured.

**Open at the second review** (see the later repairs above)

- Major: On both long sides a smooth strip without any joints runs from the ground to the eaves at every aisle window, like flat pillars or modern repairs. Visible from outside at once
- Major: No photo of the site could be matched, so the fit to the real bases is unknown
- Minor: Scale of the plan about 3 percent unsure, no published height
- Minor: Never tried on a phone or at the monument
- Not confirmed: No photo matched

Still needed: a test with a phone at the monument.

<a id="amman-darat-al-funun-church"></a>
### Byzantine Church, Darat al Funun

Destination `amman-darat-funun` · Amman · **Improved, not approved**

Inspected before by: alignment, experience, geometry, history1, performance, tracking, visual. Reviewed after by: R2.

| | Historical /20 | Alignment /15 | Tracking /8 | Geometry /15 | Look /10 | Performance /6 | Total /74 |
|---|---|---|---|---|---|---|---|
| Before | 13 | 10 | 5 | 9 | 3 | 4.7 | **44.7** |
| First review | 16.5 | 10 | 4.5 | 13 | 7 | 5.5 | **56.5** |
| Second review | 17 | 10 | 4.5 | 13.5 | 7 | 5.5 | **57.5** |

| Before | After |
|---|---|
| ![before](pictures/amman-darat-al-funun-church-before.jpg) | ![after](pictures/amman-darat-al-funun-church-after.jpg) |

**Historical accuracy: problems and corrections**

- Done: South room mosaic has the wrong design and ground colour, labelled INFERRED.. dark greenish blue ground, leaf scrolls, lines white/blue/red/yellow/white inferred; middle hypothetical
- Done: Reused Roman Corinthian capitals are shown as plain bells labelled MEASURED.. carved leaves; measured on the two complete columns, on the worn head only up to its top today, inferred elsewhere
- Done: Aisle and narthex floors: mostly white large cubes with small flowers, narthex border white/blue/red/yellow, and a Greek cross near the cave are published but not shown.. white floors with small flowers, border of the porch, Greek cross near the cave
- Done: Nave floor is a regular blue and white checker; finds are coloured marble tiles, some cut for diagonal patterns.. mixed marble slabs and a diagonal field, marked hypothetical
- Done: Horned Roman altar and block with the name of Heracles, found here, are absent.. named in the note on the cave; their places are not published, so not drawn

**Look: problems and corrections**

- Done: Stone colour is off: shafts are pink in the model; the photographs show grey ones (1.06/.89) and one pinkish. own colour per shaft; the finding that they are grey is not right: both photographs show pinkish grey, one orange brown drum and one brown grey shaft
- Done: All shafts equal; the real ones differ in stone. five shaft colours
- Done: Blue-white checker floor and brown spotted walls in a dark room. checker floor replaced, walls plain plaster
- Done: Pale sheets left and right of the apse look like missing faces. walls beside the apse have linings, ends and doorways now

**Shape of the model: problems and corrections**

- Done: Bare patches without tiles round the crossing.. roof faces closed on every edge and carried to the crossing
- Done: Brown gap at the corner of the doorways into the sanctuary.. ends of the cross walls plastered and closed
- Done: Floor stops short at the left door so sky shows.. floor runs into the doorways
- Done: Lining and gable share one plane.. lining .02 m in front of the wall, gable on its own plane

**Alignment and tracking: problems and corrections**

- Done: Place on the map is unknown within about 30 m and the bearing is nominal. direction removed, coordinateSource says 30 m and that the direction is not known; the exact place still has to be taken at the site
- Done: The near right column is drawn too tall and a little too thick. near right column now radius .32 m and 3.1 m high; all six columns measured again in two photos
- Done: Mark 3 is hidden behind the near column from the photo position. name of mark 3 tells the visitor to step sideways
- Not done by the repairer: A mark set beside the right stone is not noticed; the building appears in the wrong place with the text "Aligned, usually to within ...". shared code (writer, renderer, app), not in this monument's files

**Performance and use: problems and corrections**

- Done: The summary does not say that the walls are gone and six columns stand.. summary: six columns and low walls can be seen today
- Done: Geometry spent on thin joint lines, which are smaller than a pixel from far away.. no joint lines drawn as surfaces any more, the shader draws them
- Not done by the repairer: The simulation draws a picture far larger than the phone screen.. shared code (writer, renderer, app), not in this monument's files
- Not done by the repairer: The file is stored loosely.. shared code (writer, renderer, app), not in this monument's files

**Repairs after the first review**

- Done: coordinateSource says the direction was not published. Booklet of 1994 looked at again: hall laid out east/west, apse east, plan with north arrow. facadeBearing 270, about 10 degrees; sentence corrected.
- Done: Broken top of the front right column 0.1 m too high and flat. 3.0 m, break slopes down 0.16 m to the south-east; line lies on the stone.
- Done: Shaft of the north-west column marked as measured. Shaft INFERRED, base MEASURED; text says that only the base is certain.
- Done: Advised place of 9 m lies inside the front wall. maxMetres 8, hint says just inside the place of the west door.
- Done: Orange drum too dark, inside dull. Drum and grey shaft half of the way, since the sun falls on that corner; light inside 205 to 225.
- Done: Door frames of three doors floated above the low walls in the check view (found during repair). Only the part as high as the standing walls is MEASURED.

**Repairs after the second review (not scored again)**

- Done: Bright sliver on the south inner wall; thin dark line along it. The dark line was the edge between two layers of plaster 2 cm apart: closed. The bright sliver is no fault: it is sunlight through the guessed window of the south arm and moves with the sun, so it stays.
- Done: Low walls are smooth slabs. Small rough masonry, uneven dark tops, closed ends.
- Done: Marble floor and dark tops too light. Both have their own darker colour; colour difference 0.9, before 1.3.
- Not done: Map place good to about 30 m. Needs the site.
- Not done: Never tested on a phone or on site. Needs the site.

**Second review**

- Historical: Source sentence corrected; the weak column stump is now INFERRED and explained
- Alignment: Visible stones 1 to 6 px, but the map place is only good to about 30 m
- Tracking: Mark method unchanged; simulated error only, 9 in 10 marks: 0.06 m at 4 m, 0.07 m at 6 m. That test is older than the rebuilt model. Never tested on a phone or on site.
- Geometry: Broken column top now slanted at the real height; low walls are plain slabs
- Visual: Interior dim; low walls lack rubble; one bright sliver on the south inner wall
- Performance: 55,759 triangles, 2.79 MB. Never run on a phone.
- Fit in the photo: 6 px, 8 cm. plinths of the bases; column top now on the stone
- Colour: Mean 2.8: tops (138,127,111) 5 too light, marble floor 10.8 too light; the orange drum is 10.5 darker because the sun shines on it in the photo.

**Open at the second review** (see the later repairs above)

- Minor: Bright sliver on the south inner wall and a thin dark line along it
- Minor: Low walls are smooth slabs, real ones rubble
- Minor: Marble floor and dark tops too light
- Minor: Map place good to about 30 m only
- Minor: Never tested on a phone or on site
- Not confirmed: A flat disc in front of the tree in the match picture looked like a floating part; it is the oval baptism basin in the floor, which the tree hides in the photo. No fault

Still needed: a test with a phone at the monument.

<a id="madaba-umm-ar-rasas-st-stephen"></a>
### Church of St Stephen, Umm ar-Rasas

Destination `madaba-umm-ar-rasas` · Madaba · **Improved, not approved**

Inspected before by: alignment, experience, geometry, history1, performance, tracking, visual. Reviewed after by: R4.

| | Historical /20 | Alignment /15 | Tracking /8 | Geometry /15 | Look /10 | Performance /6 | Total /74 |
|---|---|---|---|---|---|---|---|
| Before | 13 | 10.5 | 5.5 | 10 | 4 | 3.8 | **46.8** |
| First review | 16.5 | 12 | 6 | 12 | 6 | 4 | **56.5** |
| Second review | 16.5 | 12.5 | 6 | 12.5 | 7.5 | 4 | **59** |

| Before | After |
|---|---|
| ![before](pictures/madaba-umm-ar-rasas-st-stephen-before.jpg) | ![after](pictures/madaba-umm-ar-rasas-st-stephen-after.jpg) |

**Historical accuracy: problems and corrections**

- Done: Mosaic of towns replaced by nets of diamonds in the 3D viewer. published layout drawn simply, CONTEXT only: river band with ten Delta towns, eight and seven towns between the piers with Greek names, vine circles. Greek spelling follows the transcription of 1986, several names corrected from photographs; nine of the ten Delta towns were read at their places, the tenth follows by elimination
- Done: Dedication in front of the step absent. white strip with dark letter-like lines and a row of trees, CONTEXT; the note tells what it says. The date is left to the existing text
- Done: Altar canopy open at the top. low four-sided roof, HYPOTHETICAL
- Done: Low wide arch above the west door not mentioned. in the note, marked as unexplained

**Look: problems and corrections**

- Done: Mosaic of towns replaced by nets of diamonds in the 3D viewer. published layout drawn simply, CONTEXT only: river band with ten Delta towns, eight and seven towns between the piers with Greek names, vine circles. Greek spelling follows the transcription of 1986, several names corrected from photographs; nine of the ten Delta towns were read at their places, the tenth follows by elimination
- Not done by the repairer: Everything above the floor is one grey spotted surface. SLAB is lighter now; the grey and the spots come from the indoor light and the plaster texture: not my file
- Done: Pattern colours too pure, stone colour. palette

**Shape of the model: problems and corrections**

- Done: Light lines on the nave roof. wall tops .10 m lower
- Done: Piers are plain posts. head moulding in two steps, INFERRED. No base: the two stumps that stand show none in the photograph
- Done: Two floors lie on each other. carpets are gone

**Alignment and tracking: problems and corrections**

- Done: Wall tops at the back left differ. tops of both aisle walls and of the east end read from the photograph every metre
- Not done by the repairer: No stated length confirms the scale bar. no source found; measure the apse opening on site, 5.2 m in the model
- Not done by the repairer: A mark set beside the stone is not noticed. ArScene.kt / Registration.kt: not my file

**Performance and use: problems and corrections**

- Done: Hint asks to hold the phone over the railing. changed in both languages
- Done: Level instruction makes no sense. calibration level text in both languages
- Done: Caption promises wide arches. texts.json
- Not done by the repairer: Joint lines cost triangles. kept: 45,000 triangles in all, far below the limit
- Not done by the repairer: Canvas size, loose file. not my file

**Repairs after the first review**

- Done: Stone of piers and outside pink-brown, real limestone pale cream. Sunlit walls in exterior 2727 and 2729 sampled (red/green 1.14-1.25, blue/green 0.75-0.83; shelter wall neutral in the same pictures). Model was 1.38/0.74, now 1.23/0.70: walls (203,185,159), piers (201,183,156).
- Done: Piers have no joints. Jointed blocks, rows 0.35 m, tight joints.
- Done: South wall beside the arched door up to 20 px above the stones; apse shoulders higher than the model. Inner edge fitted, outer edge 12-15 px too high: tops lowered 0.05-0.10 m, the rest is the broken crown. Stones beside the apse mouth up to 2.9 (north) and 3.05-3.3 m (south) added as measured.
- Not done: Plaster grey-green. Shared plaster surface, main session; its colour in the palette is a warm white (232,224,206) and was left alone.
- Not done: No published length confirms the scale. Needs a tape at the site: apse opening, model 5.20 m.

**Repairs after the second review (not scored again)**

- Done: Colour number of this photo is stated without its limits. Written in the match notes and the research file: hue from the open-air photographs 2727 and 2729, shelter photograph for brightness only.
- Done: Thin dark crack in the plaster at the right side of the apse. It was the edge of the stone behind the plaster; thin plaster beads cover both corners of the mouth and the line at the round of the apse. A very faint line is left from one metre away.

**Second review**

- Historical: Unchanged; standing walls, feet of piers and inscriptions agree with the plan and photographs; scale still rests on a drawn bar.
- Alignment: Step, stumps, pulpit foot and apse 1-6 px; stones beside the apse mouth added; outer crown of the south wall about 10-15 px off.
- Tracking: Marking rerun: median 0.05 m, 9 in 10 below 0.08 m, no 0.5 m mistake accepted. Never tried on a phone.
- Geometry: Piers have joints and caps, windows round-headed; a hair crack beside the apse remains.
- Visual: Outside stone is now the pale cream of the exterior photographs, plaster calm and warm; walls more regular than the real rubble.
- Performance: 2.6 MB.
- Fit in the photo: 5 px, 8 cm. step, stumps, pulpit foot 1-4 px; apse top 3-5 px; outer edge of the south wall 10-15 px above the broken crown
- Colour: Leaving out the stone behind the blue glass is fair. But the shelter photo cannot prove the stone colour at all: its yellow light is solved from the same stones, so the 1.8 only checks brightness. The near slab, which is not behind glass, is 12 steps too light and 9 less yellow. The real proof is exterior 2727 and 2729: there the new cream stone agrees by eye.

**Open at the second review** (see the later repairs above)

- Minor: Colour number of this photo is stated without its limits
- Minor: Thin dark crack in the plaster at the right side of the apse
- Minor: Scale not confirmed
- Minor: Marks and placement never tried on a phone

Still needed: a test with a phone at the monument.

<a id="jerash-temple-of-artemis"></a>
### Temple of Artemis, Jerash

Destination `jerash-roman-city` · Jerash · **Improved, not approved**

Inspected before by: alignment, experience, geometry, history3, performance, tracking, visual. Reviewed after by: R1.

| | Historical /20 | Alignment /15 | Tracking /8 | Geometry /15 | Look /10 | Performance /6 | Total /74 |
|---|---|---|---|---|---|---|---|
| Before | 15 | 13 | 3 | 10 | 6 | 4.6 | **51.6** |
| First review | 17 | 13 | 6 | 12.5 | 8 | 5 | **61.5** |
| Second review | 17 | 13.5 | 6.5 | 13 | 8 | 5 | **63** |

| Before | After |
|---|---|
| ![before](pictures/jerash-temple-of-artemis-before.jpg) | ![after](pictures/jerash-temple-of-artemis-after.jpg) |

**Historical accuracy: problems and corrections**

- Done: Room of the goddess bare, marble attested. Slabs above a plain base and green floor INFERRED; coloured fields and floor bands HYPOTHETICAL
- Done: Great altar missing. Lowest course only, INFERRED, place read off the plan of the sanctuary; the tower is described but not drawn
- Done: Side niches and arched doors missing in the back wall. Measured on two photographs of the inside, +/-0.3 m; also six niches in each side wall
- Done: "About 160" stated as fact. Later 2nd century, probably

**Look: problems and corrections**

- Done: Block contrast like a checkerboard. New palette; inner walls now drawn by the shader
- Done: Even stain on the shafts. Pale end drums, orange middle
- Done: Dark hole beside the stair. Steps now meet the arms of the podium
- Done: Door is one sheet. Framed panels, HYPOTHETICAL

**Shape of the model: problems and corrections**

- Done: Capitals simple, open below. Shared new capital; under 32 m viewing distance
- Done: No beam over the columns. Stays out: no parts were found; the text says so
- Not done by the repairer: Low gable on the room. Not done: stairs to a flat roof terrace are documented

**Alignment and tracking: problems and corrections**

- Done: Usual viewing distance too far for the marks. maxMetres 32 (stricter than the suggested 42: beyond it lies the altar); more side steps is app code
- Not done by the repairer: A mark set beside the right stone is not noticed. App code (ArScene.kt), not mine
- Done: maxMetres 60 to 35. 32
- Done: coordinateSource says centre. Wording

**Performance and use: problems and corrections**

- Done: Arabic for vaulted. معقودة
- Done: Hidden undersides of steps. Riser and tread only
- Not done by the repairer: Loose file. Shared packing code

**Repairs after the first review**

- Done: Foot of the north podium side does not follow the ground. The cause was not the foot: the whole north side sinks towards the back by .50 m (read at eight places). Modelled so, measured to z -20.7; the foot reaches the grass everywhere
- Done: White slit between north wall and podium (found here). Wall continued down to the walk, walk added
- Done: Broken base in the front corner marked whole (found here). Missing front left part inferred, rest measured, checked in two photographs
- Not done: Capitals too dark and disc-like. Shape: shared function, main session. Colour: measured, they were lighter than the photo, not darker; only made warmer (138,114,89 -> 140,109,78)
- Done: Shafts not orange enough. SHAFT 207,163,121; other stones also corrected, overall difference 2.8 -> 1.4
- Done: coordinateSource says 4 m. Own check: within 1 m of the picture, picture itself 2 to 3 m; text says both
- Done: Marks alike. Third column replaced by the broken base; all four now visible in the simulation photo

**Repairs after the second review (not scored again)**

- Not done: With only measured parts the back of the north wall hangs beyond the podium. no fault: the wall strip is complete to z -34.6; the edge seen in that view is the far podium
- Done: Drums too even in colour. four tones, set per column from the front photo
- Not done: Marks never tried; south side unseen. needs a visit

**Second review**

- Historical: As checked; the broken corner base is now half inferred and the sinking podium is told in both languages.
- Alignment: Eleven columns, broken tops, stepped wall and podium edge within 2-4 px of 2.7 cm; the far wall corner 6-10 px.
- Tracking: Marks are now first column, last standing column, broken base and the column without capital: distinct and all visible, but still nearly in one line.
- Geometry: North side follows the ground, slit between wall and podium closed, capitals carved.
- Visual: Shafts warmer, marble hall readable; real drums vary more from orange to pale.
- Performance: 70,000 and 25,000 triangles, 3.3 MB; warning about the weak vaults.
- Fit in the photo: 2-4; 6-10 at the far wall corner px, 5-11; up to 27 cm. far lower corner of the north wall, worn in reality
- Colour: 2.4 (was 2.7). Repairer says 1.4 with the old light; both are below what a visitor sees.

**Open at the second review** (see the later repairs above)

- Minor: With only measured parts the back of the north wall hangs beyond the podium
- Minor: Drums too even in colour
- Minor: Marks never tried; south side unseen
- Not confirmed: South side of the podium: no solved photograph

Still needed: a test with a phone at the monument.

<a id="zarqa-hammam-as-sarah"></a>
### Hammam as-Sarah

Destination `zarqa-qasr-al-hallabat` · Zarqa · **Improved, not approved**

Inspected before by: alignment, experience, geometry, history1, performance, tracking, visual. Reviewed after by: R2.

| | Historical /20 | Alignment /15 | Tracking /8 | Geometry /15 | Look /10 | Performance /6 | Total /74 |
|---|---|---|---|---|---|---|---|
| Before | 14 | 13 | 5.5 | 11 | 4.5 | 5.3 | **53.3** |
| First review | 17 | 13 | 5.5 | 13 | 7.5 | 5.5 | **61.5** |
| Second review | 17 | 13.5 | 5.5 | 13.5 | 8 | 5.5 | **63** |

| Before | After |
|---|---|
| ![before](pictures/zarqa-hammam-as-sarah-before.jpg) | ![after](pictures/zarqa-hammam-as-sarah-after.jpg) |

**Historical accuracy: problems and corrections**

- Done: Smooth dome, heated rooms not shown inside. Changing, warm and hot room built inside from Arce fig. 5; umbrella dome with 20 webs (inferred), five round windows (number hypothetical)
- Done: Chamber between warm and hot room closed and marked measured. Open slot x -.95..2.70, z -14.65..-14.20 in the roof; in the note 'Heated rooms'
- Done: Rest rooms with plain grey floor, latrine open to the sky. Mosaic of diagonal squares, latrine floors .20 higher with a hole, end walls and small vaults
- Done: Lintel shows two plain circles. Knotted wreaths with ribbon ends, tablet with handles and flowers, half round relief .034 m
- Done: Pilasters, threshold and five marble bands missing in the alcove. Built; pilaster height hypothetical
- Done: Red inscription above the pool not named. In the note 'Pool'; no invented painting

**Look: problems and corrections**

- Done: Smooth dome, heated rooms not shown inside. Changing, warm and hot room built inside from Arce fig. 5; umbrella dome with 20 webs (inferred), five round windows (number hypothetical)
- Done: Lintel shows two plain circles. Knotted wreaths with ribbon ends, tablet with handles and flowers, half round relief .034 m
- Done: Blocks too long, colour too grey-yellow. .65 m; palette values in use
- Not done by the repairer: Pitted porous stone looks smooth. Texture files are shared

**Shape of the model: problems and corrections**

- Done: Dark wedges where vaults meet the front parapet. They were the inner end walls of the vaults standing out through the roof; narrowed to the width at that height
- Done: Dark flat sheets in the doorway. Removed; the door leads into the changing room
- Done: Open rear corner, triangles without area at the pole of domes. Closed; poles are fans now

**Alignment and tracking: problems and corrections**

- Not done by the repairer: A mark beside the right stone is not noticed; file stored loosely. Shared code

**Performance and use: problems and corrections**

- Done: Hidden backs and joint lines. inside=False, no joint geometry
- Not done by the repairer: A mark beside the right stone is not noticed; file stored loosely. Shared code

**Repairs after the first review**

- Done: Door passage: back edge of the beam 12 px too low, inner side 7 px off. wall .74 thick instead of .83, second beam behind the lintel with its underside at 2.985; both edges now within 1 to 2 px
- Done: Low walls right of the door open between their faces. top of rough stones closed, MEASURED; broken ends of the rows and the raised rubble face added too
- Done: Wreaths are smooth rings. overlapping leaves with bands after photo 37
- Done: Pilasters browner than in the photo, sunlit roof too light. both colours two thirds of the way
- Not done: Far left end of the low wall 12 px too far left. photo gives x -4.4, plan -4.65; the stated inside width of 7.82 m speaks for the plan; needs a tape. Its height was corrected (.41 to .38)
- Not done: Map place 5 to 10 m uncertain. needs a GPS point at the door

**Repairs after the second review (not scored again)**

- Done: Tops of low walls are smooth bright plates. Uneven, with their own darker colour. Front wall top: photograph (199, 182, 141), model (187, 165, 122).
- Done: Stray short dark lines above the hall arches. Still there after the new finish.py. They were the joints of the wedge stones, but level wall rows were drawn across the same stones. The wedge stones have their own colour without rows now, so each line is the edge of a stone.
- Not done: Far left wall end 12 px too far left. Needs the site.
- Not done: Map place 5 to 10 m. Needs the site.
- Not done: Never tested on a phone or on site. Needs the site.

**Second review**

- Historical: Texts separate rebuilt, measured and guessed parts well
- Alignment: Door passage corrected to 1 to 2 px; far left wall end still 12 px; map place 5 to 10 m
- Tracking: Mark method unchanged; simulated error only, 9 in 10 marks: 0.05 m at 4 m, 0.09 m at 8 m. That test is older than the rebuilt model. Never tested on a phone or on site.
- Geometry: Low walls closed, rubble cores added, wreaths leafy; wall tops are flat plates
- Visual: Good stone; flat bright wall tops and simple hall
- Performance: 44,479 triangles in the detailed version, 1.9 MB. Never run on a phone.
- Fit in the photo: 12 px, 20 cm. far left end of the low wall; everything else 1 to 4 px (1 to 3 cm)
- Colour: Mean 0.8 on the walls. Tops of the low walls are far too light: smooth bright plates where the photo shows rough, partly shaded rubble.

**Open at the second review** (see the later repairs above)

- Minor: Tops of low walls are smooth bright plates
- Minor: Stray short dark lines on the walls above the hall arches
- Minor: Far left wall end 12 px too far left
- Minor: Map place 5 to 10 m
- Minor: Never tested on a phone or on site

Still needed: a test with a phone at the monument.

<a id="amman-qasr-mushatta"></a>
### Throne Hall, Qasr al-Mushatta

Destination `amman-qasr-al-mushatta` · Amman · **Improved, not approved**

Inspected before by: alignment, experience, geometry, history1, performance, tracking, visual. Reviewed after by: R2.

| | Historical /20 | Alignment /15 | Tracking /8 | Geometry /15 | Look /10 | Performance /6 | Total /74 |
|---|---|---|---|---|---|---|---|
| Before | 15 | 14 | 4.5 | 11 | 1.5 | 3 | **49** |
| First review | 17.5 | 13.5 | 5 | 12.5 | 6.5 | 5 | **60** |
| Second review | 17.5 | 14 | 5 | 13.5 | 7 | 5 | **62** |

| Before | After |
|---|---|
| ![before](pictures/amman-qasr-mushatta-before.jpg) | ![after](pictures/amman-qasr-mushatta-after.jpg) |

**Historical accuracy: problems and corrections**

- Done: Throne room and hall are bare although sculpture is published: a reclining limestone lion 0.725 m high and 1.215 m long, a second lion paw from the throne room and two fragmentary female figures.. two lying lions, hypothetical place, .725 x 1.215 m; note says what was found
- Done: Column capitals are plain baskets and carry the evidence of the shaft.. leaf capitals on the ten lower columns, inferred
- Done: Red paint seen by Schulz on the rosettes is not shown and not told to the visitor.. sentence in the note; stone left unpainted
- Not done by the repairer: Closed flat blocks hide the vaults of the side rooms that still stand.. which rooms still have vaults, and how high, was not measured in any source I could open; said in the texts instead

**Look: problems and corrections**

- Done: Limestone, brick, floor, marble and plaster all have red = 250-255 and render neon orange. palette
- Done: Brick has a joint only every .36 m and therefore reads as orange plaster. brick rows .09 x .27 m; the size is an estimate from photographs
- Done: Marble columns have the same orange as the walls. palette
- Done: Rosettes, the carved arch and the capitals are simplified lumps on an otherwise plain gate. rosettes, four rolls under each arch, vine scrolls on the arch and pier capitals of the throne room

**Shape of the model: problems and corrections**

- Done: Joints stop about 1 m before the gate block, leaving a plain strip.. drawn joint lines dropped, the shader draws stone and brick rows up to the gate block
- Done: Rosettes are flat hexagon plates on top of each other.. curved boss with eight petals, 48 x 12 steps; petal number read from photographs
- Done: Inner doorways are black sheets.. dark rooms behind the side doors and throne room doors, hypothetical
- Not done by the repairer: 334 triangles under ground, 188 without area.. the court lies .25 m below the hall floor (photo), so the walls must start there; faces without area are removed by the shared last step

**Alignment and tracking: problems and corrections**

- Not done by the repairer: Pier edge about 8-10 px off in the steep view _120. finding itself says: no change
- Not done by the repairer: A mark set beside the right stone is not noticed; the building appears in the wrong place with the text "Aligned, usually to within ...". shared code (writer, renderer, app), not in this monument's files
- Done: The anchors sit close together compared with the size of the building, so small anchor movements swing its far end.. two more anchors at x -20 and +20

**Performance and use: problems and corrections**

- Done: The simulation tells an untrue story: the hall "gets ... its high brick walls and its flat ceiling back". The palace was never finished, as the summary itself says.. poses/amman-qasr-mushatta.texts.json, EN and AR
- Done: Level instruction: "where the left side of the wide middle arch, on the stone pier above its foot meets the ground". Above the foot and on the ground cannot both be true.. calibration.level
- Done: Dead source link.. link opens
- Done: In the simulation tour the part "Hall" is labelled "Evidence: found or still standing at the site.", but most of it is not.. label set to a guess-level value (.4) in texts.json; the shared page now works the label out from the model (build_app_demo.py line 82)
- Not done by the repairer: The palace never fits in the 3D viewer on an upright phone.. shared 3D viewer
- Done: "غرف صغيرة مقبّبة" = domed rooms.. معقودة
- Not done by the repairer: The file is stored loosely.. shared code (writer, renderer, app), not in this monument's files

**Repairs after the first review**

- Done: Plain upright bands without bricks in the apses and wall corners of the throne room. palette option narrow for BRICK; rendered from 0,1.7,-10 / -21 / -27: brick rows on all round walls
- Done: Side wings are blank boxes from outside. Schulz's plan checked: no openings towards the court (photos 52 and 161 also show a closed wall), so the front stays blank; one doorway added on each outer side, HYPOTHETICAL
- Done: Dark red new bricks at the wall tops are missing. own colour RED with measured lower edge on both hall walls, rear wall and throne room; front walls left in one colour because the edge could not be measured
- Done: Rosettes deeper, worn, on many-sided blocks. rebuilt with six lobes, deep bowl, old upper and smooth new lower half; the fine pierced leaves are only suggested
- Done: Feet of the left piers up to 8 px off. outer piers moved outwards by 12 and 21 cm, feet narrower towards the openings; shafts now within about 3 px, middle feet within about 5 px
- Done: A thin sheet hung in the side doors of the hall at 2.4 m. own find; stone foot now built between the doors
- Not done: Vine carving is coarse. triangle budget is used up (108,965 of 110,000)
- Not done: Sunlit left wall paler in the photo. the right wall of the same brick is not paler, so it is light, not stone

**Repairs after the second review (not scored again)**

- Done: Modern red bricks run through the finished hall. A skin of old brick covers them; they show only when guesses are hidden.
- Done: Red brick patch on the front missing; vine coarse. New bricks on both front walls and beside the outer piers, lower edge read in two photographs, about 0.2 m either way. The vine on the piers has two finer rows; the vine on the arch is still simplified.
- Done: Guessed wing doors open onto a wall. They are closed plank doors now.
- Done: Plain end face at the broken right wall. Broken ends step back brick by brick.
- Not done: Never tested on a phone or on site. Needs the site.

**Second review**

- Historical: Texts say clearly what is known; blank court side of the wings is supported by plan and photographs
- Alignment: Pier feet now 3 to 5 px, arches and walls 1 to 4 px
- Tracking: Mark method unchanged; simulated error only, 9 in 10 marks: 0.10 m at 8 m, 0.23 m at 16 m. That test is older than the rebuilt model. Never tested on a phone or on site.
- Geometry: Brick rows on all round walls, rosettes deep with lobes; vine carving coarse
- Visual: Much better apses; hall dark, and the repair bricks make a red stripe inside the finished hall
- Performance: 108,965 triangles, near the usual limit. Never run on a phone.
- Fit in the photo: 5 px, 8 cm. pier feet; arches and hall walls 1 to 4 px
- Colour: Mean 2.1. The sunny left wall is 10 to 14 paler in the photo, the shaded ones agree within 6.

**Open at the second review** (see the later repairs above)

- Minor: Modern red bricks are also drawn through the finished hall as a stripe
- Minor: Red brick patch on the outer right front wall missing; vine carving coarse
- Minor: Guessed doors of the wings open onto a brick wall right behind
- Minor: Plain end face without joints at the broken right wall in the measured view
- Minor: Never tested on a phone or on site

Still needed: a test with a phone at the monument.

<a id="zarqa-hallabat-mosque"></a>
### Mosque of Qasr al-Hallabat

Destination `zarqa-qasr-al-hallabat` · Zarqa · **Improved, not approved**

Inspected before by: alignment, experience, geometry, history1, performance, tracking, visual. Reviewed after by: R2.

| | Historical /20 | Alignment /15 | Tracking /8 | Geometry /15 | Look /10 | Performance /6 | Total /74 |
|---|---|---|---|---|---|---|---|
| Before | 14 | 12.5 | 5.5 | 10 | 5 | 4.1 | **51.1** |
| First review | 17 | 13.5 | 5.5 | 12.5 | 7 | 5.5 | **61** |
| Second review | 17 | 14 | 5.5 | 13.5 | 7.5 | 5.5 | **63** |

| Before | After |
|---|---|
| ![before](pictures/zarqa-hallabat-mosque-before.jpg) | ![after](pictures/zarqa-hallabat-mosque-after.jpg) |

**Historical accuracy: problems and corrections**

- Done: Mihrab width marked measured but other figure recorded. Measured again on a straight photograph: 1.31 opening, 2.28 frame; 1.78 not confirmed, reason in the research note
- Not done by the repairer: Small columns beside the mihrab drawn as strips. Wrong finding: photograph 1 shows fluted pilasters. Strips replaced by such pilasters
- Done: Side windows without lobes. Seven lobes above each side door; the other windows are plain in the photo
- Not done by the repairer: Moulding at 2.10 m. Four photographs of the inner walls show none
- Not done by the repairer: Date about 730. Page gives no source

**Look: problems and corrections**

- Not done by the repairer: Moulding at 2.10 m. Four photographs of the inner walls show none
- Done: Flutes of the jambs. Round rods
- Done: Colour too yellow, domes smooth. Palette; plaster texture is shared

**Shape of the model: problems and corrections**

- Done: Two floors flicker at the foot of the arches. Floors end where the sills of the arches begin, along the slanted walls
- Done: Open slot between roof slab and cornice. Slab has edges and follows the slanted wall
- Not done by the repairer: Pilaster bases stand over the terrace edge. They really do
- Done: Hidden undersides, triangles without area. Removed

**Alignment and tracking: problems and corrections**

- Done: Coordinates are the middle of the building. Now the model origin; hint says not to stand at a corner
- Not done by the repairer: Mark beside the right stone; file stored loosely. Shared code

**Performance and use: problems and corrections**

- Done: Level instruction speaks of ground where a raised edge is. Own level text in both languages
- Done: Joint lines as geometry. Removed
- Not done by the repairer: Mark beside the right stone; file stored loosely. Shared code

**Repairs after the first review**

- Done: Black hole and loose cornice piece at the front corner of the porch when guesses are hidden. both broken ends closed with squared stones and a rubble core, MEASURED; cornice got its back; single stones of the core not surveyed
- Done: Pier stumps are open boxes without tops. tops, backs and sides added; terrace wall got a top too
- Done: Lowest step is a solid plate up to the terrace wall. three strips of slabs read from the photo laid flat; the filling behind them is inferred
- Done: Both stone colours too light. two thirds of the way; hall difference 0, dressed stone 2.1 (was 4.7)
- Done: Porch arch stood .22 m too low although 4.35 was written in the research file. own find; now within 2 px of the photo
- Done: Toothing stones at the south-east corner missing. own find; four stones, MEASURED
- Done: Pilasters beside the mihrab not confirmed by the reviewer. photo no. 1 shows flat fluted pilasters; no change needed
- Not done: Regular joints against uneven real rows. the shared shader draws regular rows
- Not done: Hall and mihrab size not found in the two open papers. Bisheh 1980 could not be opened

**Repairs after the second review (not scored again)**

- Done: Back wall and niche end above the ground. Both go down to -0.75 m, INFERRED.
- Done: Stone rows too regular. Three sets of rows (0.345, 0.41 and 0.35 m) read in rectified photographs of the north and east walls; the two walls agree to 5 cm.
- Done: Simple version above the 35% rule. 33.8%: simpler far columns and arch stones.
- Not done: Dig report of 1980 not opened. Bisheh's report was not found online.
- Not done: Never tested on a phone or on site. Needs the site.

**Second review**

- Historical: Texts clear; the main dig report of 1980 is still not opened
- Alignment: Porch arch raised and now 1 to 4 px; far porch cornice about 4 px
- Tracking: Mark method unchanged; simulated error only, 9 in 10 marks: 0.06 m at 4 m, 0.10 m at 8 m. That test is older than the rebuilt model. Never tested on a phone or on site.
- Geometry: Porch corner, pier stumps and broken stones closed and added
- Visual: Good porch; stone rows too regular against the uneven real wall
- Performance: 43,792 triangles, 2.4 MB; simple version 41%, own rule 35%. Never run on a phone.
- Fit in the photo: 4 px, 5 cm. far end of the porch cornice; other edges 1 to 4 px
- Colour: Mean 2.2. The wall stone is 6.5 too dark on the sunny side and 5.8 too light on the shaded side: contrast of the light, not the stone. The dressed stone fits in the sun and is 8 too light in the shade.

**Open at the second review** (see the later repairs above)

- Minor: Back wall and prayer niche end about 0.5 m above the ground of the 3D viewer, a strip of light shows below
- Minor: Stone rows too regular
- Minor: Simple version above the 35% rule
- Minor: Dig report of 1980 not opened
- Minor: Never tested on a phone or on site
- Not confirmed: Pilasters beside the mihrab: the repairers name photo no. 1; I did not open it
- Not confirmed: Hall and mihrab sizes against Bisheh 1980

Still needed: a test with a phone at the monument.

<a id="mafraq-umm-al-jimal-praetorium"></a>
### The Praetorium, Umm al-Jimal

Destination `mafraq-umm-al-jimal` · Mafraq · **Improved, not approved**

Inspected before by: alignment, experience, geometry, history3, performance, tracking, visual. Reviewed after by: R3.

| | Historical /20 | Alignment /15 | Tracking /8 | Geometry /15 | Look /10 | Performance /6 | Total /74 |
|---|---|---|---|---|---|---|---|
| Before | 14 | 13 | 4.5 | 9 | 5 | 4.2 | **49.7** |
| First review | 17.3 | 13.4 | 6.3 | 13 | 7.8 | 5.3 | **63.1** |
| Second review | 17.4 | 13.9 | 6.3 | 13.5 | 8 | 5.3 | **64.4** |

| Before | After |
|---|---|
| ![before](pictures/mafraq-umm-al-jimal-praetorium-before.jpg) | ![after](pictures/mafraq-umm-al-jimal-praetorium-after.jpg) |

**Historical accuracy: problems and corrections**

- Done: The court is shown in bare blocks. Butler found remains of very hard plaster on smooth walls here and concluded that they were painted; de Vries reports mosaic and frescoed plaster in the cross-shaped room (Umayyad period). The note keeps only the second fact, the app neither.. thin plain plaster on the court walls, INFERRED; no paint, because Butler found no colour. Umayyad mosaic and painted plaster told in the note, not shown (later phase)
- Done: Heights that nobody knows are labelled measured. The west wall gets 1.5 m although the note says "How high the west wall stands today is not known; the model assumes 1.5 m"; the inner walls get 2.6, 2.0, 3.0 and 3.8 m without a line in the note.. all these heights are INFERRED now; only the tall corner stays measured
- Done: The Ionic capitals are two square blocks on a plain cushion. Butler drew them and explains them: square abacus, heavy echinus, narrow ring below, scrolls and egg-and-dart modelled in white stucco.. Ionic capital with rolls and slab in white stucco after Butler ill. 141 B, C
- Done: Built-in features on the plan are left out: two flat pilasters on the east court wall opposite the columns, two niches under the court windows, and six wall cupboards in room X.. pilasters, two niches, six cupboards built, INFERRED
- Done: Capital order and date are disputed (Butler Ionic, de Vries Corinthian; Butler 371, sign 3rd century) but the visitor is not told about the capitals.. note "Court": experts do not agree on the shape of the column tops

**Look: problems and corrections**

- Done: Wall is one even brown field; doors and windows hardly stand out. masonry shader, lintel blocks, dark openings with a pale court behind them
- Not done by the repairer: Lower rows are of much larger blocks in the photo. one kind of masonry per colour; a second wall colour would cut every opening in two. Minor
- Done: Stone colour is off: bring to the common Umm al-Jimal basalt. palette 115,106,97
- Done: Painted plaster and mosaic of the Umayyad rooms not shown. see 0

**Shape of the model: problems and corrections**

- Done: You look into the hollow upper front wall at its right end.. wall ends closed
- Done: Light lines between the stair steps and a stray thin line from the landing to the window.. steps overlap by 3.5 cm
- Done: White slit along the floor inside a door.. thresholds laid in all inner doors, floors joined
- Not done by the repairer: Windows have no grilles and lintels are plain slabs.. no grilles reported; the lintels are flush blocks in the photograph and are drawn like that, with the slot above the passage door

**Alignment and tracking: problems and corrections**

- Done: Mark 3 mixes a window high up with a place on the ground. name: "...; keep the line upright"
- Not done by the repairer: A mark set beside the right stone is not noticed; the building appears in the wrong place with the text "Aligned, usually to within ...". ArScene.kt (app code): not mine. The names of the marks were made clearer where they could be mixed up.

**Performance and use: problems and corrections**

- Done: English: the tall hall "has lost its walls and its roof". Arabic: "most of its walls". The hint sends people past its corner, which still stands to full height.. EN now: "has lost its roof and most of its walls"
- Done: The name has no place in it; two other monuments of the same town do.. "The Praetorium, Umm al-Jimal" / "دار الولاية، أم الجمال"
- Done: Level instruction "the left side of the right door, at the sill meets the ground".. calibration level: 'the sill of the right door'
- Done: Geometry spent on thin joint lines, which are smaller than a pixel from far away.. joint geometry removed; the shader draws the joints
- Done: The file is stored loosely.. solved by the new write_glb (packed file)

**Repairs after the first review**

- Done: Outside stair 13-28 cm off and too steep. 12 steps read one by one; the photo shows full risers with a slanted underside, not slabs .12 m thick as the review proposed
- Done: Disc in the air when guesses are hidden. evidence of its gable
- Done: Square hole beside the right-hand door. .44 x .50 m on the photo (review: .3 x .25); the missing stone is a guess
- Done: All rows equal. lowest five rows .55 m, above .38 m
- Done: Lintel stone 3 levels too light. now 1.8
- Done: White slit along the floor inside a door. confirmed and closed: floor was 5 cm short

**Repairs after the second review (not scored again)**

- Done: Light gap in the wall top left of the stair, where the photo shows rubble. rubble added on the wall, 9.26-10.20 m, inside its thickness, so the rebuilt wall hides it
- Not done: Thin light line down the plaster of the columned hall. no gap: it is the lit side of the flat pilaster opposite the column (Butler); the floor line steps out there too
- Not done: Map position good to 5-10 m only. needs a reading on site
- Not done: Never tried on a phone or at the monument. needs a visit

**Second review**

- Historical: No text changed; labels agree with what stands.
- Alignment: Front, openings, new stair steps and quoins fit within 1-3 px.
- Tracking: Unchanged: 0.09 m median, 0.17 m for 9 in 10.
- Geometry: Stair, hole and gable right; one small see-through spot in the wall top.
- Visual: Lower rows higher than upper ones as in the photo, colour within 1.1.
- Performance: 1.8 MB, 36,000 triangles.
- Fit in the photo: 1 px, 1 cm. openings 0-1 px, stair 1-3 px, right corner 1-2 px
- Colour: Weighted 1.1.

**Open at the second review** (see the later repairs above)

- Minor: A small light gap in the wall top left of the stair, where the photo shows rubble
- Minor: Thin light line down the plaster of the columned hall
- Minor: Map position good to 5-10 m only
- Minor: Never tried on a phone or at the monument

Still needed: a test with a phone at the monument.

<a id="jerash-temple-of-zeus"></a>
### Temple of Zeus, Jerash

Destination `jerash-roman-city` · Jerash · **Improved, not approved**

Inspected before by: alignment, experience, geometry, history3, performance, tracking, visual. Reviewed after by: R1.

| | Historical /20 | Alignment /15 | Tracking /8 | Geometry /15 | Look /10 | Performance /6 | Total /74 |
|---|---|---|---|---|---|---|---|
| Before | 12 | 12 | 3 | 7 | 5.5 | 3.4 | **42.9** |
| First review | 16 | 12.5 | 6.5 | 12 | 7 | 5 | **59** |
| Second review | 16.5 | 13 | 6.5 | 12.5 | 7.5 | 5 | **61** |

| Before | After |
|---|---|
| ![before](pictures/jerash-temple-of-zeus-before.jpg) | ![after](pictures/jerash-temple-of-zeus-after.jpg) |

**Historical accuracy: problems and corrections**

- Done: Front stairway missing. 26.8 m wide with two landings as published; steps HYPOTHETICAL; the whole part is labelled a guess
- Done: Room not divided, no statue platform. Platform and two pairs of cross walls HYPOTHETICAL
- Done: 15 m column height. Explained in the text
- Done: Inner columns. Text

**Look: problems and corrections**

- Done: Large blank gable dominates. Same; stays a guess
- Done: Stone colour. Palette
- Done: Roof is a sheet. Cover tiles
- Done: Niches lack frames. They had frames, but their sides were inside out; repaired

**Shape of the model: problems and corrections**

- Done: Black slots in the beams and under the gable. Closed mouldings, higher gable field, gutter
- Done: Crude capitals. Shared new capital on the front half; simple ones behind row 6
- Done: Empty gable, plain roof. Dentils, moulded frame, rows of cover tiles; all HYPOTHETICAL
- Done: Colour change in the simple level. Fewer mixed blocks; not measured again

**Alignment and tracking: problems and corrections**

- Done: Too far for the marks. maxMetres 55 (between 45 and 59 asked for, because the near limit is 40)
- Not done by the repairer: A mark set beside the right stone is not noticed. App code, not mine
- Done: Position 20 m off. 32.276558, 35.890093
- Done: Order of the marks and level mark. Left to right; corner column

**Performance and use: problems and corrections**

- Done: Feet of the columns hidden when near. minMetres 40 and hint
- Done: Summary silent about today. Added EN and AR
- Done: Middle of a corner. It is a square pier 1.7 m wide; renamed
- Done: Same source twice. Merged
- Done: Arabic for vaulted. معقودة
- Not done by the repairer: Drawing passes and file packing. Shared code

**Repairs after the first review**

- Done: Right podium side measured although blocks lie before it. Only partly right: another photograph shows it standing to z -25.5. Measured to there, inferred behind; also inferred: right half of the back, front below today's ground
- Done: Room bare and dark. Slab floor (guess) and closer wall tones; light in rooms is the main session's
- Done: Back columns with plain cones. Full capitals on the three that stand at the back right
- Done: Stairway looks like a loose wedge. Podium foot carried down to the lower terrace behind it, guess
- Done: Wall blocks alternate brown and grey. Four close honey tones; largest colour difference 4.0 -> 1.5 on the main stones
- Done: Ragged front wall up to 12 px off. Dressed face and core modelled as two broken layers, read from the photograph
- Done: Door sides measured to 4.7 m (found here). That was the width of the door; now as high as the wall beside them (right .6 m)
- Done: Hollow behind the inferred right front niche (found here). Closed with a measured wall face

**Repairs after the second review (not scored again)**

- Done: Four plain light capitals next to carved dark ones on the right side. all capitals carved and in one colour
- Done: Podium blocks slightly green against the warm real ones. three podium tones a few steps to red
- Not done: Stairway, room division and right niche have no measured source. needs a visit

**Second review**

- Historical: Door sides, back half and buried front no longer claimed as measured; the text says that fallen blocks hide most of the right side.
- Alignment: Ten front and side columns, three back columns, pier, niches and window frames on the real edges, 1-5 px; broken front wall now modelled in two layers.
- Tracking: Best marks in Jerash: pier, shortest stump, corner column, last before the gap; no phone.
- Geometry: Stairway has masonry behind it, back columns carved; plain and carved capitals stand side by side at the back.
- Visual: Walls one honey tone now; room has slabs and is lighter but still a bare brick box; podium stone a little green.
- Performance: 96,000 and 29,000 triangles, 4.5 MB.
- Fit in the photo: 1-5, up to 7 at broken edges px, 3-14 cm. rubble edge of the south wall; the 19.5 cm shift in m.json is false: red edges at the shafts, bases and windows lie on the photo without shift
- Colour: 1.8 (was 2.1).

**Open at the second review** (see the later repairs above)

- Minor: Four plain light capitals next to carved dark ones on the right side
- Minor: Podium blocks slightly green against the warm real ones
- Minor: Stairway, room division and right niche have no measured source

Still needed: a test with a phone at the monument.

<a id="maan-petra-temple-winged-lions"></a>
### Temple of the Winged Lions, Petra

Destination `maan-petra` · Ma'an · **Improved, not approved**

Inspected before by: alignment, experience, geometry, history2, performance, tracking, visual. Reviewed after by: R1.

| | Historical /20 | Alignment /15 | Tracking /8 | Geometry /15 | Look /10 | Performance /6 | Total /74 |
|---|---|---|---|---|---|---|---|
| Before | 11 | 10.5 | 5.5 | 7 | 2 | 4.4 | **40.4** |
| First review | 17.5 | 12.5 | 6 | 12.5 | 7.5 | 5 | **61** |
| Second review | 17.5 | 12.5 | 6 | 13 | 7.5 | 5 | **61.5** |

| Before | After |
|---|---|
| ![before](pictures/maan-petra-temple-winged-lions-before.jpg) | ![after](pictures/maan-petra-temple-winged-lions-after.jpg) |

**Historical accuracy: problems and corrections**

- Done: Hall without its painted plaster. Plaster inferred, arrangement of colours hypothetical
- Done: Hall floor called measured; marble missing. Floor inferred; black and white marble on the platform. White and brown bands of the hall left out: the source page could not be opened
- Done: Lions cannot be recognised. Lion with mane, muzzle, forelegs and feathered wings at each corner
- Done: Niches missing. Between the wall columns, one with an eye stone; size hypothetical
- Done: Aretas inscription and start of the dig. Timeline

**Look: problems and corrections**

- Done: Hall without its painted plaster. Plaster inferred, arrangement of colours hypothetical
- Done: Lions cannot be recognised. Lion with mane, muzzle, forelegs and feathered wings at each corner
- Done: Roof without tiles, in wall colour. Tiles, hypothetical
- Done: Stone colour. Palette of Petra sandstone
- Not done by the repairer: Floor a plain sheet. Hall paving is not published; no slabs invented

**Shape of the model: problems and corrections**

- Done: Lions cannot be recognised. Lion with mane, muzzle, forelegs and feathered wings at each corner
- Done: Underside of the hall wall open beside the porch, different base heights. One base at -4.0 m, closed at the back; the hall itself stands on the slope
- Done: Loose block at the gable corner. One piece per side with vertical cut on the level cornice
- Done: Roof without tiles, in wall colour. Tiles, hypothetical
- Done: Buried triangles. Walls single sided where a lining stands in front

**Alignment and tracking: problems and corrections**

- Done: Stored point 21 m off. 30.330254, 35.442523
- Done: Marks only 2 m apart, none unique. Platform corner

**Performance and use: problems and corrections**

- Done: Latin letters in Arabic text. Name written in Arabic

**Repairs after the first review**

- Done: Foot of the hall walls hangs above the ground. Goes down in three steps to -1.5 m over 7.5 m, HYPOTHETICAL
- Done: Hall floor blank. Kept; the note says the paving is not known
- Not done: Only one of four marks unique. Not followed: the proposed corner is .24 m from an existing mark and cannot be made out in the photo

**Repairs after the second review (not scored again)**

- Not done: Marks look alike. needs a visit
- Not done: The porch foot is a regular masonry block, the real one is rubble with fallen drums. left as the review says

**Second review**

- Historical: Twelve lion capitals, platform, painted hall as checked; the note now says the paving is not known, in both languages.
- Alignment: Every standing shaft on its real one within 1-3 px; porch base up to 5 px at rubble edges.
- Tracking: Three columns in rows of look-alikes and one platform corner; no phone.
- Geometry: Outer wall now steps down beside the porch; complete and closed.
- Visual: Hall clearer and calmer than before; the brown floor stays empty by choice.
- Performance: About 108,000 and 36,000 triangles, 4.8 MB.
- Fit in the photo: 1-3 at columns, up to 5 at the porch base px, 5-15, up to 25 cm. broken tops of the porch base; clear_cm 84 in m.json is a false pairing of neighbouring shafts
- Colour: 1.4 (was 1.1): right.

**Open at the second review** (see the later repairs above)

- Minor: Marks look alike
- Minor: The porch foot is a regular masonry block, the real one is rubble with fallen drums

Still needed: a test with a phone at the monument.

<a id="maan-petra-byzantine-church"></a>
### Byzantine Church, Petra

Destination `maan-petra` · Ma'an · **Improved, not approved**

Inspected before by: alignment, experience, geometry, history2, performance, tracking, visual. Reviewed after by: R1.

| | Historical /20 | Alignment /15 | Tracking /8 | Geometry /15 | Look /10 | Performance /6 | Total /74 |
|---|---|---|---|---|---|---|---|
| Before | 12 | 14 | 5 | 9 | 3.5 | 4.4 | **47.9** |
| First review | 16.5 | 11 | 6.5 | 12 | 7 | 5 | **58** |
| Second review | 17 | 13 | 6.5 | 12.5 | 7.5 | 5 | **61.5** |

| Before | After |
|---|---|
| ![before](pictures/maan-petra-byzantine-church-before.jpg) | ![after](pictures/maan-petra-byzantine-church-after.jpg) |

**Historical accuracy: problems and corrections**

- Done: Nave called stone slabs; it was cut marble. Framed fields of cut marble; star fields after remains seen in photo 29, the rest hypothetical; text changed
- Done: Aisle mosaics only a repeated diamond pattern. Vine with three rows of circles in the north, figures between animals in the south; scheme inferred, figures hypothetical
- Done: All capitals alike. Five kinds, position hypothetical
- Done: Glass mosaic of the apse missing. Gold half dome with blue band, no figure, hypothetical; note says the picture is unknown
- Done: Half-round apse mosaics and early animal panel missing. Added, inferred

**Look: problems and corrections**

- Done: Aisle mosaics only a repeated diamond pattern. Vine with three rows of circles in the north, figures between animals in the south; scheme inferred, figures hypothetical
- Done: All capitals alike. Five kinds, position hypothetical
- Done: Glass mosaic of the apse missing. Gold half dome with blue band, no figure, hypothetical; note says the picture is unknown
- Done: Walls vivid salmon red. Palette from two photos

**Shape of the model: problems and corrections**

- Done: Aisle roofs and beams run over the block of the apses. Own aisle function: roof ends at the block, rafters slope under the boards
- Done: Pale strip of lining outside above the block. Stone sheet outside the upper walls and above the block
- Done: Inner gable stone coloured. lining=PLASTER
- Done: Hidden faces in one plane. Linings .015 to .02 in front of the stone

**Alignment and tracking: problems and corrections**

- Not done by the repairer: Accuracy assumes ARCore measures the steps perfectly. Kotlin code, not mine
- Done: Marks must be counted along the rows. Each mark has a sign of its own; the 2 m column without capital occurs only once
- Not done by the repairer: Page size, index size, packing, filter pivot, wrong mark not noticed. Shared code

**Performance and use: problems and corrections**

- Done: Nave called stone slabs; it was cut marble. Framed fields of cut marble; star fields after remains seen in photo 29, the rest hypothetical; text changed
- Done: Thin joint lines. No joint geometry left; rows of .40 m as read in the photo
- Not done by the repairer: Page size, index size, packing, filter pivot, wrong mark not noticed. Shared code

**Repairs after the first review**

- Done: Simulation camera leans 1.9 degrees; heights read with it are wrong. Checked first: with my own solution from steps, shaft axes, feet and upright edges the lean is 0.15 degrees (reviewer 0.0). Then solved together with a second photo (Commons no. 29, from the west door), which the old work had not used. Camera (-3.26, 1.70, -1.24), focal 1053 px, lean -0.1; 44 values in photo 10, median 0.5 px, largest 2.9. All heights read again from both photos. Some differ from the reviewer: north wall 2.64 (photo 29: 2.70, photo 10: 2.59) all along, not 2.10 west of the door - there photo 10 is covered by a capital. Drums on the fifth and sixth north columns lie on modern wooden spacers, so 0.85 and 0.70 instead of 1.54 and 1.45
- Done: Moulded bases shown as standing where the photo shows none. measured rolls only on north columns 2 and 3; worn foot measured on N4, S3, S4, S5; bare shaft elsewhere; the rebuilt rolls are inferred
- Done: Shafts too thick. radius .285 (both photos .27 to .30)
- Done: Left metre of the chancel steps broken. inferred there, rough core measured; step heights .21 .45 .60; south end 12 cm shorter
- Done: Column stone too dark. columns, steps, seats lighter, walls more orange, two thirds of the way; stored light still belongs to the old camera
- Done: Both doors of the north wall drawn with standing lintel (found here). lintels are gone in photos 29 and 45; now inferred
- Done: Side apses had no floor and the masonry round the apses was hollow (found here). floor carried on, broken masonry closed in three simplified steps up to 3.4 m as in both photos
- Done: Apse walls look like doors without joints. narrow: true for the wall stone

**Repairs after the second review (not scored again)**

- Done: Unseen heights counted as measured to 5 cm. labels INFERRED, note changed in both languages
- Done: West wall stub is hollow from above when only the standing part is shown. top closed
- Done: Columns darker and greyer than the real ones. 250,216,184 instead of the proposed 250,235,205, which has the wrong hue; difference 7.9 to 5.0
- Not done: Heights of four columns and the west wall. needs a visit

**Check of the serious fault by R1:** solved. With only the standing parts shown, both side walls now end in a closed face of stone blocks as high as the walls stand, from eye height and from above; nothing hollow is left. The full model shows clean west corners and no doubled or flickering stones there. The low west wall between them stays hidden in the standing-only view, because its height is now labelled as inferred.

**Second review**

- Historical: Heights read again from two photos, door lintels and column feet correctly labelled now; but the west wall stub (1.5 m) and the stumps no photo shows still count as measured, and the note promises 5 cm for all of them.
- Alignment: New camera: shafts, steps, wall tops and apse piers lie on the edges of the photo within 0-3 px at 1-20 m.
- Tracking: Marks are really distinct (crack, loose drum, height, no capital), across the full depth of the nave; no phone.
- Geometry: Broken steps, feet and apse masonry follow the photo; the west wall stub is an open box when only the standing part is shown.
- Visual: Inside convincing; real columns are warm beige, the model greyer and darker in the photo light; upper walls plain.
- Performance: Texts clear in both languages, corrected sizes; size of file unchanged.
- Fit in the photo: 0-3, up to 5 at rubble in the apses px, 1-3 near, about 5 at the steps cm. left apse mouth
- Colour: 2.5 (was 3.1). Floor 0.7 and walls 3.0 right; columns 7.9, too dark: real in the picture, not the photo's light alone, because floor and columns stand in the same shade.

**Open at the second review** (see the later repairs above)

- Minor: Unseen heights counted as measured to 5 cm
- Minor: West wall stub is hollow from above when only the standing part is shown
- Minor: Columns darker and greyer than the real ones
- Minor: Heights of four columns and the west wall
- Not confirmed: Height of the first columns, second south column, eighth north column and the west wall: seen in no photo at hand

Still needed: a test with a phone at the monument.

<a id="amman-nymphaeum"></a>
### Nymphaeum of Amman

Destination `amman-al-balad-markets` · Amman · **Improved, not approved**

Inspected before by: alignment, experience, geometry, history1, performance, tracking, visual. Reviewed after by: R2.

| | Historical /20 | Alignment /15 | Tracking /8 | Geometry /15 | Look /10 | Performance /6 | Total /74 |
|---|---|---|---|---|---|---|---|
| Before | 12 | 9.5 | 3 | 5 | 4.5 | 3 | **37** |
| First review | 16.5 | 13 | 4.5 | 12 | 8 | 5 | **59** |
| Second review | 16.5 | 13.5 | 4.5 | 13 | 8 | 5 | **60.5** |

| Before | After |
|---|---|
| ![before](pictures/amman-nymphaeum-before.jpg) | ![after](pictures/amman-nymphaeum-after.jpg) |

**Historical accuracy: problems and corrections**

- Done: Column height 12.0 m against about 10 m including base and capital in the newest study.. measured again in three photographs together: the whole shaft ends at 10.3 m; capital inferred; the note names the conflict
- Done: Walls and podium are bare stone; they were cased in marble.. slabs inferred, frames hypothetical
- Done: Beam, frieze and cornice are plain mouldings although their carving is published.. beads, scroll frieze with heads, teeth, brackets; busts of people left out
- Not done by the repairer: Fewer niches than published (about 28 against about 40).. niches of the platform front: Butler draws two in the ruin, not found in photo 42; reason in the research note
- Not done by the repairer: All small arches are round; Butler records a pointed one, and a sloping roof mark left of the main apse is not mentioned.. which passage is pointed is not known; said in the text, roof mark also in the text

**Look: problems and corrections**

- Done: Walls are smooth and spotted; the real ones are large ashlar with many small holes for marble slabs. courses .60 x 1.2 m; no clamp holes drawn since the slabs cover them
- Done: Known frieze of lions, panthers and scrolls is left out. frieze relief
- Done: Stone colour is off: too bright. palette

**Shape of the model: problems and corrections**

- Done: The three great apses look flat: the straight rear wall passes through them 2.08 m behind the front and hides the round back.. back wall left out behind the apses
- Done: A flat shelf crosses the half dome of the middle apse.. ring instead of lid
- Not done by the repairer: Niches are plain and one upper niche looks like a round hole.. partly: niches now have frames and sills (hypothetical, after Butler p. 58); ribs or a shell in the half domes have no source
- Done: 496 triangles without area, 70 slivers.. areas of zero size are no longer written
- Done: The platform is a plain slab.. slabs of about .9 m; moulded edge was there

**Alignment and tracking: problems and corrections**

- Done: Place is probably 15-17 m too far south-south-west. middle of the front from OSM way 680704095; the text says uncertain by about 8 m
- Done: The tall column is about 0.25 m too tall. 10.3 m, confirmed by solving the camera again
- Done: Marking error is large. 25 m: 20 m as asked would leave out the place where photo 42 was taken (22 m), 31 m was the other proposal
- Not done by the repairer: A mark set beside the right stone is not noticed; the building appears in the wrong place with the text "Aligned, usually to within ...". shared code (writer, renderer, app), not in this monument's files
- Done: The usual viewing distance is too far for the marks.. 25 m

**Performance and use: problems and corrections**

- Done: Level instruction: "Put the level line where the middle of ... the broken column just right of the tall one; its foot is on the platform meets the floor". It cannot be understood, and a visitor who takes the open ground instead of the platform puts the model 3.5 metres too low.. level text and names
- Done: The size of the arched beam is "hypothetical" in the confidence note, but the beam is drawn as inferred and stays when guesses are hidden.. the note now says inferred, size estimated
- Done: A 2025 study doubts that this was a fountain; only the last timeline line says so.. summary EN and AR
- Done: Surfaces are inside out. Culling back faces (a big saving) would open holes here, and the baked shade and the shadow offset are computed for the wrong side.. back wall cut out behind the apses; check_one 0.0 m2
- Not done by the repairer: The file is stored loosely.. shared code (writer, renderer, app), not in this monument's files

**Repairs after the first review**

- Done: Both ends of the platform are thin sheets with an open gap. Closing faces from the front line back to the end walls at both ends, INFERRED. Looked at from 45,1.65,20 and -45,1.65,20.
- Done: Main apse stands higher today than the measured part. Core of the wall read again in photo 42: three stepped half rings up to 5.15 m above the platform, MEASURED. The red line now runs along the top stones.
- Done: Pale columns 4 too dark. Shafts (246,228,201), carved parts (244,230,192): two thirds of the way.
- Not done: Column height 11.75 m against about 10 m in the newest study. Needs a measurement at the site; the text says so openly.
- Not done: Niches without ribs or shells. No source at hand describes them, so they are not invented.

**Repairs after the second review (not scored again)**

- Done: Wall right of the main apse about 0.6 m too low. It now stands 2.95 m above the platform, measured in the match photograph.
- Done: Platform end and end wall like thin sheets. The measured platform has a thickness and closed ends and reaches the pier; right wall beyond the apse, its back and the right apse sill are INFERRED.
- Done: Dark tiles on the platform; end walls blank. The dark tiles were holes between the paving stones: filled. The end walls have joints; no source shows more, so nothing was added.
- Done: Triangles above 110,000. 110,185 to 109,089: rounder columns of the frames and the shells simplified.
- Not done: Column height 11.75 or about 10 m. Needs the site.
- Not done: Map place good to about 8 m. Needs the site.
- Not done: Never tested on a phone or on site. Needs the site.

**Second review**

- Historical: Text says openly that the column height is disputed
- Alignment: Main apse now follows the real stones; elsewhere 1 to 4 px; one wall top at the right edge is off; map place good to about 8 m
- Tracking: Mark method unchanged; simulated error only, 9 in 10 marks: 0.36 m at 12 m, 0.63 m at 24 m. That test is older than the rebuilt model. Never tested on a phone or on site.
- Geometry: Platform closed at both ends, apse raised in three stepped half rings; end walls are still large blank blocks
- Visual: Clear and calm; upper niches in shade read as round holes
- Performance: 109,129 triangles, 4.74 MB. Never run on a phone.
- Fit in the photo: 30 px, 60 cm. top of the wall right of the main apse, at the right edge of the photo; elsewhere 1 to 4 px (2 to 8 cm)
- Colour: Mean 1.1: good.

**Open at the second review** (see the later repairs above)

- Minor: Wall right of the main apse is about 0.6 m lower than the real one
- Minor: Without guesses the platform end and end wall look like thin sheets from the side
- Minor: A few dark brown tiles stand out on the platform; end walls are blank
- Minor: Column height 11.75 m or about 10 m
- Minor: Map place good to about 8 m only
- Minor: Never tested on a phone or on site

Still needed: a test with a phone at the monument.

<a id="amman-citadel-umayyad-mosque"></a>
### Umayyad Mosque, Amman Citadel

Destination `amman-citadel` · Amman · **Improved, not approved**

Inspected before by: alignment, experience, geometry, history1, performance, tracking, visual. Reviewed after by: R2.

| | Historical /20 | Alignment /15 | Tracking /8 | Geometry /15 | Look /10 | Performance /6 | Total /74 |
|---|---|---|---|---|---|---|---|
| Before | 14 | 13 | 4.5 | 10 | 5 | 4.5 | **51** |
| First review | 16.5 | 13.5 | 5 | 13 | 7 | 5 | **60** |
| Second review | 17 | 13.5 | 5 | 13 | 7 | 5 | **60.5** |

| Before | After |
|---|---|
| ![before](pictures/amman-citadel-umayyad-mosque-before.jpg) | ![after](pictures/amman-citadel-umayyad-mosque-after.jpg) |

**Historical accuracy: problems and corrections**

- Done: The small niches of the front are blank panels labelled MEASURED; the real ones are filled with carved leaves and trees.. carving copied in simple form from photograph 89; measured in the eight standing arches, inferred elsewhere
- Not done by the repairer: In the rebuilt view five broken column stumps stand in front of a complete building.. not completed: a flat roof at the known column height of 3.03 m would hit the carved arches at 3.29 to 4.04 m. The text now names the 2025 proposal and says the stumps are shown as they are today
- Not done by the repairer: Interior is bare plaster although pieces of carved stucco were found in the court and cisterns, and a marble slab with a Kufic inscription painted red and blue.. finds named in the note; no band drawn because its place is not known
- Done: Text gives 'About 710 to 730' and 'built together with the palace' as a fact; no inscription or coin dates the building.. timeline: probably built together with the palace; no inscription gives the date
- Done: The small teeth in the band above the niches are drawn as dark painted triangles labelled MEASURED.. teeth are cut in relief

**Look: problems and corrections**

- Done: Upper half is spotted plaster with shallow empty panels. plain stone rows of .45 m, hypothetical
- Done: Lower wall has small rows; the photo shows slabs of about .60 x 1.0-1.4 m. slabs .60 x 1.2 m
- Done: Stone colour is off: too yellow; must equal the Amman limestone of the church beside it. palette
- Done: Wide stair is a plain ramp of lines. stones of different length, two stone colours

**Shape of the model: problems and corrections**

- Done: The sides of the door piers are inside out and look dark.. door frame rebuilt as thin front and wider rear part, ends closed; check_one under 1 m2
- Done: 96 triangles have normals against their winding.. mirrored parts rebuilt; see mesh.json
- Not done by the repairer: Capitals inside are plain blocks.. the capital of the one standing column is a plain block, so leaves would be wrong
- Done: Side walls are flat plaster and the roof is one flat sheet.. strips were there; cornice .16 m wide now on all four sides, stepped teeth on the south side too

**Alignment and tracking: problems and corrections**

- Done: The stored point is about 18 m from the model origin. 31.954859, 35.934313 with source in coordinateSource
- Not done by the repairer: The prayer hall is about 1.2 m too short. the excavators' plan was kept; the satellite picture is only sure to 1 m; written in the research note
- Not done by the repairer: A mark set beside the right stone is not noticed; the building appears in the wrong place with the text "Aligned, usually to within ...". shared code (writer, renderer, app), not in this monument's files
- Done: The anchors sit close together compared with the size of the building, so small anchor movements swing its far end.. two more anchors on the terrace corners, 16 m apart from the door

**Performance and use: problems and corrections**

- Done: Level instruction "the left side of the door, at the floor meets the ground".. level text
- Done: Name differs: English "Umayyad Mosque, Amman Citadel", Arabic without the word Amman.. Arabic name with the city
- Not done by the repairer: The file is stored loosely.. shared code (writer, renderer, app), not in this monument's files

**Repairs after the first review**

- Not done: Five broken stumps stand before a complete front. left as they are: no source gives the height of a porch, and a roof at the height of the hall columns would run into the carved arches; the text says so
- Done: Text does not say that the place of the carved pieces is unknown. added in English and Arabic: none lay in its old place, the restorers chose where each one goes
- Done: Carving soft and noisy from near. drawn again as sharp raised lines after photo 89 enlarged; the whole model went from 86,518 to 77,190 triangles
- Done: Doorways are open holes. plank wings half open in the three north doors, closed plank doors in the side walls and beside the mihrab, all HYPOTHETICAL
- Done: Lowest step ends about 10 px too high. every step edge read again at ten places; steps now lie on the photo, ground at -1.935
- Done: One stone colour 5.6 too light. step colour now differs by 0.6, all stones by 2.1 at most
- Not done: Dark stains missing, plaster empty. needs the shared shader; nothing is known of paint or stucco in its place

**Repairs after the second review (not scored again)**

- Done: Bright smears beside the flat pillars. Solved in finish.py by the main session; not touched here.
- Done: Steps are plain long blocks. The four old steps are single worn stones; their joints are read in the photograph from x -7.5 to 6 and go on in the same lengths beyond. The four repaired steps have thin joints.
- Not done: Simple version above the 35% rule. 41% to 36.3%. A further cut would show at the horseshoe arches.
- Not done: Stumps before a complete front; front 2 to 4 m from the map outline. Needs the site.
- Not done: Never tested on a phone or on site. Needs the site.

**Second review**

- Historical: Text now says none of the carved pieces lay in its old place and explains the stumps
- Alignment: Carved wall 1 to 3 px, steps now on the photo; the map outline puts the front 2 to 4 m further back
- Tracking: Mark method unchanged; simulated error only, 9 in 10 marks: 0.07 m at 6 m, 0.19 m at 12 m. That test is older than the rebuilt model. Never tested on a phone or on site.
- Geometry: Half open plank doors, sharper carving; steps are long blocks without joints
- Visual: Carving better from near, but the plain side walls now show bright smears; real stains and worn steps missing
- Performance: 77,190 triangles, 4.7 MB; simple version 41% of the detailed one, own rule 35%. Never run on a phone.
- Fit in the photo: 4 px, 5 cm. lowest step; the carved wall 1 to 3 px
- Colour: Mean 1.5: good on average; the strong dark stains of the photo are missing.

**Open at the second review** (see the later repairs above)

- Minor: NEW: bright smears and wedges on the plain outer side and back walls beside the flat pillars; the old model did not have them
- Minor: Steps are plain long blocks, the real ones are worn separate stones
- Minor: Simple version above the 35% rule
- Minor: Stumps before a complete front; front 2 to 4 m from the map outline
- Minor: Never tested on a phone or on site

Still needed: a test with a phone at the monument.

<a id="jerash-church-of-st-theodore"></a>
### Church of St Theodore, Jerash

Destination `jerash-roman-city` · Jerash · **Improved, not approved**

Inspected before by: alignment, experience, geometry, history3, performance, tracking, visual. Reviewed after by: R1.

| | Historical /20 | Alignment /15 | Tracking /8 | Geometry /15 | Look /10 | Performance /6 | Total /74 |
|---|---|---|---|---|---|---|---|
| Before | 13 | 11.5 | 5.5 | 8 | 4.5 | 3.4 | **45.9** |
| First review | 16.5 | 12.5 | 5.5 | 12 | 7.5 | 5 | **59** |
| Second review | 16 | 12.5 | 6 | 12.5 | 7.5 | 5 | **59.5** |

| Before | After |
|---|---|
| ![before](pictures/jerash-church-of-st-theodore-before.jpg) | ![after](pictures/jerash-church-of-st-theodore-after.jpg) |

**Historical accuracy: problems and corrections**

- Done: Invented floor pattern labelled inferred. Pattern HYPOTHETICAL, plain slabs INFERRED
- Done: Wall facing missing. To 2.4 m INFERRED; gold bands HYPOTHETICAL
- Done: Ambo and apse seats missing. Foot of the ambo INFERRED, the rest HYPOTHETICAL
- Done: Nine doors with moulded jambs. Six more, INFERRED
- Done: Drums. Three joints per shaft

**Look: problems and corrections**

- Done: Large bright checker floor. Octagons of .7 m, softer colours
- Done: Grey spotted plaster. New light and material; still slightly cloudy, texture is shared
- Done: Stone colour and even blocks. Palette

**Shape of the model: problems and corrections**

- Done: Inside of the apse inside out. Order of the corners
- Done: Cracks between half dome and arch. Same number of pieces
- Done: Court wall end is a thin sheet. ends=True
- Done: Slits beside piers and doors. Overlaps and thresholds
- Not done by the repairer: Hidden faces in one plane. Not measured again

**Alignment and tracking: problems and corrections**

- Done: Position 21.6 m off. 32.28088, 35.890831
- Not done by the repairer: A mark set beside the right stone is not noticed. App code, not mine
- Done: Marks repeat every 4.4 m. Mark 4 is now the wide opening in the south wall
- Not done by the repairer: Anchors close together. Two extra anchors would need ground heights nobody measured here

**Performance and use: problems and corrections**

- Done: Hint offers a place where marking fails. Hint EN and AR, maxMetres 5
- Done: Summary silent about the columns. EN and AR
- Done: Column height unclear. Text
- Done: Floor label. See floor
- Done: Joint lines as geometry. Drawn by the shader
- Not done by the repairer: Drawing passes, 16-bit indices, packing. Shared code

**Repairs after the first review**

- Done: Light hairline between half dome and arch. Same edge points on both, collar removed; cone roof .1-.2 m higher because the dome touched it
- Done: Model walls drawn over the nearer chapel walls. Low chapel walls added as invisible real part, read from the photo
- Done: Sunlit stone 5 % too dark. STONE and DRUM lighter; door front now within 1 to 9 of 255 per channel
- Done: Three of four marks alike. Second left column replaced by the narrow opening in the left wall. Not the south-west door: it is beside or behind the visitor

**Repairs after the second review (not scored again)**

- Done: Smooth white plaster ring in the apse shown as standing and measured, 1.3 m high; the real wall is bare rough stone. Stone ring MEASURED with closed top, plaster in front INFERRED
- Not done: Below every aisle window the outer masonry has a blank vertical strip and short stray dashes; also on the Cathedral, weaker. shared code; cause and tested correction in needsShared
- Not done: Shafts too dull in the simulation. light belongs to the simulation files; solve again without grass and near wall
- Not done: New door mark never seen in a photo from the visitor's place. needs a visit

**Check of the serious fault by R1:** solved. With only the standing parts shown, the apse wall is now bare stone blocks up to 1.3 m with a closed top, as in the photo; the white plaster appears only when rebuilt parts are shown too. I saw this in my own pictures of the model rebuilt on 26 December, from the two earlier places and two others.

**Second review**

- Historical: Plan, 14 columns, doors, mosaic arches, pulpit as checked; but the inside of the apse is a smooth white plaster wall labelled as measured up to 1.3 m, where the photo shows bare rough blocks. I missed this in my first review.
- Alignment: Fourteen columns, three doors and wall tops within 1-3 px of 2.4 cm; the 6.6 cm shift in m.json is not visible in the enlarged picture.
- Tracking: One look-alike column replaced by the narrow opening in the left wall: two columns and two different doors now; the new mark is not visible in the check photo, no phone.
- Geometry: Closed church, dome meets the arch, chapel wall and court columns kept clear; blank strips in the outer masonry below the windows.
- Visual: Nave convincing, capitals real; aisles plain, shafts duller than the sunlit ones.
- Performance: 98,592 and 21,561 triangles; hint and marks clear in both languages.
- Fit in the photo: 1-3 at columns and doors, 3-6 at broken wall tops px, 3-7, up to 15 cm. weathered tops of the long north wall
- Colour: 8.3 (was 9.8), still mostly the photo (grass, a nearer wall, low sun), but not only: the shafts are 9.2 and look duller and greyer than the golden real ones.

**Open at the second review** (see the later repairs above)

- Major: Smooth white plaster ring in the apse shown as standing and measured, 1.3 m high; the real wall is bare rough stone
- Minor: Below every aisle window the outer masonry has a blank vertical strip and short stray dashes; also on the Cathedral, weaker
- Minor: Shafts too dull in the simulation
- Minor: New door mark never seen in a photo from the visitor's place
- Not confirmed: 'Difference to the photo 4.0' of the repairer: 8.3 in m.json; he counted chosen patches

Still needed: a test with a phone at the monument.

<a id="jerash-cathedral"></a>
### Cathedral of Jerash

Destination `jerash-roman-city` · Jerash · **Improved, not approved**

Inspected before by: alignment, experience, geometry, history3, performance, tracking, visual. Reviewed after by: R1.

| | Historical /20 | Alignment /15 | Tracking /8 | Geometry /15 | Look /10 | Performance /6 | Total /74 |
|---|---|---|---|---|---|---|---|
| Before | 13 | 10 | 3.5 | 10 | 3 | 2.9 | **42.4** |
| First review | 16 | 12.5 | 6.5 | 12 | 7 | 5 | **59** |
| Second review | 16.5 | 12.5 | 6.5 | 12 | 7 | 5 | **59.5** |

| Before | After |
|---|---|
| ![before](pictures/jerash-cathedral-before.jpg) | ![after](pictures/jerash-cathedral-after.jpg) |

**Historical accuracy: problems and corrections**

- Done: Marble facing missing. To 2.2 m, HYPOTHETICAL, told in the notes
- Done: Pulpit and benches missing. Place INFERRED, form HYPOTHETICAL
- Done: Fourth north door. Place is our reading
- Done: Date dispute. Timeline
- Done: Seats round the apse. HYPOTHETICAL

**Look: problems and corrections**

- Done: Empty nave floor. Slabs, HYPOTHETICAL
- Done: Blank screen and walls. Framed panels, posts, facing
- Done: Stone colours merge. Palette
- Not done by the repairer: Second viewpoint to the apse. App feature; the hint tells it

**Shape of the model: problems and corrections**

- Done: Side doors without leaves, gap at the sill. Leaves and sills
- Done: Plain chancel slabs. Frames
- Done: Empty windows. Grilles
- Not done by the repairer: Long plain outer walls. String course and buttresses have no source

**Alignment and tracking: problems and corrections**

- Done: Position 21 m off. Content file: 32.280632, 35.891415; catalog.json follows when joined
- Not done by the repairer: Distance from door to columns not proved. Needs a tape on site; stays named as best reading in the research note
- Not done by the repairer: Mark beside the right stone not noticed. App code, not mine
- Not done by the repairer: Stated accuracy trusts the measured steps. App code, not mine
- Done: Marks 1 and 2 on one door. maxMetres 18
- Not done by the repairer: Anchors close together. Ground heights there not measured

**Performance and use: problems and corrections**

- Done: Mark text says middle of an edge. marks = 'edges'; the two columns now say middle themselves
- Not done by the repairer: Tour label of the columns. build_app_demo.py, not mine
- Done: Summary silent about what remains. EN and AR
- Done: Altar behind the visitor. Hint
- Not done by the repairer: Drawing passes, canvas size, packing. Shared code

**Repairs after the first review**

- Done: Capitals nearly black inside. Dark only on the three real ones, the others in the shaft colour
- Done: Right end of the west wall measured although hidden. Inferred, lower beside the north door; the hidden left end and the sills of the side doors too
- Not done: Broken capital of the nearest real column missing. It is real but sits on the stump, 1.8 m below its place; drawn there it would cut the rebuilt shaft. Told in the note
- Not done: Outside walls blank. No source
- Done: Shafts and wall slightly off in colour. Shafts lighter, wall warmer; shafts now within 5 of 255 on the mean of the four

**Repairs after the second review (not scored again)**

- Done: Three black capitals among light ones in the finished church. Cause: the palette gave the three MEASURED capitals the dirt colour 98,83,70 of the ruin. Now 140,117,92, halfway; in the ruin photo they are therefore too light (difference 11)
- Not done: Stray short dashes in the outer masonry below windows. shared, see jerash-church-of-st-theodore
- Not done: Marks never tried, choice of the four columns open. needs a visit

**Second review**

- Historical: Hidden ends of the west wall are inferred now and the note explains that the capital of the fourth column sits 1.8 m too low on its stump.
- Alignment: Four columns, west wall and middle door within 2-4 px of 2.3 cm.
- Tracking: Two door sides and two different columns, deep and unlike each other; no phone.
- Geometry: Closed church with screen, pulpit, benches; plain outside; joints beneath windows with stray dashes.
- Visual: Capitals in shaft colour help, but three black ones now stand in the row on one side; walls and floor calm, half dome readable.
- Performance: 109,568 and 21,316 triangles, 4.8 MB: at the upper limit.
- Fit in the photo: 2-4; 5 at capital corners px, 5-9, up to 12 cm. left edge of the second column, corners of the capitals
- Colour: 3.6 (was 2.3): shafts now a little too light, west wall a little too dark; by eye still right.

**Open at the second review** (see the later repairs above)

- Minor: Three black capitals among light ones in the finished church
- Minor: Stray short dashes in the outer masonry below windows
- Minor: Marks never tried, choice of the four columns open
- Not confirmed: Which four columns of the row stand: best reading, satellite agrees

Still needed: a test with a phone at the monument.

<a id="amman-citadel-byzantine-church"></a>
### Byzantine Church, Amman Citadel

Destination `amman-citadel` · Amman · **Improved, not approved**

Inspected before by: alignment, experience, geometry, history1, performance, tracking, visual. Reviewed after by: R2.

| | Historical /20 | Alignment /15 | Tracking /8 | Geometry /15 | Look /10 | Performance /6 | Total /74 |
|---|---|---|---|---|---|---|---|
| Before | 13 | 13.5 | 5 | 11 | 4.5 | 4.8 | **51.8** |
| First review | 16.5 | 13.5 | 5 | 13.5 | 7.5 | 5 | **61** |
| Second review | 17 | 14 | 5 | 13.5 | 8 | 5 | **62.5** |

| Before | After |
|---|---|
| ![before](pictures/amman-citadel-byzantine-church-before.jpg) | ![after](pictures/amman-citadel-byzantine-church-after.jpg) |

**Historical accuracy: problems and corrections**

- Done: Nave mosaic is an invented diamond net labelled INFERRED, while the text says 'rosettes and red flowers'.. white field with rosettes of three leaves and red flowers in the four published colours; outline and double inner line from the plan
- Done: Capitals on six standing columns are plain bells labelled MEASURED; the real ones are Corinthian with acanthus from the Roman temple.. carved capitals; measured on the six standing columns, inferred for the lost ones
- Done: The step read as an older screen foundation and the broken Greek inscription near the apse are not shown.. older foundation drawn as measured; Greek line drawn in the floor near the apse (place inferred) and named in the note
- Done: Umayyad rooms and cisterns built against the church are not mentioned near the east end, so visitors cannot match what they see.. sentence on the Umayyad rooms and channels in the note on the apse

**Look: problems and corrections**

- Done: Rose shafts look like painted pink tubes. pink replaced by four stone colours taken from the photograph
- Done: Front wall has no door frame, cornice or gable moulding. door frame .25 m wide and .06 m proud, cornice below the gable, hypothetical
- Done: Known mosaic motifs, rosettes and red flowers, are not used. rosettes and red flowers
- Done: Stone colour is off: too yellow. palette

**Shape of the model: problems and corrections**

- Done: The cover tiles at the porch eave are open dark triangles right above the visitor.. shared round tiles with closed ends, rebuilt
- Done: Doors have no leaves.. side doors closed with planks, west door with two open wings, hypothetical
- Not done by the repairer: The rear wall is a blank surface with joints only.. no source speaks for windows there, and the wall behind the apse is solid masonry

**Alignment and tracking: problems and corrections**

- Done: The stored point is about 9.6 m from the model origin. 31.954477, 35.935083 with source in coordinateSource, sure to about 2 m
- Not done by the repairer: The stated accuracy assumes that ARCore measures the steps between the two spots perfectly.. shared code (writer, renderer, app), not in this monument's files
- Not done by the repairer: A mark set beside the right stone is not noticed; the building appears in the wrong place with the text "Aligned, usually to within ...". shared code (writer, renderer, app), not in this monument's files

**Performance and use: problems and corrections**

- Done: The mosaic pattern is "only an example" but keeps the label inferred.. motifs are published (Zayadine 1978, p. 35) and stay inferred; the number and order of the flowers is now named as hypothetical in the confidence note
- Not done by the repairer: The file is stored loosely.. shared code (writer, renderer, app), not in this monument's files

**Repairs after the first review**

- Done: Standing stumps missing (porch, south row). checked by line of sight: all stand beside the places of the columns or where no column stood, so they are moved pieces; the text (EN, AR) now says that loose pieces are not shown
- Done: Low walls smooth blocks, real ones rubble. own colour with small rough masonry for the side walls, uneven tops
- Done: Capitals smooth with disc volutes. dense cut leaves, worn corners without scrolls; outline now follows the photo
- Done: South door jamb and front wall tops up to 10 px off. the door opening is splayed; jambs and tops now within 1 to 3 px
- Done: Porch floor bluer than in the photo. two thirds of the way
- Not done: Dark stains on the stones. needs the shared shader

**Repairs after the second review (not scored again)**

- Done: Southernmost porch base hangs beside the floor. It stands on a MEASURED stone slab, as in the match photograph.
- Done: Front wall smooth large blocks. Own colour with small rough rows of 0.28 m and an uneven top; both sides of the door follow the slant of the jamb.
- Done: Upper side walls plain white. Stone outside, plaster only inside.
- Not done: Map place good to about 2 m. Needs the site.
- Not done: Never tested on a phone or on site. Needs the site.

**Second review**

- Historical: Text now says loose pieces are not shown and that the capital on the short column is a modern placement
- Alignment: Door jambs, columns and wall tops 1 to 3 px; map place about 2 m
- Tracking: Mark method unchanged; simulated error only, 9 in 10 marks: 0.08 m at 4 m, 0.13 m at 8 m. That test is older than the rebuilt model. Never tested on a phone or on site.
- Geometry: Rubble side walls with uneven tops, splayed door; front wall still smooth large blocks
- Visual: Capitals with dense leaves, good floor; dark stains missing
- Performance: 90,198 triangles in the detailed version, 4.1 MB. Never run on a phone.
- Fit in the photo: 4 px, 4 cm. front wall tops; columns 1 to 3 px
- Colour: Mean 1.8. Large differences of single patches are sun and shade.

**Open at the second review** (see the later repairs above)

- Minor: Southernmost porch base hangs beside the floor when guesses are hidden, because the floor under it is INFERRED
- Minor: Front wall smooth large blocks, real one rough
- Minor: Upper side walls plain white beside stone fronts
- Minor: Map place good to about 2 m
- Minor: Never tested on a phone or on site
- Not confirmed: That every loose stump is a moved piece: the repairers say so from sight lines; I did not repeat it

Still needed: a test with a phone at the monument.

<a id="mafraq-umm-al-jimal-cathedral"></a>
### The Cathedral, Umm al-Jimal

Destination `mafraq-umm-al-jimal` · Mafraq · **Improved, not approved**

Inspected before by: alignment, experience, geometry, history3, performance, tracking, visual. Reviewed after by: R3.

| | Historical /20 | Alignment /15 | Tracking /8 | Geometry /15 | Look /10 | Performance /6 | Total /74 |
|---|---|---|---|---|---|---|---|
| Before | 16 | 12.5 | 4.5 | 9 | 4 | 5.3 | **51.3** |
| First review | 17.3 | 13.4 | 6.3 | 12.7 | 7.6 | 5.3 | **62.6** |
| Second review | 17.4 | 13.5 | 6.3 | 13.2 | 7.7 | 5.3 | **63.4** |

| Before | After |
|---|---|
| ![before](pictures/mafraq-umm-al-jimal-cathedral-before.jpg) | ![after](pictures/mafraq-umm-al-jimal-cathedral-after.jpg) |

**Historical accuracy: problems and corrections**

- Done: The bare floor of the whole church is labelled measured, though the source is only a plan and small pieces of nave mosaic. With guesses hidden, a smooth complete floor remains that nobody has seen.. all floor surfaces INFERRED; steps, benches and door sills stay measured
- Done: The dated stone is the most important find of the church, but the app does not show or name its place: it was the cap of a pillar of the apse arch.. note "Apse" names the dated stone (about 557); timeline says it was the top stone of a pillar of the great arch
- Done: North building: the sign at the site calls it a baptistery with a cross-shaped font. The room is shown empty and unnamed.. note "Walls and roofs": the room was perhaps used for baptism. No font: no size is recorded
- Done: Aisle walls inside are raw stone and the nave walls blotchy grey plaster on the same church; an archaeologist will ask which was found. No plaster is documented for this church.. plaster removed everywhere; confidence note says that no record of plaster was found

**Look: problems and corrections**

- Done: Stone colour is off: too dark; raise to the common Umm al-Jimal basalt. palette 115,106,97
- Done: Arches have no visible voussoirs. 13 wedge stones on every arch, HYPOTHETICAL
- Not done by the repairer: Vine mosaic of the site panel is drawn as a net. the panel shows only a small piece with a vine; place and size are unknown. Pattern is now linked circles, labelled as an example, and the note mentions the vine piece
- Done: Orange roof. tile colour 152,110,86

**Shape of the model: problems and corrections**

- Done: Dark notches at both ends of the upper nave wall beside the gables.. upper nave walls run into the gables
- Done: The front gable has no stone joints above a wall that has them.. masonry shader covers the gable
- Done: Upper windows look onto black backs.. windows open into the nave
- Done: 170 m2 of inner wall is seen only from behind.. 0.7 m2 left: wall tops, opening edges and corners closed

**Alignment and tracking: problems and corrections**

- Done: Feet of the marks are hidden by a dry-stone wall in front. hint: stand close enough to see the foot of the doors over the low wall
- Done: Porch end wall is off at its upper left. first stones of the last arch added (INFERRED), checked in the overlay
- Not done by the repairer: A mark set beside the right stone is not noticed; the building appears in the wrong place with the text "Aligned, usually to within ...". ArScene.kt (app code): not mine. The names of the marks were made clearer where they could be mixed up.
- Done: The anchors sit close together compared with the size of the building, so small anchor movements swing its far end.. calibration.anchors: four marks and two points 10 m behind the front

**Performance and use: problems and corrections**

- Done: Geometry spent on thin joint lines, which are smaller than a pixel from far away.. joint geometry removed; the shader draws the joints
- Done: The file is stored loosely.. solved by the new write_glb (packed file)

**Repairs after the first review**

- Done: Porch arches look like one band. 12 dark lines 1.5 cm wide between the 13 wedge stones, face and underside, all arches, hypothetical
- Done: Caps of the porch ends missing. .30 m high, .12 m proud, round the inner corner; both are seen on the photo, so both measured
- Done: Broken slopes 10-15 cm off. redrawn; the rear edge was the part that stuck out. Left end not shortened: on the photo its inner edge is further in, not further out
- Not done: Rough stone 10 levels too dark in shade. raised to (110,102,94), now 8 too dark: a tone that matches here would be far too light in the sun; it is the shade
- Not done: Hall too dark. shared light, main session; stones and arches can be read in the present renderer
- Done: Open step beside the apse, one could look into the wall (found here). closed

**Repairs after the second review (not scored again)**

- Done: Lintel of the left side door drawn as standing where the photo shows a gap. lintel is a guess now, in the hollow the photo shows; the dark slab above it at 2.70-2.94 m is measured
- Done: Top of the right side door lintel 10 px too high. the visible slab lies .75 m further back, between the two walls (also seen from inside); nothing of the outer wall stands over this door. Edges now within 1-2 px
- Not done: One stone tone too dark in shade; hall dark. shared light; a lighter tone would be wrong in the sun
- Not done: Never tried on a phone or at the monument. needs a visit

**Second review**

- Historical: No text changed; the new caps are seen in the photo and rightly measured.
- Alignment: Broken tops and middle door fit within 1-4 px; left side door head does not match clearly.
- Tracking: Unchanged: 0.10 m median, 0.19 m for 9 in 10.
- Geometry: Wedge stones and caps added; step beside the apse closed.
- Visual: Whole within 0.8; one tone too dark in shade, hall still dark.
- Performance: 2.1 MB, 39,000 triangles.
- Fit in the photo: 1 px, 2 cm. broken tops 0-4 px, middle door 0-2 px; left side door see open list
- Colour: Weighted 0.8; tone (110,102,94) 8.6 too dark on 162 patches.

**Open at the second review** (see the later repairs above)

- Minor: The lintel of the left side door is drawn as standing just above y 470, where the photo shows a gap; the dark slab that stands is about 26 px higher
- Minor: Top of the right side door lintel about 10 px too high
- Minor: One stone tone 8.6 too dark in shade; hall still dark
- Minor: Never tried on a phone or at the monument

Still needed: a test with a phone at the monument.

<a id="irbid-abila-area-e-church"></a>
### Church with five aisles, Abila

Destination `irbid-abila` · Irbid · **Improved, not approved**

Inspected before by: alignment, experience, geometry, history3, performance, tracking, visual. Reviewed after by: R3.

| | Historical /20 | Alignment /15 | Tracking /8 | Geometry /15 | Look /10 | Performance /6 | Total /74 |
|---|---|---|---|---|---|---|---|
| Before | 11 | 10.5 | 5 | 9 | 3.5 | 4 | **43** |
| First review | 16.3 | 13.6 | 6.6 | 12.8 | 7.8 | 4.8 | **61.9** |
| Second review | 16.7 | 13.8 | 6.6 | 13.2 | 7.8 | 4.8 | **62.9** |

| Before | After |
|---|---|
| ![before](pictures/irbid-abila-area-e-church-before.jpg) | ![after](pictures/irbid-abila-area-e-church-after.jpg) |

**Historical accuracy: problems and corrections**

- Done: Side apses in marble instead of mosaic with inscription. White mosaic, black strokes at the place of the inscription (inferred, no invented text), new note
- Done: Marble facing and plaster missing. West front, inside walls, north wall plaster; heights are a guess and said so
- Done: Porch columns all white with plain capitals. Marble, grey and red granite in a hypothetical order, Corinthian capitals
- Not done by the repairer: Two of five west doors unconfirmed. Not followed: ADAJ 59 p. 649 names five doorways; conflict written in the research note
- Done: Ionic capitals, piers, reliquary, posts, black tones, aisles wording. All done

**Look: problems and corrections**

- Done: First view is a blank wall. Hint moved to 8 m in front of the middle door; frames, marble and porch in view. No door leaves: only their timber is recorded. The start view in gallery_views.json is not my file
- Done: Ionic capitals, piers, reliquary, posts, black tones, aisles wording. All done

**Shape of the model: problems and corrections**

- Done: First view is a blank wall. Hint moved to 8 m in front of the middle door; frames, marble and porch in view. No door leaves: only their timber is recorded. The start view in gallery_views.json is not my file
- Done: Bare patches on the transept roofs. Corrected in the shared file; rebuilt; open strips beside the arms closed
- Not done by the repairer: Apse windows are square holes. church.apse is shared code

**Alignment and tracking: problems and corrections**

- Done: Not confirmed from a second place. Photo Quielbeh 38 solved by hand: 25 columns agree to about 0.1 m; two heights corrected
- Not done by the repairer: A mark beside the right stone is not noticed. Shared code
- Not done by the repairer: Scale without a stated length. Needs one spacing measured on site

**Performance and use: problems and corrections**

- Not done by the repairer: Marking step of the simulation uses another viewpoint. Caption is not my file; use the wording in experience.json
- Done: Ionic capitals, piers, reliquary, posts, black tones, aisles wording. All done

**Repairs after the first review**

- Not done: Simulation asks for 'right of the nave' where the nave runs across. Shared sites.json, see needsShared
- Done: Six or seven porch columns not told. Note of the part Porch, EN and AR
- Done: Apse windows square, apse roofs without tiles. Side apses have tile rows in the script, east apse through apse(); round window heads need apse()
- Done: East apse foot 30 cm too high. Foot measured .9 m below the floor, top .8 m
- Done: Wall stub 40 cm too far left. Inner foot and upper inner edge measured at 26.5-26.8 m, model 26.6. Only its height near the end changed (.9 to 11.6 m, .6 at the end)
- Done: Seven southern shafts float. SI1-SI3 measured to the floor (Quielbeh 38 points within .13 m); outer row hidden only .37-1.02 m, under earth in both photographs
- Done: Capitals too wide. .95 m instead of 1.27 m
- Not done: Scale not confirmed by a published length. One column spacing must be measured at the site

**Repairs after the second review (not scored again)**

- Done: Rim of the standing east apse 15-30 cm too high on the south side. read against the projected wall: north .82-.9 m (was right), east point .66, south-east .42-.5, southern end .78; the south end itself is not lower, only the south-east is (shots/r3_ab1.jpg, r3_ab3.jpg)
- Done: Outer southern shafts have no foot when guesses are hidden. told in the note of the columns, EN and AR: earth covers these feet. A drawn bank of earth would also show in the rebuilt church
- Not done: No published length confirms the scale. one column spacing must be measured
- Not done: Never tried on a phone. needs a visit

**Second review**

- Historical: The porch note now says six or seven columns and that the roof is a guess, EN and AR agree.
- Alignment: Columns fit within 1-2 px; apse foot now right; the disputed wall stub fits at its inner edge within about 5 px (15 cm).
- Tracking: Unchanged: 0.06 m median, 0.10 m for 9 in 10; caption now fits what the visitor does.
- Geometry: Round-headed apse windows are clean inside and outside, tiles on all apse roofs; a few southern shafts still hang above the floor in the compare step.
- Visual: Limestone and basalt within 4 levels; real columns have mixed drums and white paint, the model does not.
- Performance: 5.0 MB, 104,000 triangles.
- Fit in the photo: 2 px, 7 cm. columns 1-2 px; wall stub inner edge up to 5 px; rim of the east apse 4-9 px (15-30 cm) too high
- Colour: Weighted 3.3: limestone 4.0 and basalt 3.6 too dark, capitals 1.8.

**Open at the second review** (see the later repairs above)

- Minor: The rim of the standing east apse is 15-30 cm too high on its south side
- Minor: With only measured parts, the outer southern shafts have no foot and hang 0.4-1.0 m above the floor
- Minor: No published length confirms the scale
- Minor: Never tried on a phone or at the monument

Still needed: a test with a phone at the monument.
