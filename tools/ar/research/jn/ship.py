import json,pickle,base64,numpy as np
from pathlib import Path
P=Path('C:/Users/ahmad/StudioProjects/tourathi'); S=Path('C:/Users/ahmad/AppData/Local/Temp/claude/s/178361782638/scratchpad/jn')
def ed(p,*prs):
    s=(P/p).read_text(encoding='utf8')
    for a,b in prs:
        if b in s and a not in s: continue
        assert s.count(a)==1,(p,a,s.count(a)); s=s.replace(a,b)
    (P/p).write_text(s,encoding='utf8',newline='\n')
K='android/app/src/main/kotlin/com/tourathi/tourathi/ar/'
ed(K+'Monument.kt',('it.optDouble("inner", 0.0).toFloat(), it.optDouble("outer", 1000.0).toFloat())','it.optDouble("inner", 0.0).toFloat(), it.optDouble("outer", 1000.0).toFloat(),\n                it.optDouble("back", -1000.0).toFloat(), it.optDouble("front", 1000.0).toFloat())'))
ed(K+'Lighting.kt',('/** A piece of the building the visitor can tap to read about. Limits are metres in the monument frame. */\ninternal class Part(val name: String, val note: String, val low: Float, val high: Float, val inner: Float, val outer: Float)',
'''/**
 * A piece of the building the visitor can tap to read about. Limits are metres in the monument frame:
 * height, distance from the middle to either side, and distance towards the visitor.
 */
internal class Part(
    val name: String, val note: String, val low: Float, val high: Float, val inner: Float, val outer: Float,
    val back: Float, val front: Float
) {
    fun holds(hit: Picker.Hit) = hit.y in low..high && abs(hit.x) in inner..outer && hit.z in back..front
}'''))
ed(K+'ArScene.kt',('hit?.let { h -> monument.parts.firstOrNull { h.y in it.low..it.high && abs(h.x) in it.inner..it.outer } }','hit?.let { h -> monument.parts.firstOrNull { it.holds(h) } }'))
ed(K+'MonumentMesh.kt',('        gl.glUniform4f(at("uFocus"), f?.low ?: 0f, f?.high ?: 0f, f?.inner ?: 0f, f?.outer ?: 0f)\n','        gl.glUniform4f(at("uFocus"), f?.low ?: 0f, f?.high ?: 0f, f?.inner ?: 0f, f?.outer ?: 0f)\n        gl.glUniform2f(at("uFocusDepth"), f?.back ?: 0f, f?.front ?: 0f)\n'))
ed('android/app/src/main/assets/shaders/monument.frag',('level, side limits\n','level, side limits\nuniform vec2 uFocusDepth;       // its limits towards the visitor\n'),
 ('abs(vLocal.x) >= uFocus.z && abs(vLocal.x) <= uFocus.w;','abs(vLocal.x) >= uFocus.z && abs(vLocal.x) <= uFocus.w\n      && vLocal.z >= uFocusDepth.x && vLocal.z <= uFocusDepth.y;'))
ed('tools/ar/app_renderer.js',("gl.uniform4fv(u('uFocus'), L.focus);","gl.uniform4fv(u('uFocus'), L.focus); gl.uniform2fv(u('uFocusDepth'), L.focusDepth ?? [-1000, 1000]);"))
ed('tools/ar/demo_template.html',("look.part.outer ?? 1000] : [0, 0, 0, 0],","look.part.outer ?? 1000] : [0, 0, 0, 0],\n      focusDepth: look.part ? [look.part.back ?? -1000, look.part.front ?? 1000] : [0, 0],"),
 ("x: Math.abs(eye[0] + ray[0] * t) };","x: Math.abs(eye[0] + ray[0] * t), z: eye[2] + ray[2] * t };"),
 ("best.x <= (p.outer ?? 1000));","best.x <= (p.outer ?? 1000) && best.z >= (p.back ?? -1000) && best.z <= (p.front ?? 1000));"))
ed('pubspec.yaml',('    - assets/ar/petra-treasury/\n','    - assets/ar/petra-treasury/\n    - assets/ar/jerash-nymphaeum/\n'))
# recognition map
refs=pickle.load(open(S/'refs.pkl','rb'))
(P/'assets/ar/jerash-nymphaeum/landmarks.json').write_text(json.dumps({'references':[{'xyz':np.round(X.astype(float),3).tolist(),'descriptors':base64.b64encode(D.astype(np.uint8).tobytes()).decode()} for X,D in refs]},separators=(',',':')),encoding='utf8')
L=pickle.load(open(S/'lift.pkl','rb')); meta={m['k']:m for m in json.load(open(S/'meta.json',encoding='utf8'))}
use=sorted((meta[k] for k in L),key=lambda m:m['title']); by={}
for m in use: by.setdefault(m['author'],set()).add(m['lic'])
cred='; '.join(f"{a} ({', '.join(sorted(l))})" for a,l in sorted(by.items(),key=lambda q:q[0].lower()))
clean=lambda s:s.replace('|','\\|').replace('\n',' ')
(P/'docs/ar/NYMPHAEUM_PHOTO_CREDITS.md').write_text(f'''# Photographs behind the Nymphaeum model and recognition

The phone recognises the Nymphaeum of Jerash from points learned from these {len(use)} Wikimedia Commons photographs. The sizes of the 3D model were measured in the same pictures. The app contains only point positions and numeric descriptions, not the pictures.

| Photograph | Author | Licence |
|---|---|---|
'''+''.join(f"| [{clean(m['title'][5:])}]({m['url']}) | {clean(m['author'])} | {m['lic']} |\n" for m in use),encoding='utf8',newline='\n')
T=lambda en,ar:{'en':en,'ar':ar}
part=lambda n,t,low,high,**k:{'low':low,'high':high,**k,'name':T(*n),'note':T(*t)}
E={"id":"jerash-nymphaeum","placeId":"jerash-roman-city","governorate":"Jerash","name":T("The Nymphaeum, Jerash","سبيل الحوريات، جرش"),
"period":T("Roman, AD 190/191","روماني، ١٩٠/١٩١م"),
"summary":T("This was the grand public fountain of ancient Gerasa. Its two-storey curved wall still stands, but the half-dome, most of the front columns, the marble and the water are gone. This view puts them back, so the bare wall becomes a working fountain again.",
"كان هذا السبيل النافورة العامة الكبرى في جراسا القديمة. ما زال جداره المنحني بطابقيه قائمًا، لكن نصف القبة ومعظم الأعمدة الأمامية والرخام والماء اختفت. يعيدها هذا العرض ليصبح الجدار العاري نافورة جارية من جديد."),
"confidence":"mixed",
"confidenceNote":T("Taken from the surviving building: the curved wall, niches, lower beams, basin and tall porch columns, all measured from visitors' photographs. Inferred from published studies: the marble below, the plaster above, the broken gables and the half-dome. Hypothetical: the statues, every paint colour, the gilded ribs and the roof over the porch. The overall size was estimated from published figures and could be about 8% off until someone measures it on site.",
"مأخوذ من المبنى الباقي: الجدار المنحني والحنايا والعوارض السفلية والحوض وأعمدة الرواق العالية، وكلها مقيسة من صور الزوار. مستنتج من الدراسات المنشورة: الرخام في الأسفل والجص في الأعلى والجملونات المنقسمة ونصف القبة. افتراضي: التماثيل وكل ألوان الطلاء والأضلاع المذهبة وسقف الرواق. والحجم الكلي تقديري اعتمادًا على أرقام منشورة، وقد يختلف بنحو ٨٪ إلى أن يُقاس في الموقع."),
"latitude":32.280579,"longitude":35.892217,"coordinateSource":"OpenStreetMap way 616514873","facadeBearing":115.8,"alertRadius":150,
"viewing":{"minMetres":6,"maxMetres":35,"hint":T("Stand on the paved street in front of the fountain, 8 to 25 metres back, and fit the whole curved wall in the picture. Watch your step on the uneven stones.","قف في الشارع المرصوف أمام السبيل على بعد ٨ إلى ٢٥ مترًا، وأظهر الجدار المنحني كاملًا في الصورة. انتبه لخطواتك على الحجارة غير المستوية.")},
"tracking":"facade_recognition","calibration":{"landmarksFile":"landmarks.json","anchors":[[-5.9,0,0.5],[5.9,0,0.5],[-5.9,10.5,0.5],[5.9,10.5,0.5],[0,5,-4.9]]},
"model":{"version":1,"format":"glb","file":"model.glb","evidenceLevels":True,"metresPerUnit":1,"origin":"Middle of the front, on the floor the wall piers stand on; +X right as seen by the visitor, +Y up, +Z towards the visitor"},
"package":{"location":"assets/ar/jerash-nymphaeum"},
"parts":[
part(("Tall porch columns","أعمدة الرواق العالية"),("Four Corinthian columns, about 12 to 13 metres tall, carried a porch along the street. They stand at the site today.","أربعة أعمدة كورنثية بارتفاع نحو ١٢ إلى ١٣ مترًا حملت رواقًا على امتداد الشارع، وهي قائمة في الموقع اليوم."),-4,10.3,back=7),
part(("Porch roof","سقف الرواق"),("Studies describe an arched gable over the middle, but say it is unclear how the porch was built. This is one possible roof, not a known one.","تصف الدراسات جملونًا مقوسًا فوق الوسط، لكنها تذكر أن طريقة بناء الرواق غير واضحة. هذا سقف محتمل وليس شكلًا مؤكدًا."),10.3,40,back=2.5),
part(("Smaller front columns","الأعمدة الأمامية الأصغر"),("Broken shafts still stand here. Their full height is a guess.","ما زالت أجزاء مكسورة من الأعمدة قائمة هنا، أما ارتفاعها الكامل فتخميني."),-4,10.3,inner=5.2,outer=7,back=3.75),
part(("Red granite bowl","حوض الغرانيت الأحمر"),("The stream from the middle of the basin fell into this bowl. The real one is still in front of you.","كان الماء المتدفق من وسط الحوض يصب في هذا الوعاء، والوعاء الحقيقي ما زال أمامك."),-4,-0.9,outer=1.6,back=3.1),
part(("Basin and lion heads","الحوض ورؤوس الأسود"),("Water filled a basin as wide as the fountain and left through seven openings shaped as lion heads. The heads here are simplified.","كان الماء يملأ حوضًا بعرض السبيل كله ويخرج من سبع فتحات على شكل رؤوس أسود. الرؤوس هنا مبسّطة."),-4,0.08),
part(("Marble storey","الطابق الرخامي"),("Green-veined cipollino marble covered this wall. Water came out of holes in the niches: look for the real holes. The marble pattern is our choice.","غطى رخام السيبولينو ذو العروق الخضراء هذا الجدار. كان الماء يخرج من ثقوب في الحنايا، فابحث عن الثقوب الحقيقية. نقش الرخام من اختيارنا."),0.08,5.55),
part(("Painted storey","الطابق الملوّن"),("The upper wall was plastered and painted. A band of small triangles survives in one niche; here it is repeated in the others. The red lines and the statues are guesses.","كان الجدار العلوي مكسوًا بالجص ومطليًا. بقي شريط من المثلثات الصغيرة في إحدى الحنايا، وكررناه هنا في البقية. الخطوط الحمراء والتماثيل تخمينية."),5.55,11.35),
part(("Half-dome","نصف القبة"),("A half-dome of light volcanic stone roofed the recess. Only its foot is left. It may have been coloured or gilded; the gold ribs are a guess.","غطى التجويف نصف قبة من حجر بركاني خفيف لم يبق منها سوى أسفلها. ربما كانت ملونة أو مذهبة، والأضلاع الذهبية تخمينية."),11.35,40)],
"timeline":[
{"date":T("AD 190/191","١٩٠/١٩١م"),"text":T("The fountain is dedicated under the emperor Commodus, as its inscription records.","افتُتح السبيل في عهد الإمبراطور كومودوس كما يذكر نقشه.")},
{"date":T("4th to 8th century AD","من القرن الرابع إلى الثامن الميلادي"),"text":T("A series of earthquakes damages the city and the fountain.","ألحقت سلسلة زلازل أضرارًا بالمدينة والسبيل.")},
{"date":T("Today","اليوم"),"text":T("The curved wall stands about 10 metres high and has been partly restored.","يقف الجدار المنحني بارتفاع نحو ١٠ أمتار وقد رُمّم جزئيًا.")}],
"sources":[
{"title":"Athamneh 2025, doctoral dissertation on Roman nymphaea in Jordan, citing Kraeling 1938, Segal 1997 and Boyer 2022","url":"https://disszertacio.ppke.hu/id/eprint/605/1/BTK_DD_2025_athamneh.pdf"},
{"title":"Universes in Universe: The Nymphaeum of Gerasa","url":"https://universes.art/en/art-destinations/jordan/jerash/nymphaeum"},
{"title":"Visit Jordan: The Nymphaeum","url":"https://jerash.visitjordan.com/en/Site/77"},
{"title":"Ancient Jordan: Nymphaeum","url":"https://ancientjordan.com/profile/nymphaeum/"},
{"title":"Measured and recognised from Wikimedia Commons photographs by "+cred,"url":"https://commons.wikimedia.org/wiki/Category:Nymphaeum_(Jerash)"}],
"published":True}
c=P/'assets/ar/catalog.json'; d=json.loads(c.read_text(encoding='utf8')); d['experiences']=[e for e in d['experiences'] if e['id']!=E['id']]+[E]
raw=c.read_text(encoding='utf8'); ind=2 if raw.split('\n')[1].startswith('  "') else 1
c.write_text(json.dumps(d,ensure_ascii=False,indent=ind)+('\n' if raw.endswith('\n') else ''),encoding='utf8',newline='\n'); print('authors',len(by),'photos',len(use),'indent',ind,(P/'assets/ar/jerash-nymphaeum/landmarks.json').stat().st_size)
