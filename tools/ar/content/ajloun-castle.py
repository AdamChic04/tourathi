N = lambda en, ar, note_en, note_ar: {'en': en, 'ar': ar, 'note': (note_en, note_ar)}
M = lambda i, x, z, r, en, ar: {'id': i, 'x': x, 'y': 0, 'z': z, 'radius': r, 'name': (en, ar)}


def P(name, low, high, x0, x1, z0, z1):
    half = (z1 - z0) / 2
    return {'name': name, 'low': low, 'high': high, 'outer': (x1 - x0) / 2, 'back': -half, 'front': half, 'x': round((x0 + x1) / 2, 3), 'z': round((z0 + z1) / 2, 3)}


ENTRY = {
    'placeId': 'ajloun-castle', 'governorate': 'Ajloun',
    'name': ('Ajloun Castle', 'قلعة عجلون'),
    'period': ('Ayyubid, after the enlargement of 1214–15', 'أيوبية، بعد توسعة 1214–1215'),
    'summary': ('A mountain castle built in the time of Saladin and enlarged thirty years later. Its towers have lost their tops and one has split open. Here all seven stand at full height again; about three can be seen from the gate.',
                'قلعة جبلية بُنيت في عهد صلاح الدين ووُسّعت بعد ثلاثين عامًا. فقدت أبراجها قممها وانشق أحدها. هنا تعود الأبراج السبعة إلى كامل ارتفاعها، ويُرى نحو ثلاثة منها من جهة البوابة.'),
    'confidence': 'mixed',
    'confidenceNote': ('Measured on the survey published in 1932: the plan of the walls and towers. Measured by us on photographs, to about half a metre and not published: how high the front stands today and its openings. The size of the single blocks follows the real wall, but not each block. Inferred from the remains: the upper floors, the battlements, the tops of the south tower and the split tower, and the front part of the gallery over the gate. Hypothetical: the height of the three western towers, the top of the gate tower, the lower southern halls and the wooden gate. Windows on the sides hidden from the front are placed roughly.',
                       'مقيس من المسح المنشور سنة 1932: مخطط الجدران والأبراج. قسناه نحن على صور، بدقة نحو نصف متر ومن دون نشر علمي: ارتفاع ما بقي قائمًا من الواجهة اليوم وفتحاتها. أما أحجار الجدران فتشبه الأصل في الحجم ولا تطابقه حجرًا حجرًا. مستنتج من البقايا: الطوابق العليا والشرّافات المسننة وقمة البرج الجنوبي والبرج المنشق والجزء الأمامي من الشرفة فوق البوابة. افتراضي: ارتفاع الأبراج الغربية الثلاثة وقمة برج البوابة والقاعات الجنوبية المنخفضة والباب الخشبي. مواضع النوافذ في الجهات غير الظاهرة من الأمام تقريبية.'),
    'latitude': 32.32529, 'longitude': 35.72778,
    'coordinateSource': 'Outer corner of the gate tower, from laying the 1932 plan over OpenStreetMap way 35200794; good to about 5 metres',
    'facadeBearing': 57, 'alertRadius': 200,
    'viewing': {'minMetres': 15, 'maxMetres': 55,
                'hint': ('Stand on the open space in front of the bridge, opposite the gate and 20 to 40 metres from it, not below the south tower. You should see the gate, the big square tower beside it and the split tower on the right. Stay behind the railings of the ditch.',
                         'قف في الساحة أمام الجسر مقابل البوابة وعلى بعد 20 إلى 40 مترًا منها، لا أسفل البرج الجنوبي، بحيث ترى البوابة والبرج المربع الكبير بجانبها والبرج المنشق إلى اليمين. ابقَ خلف حواجز الخندق.')},
    'tracking': 'guided_columns',
    'calibration': {'marks': 'edges', 'floorLandmark': 1, 'landmarks': [
        M('south-tower', -24.78, -23.19, .12, 'the outer left corner of the castle, on the large south tower', 'الركن الخارجي الأيسر للقلعة، على البرج الجنوبي الكبير'),
        M('gate', -3.466, 1.82, .1, 'the left side of the gate opening', 'الجانب الأيسر لفتحة البوابة'),
        M('gate-tower', 11.99, -1.19, .12, 'the right corner of the square tower beside the gate', 'الركن الأيمن للبرج المربع بجانب البوابة'),
        M('split-tower', 44.6, 0, .12, 'the outer right corner of the split tower', 'الركن الخارجي الأيمن للبرج المنشق')]},
    'model': {'origin': 'Left front corner of the gate tower at the level of the gate sill; +X right as seen by the visitor (north-north-west), +Y up, +Z towards the visitor (east-north-east)'},
    'notes': [
        N('Outer gate', 'البوابة الخارجية', 'Added in 1214–15. Defenders could drop things on attackers through nine openings in the gallery above, four of them over the arch. Four stone brackets still stand on the left side with part of the wall above them, and two over the arch on the right; the others are added here.',
          'أُضيفت في 1214–1215. كان المدافعون يلقون الأشياء على المهاجمين من تسع فتحات في الشرفة العليا، أربع منها فوق القوس. ما زالت أربعة حوامل حجرية قائمة في الجانب الأيسر مع جزء من الجدار فوقها، واثنان فوق القوس إلى اليمين، والبقية مضافة هنا.'),
        N('Gate tower', 'برج البوابة', 'Part of the first castle, later made higher. Old battlements were found walled up on its north side; they are the model for the wall tops shown here.',
          'جزء من القلعة الأولى، ثم زيد ارتفاعه. عُثر على شرّافات مسننة قديمة مدمجة في جهته الشمالية، وهي نموذج أعالي الجدران هنا.'),
        N('Split tower', 'البرج المنشق', 'Photographs from the 1920s and about 1960 still show it whole. Today a tall gap runs down its face.', 'تظهره صور من عشرينيات القرن الماضي ومن نحو 1960 كاملًا. اليوم يشق واجهته صدع طويل.'),
        N('South tower', 'البرج الجنوبي', 'The largest tower, with three high floors. An inscription half-way up this side dates it to 1214–15, when Aibak was in charge of the castle. We show it as a framed stone without text; which stone it is, is our reading.', 'أكبر الأبراج، بثلاثة طوابق عالية. يؤرخه نقش في منتصف ارتفاع هذا الجانب إلى 1214–1215 حين كان أيبك مسؤولًا عن القلعة. نظهره حجرًا مؤطرًا بلا نص، وتحديد الحجر نفسه قراءة منا.'),
        N('First castle', 'القلعة الأولى', 'Four square towers around a small core, begun about 1184. The real height of three of them is not known.', 'أربعة أبراج مربعة حول نواة صغيرة، بدأ بناؤها نحو 1184. الارتفاع الحقيقي لثلاثة منها غير معروف.'),
        N('East wall', 'الجدار الشرقي', 'Two floors of long halls stood behind this wall, with a walk for the guards on top.', 'خلف هذا الجدار طابقان من القاعات الطويلة، وفوقه ممشى للحراس.'),
        N('Southern halls', 'القاعات الجنوبية', 'Long lower halls on the south side. Their height here is a guess.', 'قاعات طويلة منخفضة في الجهة الجنوبية. ارتفاعها هنا تخمين.'),
        N('Entrance way', 'ممر الدخول', 'Visitors turned the corner inside and passed more gates before reaching the heart of the castle. One inner gate carries a carving that seems to show two birds.', 'كان الداخل ينعطف ويمر ببوابات أخرى قبل أن يصل إلى قلب القلعة. وعلى إحدى البوابات الداخلية نحت يبدو أنه يمثل طائرين.')],
    'parts': [
        P('Outer gate', -4, 11.7, -6.8, 1.1, -4.5, 3),
        P('Gate tower', -4, 26, -1.1, 12.25, -12.7, .5),
        P('Split tower', -4, 27, 35.4, 44.9, -8.4, .7),
        P('Entrance way', -4, 11.2, -6, 1.2, -17.5, -3.3),
        P('South tower', -7, 27.5, -25.1, -1.7, -44.1, -22.1),
        P('East wall', -4, 21.5, 9, 39.6, -23.6, -1),
        P('Southern halls', -4, 17, -15.6, 5.2, -72.8, -29.8),
        P('First castle', -4, 33, -2, 42, -72, -11)],
    'timeline': [
        {'date': ('About 1184–85', 'نحو 1184–1185'), 'text': ('Izz al-Din Usama, an officer of Saladin, begins the castle. Some date it to 1188.', 'بدأ عز الدين أسامة، أحد قادة صلاح الدين، بناء القلعة. ويؤرخها بعضهم إلى 1188.')},
        {'date': ('1214–15', '1214–1215'), 'text': ('Aibak adds the south tower, the outer gate and upper halls. This is the state shown here.', 'أضاف أيبك البرج الجنوبي والبوابة الخارجية وقاعات علوية، وهي الحالة المعروضة هنا.')},
        {'date': ('Between 1250 and 1260', 'بين 1250 و1260'), 'text': ('Repairs, known from an inscription found in 1927.', 'أعمال ترميم يدل عليها نقش عُثر عليه سنة 1927.')},
        {'date': ('1260', '1260'), 'text': ('The Mongols reach the castle. How much they damaged is unclear.', 'وصل المغول إلى القلعة، ومقدار ما خرّبوه غير واضح.')},
        {'date': ('1837 and 1927', '1837 و1927'), 'text': ('Earthquakes bring down upper parts. Repairs follow.', 'أسقطت الزلازل أجزاء علوية، وتلتها أعمال ترميم.')}],
    'sources': [
        {'title': 'C. N. Johns, Medieval \'Ajlun I. The Castle, Quarterly of the Department of Antiquities in Palestine 1 (1932), 21–33: phased plans and sections', 'url': 'https://tpsalomonreinach.mom.fr/files/original/ebc6835a640a08d18c34b1fff775db81c9913ea5.pdf'},
        {'title': 'Creighton University, Ajlun Castle', 'url': 'https://moses.creighton.edu/vr/Ajlun/txt/intro.html'},
        {'title': 'Matson Collection, Kalaat er-Rabad, about 1920 (Library of Congress, public domain)', 'url': 'https://commons.wikimedia.org/wiki/Category:Ajlun_Castle'}],
}
