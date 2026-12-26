# AR architecture

## Audit of the previous feature

| Part | Finding |
|---|---|
| `PetraArActivity.kt` | Real ARCore tracking, but it placed a flat picture on any tapped surface. No location, alignment, 3D model or reconstruction. |
| `/ar-hub` screen | Opened that demo only. |
| `ArExperienceScreen` | A picture page with a slider. Not AR. |
| Destination data | Names and photos in `places`; no AR data. |
| Recognition study in `Desktop\tourathi-github` | Working façade recognition for the Treasury. Reused here for its landmarks and scan. That folder was not changed. |

The picture demo is still available as "Picture demo for any surface" and now says that it is not aligned with anything.

## Alignment options compared

| Option | Decision | Reason |
|---|---|---|
| ARCore motion tracking (visual-inertial SLAM, 6DoF) | **Used** | Follows the phone in metres. Does not know where the monument is. |
| Guided landmarks with a bearing solver | **Used for ruins on the first visit** | Works from published measurements, offline, in any light, with no site survey. |
| Feature matching with PnP (OpenCV SIFT, RANSAC) | **Used for the Treasury and the Nymphaeum**, and alongside marking at the Temple of Hercules and Qasr al-Bint | Automatic. Needs a distinctive surviving façade and a 3D landmark map. |
| Several ARCore anchors | **Used** | Google advises keeping content within 8 m of an anchor; the porch is 28 m wide. Five are used for each monument. |
| ARCore Depth | **Used up to 8 m** | Best at 0.5 to 5 m. Hides the model behind people, not behind distant ruins. |
| GPS and compass | **Availability and a sanity check only** | Errors of metres and many degrees are far too large for alignment. |
| Geospatial API and VPS | Not enabled | Needs Google Street View coverage, a Google Cloud key and a connection. Coverage at Petra was not confirmed. The anchor list in `ArScene` is where it would plug in. |
| Cloud Anchors | Rejected | Room-sized, need a connection, and expire after 24 hours with an API key. |
| Augmented Images | Rejected | For flat pictures that fill a quarter of the view, not deep façades. |
| Unity, SceneView | Rejected | Large additions for two static models. A small OpenGL ES 3 renderer is enough. |

Sources: ARCore developer guides for anchors, depth, geospatial, augmented images and cloud anchors; Android geofencing guide.

## How it works

```
Flutter  lib/features/ar/            Android  .../tourathi/ar/
ArCatalog       monuments            MonumentArActivity  permissions, controls, messages
ArPackageStore  checked downloads    ArScene             frame loop, anchors, drawing
ArLauncher      support + distance   Registration        solver, anchor fusion, smoothing, health
ArHubScreen, card, badge, banner     FacadeRecognizer    camera pictures, worker thread
                                     LandmarkMatcher     SIFT + PnP, site scan
                                     Tracking            gravity fit, drift filter, arrows
                                     Lighting            sun, sky, shadows, part picking
ArPlatform      method channel  ---> MonumentMesh, Glb   renderer and model reader
                                     MonumentViewerActivity  3D viewer, not AR
                                     SiteAlerts          opt-in geofences
```

### Coordinates

Each monument has its own frame in metres. ARCore's world is already level, so only four numbers are unknown: facing, and position x, y, z. Scale is fixed at 1, so the building cannot grow or shrink.

### Guided alignment

The visitor lines up a mark with the middle of each column stump, then with the floor. Ten frames are averaged for each, and a moving phone is rejected.

For column *i* at **m**ᵢ, seen from **o**ᵢ in direction **d**ᵢ, the solver minimises the sum of squared angles between **d**ᵢ and R(yaw)**m**ᵢ + **t** − **o**ᵢ, measured horizontally. It starts from 36 headings with a linear solution for **t**, refines each with Levenberg-Marquardt, and rejects placements where the visitor would stand behind the marks. Height comes from the floor mark. Column axes are used because rubble hides some of the feet.

The result carries its own error estimate:

| Result | Expected error (1σ) | What happens |
|---|---|---|
| Good | facing ≤ 1.5°, position ≤ 0.3 m | Shown |
| Fair | facing ≤ 4°, position ≤ 0.8 m | Shown, with an offer to improve |
| Poor | worse, or ambiguous | Not shown. The visitor walks about 8 steps sideways and marks again |
| Marks disagree by more than 0.8° | | Rejected, start again |

**Check after marking.** Before the building rises, only the standing stones are shown, half see-through, over the real ones. The visitor chooses "It fits" or "Mark again". A mark set beside the right stone cannot always be found by calculation, so the visitor's eye is asked.

### Recognition

The camera picture is averaged down to about 960 pixels and matched to 3D landmarks. A solution needs at least 32 agreeing points, 35% of the candidates, spread over the picture, a small median error and an upright result. The matched points are then solved again with gravity known, so only facing and position remain. This also gives an error estimate. Two recognitions must agree before anything is drawn. Pictures are not stored or sent.

The Treasury map was learned from 70 photographs. Each was located first, then its details were projected onto the 3D scan, so every landmark lies on the real surface.

The Nymphaeum has no public scan. Its map comes from 37 photographs located together with structure from motion; each landmark was seen in at least three of them. The same reconstruction gave the model its measurements.

The Temple of Hercules combines both methods: `guided_columns` tracking with a `landmarksFile`. Recognition runs while the visitor is marking, and the first good result places the temple. Qasr al-Bint works the same way; its map has 24,915 points from 63 photographs, grouped by where they were taken.

The Barracks has no columns. Its marks are wall edges and the middle of the gate (`calibration.marks` is `edges`), and the same solver is used. It has no `landmarksFile`: a map was built from 15 photographs, but it recognised too few new pictures and one of its answers was 5 m off.

The West Church is marked on wall edges in the same way. Rubble hides the feet of its pillars, so the level mark is the ledge at the top of the middle pillar instead of the ground: `calibration.level` holds the wording for the visitor, and the `y` of the level landmark is the height of that ledge, 1.90 m above the floor. Without `calibration.level` the app asks for the ground, as before.

### One monument, several destinations

`alsoAt` lists further destinations that show the same monument. Qasr al-Abd belongs to its own entry and to Iraq al-Amir. A destination can also have several monuments, like Petra.

### Indoors and in courtyards

At nine sites the visitor stands inside the plan: three palace courts (Karak, Shobak, Machaerus) and six churches. The model then surrounds the visitor, and marking distances are 2 to 16 m, which gives the most exact placement in simulation. "In front" is measured from the marks, not from the middle of the model.

### Site scan

While the monument is well aligned, the visitor can walk along it. A detail seen from two places at least 1.5 m apart gets a 3D position by triangulation. Up to 14 views are saved on the phone as points and numeric descriptions. Later sessions recognise the site from them. The scan inherits the error of the alignment it was made from, so 0.15 m and 0.4° are added to its stated error.

### Staying aligned

- One rigid placement is fitted to all tracking anchors every frame. Their disagreement measures drift.
- Recognition repeats every 0.35 s until confirmed, then every 2.5 s. Each result is blended in according to its own error and the drift expected from the distance walked. The anchors stay; what changes is which point of the building each one holds.
- A result that does not fit is ignored. Three that agree with each other within 12 seconds move the building.
- Small corrections ease in over about a third of a second; large ones apply at once. The camera pose is never smoothed, so turning the phone adds no lag.
- If tracking stops, the model is hidden at once and returns when ARCore recovers. After 45 seconds, or if anchors are lost, the app searches again by itself if it has a map, and otherwise asks the visitor to realign.
- The surviving platform hides anything standing behind it.

### Drawing

Order: shadow map, ground depth, ground shadow, building depth, building. The sun direction is calculated from the date, time, coordinates and the façade's bearing; ARCore's estimate sets its strength and the sky light. Stone, plaster and wood use a standard physically based model with a few small shared surface pictures, so no monument needs its own texture download. The Treasury picture already contains its own light and shadow, so it is drawn without a second set.

**Two kinds of stored light.** Every corner of a model carries how much sky it sees in the complete building and how much it sees today, when only the standing stones are left. When the rebuilt parts are hidden, the ruin is therefore lit like an open ruin and not like a room. The second value uses a byte that was empty before, so the files did not grow.

**Simulations take their light from the photo.** For each photo, the strength and colour of sun and sky are fitted so that the standing stones look like the same stones in the picture (`tools/ar/simulation_match.py --light`, saved in `tools/ar/simulation_light.json`). At Karak three distances have their own light, because the photo looks from a dark hall across a bright court into another dark hall. On a phone, ARCore's light estimate does this job; that has not been tried.

**Materials.** Colours of stone, plaster and wood are listed for each monument in `tools/ar/materials/palette`. The surfaces themselves come from free photographs, credited in [MATERIAL_CREDITS.md](MATERIAL_CREDITS.md), and ship once with the app for all monuments.

### Performance

The monuments have 11,000 to 115,000 triangles. All but the Treasury have a lighter version, used if the phone stays below about 24 frames a second. The packages are 0.7 to 9 MB; [MONUMENTS.md](MONUMENTS.md) lists them. Recognition runs on its own low-priority thread. Alerts use Android geofences, so the app does not poll the location. Actual speed on a phone has not been measured.

## Problems met and how they were solved

| Problem | Cause | Solution |
|---|---|---|
| Marking column feet failed on a real photo | A fallen drum hides one foot | Mark column axes; take height from the floor |
| One viewpoint gives poor facing from a distance | Four columns in a line, seen head-on | Error estimate and a second viewpoint |
| Treasury picture upside down | The study counted texture rows from the bottom | Corrected in `build_treasury.py`, found by drawing it |
| Side wall drawn over the real steps | Nothing represented the surviving platform | Invisible platform written to the depth buffer |
| No automatic map for the Great Temple | Photographs of low rubble by different people hardly match | Not shipped; a scan made on site instead |
| Ground shadow almost black | Shadow strength was applied to screen values, not light | Converted, and limited to upward faces |
| Fine adjustment counted twice after a scan | The scan already contained it | The adjustment is made permanent before the scan starts |
| Marking always failed in the Karak hall | The solver demanded that the visitor stand at least 1 m in front of the model's origin; in a court the visitor stands beside it | "In front" is now measured from the marks, found by simulating marking at every monument |
| Blocky pattern on stone | The grain in the shader was not smoothed | Smoothed in `monument.frag` |
| Tapping a round tower named the wrong part | Tap areas were only heights and sides of the whole building | Areas can have their own centre and turn |
| The app was 349 MB | Large photographs, and libraries only an emulator uses | Photographs made smaller (`tools/shrink_images.py`), libraries left out of release builds: 201 MB |
