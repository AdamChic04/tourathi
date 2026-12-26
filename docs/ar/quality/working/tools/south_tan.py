from south_done import *
i='tafilah-khirbet-et-tannur-temple'
A='android ArScene.kt / Registration.kt: not my file'
fixed(i,[
P('Altar shows a flat dark patch instead of the niche with the gods','major','history2',True,'niche with god (two bull calves), goddess (two lions), Victory with zodiac ring, corner pilasters with vine panels, frieze with scrolls; places and sizes measured on fig. 27 (p. 19); INFERRED, own simplified shapes; niche depth .5 m is not published and the note says so; the shell in the frieze is left out'),
P('Two eagles inside the gable','major','history2',True,'removed; one eagle .64 m high on a base on the point of the gable (fig. 19), INFERRED'),
P('Entrance front of the court is a plain wall','major','history2',True,'half-columns at 1.78 m, pilasters at 4.5 m (plan fig. 17), door pilasters with a bust of a city goddess and a god with a sceptre (p. 14); heights HYPOTHETICAL'),
P('Goddess over the door has no leaves','major','history2',True,'own relief: face with leaves, leaf-covered chest, flowers and figs around; field raised to 4.66 m as measured on fig. 19'),
P('Colonnades may be of Period 3','major','history2',True,'only the two found feet are MEASURED, everything else HYPOTHETICAL; note says that they belong perhaps to a later rebuilding'),
P('No leaf collars and no flutes on the inner quarter columns','minor','history2',True,'both added, INFERRED'),
P('No solved photo','major','alignment',False,'tried again: Openverse and Commons hold one open photo of the site (B. Tabbah). It shows two column feet and one stepped edge, too few points with known places for a solution. The evidence text says in both languages that the model has not been compared with a photograph'),
P('Marks 3 and 4 lie one behind the other','minor','alignment',True,'mark 4 is now the left side of the only doorway, which occurs once. The corner of the court wall was not taken: from the visitor it lies behind the inner building'),
P('Notes about parts only in live AR','major','experience',False,'viewer code, not my file'),
P('One source did not answer','minor','experience',False,'not checked again'),
P('Open slits at the corners of the court','major','geometry',True,'walls run to the outer corners'),
P('Attic is a loose thin wall','major','geometry',True,'1 m thick with closed ends and a coping on all sides; no return walls, because no source shows them'),
P('Flat, crude reliefs','major','geometry',True,'new figures worked out on a grid of 1.5-3.6 cm: 12 busts, 11 Victories, goddess, eagle, altar group'),
P('Shipped model out of date','minor','geometry',True,'rebuilt'),
P('Sides of the doorways tagged measured to full height','major','own check',True,'now measured only up to the standing wall'),
P('No door leaf','minor','geometry',True,'plank door, HYPOTHETICAL'),
P('Sculpture missing or reduced','major','visual',True,'see reliefs'),
P('No paint','major','visual',True,'muted red ground behind the busts, HYPOTHETICAL; the note calls it a guess; yellow left out because no source names the colours'),
P('Stone colour','minor','visual',True,'values from the photo measurement are in the palette'),
P('Court colonnade is a dark strip','minor','visual',True,'horned capitals and roof beam ends'),
P('Whole model sent to the GPU four times / loose file','minor','performance',False,'write_glb and MonumentMesh: not my files'),
P('A mark set beside the stone is not noticed','major','tracking',False,A)],
{'past':'1.5,1.6,12>0,4.6,0','inside':'0,1.5,-4.2>0,1.4,-6','detail':'0,5.3,2.2>0,5.2,0'},
{'historical':'16: front, altar and entrance follow the published drawings; court heights stay guesses','alignment':'8: plan only, no photo','tracking':'5.5: one mark that occurs once, limits of the app remain','geometry':'12: closed corners and real reliefs','visual':'7: sculpture reads well from the visitor place','performance':'2: 91,464 triangles, 3.3 MB'},
['no photo comparison','position good to 10-20 m only','depth of the altar niche','colours of the paint','two sources disagree about a later church'],
{'before_px':None,'after_px':None,'after_m':None,'how measured':'not measured: this monument has no simulation, because no open photo shows enough known points (no solved photo)'},
{'what differed':'not measured, no photo in the simulation','what was changed':'nothing for this check'})
research(i,'''
All sizes below were measured on the scaled drawings in the Oxford booklet (Whiting and Wellman, drawings by J. McKenzie).
- **Front, fig. 19 (p. 15).** Field over the door raised: beam 3.90-4.66 m, half-round field 4.66-5.90 m. Collars of leaves above the column bases, flutes on the inner quarter columns above 2.7 m. Beam, frieze and cornice step forward over the columns. Twelve busts and eleven Victories. One eagle on the point of the gable instead of two inside it.
- **Altar, fig. 27 (p. 19).** Niche 1.28 m wide, crown at 1.87 m, with god, goddess and the Victory with the zodiac ring; corner pilasters with vine panels. **Not published: the depth of the niche (0.5 m is my value).** The shell in the frieze is not shown.
- **Entrance front of the court, plan fig. 17 and text p. 14.** Half-columns at 1.78 m and pilasters at 4.5 m from the axis, busts of a city goddess and a god with a sceptre at the door. Heights are guesses.
- **Colonnades.** The booklet (p. 20) says that the court colonnades were replaced in Period 3. Only the two feet found in place are tagged measured.
- **Carvings** are my own simplified shapes after the subjects, places and sizes, not copies of the drawings.
- **Red ground** behind the busts is hypothetical: bright paint is reported (p. 27), its colours are not.
- **Marks.** The second column foot is replaced by the left side of the doorway, which occurs only once.
- **Photo match tried again on 25 December 2026.** Openverse and Commons hold one open photo of the ruin. Two column feet and one stepped edge are visible, too few known points. ("Khirbat al-Tannur" pictures of a Crusader church show a different place.) The evidence text now says that no comparison was made.
''')
texts(i,('The carved front with its gods and Victories stands again on the summit, before the open-air altar.','تقف الواجهة المنحوتة بآلهتها ومنحوتات النصر من جديد على القمة، أمام المذبح المكشوف.'),
('The height of the court walls, the small columns, the side walls, the roofs of the walks and the red ground of the frieze are guesses, so visitors can hide them.','ارتفاع جدران الساحة والأعمدة الصغيرة والجدران الجانبية وأسقف الممرات والخلفية الحمراء للإفريز افتراضية، لذلك يمكن إخفاؤها.'),('Frieze of gods',.7))
