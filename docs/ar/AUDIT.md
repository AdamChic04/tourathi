# AR audit, 25 December 2026

> Written when there were seven monuments. The answers about standing places, marking and tracking hold for all 41; distances for each are in [MONUMENTS.md](MONUMENTS.md). Newer changes are in the [completion report](COMPLETION_REPORT.md).

What the AR can and cannot do, checked against the source code, with what was improved and what should come next. "Before" is the first version; "now" is the code in this project. **Nothing here has been tried on a phone or at Petra yet.**

## 1. Does the visitor need a particular spot or angle?

| Question | Answer |
|---|---|
| A fixed position or angle? | No. There is a working area, not a spot. |
| Different positions and distances? | Yes. Great Temple: 8 to 40 m, best at 10 to 20 m. Treasury: 20 to 80 m is suggested; the code accepts 8 to 200 m. Nymphaeum: 6 to 35 m. Temple of Hercules: 12 to 60 m, best at 15 to 25 m. Qasr al-Bint: 15 to 80 m, best at 25 to 50 m for recognition; marking needs two spots beyond 25 m. The Barracks: 25 to 65 m, best at 30 to 50 m, from the east. The West Church: 10 to 35 m, best at 15 to 25 m, from the south. |
| Directly in front? | No, but on the front side. The Great Temple can be marked from up to 50° to the side in simulation. The Treasury needs most of the façade in view when it is first recognised. |
| Left, right, up, down, closer, farther? | Yes. The phone's full movement is followed, and the building's size is fixed, so it cannot grow, shrink or follow the phone. |
| Walking around it? | Yes while tracking holds, but only the porch and side walls of the temple are modelled, and the Treasury has no back. |
| Pointing away and back? | The building stays where it was. An arrow now shows which way to turn. If tracking stops, the picture hides and returns when the phone recovers. |
| Full 6DoF? | Yes: ARCore measures turning and moving in all directions, 30 times a second. |

Simulated marking error at the Great Temple (0.2° aiming error, 80 runs each, worst column foot). "Shown" means that the app accepted the result:

| Distance | Direction | One spot: typical / 9 in 10 below | Shown | Two spots 8 m apart | Shown |
|---|---|---|---|---|---|
| 12 m | Front | 0.12 / 0.22 m | 80 of 80 | 0.08 / 0.13 m | 80 of 80 |
| 12 m | 50° to the side | 0.09 / 0.23 m | 80 of 80 | 0.07 / 0.13 m | 80 of 80 |
| 18 m | Front | 0.22 / 0.42 m | 80 of 80 | 0.14 / 0.25 m | 80 of 80 |
| 18 m | 50° to the side | 0.32 / 0.81 m | 80 of 80 | 0.12 / 0.25 m | 80 of 80 |
| 25 m | Front | 0.39 / 0.72 m | 80 of 80 | 0.25 / 0.43 m | 80 of 80 |
| 25 m | 50° to the side | 0.83 / 2.18 m | 8 of 80 | 0.20 / 0.40 m | 80 of 80 |
| 35 m | Front | 0.73 / 1.49 m | 2 of 80 | 0.44 / 0.79 m | 80 of 80 |
| 35 m | 50° to the side | 2.35 / 5.71 m | 0 of 80 | 0.34 / 0.75 m | 80 of 80 |

So the visitor may stand almost anywhere in front, and closer is better. A second spot matters most from far away or from the side.

## 2. The "marker"

**There is no physical marker.** No QR code, sticker or printed picture exists, and none needs to be installed or scanned. "Mark" in the app is a button.

| Question | Answer |
|---|---|
| What is it for? | It tells the phone where the real column stumps are, so it can work out where the building stood. |
| How is it used? | The visitor puts an on-screen line on each of four stumps and on the floor, and taps **Mark**. The directions are compared with the excavators' measured plan. |
| Is it required? | Treasury: never. Great Temple: on the first visit with that phone. After that the visitor can save a scan, and the phone looks for the site by itself. |
| Must the stumps stay in view? | No. They are needed only while marking. |
| What if they leave the view? | Nothing changes. The phone remembers the place. |
| Can it work with no marking at all? | Yes, wherever the app has a map of the site: the Treasury and the Nymphaeum now, the Temple of Hercules and Qasr al-Bint about half the time, others, such as the Great Temple, the Barracks and the West Church, after a scan. |

### Why the Great Temple is not automatic for everyone yet

108 public photographs were tested. Pictures by different people matched each other barely better than unrelated pictures (28 to 30 matches at best, against 11 to 13 by chance; 32 agreeing matches are needed). Low, broken stone looks different in every light and from every side, so a map made from them would have been unreliable, and it was not shipped. **One proper scan on site, walked in morning and midday light, is what would make it automatic for every visitor.**

### Marker-based and markerless compared

| | Physical markers | Markerless recognition | On-screen marking |
|---|---|---|---|
| Visitor's effort | Find and scan a sign | Point the camera | About a minute, once |
| At the site | Permission, installation, upkeep; can fade or be moved | Nothing | Nothing |
| Accuracy | Good near the sign; a small angle error grows with distance | Good across the façade | Depends on distance and aim |
| Light, crowds, restoration | Little effect | Can fail | Little effect |
| Preparation | Survey each sign | A map from photographs or a scan | A published plan |
| Protected ruins | Poor fit | Best fit | Good fit |

**Recommendation:** markerless recognition first, on-screen marking as the fallback, no physical markers.

### Technologies considered

| Technology | Decision |
|---|---|
| Visual-inertial odometry and SLAM (ARCore) | Used, for movement |
| Feature recognition, camera pose estimation (SIFT, PnP, RANSAC) | Used, to find the monument |
| 3D model registration | Used while building the Treasury map: points sit on a published 3D scan. Not needed live |
| Spatial anchors | Used, five per monument |
| Hybrid visual and location | Used: location decides which monument is offered, the camera decides where it stands |
| Geospatial API, VPS | Not enabled. It needs [Street View coverage](https://developers.google.com/ar/develop/geospatial), a connection and a Google Cloud key that you would create. Coverage at Petra was not confirmed. The published [limit](https://developers.google.com/ar/develop/java/geospatial/api-usage-quota) is far above this app's needs; no price was found, so check before enabling it. It could give a first guess, not final alignment |
| Neural object detection | Rejected. It says that a monument is present, not where it stands to within centimetres |
| Learned features (SuperPoint, LightGlue and similar) | Worth testing later for low ruins. They need a neural runtime, more battery and a licence check |

## 3. Audit

Checks: **S** simulation or unit test, **R** real photographs, **W** drawn in a browser with the app's own shaders, **P** still needs a phone, **O** still needs the site.

| Area | Before | Why it fell short | Options | Now | Checked |
|---|---|---|---|---|---|
| Recognition | Map from 3 photographs | Failed from many angles; points up to 3.6 m off the surface | More photographs; learned features | 4 views, 10,400 points from 70 photographs, placed on the 3D scan (median 0.04 m) | R P O |
| Alignment upkeep | Small corrections ignored, large ones jumped | Drift stayed until it was large | Average; Kalman filter; full map optimisation | Each recognition is weighed against expected drift; mistakes are ignored; three agreeing ones move it | S P |
| Tilt | Full 3D position from the picture | Can lean and wobble | Use gravity | Only facing and position are solved | S P |
| Anchors | One for the Treasury | One bad anchor moves everything | Several, fused | Five per monument | S P |
| Recovery | Asked for a tap after 45 s | Interrupts the visit | Automatic search | Searches by itself wherever a map exists | P |
| Camera picture | 640 pixels, pixels skipped | Lost detail | Sharper input | 960 or more, averaged | S R P |
| First-visit marking | Every visit | Effort | Site scan | Optional scan saved on the phone; only points, never pictures | P O |
| Finding it again | No help | Visitors lose it | Arrow | Arrow and message | S P |
| Light | Brightness only | Looked pasted on | Estimated light; real sun | ARCore light estimate plus the calculated sun position | S W P |
| Shadows | None | Building seemed to float | Shadow map | On the building and on the ground | W P |
| Materials | Flat colour | Looked like plastic | Physically based shading; scanned textures | Physically based stone and plaster with fine grain and darkened corners | W P |
| People in front | Hard edge | Flickering outline | Blended depth | Soft edge, to about 8 m | W P |
| Distant objects in front | Not hidden | Depth is most exact at 0.5 to 5 m | Scan of the terrain | Only the temple's surviving platform hides things. **Still weak** | W O |
| Reveal | Appeared at once | No sense of rebuilding | Animation | Rises from the ground; can be replayed | W P |
| Learning | History text | Did not say what each part is | Tap a part | Parts with evidence level, and a dated timeline | S W P |
| Temple design | Porch only; beam and gable are guesses | No beam was ever found | Archaeologist's review | Unchanged and labelled; can be hidden | O |
| Capitals, ornament | Simplified | Real ones are finely carved | Scan real fragments | Unchanged. **Still weak** | O |
| Treasury colour | Imagined, AI-assisted picture | Not evidence | Pigment study | Unchanged and labelled | O |
| Treasury scale | Estimated from the published height | Could be 1 to 3% wrong | Survey | Unchanged. **Still weak** | O |
| Speed | 28,564 triangles | – | Lighter model | 56,372 with shadows, 19,286 if the phone is slow. **Frame rate unknown** | P |
| Old picture demo | Flat picture on any surface | Not aligned with anything | Remove it | Kept, and labelled so | – |

### Measured gains

| Measure | Before | Now |
|---|---|---|
| Treasury recognised in 57 photographs by photographers whose pictures were not used for the map | 23 | 32 |
| Wrong recognitions in 109 pictures of other places in Petra | 0 | 0 |
| Error after 50 m of simulated walking with 1% drift | 0.27 m uncorrected | 0.09 m |

The 32 of 57 comes from a map made without those photographers. The shipped map also includes their pictures, so it should do a little better, but that cannot be measured fairly on the same pictures. Many of the misses are night shots, narrow views through the Siq or pictures where the façade is barely visible. An app camera also gets many tries a minute, not one.

Two maps made from separate groups of photographers placed the same unseen pictures 0.07 m apart sideways (median; 9 in 10 within 0.23 m). Including depth it was 0.28 m, and 1.5 m for the worst tenth. Depth errors barely show from where the visitor stands, and the app averages repeated sightings.

## 4. Is this the best it can be?

No. The software is close to what one phone can do without a survey. The largest remaining gains come from the site, not from more code.

| Step | What it brings | Needs |
|---|---|---|
| 1. Home test with four posts | Proof that tracking, speed and shadows work | An ARCore phone |
| 2. Petra test | Real accuracy at all three Petra monuments | A visit and permission |
| 3. Site scan of the Great Temple in two kinds of light, reviewed and shipped | No marking for anyone | The same visit |
| 4. Archaeologist's review | Trustworthy content | An expert |
| 5. A laser scan for Qasr al-Bint, built so far from photographs | Finer detail and a firmer size | Permission to use the published scan, which is non-commercial |
| 6. More of the [site list](sites/README.md). 34 more monuments were added on 25 December 2026 | More governorates and periods | Measured drawings for each |
| 7. Scanned capitals and stone textures | Museum-quality detail | Close photographs of real fragments |
| 8. Terrain scan | Rocks and walls correctly hide the building | Drone or laser survey permit |
| 9. iPhone version | Other half of visitors | A Mac and separate ARKit work |

**Costs.** Everything used now is free: ARCore, OpenCV, Flutter and the photographs (with credit). Likely costs later are site permits, travel, licences for non-commercial scans, expert time and hosting for downloads.

**About Firebase.** The request mentions Firebase and Firestore. This project uses Supabase and has no Firebase, so the AR connects to Supabase.
