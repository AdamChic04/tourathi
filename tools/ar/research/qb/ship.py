import json,pickle,base64,numpy as np
from pathlib import Path
P=Path('C:/Users/ahmad/StudioProjects/tourathi'); ID='petra-qasr-al-bint'
def ed(p,*prs):
    s=(P/p).read_text(encoding='utf8')
    for a,b in prs:
        if b in s: continue
        assert s.count(a)==1,(p,a,s.count(a)); s=s.replace(a,b)
    (P/p).write_text(s,encoding='utf8',newline='\n')
refs=pickle.load(open('refs.pkl','rb'))
(P/f'assets/ar/{ID}/landmarks.json').write_text(json.dumps({'references':[{'xyz':np.round(X.astype(float),2).tolist(),'descriptors':base64.b64encode(D.astype(np.uint8).tobytes()).decode()} for X,D in refs]},separators=(',',':')),encoding='utf8')
L=pickle.load(open('allcams.pkl','rb')); meta={m['k']:m for m in json.load(open('meta.json',encoding='utf8'))}; use=sorted((meta[k] for k in L),key=lambda m:m['title']); by={}
for m in use: by.setdefault(m['author'],set()).add(m['lic'])
cred='; '.join(f"{a} ({', '.join(sorted(l))})" for a,l in sorted(by.items(),key=lambda q:q[0].lower())); clean=lambda s:s.replace('|','\\|').replace('\n',' ')
rows='\n'.join(f"| [{clean(m['title'][5:])}]({m['url']}) | {clean(m['author'])} | {m['lic']} |" for m in use)
(P/'docs/ar/QASR_AL_BINT_PHOTO_CREDITS.md').write_text(f'''# Photographs behind the Qasr al-Bint model and recognition

The ruins were measured on these {len(use)} Wikimedia Commons photographs, and the phone recognises the temple from points learned from them. The app contains only point positions and numeric descriptions, not the pictures.

| Photograph | Author | Licence |
|---|---|---|
{rows}
''',encoding='utf8',newline='\n')
b=lambda en,ar:{'en':en,'ar':ar}
marks=[('east-outer',-8.57,b('the far-left column stump','جذع العمود الأول من اليسار')),('east-inner',-3.55,b('the second stump from the left','الجذع الثاني من اليسار')),
 ('west-inner',3.20,b('the third stump, the shortest','الجذع الثالث، وهو الأقصر')),('west-outer',8.25,b('the far-right stump, the tallest','الجذع الأخير إلى اليمين، وهو الأطول'))]
part=lambda en,ar,nen,nar,**k:{**k,'name':b(en,ar),'note':b(nen,nar)}
E=dict(id=ID,placeId='maan-petra',governorate="Ma'an",name=b('Qasr al-Bint, Petra','قصر البنت، البتراء'),period=b('Nabataean, about 25 BC to AD 25','نبطي، نحو ٢٥ ق.م إلى ٢٥م'),
 summary=b('Qasr al-Bint was one of the most important temples of Petra. Its walls still stand almost to their full height, but the four giant columns of the porch, the gable and the roof are gone. This view puts them back on their real places.','كان قصر البنت من أهم معابد البتراء. ما زالت جدرانه قائمة إلى ارتفاعها الكامل تقريبًا، لكن أعمدة الرواق الأربعة الضخمة والجملون والسقف اختفت. يعيدها هذا العرض إلى مواضعها الحقيقية.'),
 confidence='mixed',confidenceNote=b('Found or still standing at the site: the walls, the corner piers, the four column stumps, the arch over the door, parts of the frieze and cornice, and the core of the stairs, measured from visitors’ photographs and scaled by the published width. Inferred: the upper columns and capitals, the rest of the frieze and the small columns of the side walks. Hypothetical: the gable, the roof, the door and the roofs of the side walks. The painted and moulded plaster is only partly known, so the walls are shown plain.','موجود أو ما زال قائمًا في الموقع: الجدران ودعامات الزوايا وجذوع الأعمدة الأربعة والقوس فوق الباب وأجزاء من الإفريز والكورنيش ولب الدرج، وهي مقيسة من صور الزوار ومضبوطة على العرض المنشور. مستنتج: الأجزاء العليا من الأعمدة وتيجانها وبقية الإفريز وأعمدة الممرات الجانبية الصغيرة. افتراضي: الجملون والسقف والباب وأسقف الممرات الجانبية. لا نعرف الجص الملون والمزخرف إلا جزئيًا، لذلك تظهر الجدران بسيطة.'),
 latitude=30.329569,longitude=35.440162,coordinateSource='OpenStreetMap way 115512688, middle of the front of the building',facadeBearing=18.3,alertRadius=100,
 viewing=dict(minMetres=15,maxMetres=80,hint=b('Stand north of the temple, near the large ruined altar, 25 to 50 metres from the columns. The arch over the door should be in front of you. Stay outside the fence.','قف شمال المعبد قرب المذبح الكبير المهدم، على بعد ٢٥ إلى ٥٠ مترًا من الأعمدة، بحيث يكون القوس فوق الباب أمامك. ابقَ خارج السياج.')),
 tracking='guided_columns',calibration=dict(landmarksFile='landmarks.json',floorLandmark=3,anchors=[[-13.15,0,0],[-3.55,-1.45,-.85],[3.2,-1.45,-.85],[13.15,0,0],[0,0,-9.55]],landmarks=[dict(id=i,x=x,y=-1.45,z=-.85,radius=1.0,name=n) for i,x,n in marks]),
 model=dict(version=1,format='glb',file='model.glb',evidenceLevels=True,metresPerUnit=1,origin='Middle of the front, in the plane of the corner piers, on the porch floor; +X right as seen by the visitor, +Y up, +Z towards the visitor'),
 package=dict(location=f'assets/ar/{ID}'),
 parts=[
 part('Gable','الجملون','A low triangular gable probably closed the front, before a low wall that hid the roof. It fell long ago and its height is a guess.','من المرجح أن جملونًا مثلثًا منخفضًا كان يغلق الواجهة أمام جدار منخفض يخفي السقف. سقط منذ زمن بعيد وارتفاعه تخميني.',low=17.69,high=40,back=-1.2),
 part('Roof','السقف','Experts disagree: some draw a flat roof, others a sloping one behind a low wall. This is one possible shape.','يختلف الخبراء: يرسمه بعضهم مسطحًا وآخرون مائلًا خلف جدار منخفض. هذا شكل محتمل.',low=17.73,high=40),
 part('Porch ceiling','سقف الرواق','A row of holes for wooden beams survives high on the wall over the door.','ما زال صف من فتحات العوارض الخشبية ظاهرًا أعلى الجدار فوق الباب.',low=15.2,high=15.9,back=-9.54,front=-.87,outer=12.61),
 part('Great door','الباب الكبير','The opening is about 5 metres wide. The arch above it still stands; it took the weight off the lost stone over the door. The door and its frame are guesses.','يبلغ عرض الفتحة نحو ٥ أمتار. ما زال القوس قائمًا فوقها، وكان يخفف الثقل عن الحجر المفقود فوق الباب. الباب وإطاره تخمينيان.',low=-.1,high=14.0,back=-11.9,front=-9.0,outer=3.4),
 part('Wall of the inner hall','جدار القاعة الداخلية','This wall stands about 15 metres high. The plaster that covered it has fallen, leaving bare stone.','يرتفع هذا الجدار نحو ١٥ مترًا. سقط الجص الذي كان يغطيه وبقي الحجر مكشوفًا.',low=-.1,high=15.9,back=-11.9,front=-9.0,outer=12.61),
 part('Giant columns','الأعمدة الضخمة','Four columns, about 15 metres tall with their bases, stood between the corner piers. Four broken stumps remain. The capitals follow the leafy style found at the site.','وقفت أربعة أعمدة بارتفاع نحو ١٥ مترًا مع قواعدها بين دعامتي الزاويتين، ولم يبقَ منها سوى أربعة جذوع مكسورة. تتبع التيجان الطراز النباتي الموجود في الموقع.',low=-.56,high=14.045,back=-1.95,front=1.2,outer=10.5),
 part('Corner piers','دعامات الزوايا','Both piers still stand to about 12 metres. The left one keeps moulded plaster panels with squares, octagons and circles.','ما زالت الدعامتان قائمتين إلى نحو ١٢ مترًا. تحتفظ اليسرى بألواح جصية بارزة من مربعات ومثمنات ودوائر.',low=-1.5,high=14.045,inner=12.0,back=-1.95),
 part('Frieze and cornice','الإفريز والكورنيش','Two stretches survive on the east wall: groups of three bars, with rosettes and round frames between them. The figures in the frames were cut away.','بقي جزآن منه على الجدار الشرقي: مجموعات من ثلاثة أعمدة بارزة بينها ورود وأطر دائرية. أزيلت الصور التي كانت داخل الأطر.',low=14.03,high=17.74),
 part('Side walk','الممر الجانبي','A covered walk with small columns ran along the sides and back. It appears on the site’s plan; its height and roof are assumed.','كان ممر مسقوف بأعمدة صغيرة يحيط بالجانبين والخلف. يظهر في مخطط الموقع، أما ارتفاعه وسقفه فمفترضان.',low=-1.5,high=6.5,inner=14.3),
 part('Walk behind the temple','الممر الخلفي','The covered walk continued behind the building.','كان الممر المسقوف يستمر خلف المبنى.',low=-1.5,high=6.5,front=-27.52),
 part('Porch steps and floor','درجات الرواق وأرضيته','Eight steps rose between the columns to the porch floor.','كانت ثماني درجات تصعد بين الأعمدة إلى أرضية الرواق.',low=-1.5,high=.02,outer=12.61,back=-9.6,front=.16),
 part('Marble stairs','الدرج الرخامي','Nineteen steps, about 32 metres wide, led up from the altar. The stone core and a few marble slabs remain.','صعدت تسع عشرة درجة بعرض نحو ٣٢ مترًا من جهة المذبح. بقي لبها الحجري وبعض ألواح الرخام.',low=-6,high=.02,back=.1),
 part('Side walls','الجدران الجانبية','The side walls still stand to most of their height. A small part of the east wall was rebuilt in the 1960s.','ما زال الجداران الجانبيان قائمين بمعظم ارتفاعهما، وأعيد بناء جزء صغير من الجدار الشرقي في الستينيات.',low=-1.46,high=14.07,outer=14.3),
 part('Platform','المنصة','The temple stood on a platform about 3 metres high.','قام المعبد على منصة يبلغ ارتفاعها نحو ٣ أمتار.',low=-6,high=-1.3)],
 timeline=[dict(date=b('About 25 BC–AD 25','نحو ٢٥ ق.م–٢٥م'),text=b('The Nabataeans build the temple, probably for their chief god Dushara.','بنى الأنباط المعبد، وعلى الأرجح لمعبودهم الرئيس ذي الشرى.')),
 dict(date=b('About AD 250–300','نحو ٢٥٠–٣٠٠م'),text=b('A fire destroys the timber roof.','دمّر حريق السقف الخشبي.')),
 dict(date=b('AD 363','٣٦٣م'),text=b('An earthquake probably brings down the columns and the gable.','من المرجح أن زلزالًا أسقط الأعمدة والجملون.')),
 dict(date=b('Today','اليوم'),text=b('The walls stand up to about 23 metres above the ground. The Arabic name means “castle of the Pharaoh’s daughter” and comes from a local legend.','ترتفع الجدران حتى نحو ٢٣ مترًا فوق الأرض. أما اسم «قصر بنت فرعون» فجاء من حكاية شعبية محلية.'))],
 sources=[dict(title='Department of Antiquities information board at Qasr al-Bint (photograph by Dosseman, CC BY-SA 4.0): plan and dates',url=meta[47]['url']),
 dict(title='Dead Sea Quake catalogue, Petra: Qasr al-Bint, with M. Rababeh’s 2005 section and the collapse evidence',url='https://deadseaquake.info/EarthquakeCatalogOfTheDeadSea/Sites/Archaeo/QasrBint.html'),
 dict(title='Tashman 2023, study of Qasr al-Bint, University of Szeged: published sizes',url='https://ojs.bibl.u-szeged.hu/index.php/suc/article/download/46050/44541/60358'),
 dict(title='Dehner, Studies in the History and Archaeology of Jordan 14, pages 397–413',url='https://publication.doa.gov.jo/uploads/publications/218/SHAJ-ICHAJ_14-part_1-CMYK-397-413.pdf'),
 dict(title=f'Measured and recognised from Wikimedia Commons photographs by {cred}',url='https://commons.wikimedia.org/wiki/Category:Qasr_al-Bint')],published=True)
j=lambda v:json.dumps(v,ensure_ascii=False)
lines=['    {']
for k,v in E.items():
    c=',' if k!='published' else ''
    if k in('parts','timeline','sources'): lines+=[f'      "{k}": [']+[f'        {j(x)}'+(',' if i<len(v)-1 else '') for i,x in enumerate(v)]+[f'      ]{c}']
    else: lines.append(f'      "{k}": {j(v)}{c}')
lines.append('    }'); p=P/'assets/ar/catalog.json'; s=p.read_text(encoding='utf8'); tail='\n  ]\n}'
if ID in s: s=s[:s.index(',\n    {\n      "id": "'+ID)]+tail+'\n'
i=s.rindex(tail); s=s[:i]+',\n'+'\n'.join(lines)+s[i:]; d=json.loads(s); print([e['id'] for e in d['experiences']]); p.write_text(s,encoding='utf8',newline='\n')
ed('pubspec.yaml',('    - assets/ar/amman-temple-of-hercules/\n',f'    - assets/ar/amman-temple-of-hercules/\n    - assets/ar/{ID}/\n'))
ed('test/ar_test.dart',('expect(sites, hasLength(4));','expect(sites, hasLength(5));'),("  testWidgets('alerts stay off until the visitor agrees'","""  testWidgets('Petra offers Qasr al-Bint next to the other two', (tester) async {
    expect(ArCatalog.forPlace('maan-petra').map((s) => s.id),
        unorderedEquals(['petra-great-temple', 'petra-treasury', 'petra-qasr-al-bint']));
    // The Great Temple is close by: each visitor gets the monument they stand at.
    expect(ArCatalog.near(const LatLng(30.32985, 35.44028), ArCatalog.items)?.id, 'petra-qasr-al-bint');
    ArLauncher.locate = () async => const LatLng(30.32985, 35.44028);
    await pump(tester, const ArHubScreen(siteId: 'petra-qasr-al-bint'));
    await tester.tap(find.byKey(const Key('ar_open_petra-qasr-al-bint')));
    await tester.pumpAndSettle();
    final open = calls.singleWhere((c) => c.method == 'openMonument');
    expect(open.arguments['files'], 'assets/ar/petra-qasr-al-bint');
  }, variant: onAndroid);

  testWidgets('alerts stay off until the visitor agrees'"""))
T='android/app/src/test/kotlin/com/tourathi/tourathi/ar/'
ed(T+'ModelTest.kt',('"petra-great-temple", "amman-temple-of-hercules")','"petra-great-temple", "amman-temple-of-hercules", "petra-qasr-al-bint")'),
 ('''    @Test fun `every part of the fountain has a description`''','''    @Test fun `Qasr al-Bint stands on its stumps and shows real stone where it stands`() {
        val m = Monument(monument("petra-qasr-al-bint"), false)
        val lod = Glb.parse(File(assets, "${m.id}/${m.modelFile}").readBytes()).lods[0]
        val p = lod.position; val c = lod.color!!
        val heights = listOf(1.5, 2.1, .85, 3.35)         // what is upright today
        m.landmarks.forEachIndexed { k, mark ->
            assertEquals(-1.45, mark.y, 1e-6)             // the plinths stand below the porch floor
            val stump = (0 until lod.vertexCount).filter { (c.data.get(it * c.stride + 3).toInt() and 255) == 255 }
                .map { i -> FloatArray(3) { a -> p.data.getFloat(i * p.stride + a * 4) } }
                .filter { it[1] > .25f && abs(it[0] - mark.x) < 1.0 && abs(it[2] - mark.z) < 1.0 }
            assertEquals(mark.x, (stump.maxOf { it[0] } + stump.minOf { it[0] }) / 2.0, 0.03)
            assertEquals(mark.z, (stump.maxOf { it[2] } + stump.minOf { it[2] }) / 2.0, 0.03)
            assertEquals(heights[k], stump.maxOf { it[1] }.toDouble(), 0.05)
        }
        val picker = Picker(Glb.parse(File(assets, "${m.id}/${m.modelFile}").readBytes()).lods.last())
        fun at(x: Float, y: Float, z: Float, to: FloatArray): String? {
            val d = FloatArray(3) { to[it] - floatArrayOf(x, y, z)[it] }; val n = sqrt(d[0] * d[0] + d[1] * d[1] + d[2] * d[2])
            val hit = picker.pick(floatArrayOf(x, y, z), FloatArray(3) { d[it] / n }, .2f) ?: return null
            return m.parts.firstOrNull { it.holds(hit) }?.name
        }
        assertEquals("Giant columns", at(3.2f, -2.9f, 35f, floatArrayOf(3.2f, 6f, -.8f)))
        assertEquals("Corner piers", at(-13f, -2.9f, 35f, floatArrayOf(-13.1f, 7f, 0f)))
        assertEquals("Frieze and cornice", at(0f, -2.9f, 35f, floatArrayOf(0f, 15.8f, 0f)))
        assertEquals("Gable", at(0f, -2.9f, 45f, floatArrayOf(0f, 19f, 0f)))
        assertEquals("Great door", at(0f, 1f, 8f, floatArrayOf(1f, 4f, -10.2f)))
        assertEquals("Marble stairs", at(0f, -2.9f, 35f, floatArrayOf(0f, -3f, 8f)))
        assertEquals("Side walls", at(-45f, 0f, -10f, floatArrayOf(-13.9f, 11f, -10f)))
        assertEquals("Roof", at(-30f, 40f, -15f, floatArrayOf(-4f, 20f, -15f)))
    }

    @Test fun `every part of the fountain has a description`'''))
ed(T+'TrackingTest.kt',('''        val file = java.io.File("../../assets/ar/petra-treasury/landmarks.json").readBytes()''','''        val qasr = LandmarkView.read(java.io.File("../../assets/ar/petra-qasr-al-bint/landmarks.json").readBytes(), false) { java.util.Base64.getDecoder().decode(it) }
        assertTrue(qasr.size >= 6 && qasr.sumOf { it.points.size } > 15000)
        for (v in qasr) assertTrue("around Qasr al-Bint", v.points.all { abs(it.x) <= 17.1 && it.y > -1.7 && it.y < 19.1 && it.z > -30.1 && it.z < 2.1 })
        val file = java.io.File("../../assets/ar/petra-treasury/landmarks.json").readBytes()'''))
ed(T+'RegistrationTest.kt',('if (floor) (truth.y - oy)','if (floor) (truth.y + m.y - oy)'),('''    @Test fun `exact sightings recover the placement''','''    /** The stumps of Qasr al-Bint are uneven in spacing and their plinths stand below the porch floor. */
    @Test fun `marking works at Qasr al-Bint`() {
        val qasr = listOf(-8.57, -3.55, 3.20, 8.25).mapIndexed { i, x -> Landmark("stump-$i", x, -1.45, -.85, 1.0) }
        val truth = Placement(.4, -2.0, 1.7, 6.0)
        for (distance in listOf(25.0, 35.0, 45.0)) for (angle in listOf(0, 30)) {
            fun spot(shift: Double): Pair<Double, Double> {
                val a = Math.toRadians(angle.toDouble())
                return Pair(distance * Math.sin(a) + shift * Math.cos(a), distance * Math.cos(a) - shift * Math.sin(a))
            }
            for (spots in listOf(listOf(spot(0.0)), listOf(spot(0.0), spot(-10.0)))) {
                val runs = (0L until 80).mapNotNull { Registration.solve(qasr, sight(truth, spots, .2, 700 + it, -2.95, qasr, 3)) }
                val off = runs.map { r -> qasr.maxOf { hypot(r.placement.worldX(it.x, it.z) - truth.worldX(it.x, it.z), r.placement.worldZ(it.x, it.z) - truth.worldZ(it.x, it.z)) } }.sorted()
                val rise = runs.map { r -> abs(r.placement.y - truth.y) }.sorted()
                println("QASR %2.0f m %2d deg %d spot(s): median %.2f m, 90%% %.2f m, height 90%% %.2f m, shown %d of 80, good %d".format(distance, angle, spots.size,
                    off[off.size / 2], off[off.size * 9 / 10], rise[rise.size * 9 / 10], runs.count { it.fit != Fit.POOR }, runs.count { it.fit == Fit.GOOD }))
                assertEquals(80, runs.size)
                if (spots.size == 2 && distance <= 25) assertTrue(runs.count { it.fit != Fit.POOR } >= 72)
            }
        }
    }

    @Test fun `exact sightings recover the placement'''))
