# The Treasury, Petra: research note

The evidence table is in `docs/ar/RECONSTRUCTION_EVIDENCE.md`. This note records what changed later.

## Quality phase 2026-12-25

| What | Before | Now | Why and source |
|---|---|---|---|
| Surface | An AI-assisted picture with repaired statues, gold, red and blue | A real photograph, [Al Khazneh 2025](https://commons.wikimedia.org/wiki/File:Al_Khazneh_2025.jpg) by Wikimedia user ほっきー, CC0, laid on the scan. All figures are shown as worn as they are | No source gives the lost details. The statues were defaced long ago ([Universes in Universe](https://universes.art/en/art-destinations/jordan/petra/al-khazneh)) |
| Colour | Strong, with gilding | Red and blue only on the friezes and gable fields, at 70 % strength over the photograph; mouldings and capitals a little paler, as if plastered. No gold | Plaster and paint are attested for Petra's facades ([World Archaeology](https://www.world-archaeology.com/features/petra-behind-the-monumental-facades/)), not for this one. Every colour is hypothetical |
| Outline | Torn, in steps | Cut along the carving, straight ground line, side 0.9 m deep | geometry review |
| Black patch behind the urn | untextured triangles | the real rock | review |
| Simple level | none | 10,698 triangles (detailed: 39,452) | review |
| Light | The sun of one hour in the picture | A photograph taken in even shade; only the rock at the top right is a little brighter | review |

**How the photograph is laid on.** Its camera was known from 22 stone corners matched by hand (`treasury/camera.json`). The picture goes through the scan into the frame of the scan's own picture, then one smooth bend and a correction of at most a few pixels make the carving meet. A chessboard of both pictures showed edges meeting within about 2 pixels (0.1 m), a little more at the lower columns.

**Names.** The figures between the upper columns are usually identified as Amazons with axes; the central one as Isis-Tyche because the emblem of Isis (sun disc, horns, ears of corn) stands on the top of the lower gable (same source).

**Date.** Finds in tombs and layers under the forecourt point to about AD 18-40 (same source).

**Bearing.** The front faces about 70 degrees (+-5), from the long side of OpenStreetMap way 488848937.

**Shape corrected with the photograph.** The scan was drawn from pictures and is bent; its lower columns were about 6 % too tall. Every point now moves sideways and up to the place where the texture photograph (Al Khazneh 2025, CC0) shows it: 0.31 m in the middle of the range, at most 1.2 m. The depth and the camera stay as they were. In the simulation the carving now lies within 1 pixel (before: up to 21). This is proved by one photograph only; a second one or a survey should confirm it.

**Not changed.** The scale. The scan's height, 38.1 m, and the published 39.1 m differ by 2.6 %; without a second measured length the scale is uncertain by about 3 %. Seen from more than about 25 degrees to the side, the columns look flat, because the scan is a relief.

## Second quality round 2026-12-26

**Recognition map moved onto the corrected shape.** `landmarks.json` still followed the scan before its shape was corrected. Its 10,400 points were moved in two steps; the descriptors are unchanged.

1. With `straighten()` of `build_treasury.py`, the same function that corrected the model: 0.34 m in the middle of the range, at most 1.05 m.
2. With a smooth sideways and upward shift learned from 30 visitors' photographs, so that the recognised stone lies where the model shows it: another 0.28 m in the middle, at most 1.9 m.

Tested in Python with a copy of the app's matcher (same OpenCV calls and limits) on 123 visitors' photographs. 57 of them are by photographers whose pictures were not used in step 2:

| Map, against the present model | Recognised, of 57 | Error of the points in the photo | Stone of the model beside the real stone, middle value |
|---|---|---|---|
| before | 33 | 1.8 pixels | 0.55 m |
| after step 1 only | 30 | 2.6 pixels | 0.40 m |
| after both steps (shipped) | 31 | 2.9 pixels | 0.26 m |

The price: two photographs in 57 are no longer recognised, and the points agree a little less with each other. 109 pictures of other places gave no false recognition. The test on a phone and the Android tests were not run. About a quarter of a metre remains because the corrected shape rests on one photograph; a survey would settle it.
