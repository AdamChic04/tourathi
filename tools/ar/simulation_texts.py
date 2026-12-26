"""Captions of the simulations that are built from tools/ar/simulation_poses.json, in English and Arabic.

aligned    what the visitor sees when the past appears
evidence   what disappears with "Hide the hypothetical parts"; it must match confidenceNote in assets/ar/catalog.json
part       the part opened in the tour, and its evidence: 1 found or standing, .7 worked out, .4 a guess
find       only for monuments the app tries to recognise by itself
"""


def two(en, ar):
    return {'en': en, 'ar': ar}


TEXTS = {
    'petra-treasury': {
        'find': (two('The app recognises the Treasury', 'يتعرف التطبيق على الخزنة'),
                 two('It compares the camera picture with points learned from photos.', 'يقارن صورة الكاميرا بنقاط تعلّمها من الصور.')),
        'aligned': two('The Treasury still stands almost complete. The colours show how it may have looked when it was plastered and painted.',
                       'ما زالت الخزنة قائمة شبه كاملة. تُظهر الألوان كيف ربما بدت حين كانت مكسوّة بالجص وملوّنة.'),
        'part': ('Porch and lower columns', 1),
        'note': two('The recognition step is acted out here. The colours are an AI-assisted illustration: nobody knows which colour was where. Not tested on a phone at the site.',
                    'خطوة التعرف على المعلم تمثيلية هنا. الألوان رسم توضيحي بمساعدة الذكاء الاصطناعي، إذ لا يُعرف موضع كل لون. لم يُختبر ذلك على هاتف في الموقع.'),
    },
    'irbid-gadara-octagonal-church': {
        'aligned': two('Walls and tiled roofs rise around the ring of black columns that stands again today.',
                       'ترتفع الجدران وأسقف القرميد حول حلقة الأعمدة السوداء التي أُعيد نصبها.'),
        'evidence': two('Everything above the six recorded rows of stone is a guess, and so are the arches and the marble inside, so visitors can hide them.',
                        'كل ما يعلو الصفوف الستة الموثقة من الحجارة افتراضي، وكذلك الأقواس والرخام في الداخل، لذلك يمكن إخفاؤها.'),
        'part': ('Ring of columns', 1),
    },
    'madaba-mount-nebo-basilica': {
        'aligned': two('The broken columns reach full height again, and arches, painted walls and a wooden roof close over the nave.',
                       'تعود الأعمدة المكسورة إلى ارتفاعها الكامل، وتعلو الصحنَ أقواسٌ وجدران ملوّنة وسقف خشبي.'),
        'evidence': two('The arches, everything above the columns, the windows and the roofs are guesses, so visitors can hide them.',
                        'الأقواس وكل ما فوق الأعمدة والنوافذ والأسقف افتراضية، لذلك يمكن إخفاؤها.'),
        'part': ('Columns', 1),
    },
    'madaba-machaerus-royal-courtyard': {
        'aligned': two('Columns, covered walks and painted walls return around the open court of Herod’s palace.',
                       'تعود الأعمدة والممرات المسقوفة والجدران الملوّنة حول الساحة المكشوفة في قصر هيرودس.'),
        'evidence': two('The roofs, the upper walls, the doors, the windows and the wall colours are guesses, so visitors can hide them.',
                        'الأسقف والجدران العليا والأبواب والنوافذ وألوان الجدران افتراضية، لذلك يمكن إخفاؤها.'),
        'part': ('Columns', .7),
    },
    'amman-qasr-al-abd': {
        'aligned': two('The upper floor returns above the giant stones, with its columned balcony, eagles and roof.',
                       'يعود الطابق العلوي فوق الحجارة العملاقة، بشرفته ذات الأعمدة ونسوره وسقفه.'),
        'evidence': two('The middle of the long sides upstairs, the roof and the total height are guesses, so visitors can hide them.',
                        'وسط الجانبين الطويلين في الأعلى والسقف والارتفاع الكلي افتراضية، لذلك يمكن إخفاؤها.'),
        'part': ('Lions', 1),
    },
    'irbid-pella-civic-complex-church': {
        'aligned': two('The hall rises again around its columns, with three round recesses, high walls and wooden roofs.',
                       'ترتفع القاعة من جديد حول أعمدتها، بحنياتها الثلاث وجدرانها العالية وأسقفها الخشبية.'),
        'evidence': two('The height of the walls, the arches, the windows and all roofs are guesses, so visitors can hide them.',
                        'ارتفاع الجدران والأقواس والنوافذ وكل الأسقف افتراضية، لذلك يمكن إخفاؤها.'),
        'part': ('Columns', 1),
    },
    'mafraq-dayr-al-kahf-fort': {
        'aligned': two('The black fort stands complete again, with its towers, barracks and gate.',
                       'يقف الحصن الأسود كاملًا من جديد، بأبراجه وثكناته وبوابته.'),
        'evidence': two('The battlements, the shape of the gate and the upper windows are guesses, so visitors can hide them.',
                        'الشرفات الدفاعية وشكل البوابة والنوافذ العلوية افتراضية، لذلك يمكن إخفاؤها.'),
        'part': ('Gate', .7),
    },
    'aqaba-mamluk-castle': {
        'aligned': two('The gate turrets, wall tops and lost corners return, as two artists drew them in 1828 and 1839.',
                       'تعود أبراج البوابة وأعالي الجدران والأركان المفقودة، كما رسمها فنانان في ١٨٢٨ و١٨٣٩.'),
        'evidence': two('The wall tops on the west, south and east, the upper windows and the west rooms are guesses, so visitors can hide them.',
                        'أعالي الجدران في الغرب والجنوب والشرق والنوافذ العلوية والغرف الغربية افتراضية، لذلك يمكن إخفاؤها.'),
        'part': ('Gate', 1),
    },
    'aqaba-wadi-ramm-temple-of-allat': {
        'aligned': two('The open ring of painted columns stands again around the small sacred room.',
                       'تنتصب من جديد حلقة الأعمدة الملوّنة المكشوفة حول الغرفة المقدسة الصغيرة.'),
        'evidence': two('The full height of the columns, their tops, the beam and the colours are guesses, so visitors can hide them.',
                        'الارتفاع الكامل للأعمدة وتيجانها والعارضة والألوان افتراضية، لذلك يمكن إخفاؤها.'),
        'part': ('Sacred room', 1),
    },
    'amman-roman-theatre-stage': {
        'aligned': two('The tall stage building closes the theatre again, opposite the seats that still stand.',
                       'يغلق مبنى المسرح المرتفع المكان من جديد، مقابل المدرجات التي ما زالت قائمة.'),
        'evidence': two('Everything above the first storey and the side walls are guesses, so visitors can hide them.',
                        'كل ما فوق الطابق الأول والجدران الجانبية افتراضي، لذلك يمكن إخفاؤه.'),
        'part': ('Lower columns', .7),
    },
    'tafilah-khirbet-edh-dharih-temple': {
        'aligned': two('The carved front rises to 15 metres again, with its half-columns, zodiac frieze and gable.',
                       'ترتفع الواجهة المنحوتة إلى ١٥ مترًا من جديد، بأنصاف أعمدتها وإفريز الأبراج والجملون.'),
        'evidence': two('The height of the side walls, the inner columns, the roof and the upper rooms are guesses, so visitors can hide them.',
                        'ارتفاع الجدران الجانبية والأعمدة الداخلية والسقف والغرف العليا افتراضية، لذلك يمكن إخفاؤها.'),
        'part': ('Zodiac frieze', .7),
    },
    'tafilah-khirbet-et-tannur-temple': {
        'aligned': two('The carved front with its gods and Victories stands again on the summit, around the open-air altar.',
                       'تقف الواجهة المنحوتة بآلهتها ومنحوتات النصر من جديد على القمة، حول المذبح المكشوف.'),
        'evidence': two('The height of the court walls, the small columns, the side walls and the roofs of the walks are guesses, so visitors can hide them.',
                        'ارتفاع جدران الساحة والأعمدة الصغيرة والجدران الجانبية وأسقف الممرات افتراضية، لذلك يمكن إخفاؤها.'),
        'part': ('Frieze of gods', .7),
    },
    'ajloun-castle': {
        'aligned': two('The towers rise again to the height we think they had.',
                       'ترتفع الأبراج من جديد إلى العلو الذي نرجّحه.'),
        'evidence': two('The height of the western towers, the top of the gate tower and the lower southern wards are guesses, so visitors can hide them.',
                        'ارتفاع الأبراج الغربية وقمة برج البوابة والساحتان الجنوبيتان المنخفضتان افتراضية، لذلك يمكن إخفاؤها.'),
        'part': ('Gate tower', 1),
    },
    'mafraq-qasr-burqu': {
        'aligned': two('The black tower reaches its full height again. The guessed rooms around it are left out here, because they would block the view.',
                       'يعود البرج الأسود إلى ارتفاعه الكامل. لا تظهر هنا الغرف الافتراضية المحيطة به لأنها ستحجب المشهد.'),
        'evidence': two('The top of the tower and the height and roofs of the rooms and the outer wall are guesses, so visitors can hide them.',
                        'قمة البرج وارتفاع الغرف والسور وأسقفها افتراضية، لذلك يمكن إخفاؤها.'),
        'part': ('Tower', 1),
    },
    'karak-castle-reception-hall': {
        'aligned': two('The rough walls get their pale plaster back, with vaults and wooden doors.',
                       'تستعيد الجدران الخشنة جصّها الفاتح، ومعه الأقبية والأبواب الخشبية.'),
        'evidence': two('The wooden doors and the top half metre of the walls are guesses, so visitors can hide them.',
                        'الأبواب الخشبية وأعلى نصف متر من الجدران افتراضية، لذلك يمكن إخفاؤها.'),
        'part': ('Tall niches', 1),
    },
    'maan-shobak-reception-hall': {
        'aligned': two('The fine stonework is complete again, up to the arch where the ruler sat.',
                       'يكتمل البناء الحجري الدقيق من جديد، حتى القوس الذي كان يجلس عنده الحاكم.'),
        'evidence': two('The depth and vault of the ruler’s hall, the floor and the wooden doors are guesses, so visitors can hide them.',
                        'عمق قاعة الحاكم وقبوها والأرضية والأبواب الخشبية افتراضية، لذلك يمكن إخفاؤها.'),
        'part': ('Three arches', 1),
    },
    'maan-jabal-haroun-church': {
        'aligned': two('The church is whole again, with its columns, marble floor and the chapel beside it.',
                       'تعود الكنيسة كاملة، بأعمدتها وأرضيتها الرخامية والمصلى المجاور لها.'),
        'evidence': two('All wall and roof heights, the windows and the roof of the chapel are guesses, so visitors can hide them.',
                        'كل ارتفاعات الجدران والأسقف والنوافذ وسقف المصلى افتراضية، لذلك يمكن إخفاؤها.'),
        'part': ('Columns', 1),
    },
    'ajloun-mar-elias-church': {
        'aligned': two('The great church rises again around the plan and column pieces that were found on the hill.',
                       'ترتفع الكنيسة الكبرى من جديد حول المخطط وقطع الأعمدة التي عُثر عليها على التلة.'),
        'evidence': two('Everything above the columns is a guess, because no height was ever published, so visitors can hide it.',
                        'كل ما فوق الأعمدة افتراضي، إذ لم يُنشر أي ارتفاع، لذلك يمكن إخفاؤه.'),
        'part': ('Main apse', 1),
    },
    'amman-darat-al-funun-church': {
        'aligned': two('Walls, arches and a cross-shaped roof return around the garden’s old columns.',
                       'تعود الجدران والأقواس والسقف الصليبي حول أعمدة الحديقة القديمة.'),
        'evidence': two('The arches, the windows, the porch heights and the roof are guesses, so visitors can hide them.',
                        'الأقواس والنوافذ وارتفاع الرواق والسقف افتراضية، لذلك يمكن إخفاؤها.'),
        'part': ('Columns', 1),
    },
    'madaba-umm-ar-rasas-st-stephen': {
        'aligned': two('Square piers and wide round arches rise again round the famous mosaic floor, which stays as it is.',
                       'ترتفع من جديد الدعامات المربعة والأقواس الواسعة المستديرة حول الأرضية الفسيفسائية الشهيرة التي تبقى كما هي.'),
        'evidence': two('The upper walls, the windows, the roof and the tops of the pulpit and altar are guesses, so visitors can hide them.',
                        'الجدران العليا والنوافذ والسقف وأعلى المنبر والمذبح افتراضية، لذلك يمكن إخفاؤها.'),
        'part': ('Apse', 1),
    },
}
