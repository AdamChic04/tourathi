from south_done import *
i='aqaba-mamluk-castle'
A='not my file'
fixed(i,[
P('Gate turrets and corner towers are inside out','critical','geometry',True,'all skin() calls give the outer side; check_one.py: 868 -> under 3 m2 (seams)'),
P('Surfaces inside out (culling)','major','performance',True,'same fix'),
P('Arrow slits labelled measured are in the wrong place','major','alignment',True,'seven slits read off photo 14 through the solved camera and one (far left) taken from the review; they land on the real ones in the overlay. My upper right slit is 0.4 m higher than the number in the review, because photo 14 shows it so. One small slit beside the gate added'),
P('Both turrets too wide','major','alignment',True,'3.85 and 3.5 m; right one 0.2 m towards the gate; both edges fit in the photo'),
P('Stored point 33 m from the origin','major','alignment',True,'29.521681, 35.002052 with source'),
P('Pale top of the left turret is modern','minor','alignment',True,'measured only up to the edge of the old stone (6.1 to 6.3 m); above it worked out. Said in the note'),
P('Right turret drawn whole although it is broken off','major','alignment',True,'found only up to the real stepped edge (7.7 m by the gate, 5.5 m outside); above it worked out'),
P('Wall behind the left turret too high','major','alignment',True,'the front now stands to three heights: 5.9, 8.8 and 5.5 m'),
P('Inscriptions missing','major','history2',True,'a raised band without writing on both sides of the hall (INFERRED) and a plain disc on each turret. The discs can be seen in photo 14 and are placed from it (MEASURED). Names and dates in the note'),
P('Barrel vaults instead of cross vault and dome','major','history2',True,'cross vault over the hall, low dome of 1.55 m radius on corner triangles behind it, INFERRED'),
P('Reason for the unequal turrets not told','minor','history2',True,'was already in the note "Gate turrets"'),
P('Benches and prayer niche not built','minor','history2',True,'benches .45 m, simple niche in the middle of the south range, INFERRED'),
P('Red stones disappear in the simple level','major','geometry',True,'in both levels'),
P('Turrets have no joints','major','geometry',True,'joints come from the stone material now, rows .37 m on turrets and walls'),
P('Box over the gate is plain and covers the window','major','geometry',True,'three slits added (HYPOTHETICAL). The window stays: its sill is on the slab in the photographs, so it was the way into the box. No open floor: the slab is there today'),
P('Arrow slits are flat','minor','geometry',False,'still flat dark sheets'),
P('Most triangles cannot be seen from the gate','minor','geometry',False,'the yard and the rear can be visited; total is 88,808'),
P('Regular red stripes','major','visual',True,'single stones of .25-.5 m, about one in three left out, INFERRED'),
P('Stone colour','major','visual',True,'palette from the photo measurement'),
P('Joints on the turrets bend','minor','visual',True,'rows .37, blocks .50 m'),
P('Coat of arms and panel','minor','visual',True,'note says that the coat of arms came after 1917 and is left out'),
P('Tour label "found" for the part Gate','major','experience',True,'evidence number .7 in the texts file; working it out from the model is for build_app_demo.py'),
P('Castle does not fit in the 3D viewer','minor','experience',False,A),
P('Joint lines as geometry','minor','performance',True,'replaced by the material'),
P('Anchors close together','major','tracking',True,'two more anchors 14 m left and right at the foot of the walls'),
P('A mark set beside the stone is not noticed','major','tracking',False,'ArScene.kt / Registration.kt: '+A),
P('Four passes, 16-bit indices, loose file','minor','performance',False,'write_glb, MonumentMesh: '+A)],
{'past':'1,1.65,17>0,4,0','inside':'0,1.6,-1.8>0,2.6,-10','detail':'1.5,1.7,6>3.6,3.4,0'},
{'historical':'16: plan, gate, hall and inscriptions follow the sources; heights are estimates','alignment':'12: turrets, slits, arch and gate land on the stones','tracking':'5: wider anchors, limits of the app remain','geometry':'12: nothing inside out, real vaults','visual':'7: sober grey-brown front','performance':'2: 88,808 triangles, 4.1 MB'},
['place and size of the inscription bands in the hall','which stones were red','heights of the lost tops'],
{'before_px':'left turret edges 14 px, box 14-17, arch 8, top of the wall 30, right turret drawn whole','after_px':'turrets 1-3 px, arch, gate, slits, window and box 1-3 px, foot of the far left corner 8 px; edge measurement of the whole picture 2 px','after_m':'0.03 m (simulation_match.py)','how measured':'camera solved again from 12 upright edges and feet; heights then read from it'},
{'what differed':'middle colour of the measured stones differs by 0.9 (photo 123,106,93; model 120,105,93). Joints were too strong','what was changed':'thinner joints. Colour kept. The upper wall between the turrets is a little pinker in the photo (about 8 of 255): not changed'})
research(i,'''
- **Turrets.** Widths 3.85 and 3.5 m (before 4.2 and 3.9), right one 0.2 m nearer to the gate; read off the frontal photo Aqaba-fort-flickr01.jpg through its solved camera, about 0.15 m.
- **Arrow slits.** Eight slits of the turrets and one beside the gate placed from the same photo (about 0.1 m low down, 0.2-0.4 m for the upper ones).
- **Round plates.** One on each turret, about 0.55 m across, centres about 3.3 and 3.45 m above the sill; visible in the same photo. Museum With No Frontiers names Qansuh al-Ghuri on them. The writing is not copied.
- **Hall behind the gate.** MWNF: cross vault, inscription of Qansuh al-Ghuri (AH 920) and one of Murad III (AD 1587/88). SHAJ X, p. 652: works of 1588 dated by inscriptions. Height and size of the bands are not published. The next room has a low dome; its circle of about 3.1 m is on the plan (SHAJ X, fig. 13).
- **Heights read again** with the corrected camera: gate 2.87, large arch 4.47, box 4.68 to 5.6 m. They were about 5 percent lower before. The front stands 8.8 m between the turrets. The square opening on the box is 1.7 m wide, 5.65 to 7.5 m high.
- **East corner of the gate building.** 36.4 m on the small published plan, 36.65 m in the photo. Conflict of 0.25 m; the photo was followed, because visitors use this corner as a mark.
- **Red stones** are now single blocks with gaps, as seen today. Which ones were red is inferred.
- **Position.** Middle of the gate 29.521681, 35.002052 (Esri imagery and OpenStreetMap, about 2 m).
''')
texts(i,('The gate turrets, wall tops and lost corners return, as two artists drew them in 1828 and 1839.','يعود برجا البوابة وأعالي الجدران والأركان المفقودة، كما رسمها فنانان في ١٨٢٨ و١٨٣٩.'),
('The wall tops on the west, south and east, the upper windows and the west rooms are guesses, so visitors can hide them.','أعالي الجدران في الغرب والجنوب والشرق والنوافذ العلوية والغرف الغربية افتراضية، لذلك يمكن إخفاؤها.'),('Gate',.7))
