import json
from pathlib import Path
P=Path('C:/Users/ahmad/StudioProjects/tourathi'); ID='mafraq-umm-al-jimal-west-church'
assert ID not in (P/'assets/ar/catalog.json').read_text(encoding='utf8'),'already done'
def ed(p,*prs):
    s=(P/p).read_text(encoding='utf8')
    for a,b in prs: assert s.count(a)==1,(p,a,s.count(a)); s=s.replace(a,b)
    (P/p).write_text(s,encoding='utf8',newline='\n')
meta={m['k']:m for m in json.load(open('../ub/meta.json',encoding='utf8'))}; use=sorted((meta[k] for k in (7,52,53,80,193)),key=lambda m:m['title'])
for m in use: print(m['title'],m['author'],m['lic'],m['url'])
cred='; '.join(f"{m['author']} ({m['lic']})" for m in sorted(use,key=lambda m:m['author'].lower()))
rows='\n'.join(f"| [{m['title'][5:]}]({m['url']}) | {m['author']} | {m['lic']} |" for m in use)
(P/'docs/ar/WEST_CHURCH_PHOTO_CREDITS.md').write_text(f'''# Photographs behind the Umm al-Jimal West Church model

The ruins were measured on these {len(use)} Wikimedia Commons photographs and on the two photographs from 1905 that Butler published in 1913 (illustrations 164 and 165), together with his plan and sections (illustration 166). The app contains no pictures.

| Photograph | Author | Licence |
|---|---|---|
{rows}
''',encoding='utf8',newline='\n')
b=lambda en,ar:{'en':en,'ar':ar}
marks=[('left-pier',-6.38,1.90,0,b('the left edge of the first free-standing pillar from the left','الحافة اليسرى لأول دعامة قائمة من اليسار')),('middle-pier',-.46,1.90,0,b('the left edge of the middle pillar','الحافة اليسرى للدعامة الوسطى')),
 ('right-pier',5.33,1.90,0,b('the left edge of the third pillar','الحافة اليسرى للدعامة الثالثة')),('east-corner',17.45,0,3.49,b('the far-right corner of the solid wall beyond the arches','الزاوية اليمنى البعيدة للجدار المصمت بعد الأقواس'))]
part=lambda t,**k:{**k,'name':b(t[0],t[1]),'note':b(t[2],t[3])}
tower=('West towers','البرجان الغربيان','Two towers of rougher stone, added after the church was built. Butler photographed the south one still about 6 metres high in 1905. How high they once were is a guess.','برجان من حجارة أخشن أُضيفا بعد بناء الكنيسة. صوّر بتلر البرج الجنوبي عام ١٩٠٥ وكان ارتفاعه الباقي نحو ٦ أمتار. أما ارتفاعهما الأصلي فتخمين.')
porch=('Porch','الرواق الأمامي','An entrance porch between the towers, open to the west under an arch. The shape of the arch and the roof are guesses. A tomb and a sarcophagus were found just outside it.','رواق مدخل بين البرجين مفتوح نحو الغرب تحت قوس. شكل القوس والسقف تخمين. عُثر على قبر وتابوت حجري أمامه مباشرة.')
apse=('Apse','الحنية','The curved east end, raised on three steps, with a stone bench for the clergy. Its half-dome was cast in light concrete made with volcanic stone, and it has fallen.','الطرف الشرقي المنحني، مرفوع على ثلاث درجات وفيه مقعد حجري لرجال الدين. صُبّت نصف قبته من خرسانة خفيفة فيها حجر بركاني، وقد سقطت.')
row=('Rows of arches','صفّا الأقواس','Two rows of four wide arches on square pillars divided the church. The south row still stands. The north row is rebuilt here to match it.','قسم الكنيسة صفّان من أربعة أقواس واسعة على دعامات مربعة. ما زال الصف الجنوبي قائمًا، وأُعيد هنا بناء الشمالي على مثاله.')
win=('Upper windows','النوافذ العليا','One square-topped window above each arch let light into the middle of the church. Parts of this wall still stand on the south side.','نافذة مستوية الأعلى فوق كل قوس أدخلت الضوء إلى وسط الكنيسة. ما زالت أجزاء من هذا الجدار قائمة في الجهة الجنوبية.')
crossp=('Carved crosses','الصلبان المنحوتة','Crosses are carved at the foot of the arches, and some can still be seen. Their exact design is simplified here.','نُحتت صلبان عند أسفل الأقواس وما زال بعضها ظاهرًا. شكلها هنا مبسّط.')
aroof=('Side roofs','سقفا الجناحين','Long slabs of basalt lay flat across each side aisle. The row of stones that carried them still sticks out above the arches.','امتدت ألواح بازلتية طويلة مستوية فوق كل جناح جانبي. ما زال صف الحجارة الذي حملها بارزًا فوق الأقواس.')
wall=('Side walls','الجداران الجانبيان','Walls of finely cut stone with a door in the middle and small windows. Butler thought this fine stone came from an older Roman building.','جداران من حجارة منحوتة بعناية، في كل منهما باب في الوسط ونوافذ صغيرة. رأى بتلر أن هذه الحجارة أُخذت من مبنى روماني أقدم.')
end=('East end','الطرف الشرقي','A straight wall hides the curved apse and a room on each side of it. It is one of the best preserved parts.','جدار مستقيم يخفي الحنية المنحنية وغرفة على كل من جانبيها. وهو من أفضل الأجزاء حفظًا.')
E=dict(id=ID,placeId='mafraq-umm-al-jimal',governorate='Mafraq',name=b('The West Church, Umm al-Jimal','الكنيسة الغربية، أم الجمال'),period=b('Byzantine; the exact date is debated','بيزنطية؛ تاريخها الدقيق محل خلاف'),
 summary=b('One of the largest churches in the black basalt town, built just outside its west wall. One row of four wide arches still stands. The other row, the roofs and the half-dome are gone. This view shows the church after its two towers and porch were added.','من أكبر كنائس المدينة البازلتية السوداء، بُنيت خارج سورها الغربي مباشرة. ما زال صف من أربعة أقواس واسعة قائمًا، أما الصف الآخر والأسقف ونصف القبة فقد اختفت. يبيّن هذا العرض الكنيسة بعد إضافة برجيها ورواقها.'),
 confidence='mixed',confidenceNote=b('Standing today or photographed in 1905: the south row of arches with part of the wall above it, the east end, much of the west front, and the lower parts of the towers and side walls. Inferred from the plan and sections published in 1913: the north row of arches, the full height of the walls, the flat stone roofs, the half-dome and the plain floor. Hypothetical: the covering and beams of the main roof, the upper towers, the porch and the mosaic pattern.','قائم اليوم أو صُوّر عام ١٩٠٥: صف الأقواس الجنوبي مع جزء من الجدار فوقه، والطرف الشرقي، ومعظم الواجهة الغربية، والأجزاء السفلى من البرجين والجدارين الجانبيين. مستنتج من المخطط والمقاطع المنشورة عام ١٩١٣: صف الأقواس الشمالي والارتفاع الكامل للجدران والأسقف الحجرية المستوية ونصف القبة والأرضية البسيطة. افتراضي: غطاء السقف الرئيسي وعوارضه وأعلى البرجين والرواق ونقش الفسيفساء.'),
 latitude=32.328859,longitude=36.367860,coordinateSource='Worked out from the OpenStreetMap outline of the building and the published plan: middle pillar of the south row of arches',facadeBearing=203.1,alertRadius=80,
 viewing=dict(minMetres=10,maxMetres=35,hint=b('Stand on the south side, 15 to 25 metres from the row of four arches, so that you see the arches from the front and the solid wall is on their right. Do not climb on the stones or stand under the arches.','قف في الجهة الجنوبية على بعد ١٥ إلى ٢٥ مترًا من صف الأقواس الأربعة، بحيث ترى الأقواس من الأمام ويكون الجدار المصمت إلى يمينها. لا تتسلق الحجارة ولا تقف تحت الأقواس.')),
 tracking='guided_columns',calibration=dict(marks='edges',floorLandmark=1,level=b('the top of the ledge that sticks out near the top of the middle pillar, where the arches begin','أعلى الحافة البارزة قرب رأس الدعامة الوسطى حيث تبدأ الأقواس'),landmarks=[dict(id=i,x=x,y=y,z=z,radius=0,name=n) for i,x,y,z,n in marks]),
 model=dict(version=1,format='glb',file='model.glb',evidenceLevels=True,metresPerUnit=1,origin='Middle pillar of the standing row of arches, on its south face at floor level; +X right as seen by the visitor, +Y up, +Z towards the visitor'),
 package=dict(location=f'assets/ar/{ID}'),
 parts=[part(tower,low=-1,high=40,inner=12.8,back=-.8,side=-1),part(tower,low=-1,high=40,inner=12.8,front=-7.55,side=-1),part(tower,low=10.2,high=40,inner=12.7,back=-.8,side=-1),part(tower,low=10.2,high=40,inner=12.7,front=-7.55,side=-1),
 part(porch,low=-1,high=5.9,inner=12.97,side=-1),part(porch,low=5.05,high=5.4,inner=12.8,side=-1),
 part(apse,low=-1,high=.45,inner=11.05,back=-7.8,front=-.8,side=1),part(apse,low=-1,high=6.0,inner=11.39,outer=16.6,back=-7.8,front=-.8,side=1),
 part(('West front','الواجهة الغربية','A tall front with a moulding across it, a door and a large arched window above. Butler photographed it nearly complete in 1905. Much of it has fallen since.','واجهة عالية يقطعها إفريز، فيها باب وفوقه نافذة كبيرة مقوسة. صوّرها بتلر شبه كاملة عام ١٩٠٥، وسقط كثير منها منذ ذلك الحين.'),low=-1,high=10.2,inner=11.9,side=-1),
 part(end,low=-1,high=10.2,inner=11.39,side=1),
 part(aroof,low=5.2,high=5.8,back=.02,front=2.62),part(aroof,low=5.2,high=5.8,back=-11.8,front=-8.65),
 part(crossp,low=2.02,high=2.34,back=-.62,front=-.29),part(crossp,low=2.02,high=2.34,back=-8.34,front=-8.01),
 part(win,low=5.6,high=8.67,back=-1.0,front=.2),part(win,low=5.6,high=8.67,back=-8.82,front=-7.6),
 part(row,low=-1,high=5.65,back=-1.06,front=.17),part(row,low=-1,high=5.65,back=-8.8,front=-7.56),
 part(('Mosaic floor','الأرضية الفسيفسائية','Butler reported a mosaic floor of geometric patterns in bright colours. Its design was not recorded, so the pattern here is only an example.','ذكر بتلر أرضية فسيفسائية بأشكال هندسية وألوان زاهية. لم يُسجَّل تصميمها، والنقش هنا مثال فقط.'),low=-1,high=.05,back=-7.56,front=-1.06),
 part(('Main roof','السقف الرئيسي','A pitched roof covered the middle of the church. A piece of the gable gives its slope. The tiles and wooden beams are guesses.','غطى سقف مائل وسط الكنيسة. يدل جزء باقٍ من الجملون على ميله، أما القرميد والعوارض الخشبية فتخمين.'),low=8.5,high=40),
 part(wall,low=-1,high=6.4,back=2.2),part(wall,low=-1,high=6.4,front=-11.3),
 part(('Side aisles','الجناحان الجانبيان','Lower passages on both sides of the middle of the church, each about two and a half metres wide on the south side and three on the north.','ممران أخفض على جانبي وسط الكنيسة، عرض الجنوبي نحو مترين ونصف والشمالي نحو ثلاثة أمتار.'),low=-1,high=.1)],
 timeline=[dict(date=b('Date debated','التاريخ محل خلاف'),text=b('The church is built. Radiocarbon tests on the dome point to the Late Roman or early Byzantine period, but archaeologists who studied the site expected a later date.','بناء الكنيسة. تشير فحوص الكربون المشع للقبة إلى أواخر العصر الروماني أو أوائل البيزنطي، بينما توقع علماء آثار درسوا الموقع تاريخًا أحدث.')),
 dict(date=b('Later','لاحقًا'),text=b('Two towers and a porch are added to the west front.','أُضيف برجان ورواق إلى الواجهة الغربية.')),
 dict(date=b('After its use as a church','بعد انتهاء استعمالها كنيسة'),text=b('The apse is walled off and becomes a separate room.','سُدّت الحنية بجدار وأصبحت غرفة منفصلة.')),
 dict(date=b('1905','١٩٠٥'),text=b('Butler’s expedition measures and photographs the church. More of it stands than today.','قاست بعثة بتلر الكنيسة وصوّرتها، وكان القائم منها أكثر مما هو اليوم.')),
 dict(date=b('2024','٢٠٢٤'),text=b('Umm al-Jimal becomes a UNESCO World Heritage Site.','أُدرجت أم الجمال في قائمة التراث العالمي لليونسكو.'))],
 sources=[dict(title='H. C. Butler, Ancient Architecture in Syria, Section A, Part 3: Umm idj-Djimâl (1913), pages 186–189: plan, sections, photographs of 1905 and description',url='https://ummeljimal.org/doc/Butler%201913a%20Ancient%20Architecture.pdf'),
 dict(title='B. de Vries, Umm el-Jimal tour guide (1990): later changes, the tomb and the date',url='https://ummeljimal.org/doc/de%20Vries%201990%20UJ%20Tour%20Guide.pdf'),
 dict(title='Northeast Insulae Project, Umm al-Jimal West Church, quoting A. Michel, Les églises d’époque byzantine et umayyade de la Jordanie (2001): dimensions',url='https://northeastinsulaeproject.org/a06-umm-al-jimal-west-church/'),
 dict(title='K. Al-Bashaireh, Radiocarbon 58 (2016), 583–598: date and concrete of the half-dome (abstract)',url='https://doi.org/10.1017/RDC.2016.40'),
 dict(title='UNESCO World Heritage documents for Umm al-Jimal',url='https://whc.unesco.org/document/208509'),
 dict(title=f'Measured from Wikimedia Commons photographs by {cred}',url='https://commons.wikimedia.org/wiki/Category:Umm_el-Jimal')],published=True)
j=lambda v:json.dumps(v,ensure_ascii=False)
lines=['    {']
for k,v in E.items():
    c=',' if k!='published' else ''
    if k in('parts','timeline','sources'): lines+=[f'      "{k}": [']+[f'        {j(x)}'+(',' if i<len(v)-1 else '') for i,x in enumerate(v)]+[f'      ]{c}']
    else: lines.append(f'      "{k}": {j(v)}{c}')
lines.append('    }'); p=P/'assets/ar/catalog.json'; s=p.read_text(encoding='utf8'); tail='\n  ]\n}'; i=s.rindex(tail); s=s[:i]+',\n'+'\n'.join(lines)+s[i:]; print([e['id'] for e in json.loads(s)['experiences']])
B='mafraq-umm-al-jimal-barracks'; K='android/app/src/main/kotlin/com/tourathi/tourathi/ar/'; T='android/app/src/test/kotlin/com/tourathi/tourathi/ar/'
ed('pubspec.yaml',(f'    - assets/ar/{B}/\n',f'    - assets/ar/{B}/\n    - assets/ar/{ID}/\n'))
ed(K+'Monument.kt',('    /** Points spread over the building, where ARCore','    /** What to aim the level line at when the ground is hidden by rubble; null for the ground itself. */\n    val levelName: String?\n    /** Points spread over the building, where ARCore'),
 ('        floorLandmark = c?.optInt("floorLandmark") ?: 0\n','        floorLandmark = c?.optInt("floorLandmark") ?: 0\n        levelName = c?.optJSONObject("level")?.getString(if (arabic) "ar" else "en")\n'))
ed(K+'MonumentArActivity.kt',('            if (monument.marksEdges) return if','''            if (s.nextSighting == names.size) monument.levelName?.let { return t("$step · Put the level line on $it, then tap Mark.",
                "$step · ضع الخط الأفقي على $it ثم اضغط حدّد.") }
            if (monument.marksEdges) return if'''))
ed('test/ar_test.dart',('expect(sites, hasLength(6));','expect(sites, hasLength(7));'),("  testWidgets('Umm Al Jimal offers the Barracks', (tester) async {\n    final site = ArCatalog.forPlace('mafraq-umm-al-jimal').single;\n    expect(site.id, 'mafraq-umm-al-jimal-barracks');\n","""  testWidgets('Umm Al Jimal offers the West Church next to the Barracks', (tester) async {
    expect(ArCatalog.forPlace('mafraq-umm-al-jimal').map((s) => s.id), ['mafraq-umm-al-jimal-barracks', 'mafraq-umm-al-jimal-west-church']);
    final site = ArCatalog.forPlace('mafraq-umm-al-jimal').last;
    const spot = LatLng(32.328693, 36.367777);
    expect(ArCatalog.near(spot, ArCatalog.items)?.id, site.id);
    ArLauncher.locate = () async => spot;
    await pump(tester, ArHubScreen(siteId: site.id));
    await tester.ensureVisible(find.byKey(Key('ar_open_${site.id}')));
    await tester.tap(find.byKey(Key('ar_open_${site.id}')));
    await tester.pumpAndSettle();
    final open = calls.singleWhere((c) => c.method == 'openMonument');
    expect(open.arguments['files'], 'assets/ar/${site.id}');
  }, variant: onAndroid);

  testWidgets('Umm Al Jimal offers the Barracks', (tester) async {
    final site = ArCatalog.forPlace('mafraq-umm-al-jimal').first;
    expect(site.id, 'mafraq-umm-al-jimal-barracks');
"""))
ed(T+'ModelTest.kt',(f'"petra-qasr-al-bint", "{B}")',f'"petra-qasr-al-bint", "{B}", "{ID}")'),('    @Test fun `every part of the fountain has a description`','''    @Test fun `the West Church marks lie on real stone and its parts are told apart`() {
        val m = Monument(monument("mafraq-umm-al-jimal-west-church"), false)
        assertTrue(m.marksEdges && m.levelName!!.contains("ledge"))
        for (id in listOf("petra-great-temple", "mafraq-umm-al-jimal-barracks")) assertNull(Monument(monument(id), false).levelName)
        val lod = Glb.parse(File(assets, "${m.id}/${m.modelFile}").readBytes()).lods[0]
        val p = lod.position; val c = lod.color!!
        val real = (0 until lod.vertexCount).filter { (c.data.get(it * c.stride + 3).toInt() and 255) == 255 }
            .map { i -> FloatArray(3) { a -> p.data.getFloat(i * p.stride + a * 4) } }
        val piers = m.landmarks.take(3); val corner = m.landmarks[3]
        for (mark in piers) {
            // Shaft of the pillar below its ledge, on the side towards the visitor.
            val shaft = real.filter { it[1] < 1.6f && abs(it[2]) < .02 && it[0] > mark.x - 1 && it[0] < mark.x + .6 }
            assertEquals(mark.id, mark.x, shaft.minOf { it[0] }.toDouble(), .02)
            val ledge = real.filter { it[1] < 1.95f && it[2] > .1f && it[2] < .15f && abs(it[0] - mark.x) < 1.2 }
            assertEquals(mark.y, ledge.maxOf { it[1] }.toDouble(), .01)
        }
        assertEquals(corner.x, real.maxOf { it[0] }.toDouble(), .02); assertEquals(corner.z, real.maxOf { it[2] }.toDouble(), .02)
        val picker = Picker(Glb.parse(File(assets, "${m.id}/${m.modelFile}").readBytes()).lods.last())
        fun at(x: Float, y: Float, z: Float, to: FloatArray): String? {
            val d = FloatArray(3) { to[it] - floatArrayOf(x, y, z)[it] }; val n = sqrt(d[0] * d[0] + d[1] * d[1] + d[2] * d[2])
            val hit = picker.pick(floatArrayOf(x, y, z), FloatArray(3) { d[it] / n }, .2f) ?: return null
            return m.parts.firstOrNull { it.holds(hit) }?.name
        }
        fun seen(vararg to: Float) = at(3f, 1.6f, 22f, to)
        assertEquals("Side walls", seen(-6f, 4f, 3.49f))
        assertEquals("West towers", seen(-15f, 8f, 3.49f))
        assertEquals("East end", seen(17f, 4f, 3.49f))
        assertEquals("Upper windows", seen(0f, 8f, 0f))
        assertEquals("Main roof", at(0f, 25f, 20f, floatArrayOf(0f, 9.6f, -2f)))
        assertEquals("Porch", at(-35f, 1.6f, -4.3f, floatArrayOf(-17.5f, 5.2f, -4.3f)))
        assertEquals("West front", at(-35f, 9f, -4.3f, floatArrayOf(-12.8f, 9f, -4.3f)))
        val inside = floatArrayOf(-8f, 1.6f, -4.3f)
        assertEquals("Rows of arches", at(inside[0], inside[1], inside[2], floatArrayOf(-5.9f, 3.5f, -.91f)))
        assertEquals("Mosaic floor", at(inside[0], inside[1], inside[2], floatArrayOf(-3f, 0f, -4.3f)))
        assertEquals("Apse", at(inside[0], inside[1], inside[2], floatArrayOf(16.6f, 3f, -4.3f)))
        assertEquals("Side roofs", at(-8f, 1.6f, 1.3f, floatArrayOf(-6f, 5.5f, 1.3f)))
    }

    @Test fun `every part of the fountain has a description`'''))
ed(T+'RegistrationTest.kt',('    @Test fun `exact sightings recover the placement','''    /** At the West Church the visitor marks three pillars and a corner; the level is a ledge 1.9 m up, just above the eye. */
    @Test fun `marking works at the West Church`() {
        val marks = listOf(Landmark("left", -6.38, 1.9, 0.0), Landmark("middle", -.46, 1.9, 0.0), Landmark("right", 5.33, 1.9, 0.0), Landmark("corner", 17.45, 0.0, 3.49))
        val truth = Placement(-.7, 3.0, .4, -2.0)
        for (distance in listOf(15.0, 25.0, 35.0)) for (side in listOf(0.0, 8.0)) {
            for (spots in listOf(listOf(side to distance), listOf(side to distance, side - 8 to distance))) {
                val runs = (0L until 80).mapNotNull { Registration.solve(marks, sight(truth, spots, .2, 1200 + it, 1.6, marks, 1)) }
                val off = runs.map { r -> marks.maxOf { hypot(r.placement.worldX(it.x, it.z) - truth.worldX(it.x, it.z), r.placement.worldZ(it.x, it.z) - truth.worldZ(it.x, it.z)) } }.sorted()
                val rise = runs.map { r -> abs(r.placement.y - truth.y) }.sorted()
                println("CHURCH %2.0f m, %2.0f m to the right, %d spot(s): median %.2f m, 90%% %.2f m, height 90%% %.2f m, shown %d of 80, good %d".format(distance, side, spots.size,
                    off[off.size / 2], off[off.size * 9 / 10], rise[rise.size * 9 / 10], runs.count { it.fit != Fit.POOR }, runs.count { it.fit == Fit.GOOD }))
                assertEquals(80, runs.size)
                if (spots.size == 2 && distance <= 25) assertTrue(runs.count { it.fit != Fit.POOR } >= 72)
            }
        }
    }

    @Test fun `exact sightings recover the placement'''))
p.write_text(s,encoding='utf8',newline='\n')
