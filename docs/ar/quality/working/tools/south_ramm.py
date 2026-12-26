from south_done import *
i='aqaba-wadi-ramm-temple-of-allat'
fixed(i,[
P('Level mark hidden behind the small room','critical','experience',True,'the marks now run from left to right and the level is taken at the second column of the left row, whose foot is free from the middle line (plan) and in photo 18'),
P('Paint bands labelled measured','major','history2',True,'stumps are now bare sandstone MEASURED; plaster and paint are a 6 mm skin of their own, HYPOTHETICAL; check() refuses measured paint or plaster'),
P('Fourteen columns stated as fact, Florence counts twelve','major','history2',True,'note "Columns" gives both counts; the front row is inferred at the foot and hypothetical above, nothing of it measured'),
P('Simulation text says the colours can be hidden, but they stayed','major','experience',True,'paint is hypothetical now, so it disappears; new caption in poses/<id>.texts.json'),
P('Part "Sacred room" called found or standing','major','experience',True,'evidence number in texts.json set to 0.4; working it out from the model is in build_app_demo.py (shared)'),
P('Bright columns in front of blank grey walls','major','visual',True,'red and blue softened; the walls stay plain, because no paint on them is reported for the first phase'),
P('Heights of the standing stumps on the left are wrong','major','alignment',True,'2.45, 2.3 and 2.0 m, as measured by the alignment check and by me (0.1 m)'),
P('Marking order jumps','minor','alignment',True,'left to right'),
P('Stone colour too orange','major','visual',True,'palette: measured hue, sandstone class, blocks 0.28 m high as in the photograph'),
P('Mark set beside the stone is not noticed','major','tracking',False,'ArScene.kt, not in my files'),
P('Side columns measured without a source','minor','history2',True,'heights of nine stumps read from photo 18 with its solved camera (0.15 m); three on the right went from 1.2 m to 1.8, 1.3 and 0.5 m'),
P('Cistern left of the room missing','minor','history2',True,'0.8 x 0.8 x 0.5 m recess, HYPOTHETICAL in size and exact place, explained in the note "Paving"'),
P('Statue, sacred stones and older inscription not mentioned','minor','history2',True,'note "Sacred room"'),
P('Surfaces inside out at the room','minor','performance',True,'the open ends of the side walls were not closed; closed now with outward faces'),
P('Summary did not say what is left; spelling of Petra','minor','experience',True,'both languages'),
P('Paint pattern unknown','minor','visual',True,'said in text, HYPOTHETICAL'),
P('Stated accuracy assumes perfect steps','minor','tracking',False,'ArScene.kt'),
P('Side walls of the shrine end open','critical','geometry',True,'all wall ends are closed; 0.3 m2 seen from behind, all of it hairline overlap at edges'),
P('Shrine roof edge flickers','major','geometry',True,'the walls have no cap under the roof slab any more'),
P('Simple level changes colour','major','geometry',True,'floor colours and drums kept in the simple level'),
P('Columns and capitals plain','minor','geometry',False,'32 sides now; no drawing of the capitals was opened, so the plain horned type stays'),
P('The inner block does not lie on the real one','major','user',True,'moved 0.30 m to the back and made 0.24 m narrower; the front 1 m of the right wall is 0.3 m high, not 0.8 m'),
],{'past':'1,1.7,19>0,2.4,0','detail':'5.64,2.05,11.56>-1,1.2,3'},
{'historical':[16,'plan from two agreeing drawings; count, paint and cistern now honestly labelled; height, capitals and beam stay a proposal'],
 'alignment':[13,'nine stumps fall on the real ones in photo 18, tops within about 0.1 m; the photo is the one the pose was fitted to'],
 'geometry':[13,'45,896 triangles, no open ends; plain capitals'],
 'visual':[8.5,'sandstone and plaster now differ clearly; evenly coloured paint'],
 'performance and use':[5.5,'1.6 MB; texts corrected']},
['the shrine was moved after one photo; plan S puts its middle 0.3 m further to the front','Kirkbride 1960 and Tholbecq 1998 were not opened: capitals and column height','platform height is an estimate','no second photo to test the alignment independently','all four marks are columns; no single, upright feature was found that occurs only once'],
{'before_px':'shrine 25 to 40 px (right side and front corner), stumps 2 to 5 px','after_px':'shrine 3 to 8 px where its stones are clear, stumps 2 to 5 px','after_m':'about 0.10 to 0.15 m at the shrine','how measured':'edges of the measured parts over photo 18 at 1280 px, read by eye with a ruler; stones traced to the floor plane with the solved camera'},
{'what differed':'nothing beyond the light: drawn stone and photo differ by 1.5 (CIEDE2000)','what was changed':'nothing'})
texts(i,('The open ring of painted columns stands again around the small sacred room.','تنتصب من جديد حلقة الأعمدة الملوّنة المكشوفة حول الغرفة المقدسة الصغيرة.'),
('The full height of the columns, their tops, the beam and the plaster are guesses, so visitors can hide them. Paint was found, but where each colour was is not known.','الارتفاع الكامل للأعمدة وتيجانها والعارضة والجص افتراضية، لذلك يمكن إخفاؤها. عُثر على ألوان، لكن موضع كل لون غير معروف.'),('Sacred room',.4))
research(i,'''
- **Stump heights.** Read from Commons file "Nabatean Temple in Wadi Rum (Columns).jpg" (Bashar Tabbah, CC BY-SA 4.0) with its solved camera: back row 2.45, 2.2, 2.15, 2.15 m; left row 2.3, 2.0, 1.55 m; right row 1.8, 1.3, 0.5 m, each good to about 0.15 m. They replace 2.6-2.7 m for two columns and an assumed 1.2 m for five. The left wall of the room is down to about 0.25 m there.
- **Paint and plaster.** Now a separate skin labelled hypothetical. Florence (page "Nabataean Temple", section 1.1) attests moulded stucco and painted plaster, not where a colour was.
- **Number of columns.** Florence, section 1.1: "surrounded by twelve columns". Plan K gives 14. The visitor is told both.
- **Cistern.** Florence, section 1.1: a small square cistern dug into the floor on the left hand of the cella. Its size (0.8 m) and exact place are my guess.
- **Low walls between the columns** (second step of phase 1, Florence) are not shown.
- **Level mark** moved to the second column of the left row: the foot of the middle ones is hidden behind the room.
- **Shrine.** Plan S gives its place from a small drawing (middle about 4.97 m from the back row). In the solved photograph the right side stands at x = 2.1 to 2.2 (not 2.4), the door sill at z = 6.3 (not 6.6) and the left front stone at z = 7.0 (not 7.35). The model follows the photograph: 0.30 m further back, half width 2.28 m. The room inside keeps the plan's 3.4 x 2.6 m. Conflict not settled; measure on site.
- **Position.** The stored point is now the model origin (middle of the back row), 2.5 m behind the middle of the OpenStreetMap outline, from plan S.
''')
