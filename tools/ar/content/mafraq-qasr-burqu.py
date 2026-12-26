import math

from build_mafraq_qasr_burqu import at

N = lambda en, ar, note_en, note_ar: {'en': en, 'ar': ar, 'note': (note_en, note_ar)}


def M(i, p, r, en, ar):
    x, z = at(p)
    return {'id': i, 'x': round(x, 3), 'y': 0, 'z': round(z, 3), 'radius': r, 'name': (en, ar)}


def Q(name, low, high, p, q, half):
    """Area along the line from p to q on the plan, half metres to each side."""
    (x0, z0), (x1, z1) = at(p), at(q)
    return {'name': name, 'low': low, 'high': high, 'outer': round(math.hypot(x1 - x0, z1 - z0) / 2, 3), 'back': -half, 'front': half,
            'x': round((x0 + x1) / 2, 3), 'z': round((z0 + z1) / 2, 3), 'turn': round(math.degrees(math.atan2(z1 - z0, x1 - x0)), 2)}


ENTRY = {
    'placeId': 'osm-way-1449540816', 'governorate': 'Mafraq',
    'name': ('Qasr Burqu', 'قصر برقع'),
    'period': ('Roman tower with early Islamic rooms, about AD 700', 'برج روماني مع غرف من صدر الإسلام، نحو 700 م'),
    'summary': ('A black tower beside a lake in the basalt desert. It guarded water long before the Umayyad prince al-Walid, a later caliph, left his name here in AD 700. The tower still stands to part of its height; the rooms around it are ruins.',
                'برج أسود بجانب بحيرة في البادية البازلتية. حرس الماء قبل زمن طويل من أن يترك الأمير الأموي الوليد، الذي صار خليفة لاحقًا، اسمه هنا سنة 700 م. ما زال جزء من ارتفاع البرج قائمًا، أما الغرف حوله فأطلال.'),
    'confidence': 'mixed',
    'confidenceNote': ('Measured from a published plan: the lines of the tower, the rooms and the outer wall on the ground. Measured by us on a photograph of 2014, not published: how high the south and east walls of the tower stand. A second photograph agrees within about 5 per cent; the figures published in 1974 are up to 15 per cent higher. Inferred: the full height of the tower, about 13 metres from its buried foot, what lies under the ground and the fallen stones, the doors, the stair, the bank of the basin and the lower 2 metres of the rooms. What stands on the lake side and the north side is less exact. When the guesses are hidden you also see the fallen stones in the tower and along the outer wall: where the heaps lie comes from the photographs, the shape of each stone does not. Hypothetical: how the tower ended at the top, the upper part and the roofs of the rooms and the height of the outer wall. The ground slopes more than shown here.',
                       'مقيس من مخطط منشور: خطوط البرج والغرف والسور على الأرض. قسناه نحن على صورة من عام 2014 ومن دون نشر علمي: ارتفاع ما بقي من جداري البرج الجنوبي والشرقي. تتفق معه صورة ثانية بفارق نحو 5 في المئة، أما الأرقام المنشورة عام 1974 فأعلى بما يصل إلى 15 في المئة. مستنتج: ارتفاع البرج الكامل، نحو 13 مترًا من أسفله المدفون، وما تخفيه الأرض والحجارة المتساقطة، والأبواب والدرج وحافة الحوض والمتران السفليان من الغرف. ارتفاع ما بقي من جهتي البحيرة والشمال أقل دقة. وعند إخفاء الأجزاء المخمَّنة تظهر أيضًا الحجارة المتساقطة داخل البرج وعلى امتداد السور: موضع الأكوام مأخوذ من الصور، أما شكل كل حجر فليس كذلك. افتراضي: شكل نهاية البرج العليا والجزء العلوي من الغرف وأسقفها وارتفاع السور. الأرض أكثر انحدارًا مما يظهر هنا.'),
    'latitude': 32.60835, 'longitude': 37.96214,
    'coordinateSource': 'South-east corner of the tower, from laying the plan over satellite imagery; good to about 3 metres',
    'facadeBearing': 130, 'alertRadius': 250,
    'viewing': {'minMetres': 6, 'maxMetres': 11,
                'hint': ('Stand in the courtyard south-east of the tower, 7 to 11 metres from its tall broken corner. The only door of the tower is on the far side, towards the lake. Loose stones lie everywhere, so find a firm place and stand still. There is probably no phone signal here: open this page before you travel.',
                         'قف في الساحة جنوب شرق البرج على بعد 7 إلى 11 مترًا من ركنه العالي المكسور. باب البرج الوحيد في الجهة الأخرى المطلة على البحيرة. الحجارة السائبة في كل مكان، فاختر مكانًا ثابتًا وقف ساكنًا. غالبًا لا توجد تغطية للهاتف هنا، فافتح هذه الصفحة قبل السفر.')},
    'tracking': 'guided_columns',
    'calibration': {'marks': 'edges', 'floorLandmark': 2, 'landmarks': [
        M('round-room-door', (590, 959), .1, 'the left side of the small door with a cross above it, in the round room on the left', 'الجانب الأيسر للباب الصغير الذي يعلوه صليب، في الغرفة المستديرة إلى اليسار'),
        M('tower-left', (318, 727), .1, 'the left corner of the tower; aim at the edge of the wall, not at the loose stones', 'الركن الأيسر للبرج؛ صوّب نحو حافة الجدار لا نحو الحجارة السائبة'),
        M('tower-middle', (541, 695), .1, 'the tallest corner of the tower, closest to you', 'أعلى أركان البرج، الأقرب إليك'),
        M('tower-right', (499, 392), .1, 'the right corner of the tower; aim at the edge of the wall, not at the loose stones', 'الركن الأيمن للبرج؛ صوّب نحو حافة الجدار لا نحو الحجارة السائبة')]},
    'model': {'origin': 'South-east corner of the tower at the ground of today; +X right as seen by the visitor (north-east), +Y up, +Z towards the visitor (south-east)'},
    'notes': [
        N('Tower', 'البرج', 'Built in the 3rd or early 4th century, with a ground floor and two floors above. One low door on the lake side was its only opening. The inside is not shown.',
          'بُني في القرن 3 أو أوائل القرن 4، بطابق أرضي وطابقين فوقه. كان بابه المنخفض من جهة البحيرة فتحته الوحيدة. لا يظهر داخله هنا.'),
        N('Stone band', 'الحزام الحجري', 'One row of stones stands out from the wall, about 5.5 metres above the ground today.', 'صف واحد من الحجارة بارز عن الجدار على ارتفاع نحو 5.5 أمتار فوق أرض اليوم.'),
        N('Round room', 'الغرفة المستديرة', 'A Greek text and a cross are cut here. It may have belonged to a monastery before AD 700.', 'نُقش هنا نص يوناني وصليب. ربما كانت جزءًا من دير قبل سنة 700 م.'),
        N('Al-Walid\'s stone', 'حجر الوليد', 'The stone above this door names al-Walid and the year 81 of the Hijra, AD 700. It was moved here from another place.',
          'الحجر فوق هذا الباب يذكر الوليد وسنة 81 للهجرة، أي 700 م. نُقل إلى هنا من مكان آخر.'),
        N('Rounded room', 'الغرفة ذات الحنية', 'Either a room to receive guests or a small chapel. Experts disagree.', 'إما غرفة لاستقبال الضيوف أو مصلى مسيحي صغير، والخبراء مختلفون.'),
        N('Rooms', 'الغرف', 'Their roofs were slabs of basalt. How many of them al-Walid built is debated, and later rooms are left out. An outside stair led up to the roofs. The height is a guess.',
          'كانت أسقفها ألواحًا من البازلت. هناك خلاف حول عدد ما بناه الوليد منها، ولا تظهر هنا الغرف الأحدث. كان درج خارجي يؤدي إلى الأسطح. الارتفاع تخمين.'),
        N('Water', 'الماء', 'This basin beside the tower held water. A long wall across the valley held back the water of the lake. That wall is not shown.',
          'كان هذا الحوض بجانب البرج يحفظ الماء. وكان جدار طويل عبر الوادي يحجز ماء البحيرة، ولا يظهر هنا.'),
        N('Outer wall', 'السور', 'About 30 metres on each side with one gate in the north. Its height is a guess. Some later rooms are left out.', 'طول كل جانب نحو 30 مترًا وله بوابة واحدة في الشمال. ارتفاعه تخمين. لا تظهر هنا بعض الغرف الأحدث.')],
    'parts': [
        Q('Water', -.1, .4, (373, 806), (516, 806), 3.8),
        Q('Stone band', 5.38, 5.76, (270, 578), (528, 541), 5.8),
        Q('Tower', -1, 12.4, (290, 575), (528, 544), 5.65),
        Q('Al-Walid\'s stone', -.1, 2.4, (937, 618), (974, 692), .95),
        Q('Round room', -2, 5, (520, 1047), (694, 1047), 3.25),
        Q('Rounded room', -2, 5, (1007, 318), (1007, 450), 2.25),
        Q('Rooms', -2, 5, (776, 70), (1125, 860), 3.8),
        Q('Rooms', -2, 5, (645, 1050), (1200, 810), 2.8),
        {'name': 'Outer wall', 'low': -2, 'high': 5}],
    'timeline': [
        {'date': ('3rd or early 4th century', 'القرن 3 أو أوائل 4'), 'text': ('The tower is built beside the water.', 'بُني البرج بجانب الماء.')},
        {'date': ('Before 700', 'قبل 700'), 'text': ('The round room is added, perhaps by monks.', 'أُضيفت الغرفة المستديرة، ربما على يد رهبان.')},
        {'date': ('700', '700'), 'text': ('Al-Walid, son of the caliph Abd al-Malik, has building work done here. This is the time shown.', 'أمر الوليد بن الخليفة عبد الملك بأعمال بناء هنا، وهو الزمن المعروض.')},
        {'date': ('1380 and 1409', '1380 و1409'), 'text': ('Visitors leave writing on the walls.', 'ترك زوار كتابات على الجدران.')},
        {'date': ('1932', '1932'), 'text': ('An air photograph shows two tall corners. Only one is left today.', 'تُظهر صورة جوية ركنين عاليين. لم يبقَ اليوم سوى واحد.')}],
    'sources': [
        {'title': 'H. Gaube, Annual of the Department of Antiquities of Jordan 19 (1974), 93–100', 'url': 'https://publication.doa.gov.jo/uploads/publications/47/ADAJ_1974_19-93-100.pdf'},
        {'title': 'S. Helms, Antiquaries Journal 71 (1991), 191–215 (summary read; plan seen on nabataea.net)', 'url': 'https://doi.org/10.1017/S000358150008687X'},
        {'title': 'C. Bührig, Archaeology in Jordan 4 (2024), 10–12', 'url': 'https://publications.acorjordan.org/articles/qasr-burqu-settlement-activity-in-the-desert-steppe-regions-in-the-transition-from-the-3rd-to-the-8th-century-ad/'},
        {'title': 'Matson Collection, air view of Qasr Burqu, 1932 (Library of Congress, public domain)', 'url': 'https://commons.wikimedia.org/wiki/Category:Qasr_Burqu'}],
}
