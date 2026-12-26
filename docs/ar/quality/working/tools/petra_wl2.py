p='C:/Users/ahmad/StudioProjects/tourathi/tools/ar/content/maan-petra-temple-winged-lions.py'; s=open(p,encoding='utf8').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(a,s.count(a)); s=s.replace(a,b)
r("'latitude': 30.3300823, 'longitude': 35.4424319,\n    'coordinateSource': 'OpenStreetMap, not checked against the building'","'latitude': 30.330254, 'longitude': 35.442523,\n    'coordinateSource': 'Origin of the model (middle of the doorway), from the outline in OpenStreetMap (way 206388785) and Esri World Imagery, about 2 metres'")
r("M('platform-right', 3.63, -8.76, .355, 'the column at the front right corner of the raised platform', 'العمود عند الركن الأمامي الأيمن للمنصة المرتفعة')",
  "M('platform-corner', 3.6, -8.5, 0, 'the front right corner of the raised platform, at its foot, just in front of the corner column', 'الركن الأمامي الأيمن للمنصة المرتفعة عند أسفلها، أمام عمود الركن مباشرة')")
r("the beams inside and the roof. The lions are simplified. How","the upper floor with its windows, the beams, the ceiling and the roof. The hall was plastered and painted red, green, yellow, black and white, and the platform had black and white marble, but which colour was where is a guess. So are the size of the wall niches and the pattern of the marble. The lions are simplified. How")
r("والعوارض الداخلية والسقف. الأسود مبسّطة.","والطابق العلوي بنوافذه والعوارض والسقف. كانت القاعة مكسوة بجص ملوّن بالأحمر والأخضر والأصفر والأسود والأبيض، وكان على المنصة رخام أسود وأبيض، لكن توزيع الألوان تخمين، وكذلك حجم حنايا الجدران ونقش الرخام. الأسود مبسّطة.")
r("لـ C. Kanellopoulos","التي نشرها خريسانثوس كانيلوبولوس") if False else None
r("جملون بسيط منخفض بحسب إعادة البناء المنشورة لـ C. Kanellopoulos.","جملون بسيط منخفض بحسب إعادة البناء التي نشرها خريسانثوس كانيلوبولوس.")
r("'What covered the hall is not known. This roof is a guess.', 'لا يُعرف ما الذي غطّى القاعة. هذا السقف تخمين.'","'What covered the hall is not known. This tiled roof is a guess.', 'لا يُعرف ما الذي غطّى القاعة. هذا السقف القرميدي تخمين.'")
r("and they gave the temple its modern name. The lions here are simple shapes.","and they gave the temple its modern name. A lion with spread wings sat at each corner. The lions here are simplified, their colours a guess.")
r("ومنها جاء اسم المعبد الحديث. الأسود هنا أشكال مبسّطة.","ومنها جاء اسم المعبد الحديث. كان على كل ركن أسد باسط جناحيه. الأسود هنا مبسّطة وألوانها تخمين.")
r("with a small stair at each front corner. It was the centre of worship.","with a small stair at each front corner. It was the centre of worship and was paved with black and white marble; this pattern is an example. A canopy probably covered it.")
r("مع درج صغير عند كل ركن أمامي. كانت مركز العبادة.","مع درج صغير عند كل ركن أمامي. كانت مركز العبادة ومبلّطة برخام أسود وأبيض، وهذا النقش مثال فقط. ويُرجَّح أن مظلة كانت تعلوها.")
r("Its walls and columns were covered with painted plaster in bright colours, which is not shown.', 'القاعة مربعة بضلع نحو 17.4 متر. غُطيت جدرانها وأعمدتها بجص ملوّن زاهٍ لا يظهر هنا.'","Its walls and columns were covered with plaster in bright colours, and small niches held figures and offerings. Which colour was where is a guess.', 'القاعة مربعة بضلع نحو 17.4 متر. غُطيت جدرانها وأعمدتها بجص زاهي الألوان، وحملت حنايا صغيرة تماثيل وقرابين. توزيع الألوان تخمين.'")
r("        N('Walls', 'الجدران',","        N('Upper floor', 'الطابق العلوي', 'The excavators thought there was a second floor with windows. Its form is a guess.', 'رأى المنقبون أنه كان هناك طابق ثانٍ بنوافذ. شكله هنا تخمين.'),\n        N('Walls', 'الجدران',")
r("        {'name': 'Porch', 'low': -.02,","        {'name': 'Upper floor', 'low': 6.3, 'high': 12.5, 'outer': 8.1, 'back': -16.3, 'front': -1.45},\n        {'name': 'Porch', 'low': -.02,")
r("        {'date': ('106', '106')","        {'date': ('AD 27/28', '27/28 م'), 'text': ('An inscription found in a side room names year 37 of King Aretas IV.', 'نقش عُثر عليه في غرفة جانبية يذكر السنة 37 من حكم الملك الحارث الرابع.')},\n        {'date': ('106', '106')")
r("('1973', '1973'), 'text': ('Excavations led by Philip Hammond begin.', 'بدأت الحفريات بقيادة فيليب هاموند.')","('1973–1974', '1973–1974'), 'text': ('Survey and first excavations led by Philip Hammond.', 'المسح وأولى الحفريات بقيادة فيليب هاموند.')")
r("    'sources': [\n","""    'sources': [
        {'title': 'ACOR, Excavations: the American Expedition to Petra and beyond: twelve lion columns, two floors, niches, inscription', 'url': 'https://acorjordan.org/excavations-the-american-expedition-to-petra-and-beyond/'},
        {'title': 'Universes in Universe, Temple of the Winged Lions: painted walls, marble on the platform, canopy, windows', 'url': 'https://universes.art/en/art-destinations/jordan/petra/winged-lions-temple/'},
""")
open(p,'w',encoding='utf8',newline='\n').write(s)
