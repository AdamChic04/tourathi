N = lambda en, ar, note_en, note_ar: {'en': en, 'ar': ar, 'note': (note_en, note_ar)}
M = lambda i, x, z, r, en, ar: {'id': i, 'x': x, 'y': 0, 'z': z, 'radius': r, 'name': (en, ar)}
S = .5 ** .5


def P(name, low, high, x0, x1, z0, z1):
    """Area in metres of the plan: x from the north-west corner along the north side, z along the west side."""
    x, z = (x0 + x1) / 2 - 62.5, (z0 + z1) / 2
    half = (z1 - z0) / 2
    return {'name': name, 'low': low, 'high': high, 'outer': (x1 - x0) / 2, 'back': -half, 'front': half,
            'x': round(-S * x - S * z, 4), 'z': round(S * x - S * z, 4), 'turn': 135}


ENTRY = {
    'placeId': 'mafraq-dayr-al-kahf', 'governorate': 'Mafraq',
    'name': ('Roman Fort of Dayr al-Kahf', 'حصن دير الكهف الروماني'),
    'period': ('Late Roman, AD 306', 'روماني متأخر، 306 م'),
    'summary': ('A black basalt fort on the desert frontier of the Roman Empire, about 60 metres long on each side. Its five towers, barracks and gate stand complete again here.',
                'حصن من البازلت الأسود على الحدود الصحراوية للإمبراطورية الرومانية، طول كل جانب نحو 60 مترًا. تعود هنا أبراجه الخمسة وثكناته وبوابته كاملة.'),
    'confidence': 'mixed',
    'confidenceNote': ('Known from surveys: the plan, the five towers, the rooms and the width of the gate. The figures come from a modern drawing that combines two surveys. What stands of the north-east tower was read from one photograph of 2013. For the other walls only the line on the ground is known. Inferred: their heights, taken from Qasr Bshir, a better preserved fort of the same time, the arches in the rooms and the cover of the water tank. Hypothetical: the battlements, the upper windows, the doors of the gate and the south-east corner above the ground. The whole model has not been compared with a photograph of the site.',
                       'معروف من المسوحات: المخطط والأبراج الخمسة والغرف وعرض البوابة. الأرقام مأخوذة من رسم حديث يجمع بين مسحين. قُرئ ما بقي قائمًا من البرج الشمالي الشرقي من صورة واحدة من عام 2013. أما بقية الجدران فلا يُعرف منها إلا خطها على الأرض. مستنتج: ارتفاعاتها، من قصر بشير وهو حصن من الفترة نفسها محفوظ بشكل أفضل، وأقواس الغرف وغطاء خزان الماء. افتراضي: الشرّافات المسننة والنوافذ العلوية ومصراعا البوابة والركن الجنوبي الشرقي فوق الأرض. لم يُقارن النموذج كاملًا بصورة من الموقع.'),
    'latitude': 32.281336, 'longitude': 36.838369,
    'coordinateSource': 'Outer corner of the north-east tower, from the outline in OpenStreetMap (way 330177138) and Esri World Imagery, read 2026-12-25; good to about 3 metres',
    'facadeBearing': 62, 'alertRadius': 150,
    'viewing': {'minMetres': 14, 'maxMetres': 40,
                'hint': ('Go to the tall tower at the north end of the side that faces the road. Stand 15 to 30 metres from its outer corner, so that you see two of its sides. Watch out for cars, and keep away from loose walls.',
                         'اذهب إلى البرج المرتفع في الطرف الشمالي من الجهة المقابلة للطريق. قف على بعد 15 إلى 30 مترًا من ركنه الخارجي بحيث ترى جانبين منه. انتبه للسيارات وابتعد عن الجدران غير الثابتة.')},
    'tracking': 'guided_columns',
    'calibration': {'marks': 'edges', 'floorLandmark': 2, 'landmarks': [
        M('tower-left', -6.081, -6.081, .1, 'the left corner of the tower', 'الركن الأيسر للبرج'),
        M('tower-opening', -1.930, -1.930, .47, 'the middle of the narrow opening low in the tower’s left side', 'منتصف الفتحة الضيقة أسفل الجانب الأيسر للبرج'),
        M('tower-front', 0, 0, .1, 'the corner of the tower nearest to you', 'ركن البرج الأقرب إليك'),
        M('tower-right', 6.470, -6.470, .1, 'the right corner of the tower', 'الركن الأيمن للبرج')],
        # The marks and two points along the walls, so that small anchor movements swing the far end less.
        'anchors': [[-6.081, 0, -6.081], [0, 0, 0], [6.47, 0, -6.47], [-8.98, 0, -10.82], [8.94, 0, -10.85]]},
    'model': {'origin': 'Outer corner of the north-east tower on the ground; +Z points away from the fort along the diagonal (062 degrees), +X to the visitor’s right, +Y up'},
    'notes': [
        N('Battlements', 'الشرّافات المسننة', 'Nothing of them was recorded here. Qasr Bshir, a similar fort, had them.', 'لم يُسجَّل منها شيء هنا، لكنها وُجدت في قصر بشير المشابه.'),
        N('North-east tower', 'البرج الشمالي الشرقي', 'The best preserved part of the fort. Sources give three storeys for the towers. The full height of about 10 metres is taken from Qasr Bshir.',
          'أفضل أجزاء الحصن حفظًا. تذكر المصادر أن الأبراج من ثلاثة طوابق. الارتفاع الكامل، نحو 10 أمتار، مأخوذ من قصر بشير.'),
        N('Towers', 'الأبراج', 'Three stand at the corners and two in the middle of the north and west sides. Each had a cross wall with small stairs inside.',
          'ثلاثة عند الأركان واثنان في منتصف الجهتين الشمالية والغربية. في داخل كل برج جدار عرضي ودرج صغير.'),
        N('Gate', 'البوابة', 'The only gate was 2.40 metres wide and led through a passage room. It was still well preserved in 1904 and is now gone. It had an arch. Its height is a guess.',
          'كان عرض البوابة الوحيدة 2.40 متر وتؤدي إلى غرفة مرور. كانت محفوظة جيدًا سنة 1904 واختفت اليوم. كان لها قوس، أما ارتفاعه فتخمين.'),
        N('South-east corner', 'الركن الجنوبي الشرقي', 'No real tower stood here, only a thicker corner built against a small older fort. Its height is not known.',
          'لم يكن هنا برج حقيقي، بل ركن أسمك بُني ملاصقًا لحصن صغير أقدم. ارتفاعه غير معروف.'),
        N('Barracks', 'الثكنات', 'Pairs of rooms, one behind the other, ran along all four sides. Travellers described two storeys and ceilings of long basalt slabs. The upper windows are guesses.',
          'امتدت أزواج من الغرف، إحداها خلف الأخرى، على الجهات الأربع. وصف رحالة طابقين وأسقفًا من ألواح بازلتية طويلة. النوافذ العلوية تخمين.'),
        N('Arches', 'الأقواس', 'Stone arches crossed the rooms and carried the long slabs of the ceiling. One such arch still stands in the ruin.',
          'امتدت أقواس حجرية عبر الغرف وحملت ألواح السقف الطويلة. ما زال أحد هذه الأقواس قائمًا بين الأطلال.'),
        N('Water', 'الماء', 'This tank in the yard is older than the large fort. A second one, 6 metres wide inside, was built outside the wall in the south-west. It is not shown.',
          'هذا الخزان في الساحة أقدم من الحصن الكبير. وبُني خزان ثانٍ عرضه من الداخل 6 أمتار خارج السور في الجنوب الغربي، ولا يظهر هنا.'),
        N('Outer wall', 'السور الخارجي', 'About 1.5 metres thick, built of basalt blocks with lime mortar. Soldiers could walk along the top. In the south-east, fine stonework of a smaller fort was reused.',
          'سماكته نحو 1.5 متر، مبني من كتل بازلتية بملاط جيري. كان الجنود يمشون على أعلاه. وفي الجنوب الشرقي أُعيد استخدام جدران متقنة من حصن أصغر.'),
        N('Courtyard', 'الساحة', 'One large open yard. Later a church was built in it, and older walls stood on one side. They are left out here.',
          'ساحة واحدة كبيرة مكشوفة. بُنيت فيها لاحقًا كنيسة، وكانت في جانب منها جدران أقدم، ولا تظهر هنا.')],
    'parts': [
        {'name': 'Battlements', 'low': 9.33, 'high': 20},
        P('North-east tower', -.1, 9.4, 53.3, 62.6, -.1, 8.7),
        P('Towers', -.1, 9.4, -.1, 9.0, -.1, 9.0),
        P('Towers', -.1, 9.4, 27.4, 36.2, -.1, 8.8),
        P('Towers', -.1, 9.4, .9, 10.6, 26.0, 34.5),
        P('Towers', -.1, 9.4, 1.4, 10.8, 51.9, 61.0),
        {'name': 'Battlements', 'low': 5.74, 'high': 9.4},
        P('South-east corner', -.1, 5.8, 45.7, 62.6, 58.55, 61.0),
        P('South-east corner', -.1, 5.8, 59.7, 62.6, 50.7, 61.0),
        P('Gate', -.1, 3.6, 51.8, 61.3, 27.25, 32.5),
        P('Water', -.1, .7, 39.1, 46.1, 35.7, 41.6),
        P('Arches', -.1, 2.31, 53.65, 59.74, 9.0, 27.2), P('Arches', -.1, 2.31, 53.65, 59.74, 32.6, 51.9),
        P('Courtyard', -.1, .03, -1, 63, -1, 62),
        P('Barracks', -.1, 5.5, 3.76, 59.74, 2.81, 58.64),
        P('Outer wall', -.1, 5.8, -1, 63, -1, 62),
    ],
    'timeline': [
        {'date': ('Soon after AD 200', 'بعد سنة 200 م بقليل'), 'text': ('A small fort about 28 metres wide probably stands in the south-east part.', 'على الأرجح وقف في الجزء الجنوبي الشرقي حصن صغير عرضه نحو 28 مترًا.')},
        {'date': ('306', '306'), 'text': ('The large fort shown here is built, according to a Latin inscription.', 'بُني الحصن الكبير المعروض هنا بحسب نقش لاتيني.')},
        {'date': ('367–375', '367–375'), 'text': ('Another inscription records work on the fort.', 'يسجل نقش آخر أعمالًا في الحصن.')},
        {'date': ('Later', 'لاحقًا'), 'text': ('A church is built in the yard.', 'بُنيت كنيسة في الساحة.')},
        {'date': ('1904', '1904'), 'text': ('Howard Butler’s team measures the fort. By 1950 all its inscriptions had disappeared.', 'قاس فريق هوارد بتلر الحصن. وبحلول 1950 اختفت كل نقوشه.')}],
    'sources': [
        {'title': 'Phase plan with dimensions, after H. C. Butler (1909) and I. Arce (2010), Wikimedia Commons, CC BY-SA 3.0', 'url': 'https://commons.wikimedia.org/wiki/File:Kastell_Deir_el-Kahf,_jordanischer_Limes_Arabicus.svg'},
        {'title': 'Deir el-Kahf, German Wikipedia, citing Kennedy, Butler, Dussaud and Macler, and Arce', 'url': 'https://de.wikipedia.org/wiki/Deir_el-Kahf'},
        {'title': 'UNESCO tentative list, Qasr Bshir: heights used for comparison', 'url': 'https://whc.unesco.org/en/tentativelists/1553'},
        {'title': 'Photograph of the east side by Bashar Tabbah, 2013 (Wikimedia Commons, CC BY-SA 4.0): used for what stands of the north-east tower and its two openings', 'url': 'https://commons.wikimedia.org/wiki/File:Qasr_Deir_Al_Kahf.jpg'}],
}
