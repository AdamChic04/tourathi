from south_done import *
i='madaba-machaerus-royal-courtyard'
A='not my file'
fixed(i,[
P('Four outer corners open','major','geometry',True,'walls closed at the corners; check_one.py: 47 -> 0.0 m2'),
P('Two of four roof slopes without ribs','major','geometry',True,'shared roof_face draws them on all four now'),
P('Outer walls blank, doors without leaves','major','geometry',True,'stone with joints outside, plank doors, both HYPOTHETICAL'),
P('Throne niche is a box outside','minor','geometry',True,'half-round shell with a low roof'),
P('Text says the wall colours are not published','major','history1',True,'note now names the more than 300 painted pieces and 500 plaster mouldings. The colours themselves (book Machaerus III) could not be read, so the band stays an example'),
P('Published plaster ornament absent','major','history1',True,'framed panels with four-petal flowers, HYPOTHETICAL, and told in the note'),
P('Fluted plaster of the standing column tagged measured','minor','history1',True,'the column is now seven bare drums, MEASURED; the white plaster in front of it is INFERRED'),
P('Doric or Ionic not told','minor','history1',True,'one sentence in the note on the columns'),
P('Visitor starts behind two smooth grey shafts','major','visual',True,'the shafts have the same white fluted plaster as the others; they look grey in the first view because they stand in shade. The hint asks for 4 to 6 m distance, because that column is the best mark'),
P('Dark red wall band','major','visual',True,'(112, 82, 70), HYPOTHETICAL'),
P('Back walls blank','minor','visual',True,'panels, see above'),
P('Stone colour','minor','visual',True,'palette from the photo measurement'),
P('Marks ask for the middle of edges','major','experience',True,'marks: edges; "the middle of" only in the name of the column'),
P('Summary does not say what is left','major','experience',True,'one sentence in both languages'),
P('Arabic words','minor','experience',True,'changed as asked'),
P('Marks give a poor position','major','alignment',True,'minMetres 4. The second standing column cannot be used before its place is measured on site'),
P('Capital too wide and high','minor','alignment',True,'worn capital 0.80 m wide, top 3.70 m, read from the photo; whole capital in plaster INFERRED at 3.80 m'),
P('Walls tagged measured to 0.5 m where the photo shows only a line of stones','major','alignment',True,'found up to 0.15 m, 0.5 m only beside the niche'),
P('Paving of the court tagged measured although it is modern','major','alignment',True,'INFERRED'),
P('White feet of nine columns tagged measured','major','alignment',True,'only their marks on the paving are MEASURED now'),
P('A mark set beside the stone is not noticed; uncertainty at the origin','major','tracking',False,'ArScene.kt / Registration.kt: '+A),
P('Four passes, loose file','minor','performance',False,'write_glb, MonumentMesh: '+A)],
{'past':'-.1,1.7,13>0,2.2,-14','inside':'-9.6,1.7,6>-11,2.4,-4','detail':'0,1.7,-4>0,2,-14'},
{'historical':'16: plan and columns follow the published dimensions','alignment':'11.5: column exact; far marks low','tracking':'4.5: limits of the app remain','geometry':'12.5: closed','visual':'6','performance':'1.8: 87,000 triangles','experience':'2.5'},
['place of the second standing column','real colours of the wall paint (Machaerus III, chapter V, not free)','the photograph is from 2017; the niche was rebuilt in 2019'],
{'before_px':'capital 25 px too wide on each side and 20 px too high, shaft 4 px too wide','after_px':'column 1 to 3 px at foot, shaft and capital','after_m':'0.02 m','how measured':'outline of the column read on an enlarged photograph through the unchanged camera (24 points). simulation_match.py reports 0.18 m: apart from the column it finds only flat lines on the ground, which do not fix the height. The wall lines have no clear edge in the photo and cannot be checked'},
{'what differed':'the bare shaft is about 1.3 times brighter than the low walls in the photo; both had one colour','what was changed':'own colour for the drums, same hue (218,188,158); difference 10.5 -> 1.6'})
research(i,'''
- **Standing column, read on the photograph of 2017:** seven bare drums and a worn capital. Radius 0.318 m at the foot, 0.278 m at the neck, capital 0.80 m wide, top 3.70 m (about 0.02 m). The published 0.69 and 3.80 m include the plaster.
- **Walls.** In the photograph most of them are only a line of stones. They count as found up to 0.15 m, and up to 0.5 m beside the niche (one course, rebuilt in 2019).
- **Paving.** Most slabs seen today are modern. Only the row under the columns and the north-west side count as found.
- **Paint and plaster (Vörös, Herodian stone and stucco artworks, pp. 699-722).** More than 300 painted pieces and more than 500 mouldings, shown in colour in his book Machaerus III (2019, pp. 344-425; not free, not read). The restored flower decoration comes from the bath house. Panels and band in the model are examples.
- **Doric or Ionic:** the visitor text now says that an earlier team rebuilt the court with Ionic columns.
''')
texts(i,('The white columns return around the paved court, with their cedar beam and tiled walks.','تعود الأعمدة البيضاء حول الفناء المرصوف، ومعها عارضة خشب الأرز والممرات المسقوفة بالقرميد.'),
('The roofs, the upper walls, the doors and the painted band are guesses, so visitors can hide them.','الأسقف والجدران العليا والأبواب والشريط الملون افتراضية، لذلك يمكن إخفاؤها.'),('Columns',.7))
import json
p=S/f'{i}.json'; d=json.loads(p.read_text(encoding='utf8'))
d['check']='Camera fitted to the standing column (foot, sides, top), to 18 joints of the modern paving and to the distant Ionic column, whose place was given some play. Outline of the standing column now within 1 to 3 px. The modern paving and the Ionic column are not part of the model. The three other marks are outside the picture; the low walls have no clear edge in the photo.'
p.write_text(json.dumps(d,ensure_ascii=False,indent=1),encoding='utf8')
