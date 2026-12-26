# AR test report, 26 December 2026

## Verified on this computer

| Check | Result |
|---|---|
| Flutter tests | 146 of 146 pass. Every monument is offered on its destination page and opened from the AR screen |
| Android unit tests | 61 of 61 pass, really run and not repeated from saved results. They check all 41 catalogue entries: a text for every surface, marks on parts of the model labelled as surviving, a stated accuracy that holds in 91% of simulated runs (at the weakest place in 66 of 80), marks that can be told apart, and simulated marking |
| Flutter analyzer | 43 style notes, no errors |
| Debug, release and web builds | All succeed. The release app is 237.5 MB |
| Native libraries | 16 KB aligned, as Google Play requires |
| Shaders and models | The app's own shader and model files draw without errors in WebGL 2, for all 41 monuments. Three pictures of each are in the [gallery](demo/gallery.html) |
| Display modes | Past, compare, see-through, hidden guesswork, shadows, rising, part highlight, platform and person occlusion look right in WebGL 2 |
| Site list | 67 entries pass the format checks. Coordinates match their OpenStreetMap source for 54 of the 55 that cite one; the other no longer resolves but agrees with a second source. 224 reference links were tried: 2 dead ones were removed, and 18 could not be opened automatically |

### The simulation inside the app

"Explore in AR" (`/ar-hub`) lists 38 simulations: a monument's own model drawn on one visitor photo, with the recognition or marking acted out. They are labelled "Simulation on a real photo, not a live camera" the whole time and prove nothing about tracking on a phone. The camera AR list is one tap away, at `/ar-sites`.

In 19 of them the marks are shown one by one. In 16 the photo does not show all of them clearly, so that step is skipped and the app says so (`tools/ar/check_marks.py` checks this). At the Treasury, the Nymphaeum of Jerash and Qasr al-Bint the recognition is acted out.

| Check | Result |
|---|---|
| Fit of model and photo | The known points are off by 0.2 to 6.6 pixels in a picture 1280 wide (middle value for each photo). Low figures are not proof: at some monuments, such as Abila, Burqu and the Nymphaeum in Amman, sizes were measured in the same photo |
| Fit and colour, measured on 26 December | 34 of 38 fit within 14 cm by the automatic reading. Average colour difference is below 2 (hardly visible) for 20 of 37, 2 to 5 for 15, above 5 for St Theodore and Jabal Harun. Details and exceptions: [quality report](quality/QUALITY_REPORT.md) |
| Looked at | Every simulation in five states: start, marking, past, compare, only the evidence |
| Played from start to end | All 38 played from start to end in Chrome on the final models, every second one in Arabic. In the full run the laptop's graphics gave out twice: one simulation reloaded itself and finished, and Qasr Burqu stopped. Played again four times, Qasr Burqu finished each time without errors (`tools/ar/play_simulations.py`). Not tried on an Android device |
| Controls, on the Nymphaeum of Jerash | Play, stop, compare, see-through, hide the hypothetical parts and tap a part, drag the gold line and drag the picture all work |
| Works without a connection | A test checks that the page holds its photo and model and loads nothing from the internet |
| Android | The app builds, and an earlier list of six opened on an emulator. **Playing a simulation there is not confirmed:** the emulator was stopped twice because the laptop ran short of memory; the only picture taken after tapping Play was still blank |

**A mistake that was found and corrected:** for part of the evening the Android tests were reported as passing with the new monuments, but Gradle had only repeated older saved results. Run for real, two checks failed. Two marks at the Praetorium were too close together, and the stated accuracy was too hopeful. One mark was moved to a window, the stated margin was widened by about 9%, and the tests now always run again when a monument changes.

To rebuild the page and pictures: `python -X utf8 tools/ar/build_app_demo.py --cards` (needs Chrome).

### Simulated marking at every monument that uses it

Run by `CatalogueTest` with the app’s own solver: 0.2° aiming error, two standing places, 80 runs for each distance. The figure is the largest error at any of the marks (four, or six at Khirbet edh-Dharih). The app accepted all 80 results everywhere. Simulation assumes that the ruin matches the published plan, that the marks can be seen and that ARCore’s tracking is perfect.

| Monument | Distance | Middle result | 9 in 10 below | Height, 9 in 10 below |
|---|---|---|---|---|
| `petra-great-temple` | 8 m | 0.05 m | 0.10 m | 0.03 m |
| `petra-great-temple` | 12 m | 0.09 m | 0.17 m | 0.05 m |
| `amman-temple-of-hercules` | 12 m | 0.08 m | 0.16 m | 0.07 m |
| `amman-temple-of-hercules` | 18 m | 0.16 m | 0.30 m | 0.10 m |
| `petra-qasr-al-bint` | 15 m | 0.11 m | 0.22 m | 0.07 m |
| `petra-qasr-al-bint` | 20 m | 0.17 m | 0.35 m | 0.09 m |
| `mafraq-umm-al-jimal-barracks` | 25 m | 0.18 m | 0.40 m | 0.18 m |
| `mafraq-umm-al-jimal-barracks` | 30 m | 0.21 m | 0.47 m | 0.20 m |
| `mafraq-umm-al-jimal-west-church` | 10 m | 0.08 m | 0.17 m | 0.06 m |
| `mafraq-umm-al-jimal-west-church` | 19 m | 0.17 m | 0.34 m | 0.09 m |
| `irbid-gadara-octagonal-church` | 14 m | 0.09 m | 0.21 m | 0.10 m |
| `irbid-gadara-octagonal-church` | 21 m | 0.17 m | 0.39 m | 0.13 m |
| `madaba-mount-nebo-basilica` | 2 m | 0.05 m | 0.12 m | 0.02 m |
| `madaba-mount-nebo-basilica` | 4 m | 0.06 m | 0.13 m | 0.03 m |
| `madaba-machaerus-royal-courtyard` | 4 m | 0.12 m | 0.32 m | 0.07 m |
| `madaba-machaerus-royal-courtyard` | 5 m | 0.12 m | 0.31 m | 0.06 m |
| `amman-qasr-al-abd` | 12 m | 0.08 m | 0.17 m | 0.05 m |
| `amman-qasr-al-abd` | 17 m | 0.12 m | 0.27 m | 0.06 m |
| `irbid-pella-civic-complex-church` | 5 m | 0.04 m | 0.07 m | 0.04 m |
| `irbid-pella-civic-complex-church` | 9 m | 0.06 m | 0.10 m | 0.05 m |
| `mafraq-dayr-al-kahf-fort` | 14 m | 0.10 m | 0.19 m | 0.06 m |
| `mafraq-dayr-al-kahf-fort` | 23 m | 0.21 m | 0.38 m | 0.09 m |
| `aqaba-mamluk-castle` | 8 m | 0.05 m | 0.09 m | 0.03 m |
| `aqaba-mamluk-castle` | 16 m | 0.12 m | 0.22 m | 0.06 m |
| `aqaba-wadi-ramm-temple-of-allat` | 8 m | 0.07 m | 0.13 m | 0.04 m |
| `aqaba-wadi-ramm-temple-of-allat` | 13 m | 0.13 m | 0.25 m | 0.06 m |
| `amman-roman-theatre-stage` | 9 m | 0.07 m | 0.13 m | 0.04 m |
| `amman-roman-theatre-stage` | 18 m | 0.13 m | 0.27 m | 0.08 m |
| `tafilah-khirbet-edh-dharih-temple` | 12 m | 0.06 m | 0.11 m | 0.06 m |
| `tafilah-khirbet-edh-dharih-temple` | 19 m | 0.11 m | 0.19 m | 0.08 m |
| `tafilah-khirbet-et-tannur-temple` | 7 m | 0.05 m | 0.10 m | 0.04 m |
| `tafilah-khirbet-et-tannur-temple` | 10 m | 0.07 m | 0.14 m | 0.05 m |
| `ajloun-castle` | 15 m | 0.12 m | 0.22 m | 0.08 m |
| `ajloun-castle` | 29 m | 0.19 m | 0.36 m | 0.13 m |
| `mafraq-qasr-burqu` | 6 m | 0.07 m | 0.13 m | 0.05 m |
| `mafraq-qasr-burqu` | 8 m | 0.09 m | 0.15 m | 0.06 m |
| `karak-castle-reception-hall` | 2 m | 0.02 m | 0.05 m | 0.02 m |
| `karak-castle-reception-hall` | 3 m | 0.04 m | 0.07 m | 0.03 m |
| `maan-shobak-reception-hall` | 2 m | 0.02 m | 0.05 m | 0.03 m |
| `maan-shobak-reception-hall` | 4 m | 0.03 m | 0.07 m | 0.04 m |
| `maan-jabal-haroun-church` | 4 m | 0.03 m | 0.05 m | 0.03 m |
| `maan-jabal-haroun-church` | 6 m | 0.04 m | 0.07 m | 0.04 m |
| `ajloun-mar-elias-church` | 9 m | 0.11 m | 0.28 m | 0.07 m |
| `ajloun-mar-elias-church` | 11 m | 0.11 m | 0.25 m | 0.07 m |
| `amman-darat-al-funun-church` | 4 m | 0.03 m | 0.06 m | 0.03 m |
| `amman-darat-al-funun-church` | 5 m | 0.04 m | 0.07 m | 0.03 m |
| `madaba-umm-ar-rasas-st-stephen` | 5 m | 0.03 m | 0.05 m | 0.03 m |
| `madaba-umm-ar-rasas-st-stephen` | 8 m | 0.05 m | 0.09 m | 0.04 m |
| `jerash-temple-of-artemis` | 22 m | 0.19 m | 0.37 m | 0.09 m |
| `jerash-temple-of-artemis` | 26 m | 0.22 m | 0.46 m | 0.10 m |
| `zarqa-hammam-as-sarah` | 4 m | 0.03 m | 0.05 m | 0.02 m |
| `zarqa-hammam-as-sarah` | 8 m | 0.05 m | 0.09 m | 0.03 m |
| `amman-qasr-mushatta` | 8 m | 0.05 m | 0.10 m | 0.04 m |
| `amman-qasr-mushatta` | 16 m | 0.12 m | 0.23 m | 0.06 m |
| `zarqa-hallabat-mosque` | 4 m | 0.03 m | 0.06 m | 0.02 m |
| `zarqa-hallabat-mosque` | 8 m | 0.05 m | 0.10 m | 0.04 m |
| `mafraq-umm-al-jimal-praetorium` | 7 m | 0.04 m | 0.09 m | 0.03 m |
| `mafraq-umm-al-jimal-praetorium` | 14 m | 0.09 m | 0.18 m | 0.05 m |
| `jerash-temple-of-zeus` | 40 m | 0.31 m | 0.54 m | 0.17 m |
| `jerash-temple-of-zeus` | 45 m | 0.35 m | 0.63 m | 0.19 m |
| `maan-petra-temple-winged-lions` | 1 m | 0.02 m | 0.05 m | 0.03 m |
| `maan-petra-temple-winged-lions` | 6 m | 0.05 m | 0.12 m | 0.04 m |
| `maan-petra-byzantine-church` | 1 m | 0.04 m | 0.09 m | 0.05 m |
| `maan-petra-byzantine-church` | 5 m | 0.05 m | 0.10 m | 0.03 m |
| `amman-nymphaeum` | 12 m | 0.15 m | 0.39 m | 0.08 m |
| `amman-nymphaeum` | 17 m | 0.20 m | 0.53 m | 0.10 m |
| `amman-citadel-umayyad-mosque` | 6 m | 0.04 m | 0.07 m | 0.03 m |
| `amman-citadel-umayyad-mosque` | 12 m | 0.10 m | 0.19 m | 0.05 m |
| `jerash-church-of-st-theodore` | 3 m | 0.04 m | 0.08 m | 0.03 m |
| `jerash-church-of-st-theodore` | 4 m | 0.04 m | 0.08 m | 0.03 m |
| `jerash-cathedral` | 12 m | 0.13 m | 0.29 m | 0.11 m |
| `jerash-cathedral` | 14 m | 0.16 m | 0.38 m | 0.12 m |
| `amman-citadel-byzantine-church` | 4 m | 0.04 m | 0.08 m | 0.02 m |
| `amman-citadel-byzantine-church` | 8 m | 0.06 m | 0.13 m | 0.04 m |
| `mafraq-umm-al-jimal-cathedral` | 5 m | 0.05 m | 0.09 m | 0.03 m |
| `mafraq-umm-al-jimal-cathedral` | 10 m | 0.09 m | 0.20 m | 0.05 m |
| `irbid-abila-area-e-church` | 4 m | 0.03 m | 0.06 m | 0.02 m |
| `irbid-abila-area-e-church` | 8 m | 0.05 m | 0.10 m | 0.03 m |

### Alignment on a real photo

The published plan was fitted to a visitor's photo of the Great Temple, taken about 38 m away. The four marked columns agree with the plan within 0.03°. Distances calculated from the plan agree with distances from the visible shaft widths within 1 to 9%. The drawn columns stand on their stumps.

From that distance and a single spot, the solver correctly calls the result too weak to show and asks for a second viewpoint.

### Simulated guided alignment, 25 m away, 0.2° aiming error, 150 runs

| | Median facing error | Position error, 9 in 10 runs below | Rated good |
|---|---|---|---|
| One spot | 1.6° | 0.34 m | 0 of 150 |
| Two spots 10 m apart | 0.8° | 0.21 m | 146 of 150 |

In 195 of 200 runs the true facing was within twice the stated error. Simulation assumes that the real columns match the published plan and that ARCore's tracking between the two spots is perfect.

Results by distance and direction are in the [audit](AUDIT.md).

### Simulated tracking

| Check | Result |
|---|---|
| Position from 80 matched points at 45 m, 0.08° noise, 4 wrong matches | 0.03 m median, 0.06 m in 9 of 10 |
| The stated error is honest | At least 114 of 120 runs within 2.5 times the stated error |
| After 50 m of walking with 1% drift | 0.27 m uncorrected, 0.09 m with repeated recognition |
| One wrong recognition | Ignored |
| Scattered wrong recognitions | Ignored |
| A real jump, seen three times | Followed |

### Treasury recognition on real photographs

| Check | Result |
|---|---|
| 57 photographs by photographers not used for that map | 32 recognised; the first map recognised 23 |
| The same 57 photographs after the map was moved onto the corrected model (26 December) | 31 recognised. The model lies 0.26 m beside the real stone (0.55 m before). Reprojection error 2.7 px of 960; the limit is 3.75. This is not a rate for new visitors: the shipped map was made from both groups of photographs |
| 109 pictures of other places in Petra, with the moved map | 0 wrong recognitions |
| Two maps from separate groups of photographers, same unseen pictures | 0.07 m apart sideways (median), 0.23 m in 9 of 10; with depth 0.28 m and 1.5 m |

### Nymphaeum recognition on real photographs

| Check | Result |
|---|---|
| 10 views by photographers whose pictures were never used, with the shipped map | 8 recognised. The two misses are old pictures: one from far away, one a close-up of the broken cornice |
| Each photographer's pictures left out in turn (48 photographs) | 34 recognised, from 6 to 37 m away and up to 55° to the side |
| Position found, against the position from the full reconstruction | 0.15 m median, 0.31 m in 9 of 10, 0.75 m worst. The estimated overall size (about ±8%) comes on top |
| 135 pictures of other places in Jerash and Petra | 0 wrong recognitions |

The misses in the second row are mostly low-resolution pictures or steep side views. The Jerash site has been partly restored over the years, so old photographs differ from the building today.

### Temple of Hercules recognition on real photographs

| Check | Result |
|---|---|
| 22 photographs by photographers never used, with the shipped map | 11 recognised |
| Each photographer's pictures left out in turn (110 photographs) | 45 recognised. Weakest from straight in front: 8 of 27 |
| Position found, against the position from the full reconstruction | 0.21 m median, 0.67 m in 9 of 10, 2.8 m worst |
| 166 pictures of places in Jerash and Petra | 0 wrong recognitions |

Slim, plain columns against open sky give the camera little to hold on to. That is why this temple is marked by the visitor, with recognition as a shortcut when it works.

### Simulated marking at the Temple of Hercules, 0.2° aiming error, 80 runs each

Largest error at any of the four columns. Two spots are 8 m apart.

| Distance and direction | One spot: median, 9 in 10 below | Two spots: median, 9 in 10 below |
|---|---|---|
| 18 m, in front | 0.23 m, 0.44 m | 0.15 m, 0.26 m |
| 18 m, 35° to the side | 0.28 m, 0.71 m | 0.13 m, 0.24 m |
| 25 m, in front | 0.41 m, 0.84 m | 0.24 m, 0.45 m |
| 25 m, 35° to the side | 0.64 m, 1.79 m | 0.22 m, 0.44 m |
| 35 m, in front | too weak to show | 0.45 m, 0.83 m |
| 35 m, 35° to the side | too weak to show | 0.37 m, 0.80 m |

The app therefore suggests 15 to 25 m. The column spacing is the same from the front and the back, so the instructions say which side the tall pair must be on. Marked from behind, the temple would appear turned round.

### Qasr al-Bint recognition on real photographs

| Check | Result |
|---|---|
| Each photographer's pictures left out in turn (50 photographs) | 26 recognised. From the front within 75 m: 13 of 17. Weakest from the north-east corner |
| Position found, against the position from the full reconstruction | 0.31 m median, 0.71 m in 9 of 10, 3.1 m worst (from the east side, 70 m away) |
| 140 pictures of other places in Petra, Jerash and Amman | 0 wrong recognitions |

No close photographs by unused photographers were left, so there is no separate test on completely new pictures.

### Qasr al-Bint model against the photographed stone

Median distance from the photographed points to the model: 4 cm on the wall with the door and the corner piers, 5 cm on the east wall, 8 cm on the surviving frieze, 4 cm on the stairs, 5 to 7 cm on three stumps. The third stump has only one usable point (13 cm). The points come from the same photographs, so this checks the shape, not the overall size.

### Simulated marking at Qasr al-Bint, 0.2° aiming error, 80 runs each

Largest error at any of the four columns. Two spots are 10 m apart.

| Distance and direction | One spot: median, 9 in 10 below | Two spots: median, 9 in 10 below |
|---|---|---|
| 25 m, in front | 0.39 m, 0.79 m | 0.23 m, 0.42 m |
| 25 m, 30° to the side | 0.52 m, 1.61 m | 0.21 m, 0.39 m |
| 35 m, in front | too weak to show | 0.38 m, 0.77 m |
| 35 m, 30° to the side | too weak to show | 0.35 m, 0.62 m |
| 45 m, in front | too weak to show | 0.62 m, 1.24 m |
| 45 m, 30° to the side | too weak to show | 0.48 m, 0.93 m |

### The Barracks against the photographed stone

15 photographs were located together with the plan published in 1913. Median distance from the photographed points to the model: 4 cm on the tower and on the wall with the gate, 5 cm on the southern part, 3 cm at the north-east. The chapel is weaker, 35 cm: its side walls are ruined and partly under rubble. One point in ten overall is 1 m or more away; most of these lie on rubble or on surfaces the model does not contain. The points come from the same photographs, so this checks the shape, not the overall size.

### Barracks recognition: tested, not used

| Check | Result |
|---|---|
| Each photographer's pictures left out in turn (15 photographs) | 2 recognised |
| Each photograph left out in turn | 8 recognised, one of them 5.2 m off |
| 7 more photographs | 0 recognised |

A wrong placement is worse than none, so the app always asks for marking here.

### Simulated marking at the Barracks, 0.2° aiming error

Nine runs in ten were within these limits. The range covers different directions.

| Distance | One spot | Two spots |
|---|---|---|
| 30 m | 0.36 to 0.44 m | 0.18 to 0.27 m |
| 45 m | 0.54 to 0.60 m | 0.36 to 0.42 m |
| 60 m | 0.80 to 0.84 m | 0.60 m |

### The West Church against the photographed stone

Seven photographs were located together with the plan published in 1913: five recent ones and the two that Butler took in 1905. Over 59 recognisable points, such as arch crowns, ledges, window sills and corners, the median distance to the model is 11 cm, and nine in ten are within 25 cm. The points come from the same photographs, so this checks the shape, not the overall size. Two outside checks on the size: the model is 1 to 2% smaller than the published length and width (35.60 × 16.30 m), and a recent photograph's own GPS put it 146 m away, where the calculation gave 157 m.

### West Church recognition: tested, not used

Of the 21 possible pairs of photographs, only one pair shared enough detail to be matched. That is far too little to learn the building from, so the app always asks for marking here. A scan on site would change that.

### Simulated marking at the West Church, 0.2° aiming error, 80 runs each

Nine runs in ten were within these limits. The range covers different directions.

| Distance | One spot | Two spots |
|---|---|---|
| 15 m | 0.27 to 0.28 m | 0.15 to 0.18 m |
| 25 m | 0.72 to 0.73 m | 0.36 to 0.40 m |
| 35 m | 1.38 to 1.84 m | 0.75 to 0.78 m |

At 35 m no run earned the "good" rating, so the app asks for a second spot there.

All four were measured in Python with the same method and settings. The Android version of the matching code compiles, but it has not been run on pictures. The shipped Treasury map was made from both groups, so no unseen photographs remain to measure it fairly.

## Not verified

No phone was available.

- The AR camera screen, 3D viewer, touch controls and rotation on any device, including tapping the picture to hide the controls and the sideways layout of the panels
- ARCore tracking, anchors, depth and recovery
- Recognition through a live camera, and its speed
- The site scan and automatic recognition from it
- Light estimation, shadows, the turn arrow and tapping parts on a device
- Frame rate, memory, heat and battery use
- Location alerts, their permission steps and restart behaviour
- **Any alignment at the real monuments**
- For the 34 monuments added later: that the four marks are visible and easy to find today. They were chosen from plans and photographs, some of them old

## Acceptance targets for the phone tests

| Measure | Target |
|---|---|
| Column position error, good result, 10 to 25 m | 0.3 m or less |
| Facing error | 1.5° or less |
| Drift after walking 20 m and returning | 0.3 m or less |
| Return after covering the camera for 5 s | Within 5 s, in the same place |
| Treasury and Nymphaeum recognised from the main viewing area | Within 10 s, in 9 of 10 tries |
| Frame rate | 28 or more frames a second |
| Ten minutes of use | No crash or overheating warning |

## Step 1: any ARCore phone, at home

1. Install the app. Open **Explore in AR**, choose the Great Temple and tap **View the 3D model**. Turn, zoom and hide the hypothetical parts. Do the same for the other monuments.
2. Mark four spots on open ground at 0, 5.03, 12.09 and 17.12 m in a line, and stand a post at each.
3. Tap **Experience in AR**, then **Try the camera**. Stand 15 m in front and mark the posts from left to right, then the floor at the second post.
4. Check that each column stands on its post. Measure the largest gap.
5. Walk around, tilt, turn the phone sideways, cover the camera for 5 seconds, and switch apps. Record the gap again.
6. Refuse the camera permission, use airplane mode, and try a dark room. Each should give a clear message.
7. With the posts aligned, choose **More > Teach this phone to recognise the site**, walk along them, and finish. Close AR, open it again and check whether it finds the place without marking.
8. Read the frame rate with `adb logcat -s TouRathiAR`.

## Step 2: at the monuments

Use the marked paths and ask the site authority first. For each monument, test at three distances, from left, centre and right, and in morning and midday light. For each, record the phone model, time, distance, rating shown, largest gap on the columns, and a screenshot with **Compare** on. Also check:

- that shadows fall the same way as the real ones
- a site scan of the Great Temple, reopened later the same day in different light
- that the four stumps are easy to identify from where visitors may stand
- the coordinates of the Great Temple porch, which are uncertain by about 15 m
- that alerts arrive, and only near the monument

At the Nymphaeum, first measure the clear width between the two tall wall piers that frame the curved recess, at floor height. The model has 10.8 m. If it differs by more than 2%, correct the size as described in the [evidence](RECONSTRUCTION_EVIDENCE.md) before judging anything else. A wrong size does not show from one spot; it shows as sliding when you walk nearer or farther.

At the Temple of Hercules, measure from the left edge of one tall column to the left edge of the other at the same height. The model has 4.71 m. Mark from the open ground on the east side, once from one spot and once from two, and note how often the app recognises the temple before you finish marking.

At Qasr al-Bint, try recognition from several places before marking and note how often it works. Stay outside the fence. If the site staff can measure it, the clear distance between the two front corner piers is 24.7 m in the model.

At the Barracks, stand on the open ground to the east and keep away from the walls, because many stones are loose. Mark once from one spot and once from two. The tower is 4.40 m wide and the gate 0.93 m wide in the model; site staff can check either. Also check that the four marks are easy to find, above all the chapel corner, which is hidden from some places.

At the West Church, stand on the south side, 15 to 25 m from the arches, and stay off the rubble and out from under the arches. From the left edge of the first free-standing pillar to the left edge of the third, the model has 11.71 m; site staff can check it. Also check that the ledge used for the level mark is easy to find, and that the fallen stones leave a safe place to stand.

For the 34 monuments added later, first check that the four marks named by the app can be found and safely seen from where visitors may stand. These points also need a measurement or a look on site:

| Monument | Check on site |
|---|---|
| Royal Courtyard, Mukawir | That the shorter column is standing. It fell in 2022 and was put up again. AR cannot be aligned without it |
| Mar Elias | The distance between the two side recesses, 20.1 m in the model. The published plan has a wrong scale |
| Darat al Funun | Which way the church faces (not published, east assumed) and the column height, about 5.5 m |
| Karak and Shobak halls | One arch height each. Heights were estimated from photographs and are about 10% uncertain |
| Aqaba Castle, Ajloun Castle, Dayr al-Kahf | One wall height each |
| Khirbet edh-Dharih, Khirbet et-Tannur, Qasr Burqu, Jabal Harun | Remote places: the way there, phone signal and safe ground |
| Umm ar-Rasas | That marking works from the raised walkway under the shelter |
| Jerash Cathedral | One column height and one wall height. Both were read from a single photo |
| Nymphaeum, Amman | The direction of the front, with a compass away from cars and metal |
| Praetorium, Umm al-Jimal | That the high window can be seen, and that visitors keep away from the propped corner |
| Abila | The distance between two columns of one row, and a safe place to stand in front of the west doors |
| Mount Nebo | That the staff allow AR inside the memorial, and that the floor and columns are not covered |

Send the results to an archaeologist together with the evidence document.
