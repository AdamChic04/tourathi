from south_done import *
i='madaba-umm-ar-rasas-st-stephen'
A='not my file'
fixed(i,[
P('Mosaic of towns replaced by nets of diamonds in the 3D viewer','major','history1, visual',True,'published layout drawn simply, CONTEXT only: river band with ten Delta towns, eight and seven towns between the piers with Greek names, vine circles. Greek spelling follows the transcription of 1986, several names corrected from photographs; nine of the ten Delta towns were read at their places, the tenth follows by elimination'),
P('Dedication in front of the step absent','major','history1',True,'white strip with dark letter-like lines and a row of trees, CONTEXT; the note tells what it says. The date is left to the existing text'),
P('Altar canopy open at the top','minor','history1',True,'low four-sided roof, HYPOTHETICAL'),
P('Low wide arch above the west door not mentioned','minor','history1',True,'in the note, marked as unexplained'),
P('Light lines on the nave roof','major','geometry',True,'wall tops .10 m lower'),
P('Gap in the upper wall at the west end, sky seen from inside','major','own check',True,'closed on both sides; the upper walls have stone outside'),
P('Piers are plain posts','minor','geometry',True,'head moulding in two steps, INFERRED. No base: the two stumps that stand show none in the photograph'),
P('Two floors lie on each other','minor','geometry',True,'carpets are gone'),
P('Hint asks to hold the phone over the railing','major','experience',True,'changed in both languages'),
P('Level instruction makes no sense','major','experience',True,'calibration level text in both languages'),
P('Caption promises wide arches','minor','experience',True,'texts.json'),
P('Everything above the floor is one grey spotted surface','major','visual',False,'SLAB is lighter now; the grey and the spots come from the indoor light and the plaster texture: '+A),
P('Pattern colours too pure, stone colour','minor','visual',True,'palette'),
P('Wall tops at the back left differ','minor','alignment',True,'tops of both aisle walls and of the east end read from the photograph every metre'),
P('High measured side walls near the camera','major','coordinator',True,'checked with a second photograph (D 2813, own camera from 12 points): both walls do stand there, seen through the glass of the walkway. South 1.1 to 1.5 m west of x = 11.8, with the two door gaps, then rising to 2.55 m; north 1.2 to 2.15 m. North wall west of x = 8.7: top in no picture, so 1.0 m (least height given by the excavators), the rest HYPOTHETICAL'),
P('West wall drawn as standing across the north aisle','major','own check',True,'plan of 1986 marks an entrance there and photograph 2797 shows it open: now a passage, its arch INFERRED'),
P('North-west free pier tagged as found slab','major','own check',True,'the photograph shows an empty pit: nothing MEASURED there now'),
P('Step and pulpit foot too pale','minor','coordinator',True,'stone colour of the piers'),
P('No stated length confirms the scale bar','minor','alignment',False,'no source found; measure the apse opening on site, 5.2 m in the model'),
P('Joint lines cost triangles','minor','performance',False,'kept: 45,000 triangles in all, far below the limit'),
P('Canvas size, loose file','minor','performance',False,A),
P('A mark set beside the stone is not noticed','minor','tracking',False,'ArScene.kt / Registration.kt: '+A)],
{'past':'0,1.7,10>0,2.5,-6','inside':'0,4.4,10>0,1,-3','detail':'0,1.7,-1>0,2,-8'},
{},
['height of the arches, walls and roof','scale: no published length','top of the north wall west of x = 8.7 m','the feet of both aisle walls lie behind the walkway decks, so outlines of measured walls still cross the walkway in any overlay: the glass and deck stand in front of the walls','check_one.py still reports 7.8 m2 seen from behind, above the limit of 1 m2. About 1.7 m2 are the inner sides of the step, whose top is left out so that the real mosaic stays in view; the rest was not traced, no gap was seen in six views'],
{'before_px':'north side room and wall about 20 px too high','after_px':'13 floor and foot points 4.4 px on average at 1280 px; simulation_match.py: whole picture shifted by (-6, 2) px','after_m':'0.10 m by simulation_match.py','how measured':'wall tops read against a grid of the solved camera; camera kept: a new solution from 13 points gave 3.3 instead of 4.4 px but moved the camera 0.2 m on fewer points than the old one (27). Loose stones on top of the walls are not copied, so tops can differ by one course'},
{'what differed':'photo 71,66,54, model 96,77,50 (difference 10.5). Part of the compared walls is seen through bluish glass. The roof over the site gives yellow light and deep shade','what was changed':'standing walls are bare stone now, their plaster is a separate INFERRED skin. Stone colour kept from sunlit photographs'})
research(i,'''
- **Floor of the 3D model (Piccirillo and Attiyat, ADAJ 30, 1986, pp. 346-348).** North side, from the altar: Jerusalem, Neapolis, Sebastis, Caesarea, Diospolis, Eleutheropolis, Askalon, Gaza. South side: Kastron Mefaa (double), Philadelphia, Madaba, Esbounta, Belemounta, Areopolis, Charachmouba. River band: ten towns of the Nile delta. Pictures are simple signs. The Greek spelling follows the transcription; AGIA POLIS (with omega), NEAPOLES (with eta), MIDABA and the delta names are read from photographs. Places of the delta towns: photographs C 2812, 2756, 2797, 2799 and 2800; only Thenesos is placed by elimination.
- **Inscriptions (p. 347).** The long one lies along the step: Bishop Sergius, the people of Kastron Mefaa, October 785. The article notes that the year fits the ninth indiction, not the second one given. The one by the altar gives 756 and names the mosaicist Staurachios of Hesban; note 25 says it was damaged and restored just at the date.
- **Standing heights** read from two photographs of 2013 (route C 2812 and D 2813; the second camera solved from 12 points): south wall 1.1 to 1.5 m from the west corner to x = 11.8 with gaps at both doors, then rising to 2.55 m; north wall 1.2 to 2.15 m from x = 8.7 on, top further west in no picture (1 m used, ADAJ 30, p. 344), apse 3.2 m, pier stumps about 0.3 and 0.5 m. Expect an error of about 0.1 to 0.2 m.
- **West end of the north aisle:** open entrance (plan 1986, photograph 2797). The north-west free pier is an empty pit.
- **Plaster** is a separate, inferred skin; the standing walls are bare stone.
- **Low wide arch above the west door:** not explained in any source read; not modelled.
- **For the site visit:** measure the apse opening (5.2 m in the model).
''')
texts(i,('The apse, the piers and the high walls rise again around the famous mosaic floor, which stays as it is.','ترتفع من جديد الحنية والدعامات والجدران العالية حول الأرضية الفسيفسائية الشهيرة التي تبقى كما هي.'),
('The upper walls, the windows, the roof and the tops of the pulpit and altar are guesses, so visitors can hide them.','الجدران العليا والنوافذ والسقف وأعلى المنبر والمذبح افتراضية، لذلك يمكن إخفاؤها.'),('Apse',.7))
