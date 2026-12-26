from south_done import *
i='madaba-mount-nebo-basilica'
A='not my file'
fixed(i,[
P('North hall note contradicts the stage shown','major','history1',True,'note now says that the mosaic of 530/531 was already buried about a metre below'),
P('Aisle mosaics are an invented net','major','history1',True,'drawn after Bianchi 2021, fig. 14: vine and double key borders, four fields, panels between the columns; simplified, INFERRED. The note says so'),
P('Capitals are plain baskets tagged measured','major','history1',True,'Corinthian, INFERRED on all columns'),
P('Nave floor and side rooms have plain slabs labelled inferred','major','history1',True,'nave floor HYPOTHETICAL with the key band whose pieces were found; font and two round inscriptions in the baptistery, INFERRED, without readable text'),
P('Pulpit and painted letters not mentioned','minor','history1',True,'six-sided pulpit base at its place on the plan, body INFERRED; painted Syriac letters in the note'),
P('Sky shows through the clergy steps and the north hall','minor','history1',True,'closed; also under the apse floor and the side doors'),
P('Light lines between nave wall and aisle roof','major','geometry',True,'aisle roof runs .15 m into the wall'),
P('Shipped model out of date','minor','geometry',True,'rebuilt'),
P('Apse shows flat facets','minor','geometry',True,'more steps, shared church.py'),
P('No joints on some walls','minor','geometry',True,'joints come from the stone material'),
P('Marks repeat at the spacing of the columns','minor','alignment',True,'fourth mark is now the old column on the right of the apse, which occurs once'),
P('Stored point 13 m from the origin','minor','alignment',True,'31.767999, 35.725567 with source'),
P('Egeria reads as a Muslim pilgrim','major','experience',True,'changed'),
P('Summary does not say what is a proposal','major','experience',True,'changed in both languages'),
P('Nave is dull grey','major','visual',False,'indoor light of the app and gallery: '+A+'. Plaster and floor of the model are pale now'),
P('Continuous red dado','major','visual',True,'removed: only loose bits are reported, the note says so'),
P('Mosaics are an example pattern','major','visual',True,'see above'),
P('No glass mosaic in the apse','minor','visual',True,'plain gold half-dome, HYPOTHETICAL'),
P('Stone colour too yellow','minor','visual',True,'palette from the photo measurement'),
P('Apse, side walls and west wall tagged as found plaster','major','alignment',True,'the standing walls are bare stone in the photo: now stone, MEASURED, with a separate skin of plaster, INFERRED'),
P('Clergy steps tagged measured although the middle is gone','major','alignment',True,'INFERRED; only two broken ends stand'),
P('Four passes, loose file, demo canvas','minor','performance',False,A),
P('A mark set beside the stone is not noticed','major','tracking',False,'ArScene.kt / Registration.kt: '+A),
P('Anchors close together','minor','tracking',True,'two more anchors 14 m into the church')],
{'past':'0,1.7,-2>0,2.4,-30','inside':'-3,1.7,-25>3.5,1,-30','detail':'4,1.7,-12>5.6,1,-20'},
{'historical':'14: plan, floors and apse follow Bianchi; everything above the columns is a proposal','alignment':'13: columns land within 1-4 px','tracking':'5.5: one mark that occurs once','geometry':'12: closed','visual':'6.5: real mosaic layout; indoor light still grey','performance':'1.5: 102,000 triangles','experience':'2.5'},
['what the middle of the nave floor showed (the piece with a wild animal is only told)','height of the arches, walls and roof','exact width of the clergy steps: in the photo their ends stand about 0.5 m further out than ours','reported 37 m2 seen from behind are overlap strips of 2 mm at openings (shared solid()); nothing is visible'],
{'before_px':'column feet 5 to 22 px, tops about 6 px','after_px':'shafts 1 to 4 px, tops of the two nearest columns 12 and 8 px','after_m':'about 0.03 m, the two nearest tops 0.07 and 0.04 m; simulation_match.py reports 0.11 m, because the real capitals stand on steel holders and the modern benches and rails confuse its edges','how measured':'camera solved again from more than 20 points on columns 3 to 8 of both rows'},
{'what differed':'3.3 (photo 123,112,89, model 136,120,93). The real apse is dark because it lies in shade behind the lamps, not because its stone differs','what was changed':'standing walls are bare stone now, no longer white plaster'})
research(i,'''
- **Floors (Bianchi 2021, fig. 14, plan with mosaics).** Aisles: vine border, double Greek key, four fields (squares and rings, net, four-lobed figures, crosses in the restored west part), separate panels between the columns. Drawn simply; colours from visitor photographs.
- **Nave floor.** Pieces of a Greek key border by the altar and one piece with a wild animal among trees. The model shows the border and leaves the middle white, hypothetical.
- **Pulpit (Bianchi p. 39).** Six-sided base found on the south side in front of the screen; the body is inferred.
- **Painted Syriac letters (p. 61)** on plaster, perhaps from the walls between the columns: told, not drawn. The red band was removed.
- **Clergy steps (pp. 37-38).** Five rows, 1.27 m. Today two broken ends stand, so their run is inferred.
- **North hall (p. 36).** Filled up to the nave level by 597; its mosaic of 530/531 was then buried.
- **Standing walls** are bare stone; the plaster is a separate, inferred skin.
- **Camera** solved again on the columns 3 to 8. The west wall stands behind the camera and is not checked.
- **Position.** Origin 31.767999, 35.725567, good to about 4 m.
''')
texts(i,('The broken columns stand at full height again, between the mosaic floors of the side aisles.','تعود الأعمدة المكسورة إلى ارتفاعها الكامل بين الأرضيات الفسيفسائية في الجناحين.'),
('The arches, the upper walls, the roof and the gold in the apse are a proposal, so visitors can hide them.','الأقواس والجدران العليا والسقف واللون الذهبي في الحنية اقتراح، لذلك يمكن إخفاؤها.'),('Columns',1))
