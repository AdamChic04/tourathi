import json,pickle,numpy as np
from pathlib import Path
P=Path('C:/Users/ahmad/StudioProjects/tourathi'); ID='mafraq-umm-al-jimal-barracks'
def ed(p,*prs):
    s=(P/p).read_text(encoding='utf8')
    for a,b in prs:
        if b in s: continue
        assert s.count(a)==1,(p,a,s.count(a)); s=s.replace(a,b)
    (P/p).write_text(s,encoding='utf8',newline='\n')
use=[36,37,59,98,139,140,141,145,146,183,184,185,186,187,189]; meta={m['k']:m for m in json.load(open('meta.json',encoding='utf8'))}; use=sorted((meta[k] for k in use),key=lambda m:m['title']); by={}
for m in use: by.setdefault(m['author'],set()).add(m['lic'])
cred='; '.join(f"{a} ({', '.join(sorted(l))})" for a,l in sorted(by.items(),key=lambda q:q[0].lower())); clean=lambda s:s.replace('|','\\|').replace('\n',' ')
rows='\n'.join(f"| [{clean(m['title'][5:])}]({m['url']}) | {clean(m['author'])} | {m['lic']} |" for m in use)
(P/'docs/ar/BARRACKS_PHOTO_CREDITS.md').write_text(f'''# Photographs behind the Umm al-Jimal Barracks model

The ruins were measured on these {len(use)} Wikimedia Commons photographs, together with the plan Butler published in 1913. The app contains no pictures.

| Photograph | Author | Licence |
|---|---|---|
{rows}
''',encoding='utf8',newline='\n')
b=lambda en,ar:{'en':en,'ar':ar}
marks=[('tower-edge',-23.35,.8,0,b('the right-hand edge of the tall tower','الحافة اليمنى للبرج العالي')),('chapel-corner',-.25,.21,19.0,b('the right front corner of the chapel, the part that sticks out towards you','الزاوية الأمامية اليمنى للكنيسة، وهي الجزء البارز نحوك')),
 ('gate',14.19,.10,0,b('the middle of the small gate','منتصف البوابة الصغيرة')),('north-corner',27.75,-.13,0,b('the far-right end of the long wall','الطرف الأيمن للجدار الطويل'))]
part=lambda en,ar,nen,nar,**k:{**k,'name':b(en,ar),'note':b(nen,nar)}
box=('Boxes on the tower','صناديق البرج','Small stone boxes on brackets, one on each side, each carved with a cross and the name of an archangel: Gabriel, Raphael, Michael and Uriel. Only the brackets and some slabs are left.','صناديق حجرية صغيرة على حوامل، واحد في كل جانب، نُقش على كل منها صليب واسم أحد رؤساء الملائكة: جبرائيل ورافائيل وميخائيل وأورئيل. لم يبقَ منها إلا الحوامل وبعض الألواح.')
tower=('Corner tower','برج الزاوية','Six storeys, still standing about 13 to 14 metres high. The two pale bands are old plaster. Many archaeologists think the tower was added in the 5th or 6th century; Butler, who drew it in 1905, thought it was as old as the building.','ستة طوابق ما زالت قائمة بارتفاع نحو ١٣ إلى ١٤ مترًا. الشريطان الفاتحان من الجص القديم. يرى كثير من علماء الآثار أن البرج أُضيف في القرن الخامس أو السادس، بينما رأى بتلر الذي رسمه عام ١٩٠٥ أنه من عمر المبنى نفسه.')
wall=('Outer wall','الجدار الخارجي','Almost a metre thick, with narrow slits. It was about 8 metres high, some 3 metres above the roofs behind it. The pale plaster is based on traces; its colour and any painting are not known.','سماكته نحو متر وفيه فتحات ضيقة. بلغ ارتفاعه نحو ٨ أمتار، أي أعلى من الأسطح خلفه بنحو ٣ أمتار. يستند الجص الفاتح إلى آثار باقية، أما لونه ورسومه فغير معروفة.')
block=('High west block','المبنى الغربي المرتفع','Two high rooms, one above the other, built of finely cut stone. Parts of the front still stand about 11 metres high.','غرفتان عاليتان إحداهما فوق الأخرى، من حجارة منحوتة بعناية. ما زالت أجزاء من الواجهة قائمة بارتفاع نحو ١١ مترًا.')
E=dict(id=ID,placeId='mafraq-umm-al-jimal',governorate='Mafraq',name=b('The Barracks, Umm al-Jimal','الثكنة العسكرية، أم الجمال'),period=b('Late Roman, about AD 412; changed in the 5th–6th century','روماني متأخر، نحو ٤١٢م؛ عُدّل في القرنين الخامس والسادس'),
 summary=b('This fort of black basalt was built for soldiers around AD 412. Later it got its tall tower and a chapel, and it may have become a monastery. The tower still stands, but the roofs, upper floors and much of the walls are gone. This view shows it as it may have looked in the 6th century.','بُني هذا الحصن من البازلت الأسود للجنود نحو عام ٤١٢م. أُضيف إليه لاحقًا البرج العالي وكنيسة، وربما أصبح ديرًا. ما زال البرج قائمًا، لكن الأسقف والطوابق العليا وأجزاء كبيرة من الجدران اختفت. يبيّن هذا العرض كيف ربما بدا في القرن السادس.'),
 confidence='mixed',confidenceNote=b('Found or still standing at the site: the tower, the lower walls, parts of the high west block, the gate and the box above it, measured from visitors’ photographs together with a plan published in 1913. Inferred: the full height of the walls, the rooms around the yard with their doors and windows, the flat stone roofs, the stair and the plaster. Hypothetical: the low walls at the edges of the inner roofs and the top of the tower. The colours of the plaster are not known.','موجود أو ما زال قائمًا في الموقع: البرج والأجزاء السفلى من الجدران وأجزاء من المبنى الغربي المرتفع والبوابة والصندوق فوقها، وهي مقيسة من صور الزوار مع مخطط نُشر عام ١٩١٣. مستنتج: الارتفاع الكامل للجدران والغرف حول الساحة بأبوابها ونوافذها والأسقف الحجرية المستوية والدرج والجص. افتراضي: الجدران المنخفضة على حواف الأسطح الداخلية وأعلى البرج. ألوان الجص غير معروفة.'),
 latitude=32.324927,longitude=36.367874,coordinateSource='OpenStreetMap outline of the building, middle of the east wall',facadeBearing=113.4,alertRadius=100,
 viewing=dict(minMetres=25,maxMetres=65,hint=b('Stand on the open ground east of the building, 30 to 50 metres from the long wall with the small gate. The tall tower should be on your left. Keep away from the walls: many stones are loose.','قف في الأرض المفتوحة شرق المبنى، على بعد ٣٠ إلى ٥٠ مترًا من الجدار الطويل ذي البوابة الصغيرة، بحيث يكون البرج العالي إلى يسارك. ابتعد عن الجدران فكثير من حجارتها غير ثابت.')),
 tracking='guided_columns',calibration=dict(marks='edges',floorLandmark=2,landmarks=[dict(id=i,x=x,y=y,z=z,radius=0,name=n) for i,x,y,z,n in marks]),
 model=dict(version=1,format='glb',file='model.glb',evidenceLevels=True,metresPerUnit=1,origin='Middle of the east wall on its outer face, 10 cm below the sill of the gate; +X right as seen by the visitor, +Y up, +Z towards the visitor'),
 package=dict(location=f'assets/ar/{ID}'),
 parts=[
 part(*box,low=11.7,high=13.62,inner=20,back=.02,side=-1),
 part(*box,low=11.7,high=13.62,inner=27.77,side=-1),
 part(*tower,low=8.8,high=40,inner=20,side=-1),
 part(*tower,low=-1,high=40,inner=23.34,back=-4.41,side=-1),
 part('Box above the gate','الصندوق فوق البوابة','A stone box on brackets that still hangs high above the gate. From here, defenders could watch or drop things on attackers.','صندوق حجري على حوامل ما زال معلقًا عاليًا فوق البوابة. كان يمكن للمدافعين المراقبة منه أو إلقاء أشياء على المهاجمين.',low=5.1,high=7.0,inner=13.6,outer=14.7,back=.01,side=1),
 part('Gate','البوابة','Less than a metre wide and about a metre and a half high. Butler thought it replaced a larger gate in the same place, and that it had a stone door.','عرضها أقل من متر وارتفاعها نحو متر ونصف. رأى بتلر أنها حلت محل بوابة أكبر في الموضع نفسه وأن بابها كان من الحجر.',low=-1,high=2.05,inner=13.4,outer=15,back=-.5,side=1),
 part('Chapel','الكنيسة','Added outside the wall. Butler’s plan shows three bays, a flat stone roof and small high windows.','أُضيفت خارج الجدار. يبيّن مخطط بتلر ثلاثة أقسام وسقفًا حجريًا مستويًا ونوافذ صغيرة عالية.',low=-1,high=6.2,outer=13.4,back=.02,side=-1),
 part('Upper floor','الطابق العلوي','A second storey beside the tower. Two of its windows can still be seen in the outer wall.','طابق ثانٍ بجانب البرج. ما زالت نافذتان من نوافذه ظاهرتين في الجدار الخارجي.',low=5.06,high=8.8,inner=12.3,outer=23.4,back=-9.4,side=-1),
 part('Balcony','الشرفة','Long basalt slabs on brackets led along the front of the upper room. Many are still in place.','امتدت ألواح بازلتية طويلة على حوامل أمام الغرفة العليا، وما زال كثير منها في مكانه.',low=3.7,high=4.2,outer=5.8,back=-24.1,front=-22.9),
 part(*block,low=-1,high=11.5,outer=6.0,front=-22.9,side=1),
 part(*block,low=8.4,high=11.5,outer=.7,front=-22.9),
 part('Stair','الدرج','Steps set into the wall led up towards the roofs.','صعدت درجات مثبتة في الجدار نحو الأسطح.',low=-1,high=5.2,outer=6.4,back=-24.87,front=-24.0,side=-1),
 part(*wall,low=-1,high=8.8,back=-.92),
 part(*wall,low=-1,high=8.8,inner=26.8),
 part(*wall,low=-1,high=8.8,front=-32.55),
 part('Rooms around the yard','الغرف حول الساحة','Rows of rooms opened onto the yard. The plan is known. Their heights follow the ledge on the tower, and their roofs were long slabs of basalt.','انفتحت صفوف من الغرف على الساحة. المخطط معروف، أما ارتفاعها فيتبع الحافة الباقية على البرج، وكانت أسقفها من ألواح بازلتية طويلة.',low=.02,high=8.8),
 part('Yard','الساحة','An open yard filled the middle of the building.','شغلت ساحة مكشوفة وسط المبنى.',low=-1,high=.03)],
 timeline=[dict(date=b('About AD 412','نحو ٤١٢م'),text=b('The fort is built for Roman soldiers.','بُني الحصن للجنود الرومان.')),
 dict(date=b('5th–6th century','القرنان الخامس والسادس'),text=b('The building is changed. The tower and chapel are probably added now, and it may have become a monastery.','عُدّل المبنى، ومن المرجح أن البرج والكنيسة أُضيفا آنذاك، وربما أصبح ديرًا.')),
 dict(date=b('20th century','القرن العشرون'),text=b('The ruins are reused by Druze settlers and by the French army.','أعاد مستوطنون دروز والجيش الفرنسي استخدام الأطلال.')),
 dict(date=b('2024','٢٠٢٤'),text=b('Umm al-Jimal becomes a UNESCO World Heritage Site.','أُدرجت أم الجمال في قائمة التراث العالمي لليونسكو.'))],
 sources=[dict(title='H. C. Butler, Ancient Architecture in Syria, Section A, Part 3: Umm idj-Djimâl (1913), pages 166–171: plan, sections and description',url='https://ummeljimal.org/doc/Butler%201913a%20Ancient%20Architecture.pdf'),
 dict(title='B. de Vries, Umm el-Jimal tour guide (1990): dates and later changes',url='https://ummeljimal.org/doc/de%20Vries%201990%20UJ%20Tour%20Guide.pdf'),
 dict(title='B. de Vries, The Umm el-Jimal Project 1981–1992',url='https://ummeljimal.org/doc/de%20Vries%201992%20Umm%20el-Jimal%20Project%201981-1992.pdf'),
 dict(title='Site information board at the Barracks (photograph by Mohammad hajeer, CC BY-SA 4.0): dates and later use',url=meta[184]['url']),
 dict(title='UNESCO World Heritage documents for Umm al-Jimal',url='https://whc.unesco.org/document/208509'),
 dict(title=f'Measured from Wikimedia Commons photographs by {cred}',url='https://commons.wikimedia.org/wiki/Category:Umm_el-Jimal')],published=True)
j=lambda v:json.dumps(v,ensure_ascii=False)
lines=['    {']
for k,v in E.items():
    c=',' if k!='published' else ''
    if k in('parts','timeline','sources'): lines+=[f'      "{k}": [']+[f'        {j(x)}'+(',' if i<len(v)-1 else '') for i,x in enumerate(v)]+[f'      ]{c}']
    else: lines.append(f'      "{k}": {j(v)}{c}')
lines.append('    }'); p=P/'assets/ar/catalog.json'; s=p.read_text(encoding='utf8'); tail='\n  ]\n}'
if ID in s: s=s[:s.index(',\n    {\n      "id": "'+ID)]+tail+'\n'
i=s.rindex(tail); s=s[:i]+',\n'+'\n'.join(lines)+s[i:]; d=json.loads(s); print([e['id'] for e in d['experiences']]); p.write_text(s,encoding='utf8',newline='\n')
ed('pubspec.yaml',('    - assets/ar/petra-qasr-al-bint/\n',f'    - assets/ar/petra-qasr-al-bint/\n    - assets/ar/{ID}/\n'))
ed('test/ar_test.dart',('expect(sites, hasLength(5));','expect(sites, hasLength(6));'),("  testWidgets('alerts stay off until the visitor agrees'","""  testWidgets('Umm Al Jimal offers the Barracks', (tester) async {
    final site = ArCatalog.forPlace('mafraq-umm-al-jimal').single;
    expect(site.id, 'mafraq-umm-al-jimal-barracks');
    expect(ArCatalog.near(const LatLng(32.32478, 36.36832), ArCatalog.items)?.id, site.id);
    ArLauncher.locate = () async => const LatLng(32.32478, 36.36832);
    await pump(tester, ArHubScreen(siteId: site.id));
    await tester.tap(find.byKey(Key('ar_open_${site.id}')));
    await tester.pumpAndSettle();
    final open = calls.singleWhere((c) => c.method == 'openMonument');
    expect(open.arguments['files'], 'assets/ar/${site.id}');
  }, variant: onAndroid);

  testWidgets('alerts stay off until the visitor agrees'"""))
T='android/app/src/test/kotlin/com/tourathi/tourathi/ar/'
ed(T+'ModelTest.kt',('"amman-temple-of-hercules", "petra-qasr-al-bint")','"amman-temple-of-hercules", "petra-qasr-al-bint", "mafraq-umm-al-jimal-barracks")'),
 ('''    @Test fun `every part of the fountain has a description`''','''    @Test fun `the Barracks marks lie on real stone and one-sided parts stay on their side`() {
        val m = Monument(monument("mafraq-umm-al-jimal-barracks"), false)
        assertTrue(m.marksEdges)
        val lod = Glb.parse(File(assets, "${m.id}/${m.modelFile}").readBytes()).lods[0]
        val p = lod.position; val c = lod.color!!
        val real = (0 until lod.vertexCount).filter { (c.data.get(it * c.stride + 3).toInt() and 255) == 255 }
            .map { i -> FloatArray(3) { a -> p.data.getFloat(i * p.stride + a * 4) } }
        fun right(low: Float, high: Float, from: Double, to: Double, z: Double) =
            real.filter { it[1] in low..high && it[0] > from && it[0] < to && abs(it[2] - z) < .02 }.maxOf { it[0] }.toDouble()
        val (tower, chapel, gate, north) = m.landmarks
        assertEquals(right(5.1f, 7.4f, -29.0, -23.0, 0.0), tower.x, .02)
        assertEquals(right(.9f, 4f, -5.0, .5, 19.0), chapel.x, .02); assertEquals(19.0, chapel.z, 0.0)
        assertEquals(right(0f, 6f, 20.0, 29.0, 0.0), north.x, .02)
        val opening = real.filter { abs(it[0] - gate.x) < 1.0 && it[1] > .05f && it[1] < 1.58f && abs(it[2] + .30) < .01 }
        assertEquals(gate.x, (opening.maxOf { it[0] } + opening.minOf { it[0] }) / 2.0, .02)
        assertEquals(.93, (opening.maxOf { it[0] } - opening.minOf { it[0] }).toDouble(), .02)
        val picker = Picker(Glb.parse(File(assets, "${m.id}/${m.modelFile}").readBytes()).lods.last())
        fun at(x: Float, y: Float, z: Float, to: FloatArray): String? {
            val d = FloatArray(3) { to[it] - floatArrayOf(x, y, z)[it] }; val n = sqrt(d[0] * d[0] + d[1] * d[1] + d[2] * d[2])
            val hit = picker.pick(floatArrayOf(x, y, z), FloatArray(3) { d[it] / n }, .2f) ?: return null
            return m.parts.firstOrNull { it.holds(hit) }?.name
        }
        val eye = floatArrayOf(6f, 1.6f, 45f)
        fun seen(vararg to: Float) = at(eye[0], eye[1], eye[2], to)
        assertEquals("Corner tower", seen(-25.5f, 7f, 0f))
        assertEquals("Boxes on the tower", seen(-25.5f, 12.6f, .6f))
        assertEquals("Outer wall", seen(25.5f, 7f, 0f))
        assertEquals("Gate", seen(14.2f, 1f, -.2f))
        assertEquals("Box above the gate", seen(14.1f, 6.2f, .75f))
        assertEquals("Chapel", seen(-6f, 3f, 19f))
        assertEquals("Outer wall", at(-14.2f, 1.6f, 12f, floatArrayOf(-14.2f, 1.5f, 0f)))
        assertEquals("High west block", seen(2f, 10.5f, -24f))
        assertEquals("Balcony", at(2f, 2f, -12f, floatArrayOf(2f, 4.05f, -23f)))
        assertEquals("Rooms around the yard", at(0f, 1.6f, -16f, floatArrayOf(22f, 3f, -16f)))
        assertEquals("Upper floor", at(-16f, 7f, 20f, floatArrayOf(-16f, 7f, 0f)))
        assertEquals("Yard", at(0f, 12f, -14f, floatArrayOf(1f, 0f, -14f)))
    }

    @Test fun `every part of the fountain has a description`'''))
ed(T+'RegistrationTest.kt',('''    @Test fun `exact sightings recover the placement''','''    /** At the Barracks the visitor marks wall corners and the gate, spread over 51 m and not in one line. */
    @Test fun `marking works at the Barracks`() {
        val marks = listOf(Landmark("tower", -23.35, .8, 0.0), Landmark("chapel", -.25, .65, 19.0), Landmark("gate", 14.19, .1, 0.0), Landmark("north", 27.75, -.13, 0.0))
        val truth = Placement(1.1, -4.0, .8, 3.0)
        for (distance in listOf(30.0, 45.0, 60.0)) for (side in listOf(5.0, 20.0)) {
            for (spots in listOf(listOf(side to distance), listOf(side to distance, side - 8 to distance))) {
                val runs = (0L until 80).mapNotNull { Registration.solve(marks, sight(truth, spots, .2, 900 + it, 1.6, marks, 2)) }
                val off = runs.map { r -> marks.maxOf { hypot(r.placement.worldX(it.x, it.z) - truth.worldX(it.x, it.z), r.placement.worldZ(it.x, it.z) - truth.worldZ(it.x, it.z)) } }.sorted()
                val rise = runs.map { r -> abs(r.placement.y - truth.y) }.sorted()
                println("BARRACKS %2.0f m, %2.0f m to the right, %d spot(s): median %.2f m, 90%% %.2f m, height 90%% %.2f m, shown %d of 80, good %d".format(distance, side, spots.size,
                    off[off.size / 2], off[off.size * 9 / 10], rise[rise.size * 9 / 10], runs.count { it.fit != Fit.POOR }, runs.count { it.fit == Fit.GOOD }))
                assertEquals(80, runs.size)
                if (spots.size == 2 && distance <= 45) assertTrue(runs.count { it.fit != Fit.POOR } >= 72)
            }
        }
    }

    @Test fun `exact sightings recover the placement'''))
