N = lambda en, ar, note_en, note_ar: {'en': en, 'ar': ar, 'note': (note_en, note_ar)}
M = lambda i, x, r, en, ar: {'id': i, 'x': x, 'y': 0, 'z': 0, 'radius': r, 'name': (en, ar)}


def P(name, low, high, x0, x1, z0, z1):
    """Area in metres of the plan: x from the north-west corner along the north wall, z along the west wall."""
    half = (z1 - z0) / 2
    return {'name': name, 'low': low, 'high': high, 'outer': (x1 - x0) / 2, 'back': -half, 'front': half,
            'x': round(28.75 - (x0 + x1) / 2, 3), 'z': round(-(z0 + z1) / 2 - 6.9, 3)}


ENTRY = {
    'placeId': 'aqaba-fort', 'governorate': 'Aqaba',
    'name': ('Aqaba Castle', 'قلعة العقبة'),
    'period': ('Mamluk, shown as it stood in 1828 to 1839', 'مملوكية، كما كانت بين 1828 و1839'),
    'summary': ('A fortified inn that protected pilgrims on their way to Mecca. Shelling in the First World War period destroyed its west side. Two artists had drawn the castle while it was still whole, and their views bring back what is missing.',
                'خان محصّن حمى الحجاج في طريقهم إلى مكة. دمّر القصف في فترة الحرب العالمية الأولى جهته الغربية. كان فنانان قد رسما القلعة وهي كاملة، ومن رسومهما يعود هنا ما فُقد.'),
    'confidence': 'mixed',
    'confidenceNote': ('Surveyed: the ground plan, the gatehouse and three corner towers. Shown in drawings of 1828 and 1839: the many-sided north-east tower, the striped stone, the plain wall tops and the square north-west corner. Measured by us in photographs, to about 0.2 metres: the gate opening, the large arch, the box above the gate, the arrow slits and the width of the turrets. Inferred: which stones were red, all other heights, estimated from a photograph and the drawings. Hypothetical: the wall tops on the west, south and east, the upper windows and the west rooms.',
                       'مأخوذ من مسح أثري: المخطط وبناء البوابة وثلاثة أبراج ركنية. ظاهر في رسوم 1828 و1839: البرج الشمالي الشرقي المضلّع والحجر المخطط وأعالي الجدران البسيطة والركن الشمالي الغربي المربع. قسناه نحن في الصور بدقة نحو 0.2 متر: فتحة البوابة والقوس الكبير والصندوق فوق البوابة وفتحات السهام وعرض البرجين. مستنتج: مواضع الحجارة الحمراء وبقية الارتفاعات، وهي مقدّرة من صورة ومن الرسوم. افتراضي: أعالي الجدران في الغرب والجنوب والشرق والنوافذ العلوية والغرف الغربية.'),
    'latitude': 29.5218, 'longitude': 35.00208,
    'coordinateSource': 'Middle of the gate, from laying the published survey plan on two satellite pictures (Esri World Imagery) and checking them against Sentinel-2; good to about 5 metres. The castle outline in OpenStreetMap (way 106995824) lies about 13 metres too far south',
    'facadeBearing': 2, 'alertRadius': 150,
    'viewing': {'minMetres': 8, 'maxMetres': 30,
                'hint': ('Stand on the paved square in front of the gate, 10 to 20 metres away. The gate, both round turrets and the walls beside them should be in view.',
                         'قف في الساحة المرصوفة أمام البوابة على بعد 10 إلى 20 مترًا، بحيث تظهر البوابة والبرجان المستديران والجداران بجانبهما.')},
    'tracking': 'guided_columns',
    'calibration': {'marks': 'edges', 'anchors': [[-7.9, 0, 0], [-1.05, 0, 0], [1.05, 0, 0], [7.85, 0, 0], [-14, 0, -6.5], [14, 0, -6.5]], 'floorLandmark': 1, 'landmarks': [
        M('left-corner', -7.9, .1, 'the outer corner of the gate building, left of the left turret', 'الركن الخارجي لبناء البوابة، إلى يسار البرج الأيسر'),
        M('gate-left', -1.05, .1, 'the left side of the gate opening', 'الجانب الأيسر لفتحة البوابة'),
        M('gate-right', 1.05, .1, 'the right side of the gate opening', 'الجانب الأيمن لفتحة البوابة'),
        M('right-corner', 7.85, .1, 'the outer corner of the gate building, right of the right turret', 'الركن الخارجي لبناء البوابة، إلى يمين البرج الأيمن')]},
    'model': {'origin': 'Middle of the gate opening on the outer face of the gate building, at its sill; +X right as seen by the visitor (west), +Y up, +Z towards the visitor (north)'},
    'notes': [
        N('Box above the gate', 'الصندوق الدفاعي فوق البوابة', 'Defenders could drop things on attackers from here. The brackets are still in place. After 1917 a coat of arms was put above them; it is left out.',
          'كان المدافعون يلقون منه الأشياء على المهاجمين. ما زالت حوامله في مكانها. وُضع فوقها شعار بعد 1917، ولا يظهر هنا.'),
        N('Gate turrets', 'برجا البوابة', 'The right one is wider on purpose: seen from the north-east, where travellers arrived, the gate looks even. A round plate on each carried the name of Sultan al-Ghawri. Today the right one is broken off in steps. The missing tops follow the drawings of 1828 and 1839; the pale top of the left turret today is modern.',
          'البرج الأيمن أعرض عن قصد: فمن الشمال الشرقي، حيث كان يصل المسافرون، تبدو البوابة متناظرة. على كل برج لوحة مستديرة حملت اسم السلطان الغوري. أعلى البرج الأيمن اليوم متهدّم بشكل متدرّج. الأجزاء العلوية المفقودة تتبع رسوم 1828 و1839، أما أعلى البرج الأيسر الفاتح اللون اليوم فحديث.'),
        N('Gate', 'البوابة', 'A small arched door inside a large arch with stones of two colours. Behind it lie a hall with benches and a room with a low dome. Inscriptions in the hall name Sultan al-Ghawri (1514/15) and Murad III (1587/88). The bands show their place roughly; the text is not copied.',
          'باب مقوّس صغير داخل قوس كبير بحجارة من لونين. خلفه قاعة ذات مقاعد ثم غرفة بقبة منخفضة. تذكر نقوش القاعة السلطان الغوري (1514/15) ومراد الثالث (1587/88). يبيّن الشريطان موضعها تقريبًا، ونصها غير منقول.'),
        N('North-west corner', 'الركن الشمالي الغربي', 'Destroyed by shelling. Roberts drew a square block in 1839, but archaeologists think all corners may have had many-sided towers.',
          'دمّره القصف. رسمه روبرتس سنة 1839 كتلة مربعة، لكن علماء الآثار يرجحون أن كل الأركان كانت لها أبراج مضلّعة.'),
        N('Corner towers', 'الأبراج الركنية', 'They had many sides. The two on the east were rebuilt as round towers later in the 19th century, which is how they look today.',
          'كانت مضلّعة. أُعيد بناء البرجين الشرقيين مستديرين لاحقًا في القرن التاسع عشر، وهكذا يبدوان اليوم.'),
        N('Rooms round the yard', 'الغرف حول الساحة', 'Two floors of rooms for travellers, goods and soldiers. There was a small mosque in the middle of the south side; its prayer niche is shown in simple form. The upper floor and the west rooms are partly guesses.',
          'طابقان من الغرف للمسافرين والبضائع والجنود، ومسجد صغير في وسط الجهة الجنوبية يظهر محرابه بشكل مبسّط. الطابق العلوي والغرف الغربية تخمين جزئيًا.'),
        N('Yard', 'الساحة', 'Pilgrims, animals and goods gathered here. An older inn lies buried below.', 'هنا تجمّع الحجاج والدواب والبضائع. وتحت الأرض خان أقدم مدفون.'),
        N('Walls', 'الأسوار', 'About 57 metres on each side and 1.6 metres thick. Red stones were set in rows among the pale ones on the lower half. Which stones were red is a guess, except in the arch over the gate.',
          'طول كل جانب نحو 57 مترًا والسماكة 1.6 متر. في النصف السفلي صفوف من الحجارة الحمراء بين الفاتحة. مواضعها تخمين، ما عدا قوس البوابة.')],
    'parts': [
        P('Box above the gate', 4.63, 6.85, 27.5, 30.0, -7.6, -6.905),
        P('Gate turrets', -.1, 10.1, 21.9, 26.25, -8.8, -5.45),
        P('Gate turrets', -.1, 10.1, 31.6, 35.6, -8.8, -5.45),
        P('Gate', -.1, 4.62, 26.0, 31.5, -7, 7.95),
        P('Corner towers', -.1, 8.6, 52.9, 61.6, -4.2, 4.6),
        P('Corner towers', -.1, 8.6, 53.1, 61.9, 52.3, 61.1),
        P('Corner towers', -.1, 8.6, -4.3, 4.9, 51.9, 60.7),
        P('North-west corner', -.1, 8.3, -.6, 6.7, -.6, 6.7),
        P('Yard', -.1, .03, -1, 58, -1, 58),
        P('Rooms round the yard', -.1, 7.4, 1.605, 55.395, 1.605, 54.995),
        P('Walls', -.1, 8.9, -1, 58, -7, 58)],
    'timeline': [
        {'date': ('Late 12th or early 13th century', 'أواخر القرن الثاني عشر أو أوائل الثالث عشر'), 'text': ('A first inn is built on this spot.', 'بُني أول خان في هذا الموقع.')},
        {'date': ('About 1515', 'نحو 1515'), 'text': ('The Mamluk sultan al-Ghawri has the present castle built.', 'بُنيت القلعة الحالية بأمر السلطان المملوكي الغوري.')},
        {'date': ('1587/8', '1587/8'), 'text': ('Repairs or completion under the Ottoman sultan Murad III.', 'ترميم أو إكمال في عهد السلطان العثماني مراد الثالث.')},
        {'date': ('1828 and 1839', '1828 و1839'), 'text': ('Léon de Laborde and David Roberts draw the castle. This is the state shown here.', 'رسم ليون دي لابورد وديفيد روبرتس القلعة، وهي الحالة المعروضة هنا.')},
        {'date': ('1911–1917', '1911–1917'), 'text': ('Shelling from the sea destroys the west side and much of the upper floor.', 'دمّر القصف من البحر الجهة الغربية وكثيرًا من الطابق العلوي.')},
        {'date': ('After the war', 'بعد الحرب'), 'text': ('Large parts are rebuilt. The Department of Antiquities has worked on it since 1980.', 'أُعيد بناء أجزاء كبيرة. وتعمل فيها دائرة الآثار منذ 1980.')}],
    'sources': [
        {'title': 'R. al-Shqour, J. De Meulemeester and D. Herremans, Studies in the History and Archaeology of Jordan X (2009), 641–656: survey plan and history', 'url': 'https://publication.doa.gov.jo/uploads/publications/25/SHAJ_10-641-656.pdf'},
        {'title': 'David Roberts, Fortress of Akabah, 28 February 1839 (Library of Congress, public domain)', 'url': 'https://commons.wikimedia.org/wiki/File:Fortress_of_Akabah_Arabia_Petra_Feb._28th_1839_-_David_Roberts,_R.A._LCCN2002717552.jpg'},
        {'title': 'Léon de Laborde, Journey through Arabia Petraea (1836): view of the castle in 1828', 'url': 'https://archive.org/details/b29350025'},
        {'title': 'Museum With No Frontiers, Aqaba Castle', 'url': 'https://islamicart.museumwnf.org/database_item.php?id=monument;ISL;jo;Mon01;29;en'}],
}
