import json,pickle,base64,numpy as np,urllib.parse
from pathlib import Path
P=Path('C:/Users/ahmad/StudioProjects/tourathi'); ID='amman-temple-of-hercules'
def ed(p,*prs):
    s=(P/p).read_text(encoding='utf8')
    for a,b in prs:
        if b in s: continue
        assert s.count(a)==1,(p,a,s.count(a)); s=s.replace(a,b)
    (P/p).write_text(s,encoding='utf8',newline='\n')
refs=pickle.load(open('refs.pkl','rb'))
(P/f'assets/ar/{ID}/landmarks.json').write_text(json.dumps({'references':[{'xyz':np.round(X.astype(float),2).tolist(),'descriptors':base64.b64encode(D.astype(np.uint8).tobytes()).decode()} for X,D in refs]},separators=(',',':')),encoding='utf8')
L=pickle.load(open('lift.pkl','rb')); meta={m['k']:m for m in json.load(open('meta.json',encoding='utf8'))}; use=sorted((meta[k] for k in L),key=lambda m:m['title']); by={}
for m in use: by.setdefault(m['author'],set()).add(m['lic'])
cred='; '.join(f"{a} ({', '.join(sorted(l))})" for a,l in sorted(by.items(),key=lambda q:q[0].lower())); clean=lambda s:s.replace('|','\\|').replace('\n',' ')
rows='\n'.join(f"| [{clean(m['title'][5:])}]({m['url']}) | {clean(m['author'])} | {m['lic']} |" for m in use)
(P/'docs/ar/HERCULES_PHOTO_CREDITS.md').write_text(f'''# Photographs behind the Temple of Hercules model and recognition

The phone recognises the temple from points learned from these {len(use)} Wikimedia Commons photographs. 59 of them were also used to measure the ruins. The app contains only point positions and numeric descriptions, not the pictures.

| Photograph | Author | Licence |
|---|---|---|
{rows}
''',encoding='utf8',newline='\n')
b=lambda en,ar:{'en':en,'ar':ar}
marks=[('south-corner',-7.32,b('the far-left column, broken halfway up','العمود الأول من اليسار، المكسور عند منتصفه')),('second',-2.61,b('the second column from the left, the shortest','العمود الثاني من اليسار، وهو الأقصر')),
 ('third',2.61,b('the third column, a tall one under the stone beam','العمود الثالث، وهو عمود طويل تحت العارضة الحجرية')),('fourth',7.32,b('the far-right column, the other tall one under the beam','العمود الأخير إلى اليمين، وهو العمود الطويل الآخر تحت العارضة'))]
part=lambda en,ar,nen,nar,**k:{**k,'name':b(en,ar),'note':b(nen,nar)}
E=dict(id=ID,placeId='amman-citadel',governorate='Amman',name=b('Temple of Hercules, Amman Citadel','معبد هرقل، جبل القلعة'),period=b('Roman, AD 161–166','روماني، ١٦١–١٦٦م'),
 summary=b('This was the great Roman temple of ancient Philadelphia, today’s Amman. A few columns and one stone beam still stand. This view adds the missing columns, the walls, the gable and the roof, where the published plan and measurements from photos put them. This has not been checked at the site.','كان هذا المعبد الروماني الكبير في فيلادلفيا، عمّان اليوم. ما زالت بضعة أعمدة وعارضة حجرية واحدة قائمة. يضيف هذا العرض الأعمدة المفقودة والجدران والجملون والسقف حيث يضعها المخطط المنشور والقياسات من الصور، ولم يُتحقق من ذلك في الموقع.'),
 confidence='mixed',confidenceNote=b('Found at the site: the standing columns, the beam, the wall ends and the platform outline, measured from visitors’ photographs and matched to published sizes. Inferred from the restoration project’s drawings: the lost columns at both ends of the front, the walls, the upper beam and the steps. Hypothetical: the gable, the roof, the ceiling and the door. No statue or paint is shown, because neither is known well enough.','موجود في الموقع: الأعمدة القائمة والعارضة وأطراف الجدران وحدود المنصة، وهي مقيسة من صور الزوار ومطابقة للقياسات المنشورة. مستنتج من رسوم مشروع الترميم: الأعمدة المفقودة عند طرفي الواجهة والجدران والإفريز والدرج. افتراضي: الجملون والسقف وسقف الرواق والباب. لا نعرض تمثالًا ولا ألوانًا لأن المعروف عنها غير كافٍ.'),
 latitude=31.953787,longitude=35.935051,coordinateSource='OpenStreetMap way 245144085, middle of the front row of columns',facadeBearing=75.4,alertRadius=150,
 viewing=dict(minMetres=12,maxMetres=60,hint=b('Stand on the open ground east of the temple, 15 to 25 metres back. From the right side, the two tall columns joined by a beam are on your right. Keep off the loose stones.','قف في الساحة المفتوحة شرق المعبد على بعد ١٥ إلى ٢٥ مترًا. تكون في الجهة الصحيحة إذا كان العمودان الطويلان المتصلان بعارضة إلى يمينك. ابتعد عن الحجارة غير الثابتة.')),
 tracking='guided_columns',calibration=dict(landmarksFile='landmarks.json',floorLandmark=3,anchors=[[-7.32,0,0],[-2.61,0,0],[2.61,0,0],[7.32,0,0],[7.32,0,-9.75]],landmarks=[dict(id=i,x=x,y=0,z=0,radius=1.25,name=n) for i,x,n in marks]),
 model=dict(version=1,format='glb',file='model.glb',evidenceLevels=True,metresPerUnit=1,origin='Middle of the front row of columns, on the platform floor; +X right as seen by the visitor, +Y up, +Z towards the visitor'),
 package=dict(location=f'assets/ar/{ID}'),
 parts=[
 part('Front steps','الدرج الأمامي','Wide steps led up between two side walls. Their exact number and slope are worked out from the plan.','كان درج عريض يصعد بين جدارين جانبيين. عدد الدرجات وميلها محسوبان من المخطط.',low=-6,high=.02,outer=8.72,back=1.27),
 part('Platform','المنصة','The temple stood on a platform of about 43 by 27 metres. Parts of its walls and carved edge survive, and one corner was rebuilt.','قام المعبد على منصة مساحتها نحو ٤٣ × ٢٧ مترًا. بقيت أجزاء من جدرانها وحافتها المنحوتة، وأعيد بناء إحدى زواياها.',low=-6,high=.02),
 part('Porch columns','أعمدة الرواق','Columns about 13 metres tall, each a stack of drums weighing up to 11 tonnes. Six stood across the front. Four still have remains, and two were raised again with their beam in 1993.','أعمدة بارتفاع نحو ١٣ مترًا، وكل منها مركّب من أسطوانات يصل وزن الواحدة إلى ١١ طنًا. كانت ستة منها تصطف في الواجهة، بقيت آثار أربعة، وأعيد رفع اثنين مع عارضتهما عام ١٩٩٣.',low=.02,high=13.37,back=-8.3),
 part('Inscribed beam','العارضة المنقوشة','One real block of this beam is back on its columns. Its inscription named the emperors Marcus Aurelius and Lucius Verus and the governor Geminius Marcianus.','عادت كتلة أصلية من هذه العارضة إلى مكانها فوق الأعمدة. ذكر نقشها الإمبراطورين ماركوس أوريليوس ولوكيوس فيروس والوالي جيمينيوس مارقيانوس.',low=13.37,high=14.385,back=-10.5),
 part('Upper beam and cornice','الإفريز والكورنيش','A few blocks were found on the ground. The full height comes from the excavators’ drawing; the porch ceiling behind it is a guess.','عُثر على بضع كتل منه على الأرض. الارتفاع الكامل مأخوذ من رسم المنقبين، أما سقف الرواق خلفه فتخميني.',low=14.385,high=16.72,back=-10.5),
 part('Gable','الجملون','A triangular gable closed the front. Its slope follows a 1991 drawing and is not proven.','كان جملون مثلث يغلق الواجهة. ميله مأخوذ من رسم يعود إلى عام ١٩٩١ وليس مؤكدًا.',low=16.7,high=40,back=-.75),
 part('Side columns and wall ends','الأعمدة الجانبية وأطراف الجدران','The walls of the room ended in half-columns. The lower part of one still stands behind the tall columns.','كانت جدران الحجرة تنتهي بأنصاف أعمدة، وما زال الجزء السفلي من أحدها قائمًا خلف العمودين الطويلين.',low=.02,high=13.37,back=-11.05,inner=5.9),
 part('Inner room','الحجرة الداخلية','The closed room held the god’s statue. Pieces of a colossal marble hand and an elbow were found nearby. The length and height of the walls are estimates, and the door is a guess.','ضمت الحجرة المغلقة تمثال المعبود. عُثر بالقرب منها على أجزاء من يد ومرفق رخاميين ضخمين. طول الجدران وارتفاعها تقديريان، والباب تخميني.',low=.02,high=19.1,outer=8.7,front=-9.0),
 part('Roof','السقف','A tiled roof is likely, but no plan of it survives. This is one possible shape.','من المرجح أن السقف كان من القرميد، لكن لم يبقَ مخطط له. هذا شكل محتمل.',low=.02,high=40)],
 timeline=[dict(date=b('AD 161–166','١٦١–١٦٦م'),text=b('The temple is dedicated under Marcus Aurelius and Lucius Verus.','افتُتح المعبد في عهد ماركوس أوريليوس ولوكيوس فيروس.')),
 dict(date=b('About AD 747–749','نحو ٧٤٧–٧٤٩م'),text=b('Much of the stone had already been carried away when an earthquake threw down the last front columns.','كان كثير من حجارته قد نُقل حين أسقط زلزال آخر الأعمدة الأمامية.')),
 dict(date=b('1990–1993','١٩٩٠–١٩٩٣م'),text=b('Jordanian and American teams excavate the temple and raise columns and one beam again.','نقّبت فرق أردنية وأمريكية في المعبد وأعادت رفع أعمدة وعارضة واحدة.')),
 dict(date=b('Today','اليوم'),text=b('Seven columns or parts of columns stand on the platform. Its link with Hercules is likely but still debated.','تقف على المنصة سبعة أعمدة أو أجزاء منها. صلته بهرقل مرجحة لكنها ما زالت موضع نقاش.'))],
 sources=[dict(title='ACOR 2015: Amman’s Great Roman Temple, with C. Kanellopoulos’s reconstruction',url='https://acorjordan.org/2015/04/16/amman-great-roman-temple/'),
 dict(title='ACOR Newsletter 5, 1991: K. W. Russell’s façade drawing and C. Kanellopoulos’s plan',url='https://www.acorjordan.org/wp-content/uploads/2017/10/ACOR-Newsletter-No.-5.pdf'),
 dict(title='H. C. Butler 1907, Ammonitis (Princeton expedition to Syria II A 1), pages 38–41: measured details',url='https://archive.org/details/in.gov.ignca.17013'),
 dict(title=f'Measured and recognised from Wikimedia Commons photographs by {cred}',url='https://commons.wikimedia.org/wiki/Category:Temple_of_Hercules_(Amman)')],published=True)
j=lambda v:json.dumps(v,ensure_ascii=False)
lines=['    {']
for k,v in E.items():
    c=',' if k!='published' else ''
    if k in('parts','timeline','sources'): lines+=[f'      "{k}": [']+[f'        {j(x)}'+(',' if i<len(v)-1 else '') for i,x in enumerate(v)]+[f'      ]{c}']
    else: lines.append(f'      "{k}": {j(v)}{c}')
lines.append('    }'); p=P/'assets/ar/catalog.json'; s=p.read_text(encoding='utf8'); tail='\n  ]\n}'
if ID in s: s=s[:s.index(',\n    {\n      "id": "'+ID)]+tail+'\n'
i=s.rindex(tail); s=s[:i]+',\n'+'\n'.join(lines)+s[i:]; d=json.loads(s); print([e['id'] for e in d['experiences']]); p.write_text(s,encoding='utf8',newline='\n')
ed('pubspec.yaml',('    - assets/ar/jerash-nymphaeum/\n',f'    - assets/ar/jerash-nymphaeum/\n    - assets/ar/{ID}/\n'))
ed('test/ar_test.dart',('expect(sites, hasLength(3));','expect(sites, hasLength(4));'),("  testWidgets('alerts stay off until the visitor agrees'","""  testWidgets('Amman Citadel offers the Temple of Hercules', (tester) async {
    expect(ArCatalog.forPlace('amman-citadel').single.id, 'amman-temple-of-hercules');
    ArLauncher.locate = () async => const LatLng(31.9539, 35.9353);
    await pump(tester, const ArHubScreen(siteId: 'amman-temple-of-hercules'));
    await tester.tap(find.byKey(const Key('ar_open_amman-temple-of-hercules')));
    await tester.pumpAndSettle();
    final open = calls.singleWhere((c) => c.method == 'openMonument');
    expect(open.arguments['files'], 'assets/ar/amman-temple-of-hercules');
  }, variant: onAndroid);

  testWidgets('alerts stay off until the visitor agrees'"""))
T='android/app/src/test/kotlin/com/tourathi/tourathi/ar/'
ed(T+'ModelTest.kt',('listOf("jerash-nymphaeum", "petra-great-temple")','listOf("jerash-nymphaeum", "petra-great-temple", "amman-temple-of-hercules")'),
 ('''    @Test fun `every part of the fountain has a description`''','''    @Test fun `Amman temple stands on the marks and shows real stone where it stands`() {
        val m = Monument(monument("amman-temple-of-hercules"), false)
        val lod = Glb.parse(File(assets, "${m.id}/${m.modelFile}").readBytes()).lods[0]
        val p = lod.position; val c = lod.color!!
        val heights = listOf(7.65, 5.1, 13.38, 13.38)     // what is upright today
        m.landmarks.forEachIndexed { k, mark ->
            val shaft = (0 until lod.vertexCount).filter { (c.data.get(it * c.stride + 3).toInt() and 255) == 255 }
                .map { i -> FloatArray(3) { a -> p.data.getFloat(i * p.stride + a * 4) } }
                .filter { it[1] > 1.5f && it[1] < 13.39f && abs(it[0] - mark.x) < 1.2 && abs(it[2] - mark.z) < 1.2 }
            assertEquals(mark.x, (shaft.maxOf { it[0] } + shaft.minOf { it[0] }) / 2.0, 0.03)
            assertEquals(mark.z, (shaft.maxOf { it[2] } + shaft.minOf { it[2] }) / 2.0, 0.03)
            assertEquals(heights[k], shaft.maxOf { it[1] }.toDouble(), 0.05)
        }
        val picker = Picker(Glb.parse(File(assets, "${m.id}/${m.modelFile}").readBytes()).lods.last())
        fun at(x: Float, y: Float, z: Float, to: FloatArray): String? {
            val d = FloatArray(3) { to[it] - floatArrayOf(x, y, z)[it] }; val n = sqrt(d[0] * d[0] + d[1] * d[1] + d[2] * d[2])
            val hit = picker.pick(floatArrayOf(x, y, z), FloatArray(3) { d[it] / n }, .2f) ?: return null
            return m.parts.firstOrNull { it.holds(hit) }?.name
        }
        assertEquals("Porch columns", at(2.61f, -2.4f, 28f, floatArrayOf(2.61f, 6f, 0f)))
        assertEquals("Inscribed beam", at(5f, -2.4f, 28f, floatArrayOf(5f, 13.9f, .7f)))
        assertEquals("Gable", at(0f, -2.4f, 32f, floatArrayOf(0f, 18.5f, .5f)))
        assertEquals("Front steps", at(0f, -2.4f, 28f, floatArrayOf(0f, -2.4f, 5f)))
        assertEquals("Inner room", at(0f, 1f, 6f, floatArrayOf(.8f, 3f, -13f)))
        assertEquals("Inner room", at(40f, 2f, -20f, floatArrayOf(8f, 6f, -22f)))
        assertEquals("Roof", at(30f, 30f, -20f, floatArrayOf(3f, 20.5f, -22f)))
    }

    @Test fun `every part of the fountain has a description`'''))
ed(T+'TrackingTest.kt',('''        val file = java.io.File("../../assets/ar/petra-treasury/landmarks.json").readBytes()''','''        val temple = LandmarkView.read(java.io.File("../../assets/ar/amman-temple-of-hercules/landmarks.json").readBytes(), false) { java.util.Base64.getDecoder().decode(it) }
        assertTrue(temple.size >= 5 && temple.sumOf { it.points.size } > 15000)
        for (v in temple) assertTrue("around the temple", v.points.all { abs(it.x) <= 16.1 && it.y > -4.7 && it.y < 16.1 && it.z > -45.1 && it.z < 22.1 })
        val file = java.io.File("../../assets/ar/petra-treasury/landmarks.json").readBytes()'''))
ed(T+'RegistrationTest.kt',('''    @Test fun `exact sightings recover the placement''','''    /** The four front columns of the Temple of Hercules stand above the visitor's eye. */
    @Test fun `marking works at the Amman temple`() {
        val amman = listOf(-7.32, -2.61, 2.61, 7.32).mapIndexed { i, x -> Landmark("column-$i", x, 0.0, 0.0, 1.25) }
        val truth = Placement(-.7, 3.0, 2.4, -9.0)
        for (distance in listOf(18.0, 25.0, 35.0)) for (angle in listOf(0, 35)) {
            fun spot(shift: Double): Pair<Double, Double> {
                val a = Math.toRadians(angle.toDouble())
                return Pair(distance * Math.sin(a) + shift * Math.cos(a), distance * Math.cos(a) - shift * Math.sin(a))
            }
            for (spots in listOf(listOf(spot(0.0)), listOf(spot(0.0), spot(-8.0)))) {
                val runs = (0L until 80).mapNotNull { Registration.solve(amman, sight(truth, spots, .2, 400 + it, -2.5, amman, 3)) }
                val off = runs.map { r -> amman.maxOf { hypot(r.placement.worldX(it.x, it.z) - truth.worldX(it.x, it.z), r.placement.worldZ(it.x, it.z) - truth.worldZ(it.x, it.z)) } }.sorted()
                println("AMMAN %2.0f m %2d deg %d spot(s): median %.2f m, 90%% %.2f m, shown %d of 80, good %d".format(distance, angle, spots.size,
                    off[off.size / 2], off[off.size * 9 / 10], runs.count { it.fit != Fit.POOR }, runs.count { it.fit == Fit.GOOD }))
                assertEquals(80, runs.size)
                if (spots.size == 2 && distance <= 25) assertTrue(runs.count { it.fit != Fit.POOR } >= 72)
            }
        }
    }

    @Test fun `exact sightings recover the placement'''),
 ('sd: Double, seed: Long, eye: Double = -0.1): List<Sighting> {','sd: Double, seed: Long, eye: Double = -0.1,\n                      columns: List<Landmark> = this.columns, foot: Int = 1): List<Sighting> {'),('+ ray(s, 1, true) }','+ ray(s, foot, true) }'))
