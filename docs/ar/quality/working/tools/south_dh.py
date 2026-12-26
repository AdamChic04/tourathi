from south_done import *
i='tafilah-khirbet-edh-dharih-temple'
fixed(i,[
P('Platform columns carry a thin beam','major','history2',True,'columns 4.8 m and a wall of 2.7 m with pilasters and stepped top, INFERRED after fig. 33 (error .3 m); figures between the pilasters are HYPOTHETICAL because the drawing does not name them'),
P('Frieze figures look like snowmen','major','history2',True,'12 busts in the order of the zodiac with their signs and 11 Victories; Taurus, Gemini, Cancer and the Victories INFERRED (fig. 34), the other nine HYPOTHETICAL'),
P('Vine scrolls, Medusa heads and sea-centaurs are missing','major','history2',True,'scroll band without animals, a head at each end, two sea-centaurs beside the arch, INFERRED. Flying Victories left out: no room between arch and gable edge; the note says so'),
P('Sacred stones missing','major','history2',True,'middle slab with rectangular and two small round holes, one stone. NOT three: the source says that two more holes were cut in a later phase'),
P('Moulding and pilasters inside','minor','history2',True,'moulding at 7.4 m and two pilasters, INFERRED (fig. 33)'),
P('Door jambs tagged measured up to 4.4 and 5.4 m','major','alignment',True,'found in the photo at x 415-690 px: grey strips above the ruin. Now measured only up to the standing wall. This is the "measured tops above the real stone" of the review; the platform columns themselves fit within a few pixels'),
P('Stored point 14.7 m from the origin','minor','alignment',True,'30.907534, 35.70286 with source'),
P('"the middle of" is asked for corners','major','experience',True,'marks: edges; "the middle of" only in the names of the half-columns'),
P('Arabic word for the zodiac','minor','experience',True,'changed'),
P('Gable looks like a stage set from the side','major','geometry',False,'no roof added: the published drawing (fig. 33) shows the first room open to the sky and the gable standing free. Back and ends of the wall are closed and jointed'),
P('Windows open onto the sky','major','geometry',True,'wooden grilles, HYPOTHETICAL'),
P('Door is an empty hole','major','geometry',True,'plank door, HYPOTHETICAL'),
P('Reliefs coarse, stepped outline','minor','geometry',True,'own relief function with smooth outlines'),
P('No colour on the front','major','visual',True,'muted red ground of the frieze only, HYPOTHETICAL. Not on the door frame: painted stucco is reported for the inside (research note), not for the front'),
P('Stone colour','major','visual',True,'palette from the photo measurement'),
P('Statue bases stand empty','minor','visual',True,'kept empty, with moulded tops, as asked'),
P('Joints .55 instead of .48 m','minor','visual',True,'palette: rows .48, blocks 1.05 m'),
P('Hidden wall backs','minor','performance',False,'they can be seen from the open first room and the side rooms'),
P('Four passes / loose file','minor','performance',False,'not my files'),
P('A mark set beside the stone is not noticed','major','tracking',False,'ArScene.kt / Registration.kt: not my files')],
{'past':'1.5,1.65,19>0,7,0','inside':'0,8,-10>0,8.2,-18','detail':'0,10.4,4>0,10.4,0'},
{'historical':'16.5: follows the published drawing inside and outside; side walls are guesses','alignment':'12.5: standing parts land on the stones in the solved photo','tracking':'4.5: wording fixed, limits of the app remain','geometry':'12: closed ends, door, grilles, real figures','visual':'7: strong front, one stone colour','performance':'2: 104,272 triangles, 3.7 MB'},
['Chambon 2019 on the painted stucco not read','statue bases follow the standing stone, 0.6 m higher than the published drawing','subjects of the figures above the platform'],
{'before_px':'corner piers 23 to 35, statue bases 8 to 13, half-columns 2 to 6 px','after_px':'front 0 to 5 px, platform columns 0 to 7 px','after_m':'front about 0.05 m, platform about 0.15 m','how measured':'camera solved again on 26 points spread over the front and the platform (7 unknowns; all plan measures kept). The old one had 23 points, most on the front'},
{'what differed':'nothing between the stones: all one sandstone in the photo','what was changed':'nothing'})
research(i,'''
- **Platform (Oxford booklet p. 24, fig. 33, scaled with its 5 m bar, error about 0.3 m).** Columns with capitals 4.8 m; above them a wall of 2.7 m with pilasters, figures and a stepped top. The figures' subjects are not given: hypothetical Victories.
- **Sacred stone.** Universes in Universe: the middle slab has a rectangular hole between two small round ones; two more holes for stones were cut in a later phase. The model shows one stone (hypothetical, 0.9 m).
- **Frieze (fig. 34, Jordan Museum).** Busts in zodiac order. Taurus, Gemini and Cancer are seen on the photograph, the rest is hypothetical. Vine scrolls below, a Medusa head at each end, sea-centaurs beside the arch. The eagles were taken out of the gable corners because the centaurs belong there.
- **Inner hall (fig. 33).** Moulding at 7.4 m, pilasters opposite the platform corners.
- **Evidence corrected.** The sides of both doors were tagged measured up to 4.4 and 5.4 m. They now stop at the height of the standing walls. Checked on the solved photograph.
- **Red ground of the frieze, door leaves and window grilles** are hypothetical. Painted stucco is reported for the inside only.
- **Standing heights read again** with the camera solved again on the photograph of 2021: half-columns 3.8 and 2.85 m; corner piers 2.6 and 3.1 m; above the ledge of the platform: pillars 2.5, 0.9, 0.9 and 1.6 m, round columns 1.8, 1.65, 0.85, 0.7, 0.5 and 0.5 m (about 0.15 m). They replace older readings that were up to 0.9 m too high.
- **Statue bases 2.2 m high,** as the eastern one stands today with its cornice. Fig. 32 gives about 1.6 m: conflict, the standing stone was followed. The top of the western one is inferred.
- **Position.** Middle of the front 30.907534, 35.702860 (Esri imagery and OpenStreetMap outlines, about 2 m).
''')
texts(i,('The carved front rises to 15 metres again, with its half-columns, the zodiac frieze and the gable.','ترتفع الواجهة المنحوتة إلى ١٥ مترًا من جديد، بأنصاف أعمدتها وإفريز دائرة البروج والجملون.'),
('The height of the side walls, the roof, the upper rooms, the sacred stone and most signs of the zodiac are guesses, so visitors can hide them.','ارتفاع الجدران الجانبية والسقف والغرف العليا والحجر المقدس ومعظم البروج افتراضية، لذلك يمكن إخفاؤها.'),('Zodiac frieze',.7))
