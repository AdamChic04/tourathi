"""Facts about the Temple of Artemis, Jerash, shared by the Blender build and
the app exporter: published dimensions, labels, narration, sources and the
assumptions behind the reconstruction.

Coordinates here are the app's: metres, +y up, origin at the centre of the
bottom step of the front (east) staircase, +z toward a visitor in the
courtyard, +x to the visitor's right (north) when facing the temple.
"""

# Published dimensions (see SOURCES); derived values are marked.
PODIUM_H = 4.3          # "a little more than 4 m high"
PODIUM_W = 22.0         # podium 22-23 x 40 m
PODIUM_L = 40.0
COLUMN_H = 13.2         # 13.20 m
COLUMN_D = 1.5          # about 1.5 m lower diameter
SPACING = 3.7           # derived: 6 x 11 colonnade fitted to the podium
STAIR_D = 4.9           # derived: 14 risers of ~0.31 m
ENTAB_H = 3.1           # derived: about a quarter of the column height

XS = [-9.25 + SPACING * i for i in range(6)]
ROW0_Z = -STAIR_D - 1.75
def row_z(i: int) -> float:
    return ROW0_Z - SPACING * i

PODIUM_Z0 = -STAIR_D
PODIUM_Z1 = -STAIR_D - PODIUM_L
TOP = PODIUM_H                       # stylobate level
COL_TOP = TOP + COLUMN_H             # 17.5 m
ROOF_Y = COL_TOP + ENTAB_H           # 20.6 m

CELLA_X = 6.6       # outer face of cella side walls
WALL_T = 1.3
DOOR_WALL_Z = -17.0
ANTA_END_Z = -13.4
BACK_WALL_Z = -41.4
BACK_T = 1.5


CELLA_X = 6.6       # outer face of the cella side walls (derived)
WALL_T = 1.3
DOOR_WALL_Z = -17.0
ANTA_END_Z = -13.4
BACK_WALL_Z = -41.4
BACK_T = 1.5
DOOR_HALF_W = 2.4
DOOR_H = 8.6

ALTAR_X, ALTAR_Z, ALTAR_SIDE = 6.0, 24.0, 12.0
TEMENOS_LEN, TEMENOS_W = 162.0, 123.0
GUIDE_POS = (-12.5, 0.0, 3.0)

LABELS = [
    ("porch-columns", (XS[0], COL_TOP + 1.0, row_z(0)),
     "Porch columns", "أعمدة الرواق",
     "Twelve Corinthian columns about 13 m tall were raised in the porch. Eleven still stand.",
     "أقيم في الرواق اثنا عشر عمودًا كورنثيًا يبلغ ارتفاع كل منها نحو ثلاثة عشر مترًا، ولا يزال أحد عشر منها قائمًا.",
     "today"),
    ("capital", (XS[2], COL_TOP + 0.3, row_z(0) + 1.2),
     "Corinthian capital", "تاج كورنثي",
     "The capitals are well preserved and bear the signature of Hygeinos, the contractor who carved the columns.",
     "التيجان محفوظة جيدًا وتحمل توقيع هيجينوس، المتعهد الذي نحت الأعمدة.",
     "today"),
    ("missing-column", (XS[3], TOP + 2.0, row_z(2)),
     "The missing column", "العمود المفقود",
     "Only its base remains. Which position it held is approximated in this model.",
     "لم يبق منه إلا قاعدته. موضعه في هذا النموذج تقريبي.",
     "restored"),
    ("podium", (PODIUM_W / 2 + 0.4, 2.5, -24.0),
     "Podium", "المنصة",
     "The temple stands on a podium a little more than 4 m high, built over vaulted chambers.",
     "يقوم المعبد على منصة يزيد ارتفاعها قليلًا على أربعة أمتار، بُنيت فوق غرف مقببة.",
     "today"),
    ("cella", (CELLA_X + 0.3, TOP + 9.0, -30.0),
     "Cella", "قدس المعبد",
     "The inner hall. Its walls were once clad in coloured marble. An earthquake in the 12th or 13th century brought down their upper half.",
     "القاعة الداخلية. كانت جدرانها مكسوة بالرخام الملون، وأسقط زلزال في القرن الثاني عشر أو الثالث عشر نصفها العلوي.",
     "today"),
    ("thalamos", (0.0, TOP + 9.6, BACK_WALL_Z + BACK_T + 0.5),
     "Thalamos", "مقام التمثال",
     "An arched niche at the back of the cella held the statue of the goddess.",
     "كان التجويف المقوس في صدر القاعة يضم تمثال الإلهة.",
     "today"),
    ("door", (0.0, TOP + 9.8, DOOR_WALL_Z + 0.6),
     "Great doorway", "البوابة الكبرى",
     "The doorway's cornice was later taken down and replaced with plain jambs.",
     "أُزيل إفريز البوابة لاحقًا واستُبدل بدعامات بسيطة.",
     "restored"),
    ("planned-ring", (XS[-1], COL_TOP + 1.0, row_z(6)),
     "Planned colonnade", "الرواق المخطط",
     "The plan called for 32 columns around the temple, but the temple was never finished. These columns were never built.",
     "نصّ التصميم على اثنين وثلاثين عمودًا حول المعبد، لكن المعبد لم يكتمل، ولم تُبنَ هذه الأعمدة قط.",
     "planned"),
    ("altar", (6.0, 3.4, 24.0),
     "Altar", "المذبح",
     "A square altar, 12 m on each side, stood 18 m in front of the temple steps, north of the temple's axis.",
     "كان المذبح مربعًا طول ضلعه اثنا عشر مترًا، ويقع على بعد ثمانية عشر مترًا أمام درج المعبد، إلى الشمال من محوره.",
     "restored"),
    ("temenos", (-40.0, 10.5, 30.0),
     "Sacred courtyard", "الساحة المقدسة",
     "The temple stood in a courtyard of about 162 by 123 m, framed by colonnades.",
     "قام المعبد في ساحة مساحتها نحو 162 في 123 مترًا، تحيط بها الأروقة.",
     "sanctuary"),
]

GUIDE_SCRIPT = {
    "en": [
        "Welcome to the Temple of Artemis, the heart of ancient Gerasa. Artemis was the city's patron goddess. Her sanctuary was dedicated around AD 150 and was probably completed about thirty years later.",
        "You are standing in her sacred courtyard, about 162 by 123 metres, once framed by colonnades. In front of the steps stood a great square altar, 12 metres on each side.",
        "The temple rises on a podium a little more than four metres high, built over vaulted chambers. Twelve Corinthian columns, each about thirteen metres tall, were raised in its porch. Eleven still stand. Their capitals carry the signature of Hygeinos, the contractor who carved them.",
        "The plan called for thirty-two columns all around the temple, but the temple was never finished. In this reconstruction, the columns that were planned but never built appear in a pale tone.",
        "Inside, the walls of the cella were once clad in coloured marble, and an arched niche at the back held the statue of the goddess. An earthquake in the twelfth or thirteenth century brought down the upper half of the walls. Slide the control to compare the temple today with how it may have looked.",
    ],
    "ar": [
        "أهلًا بك في معبد أرتميس، قلب مدينة جراسا القديمة. كانت أرتميس الإلهة الحامية للمدينة، وقد كُرّس معبدها نحو عام 150 للميلاد، واكتمل على الأرجح بعد ذلك بنحو ثلاثين عامًا.",
        "أنت تقف الآن في ساحتها المقدسة التي تبلغ مساحتها نحو 162 في 123 مترًا، وكانت تحيط بها الأروقة. وأمام الدرج كان يقوم مذبح مربع كبير، طول ضلعه اثنا عشر مترًا.",
        "يرتفع المعبد على منصة يزيد ارتفاعها قليلًا على أربعة أمتار، بُنيت فوق غرف مقببة. وأقيم في رواقه اثنا عشر عمودًا كورنثيًا، يبلغ ارتفاع كل منها نحو ثلاثة عشر مترًا، ولا يزال أحد عشر منها قائمًا. وتحمل تيجانها توقيع هيجينوس، المتعهد الذي نحتها.",
        "نصّ التصميم على اثنين وثلاثين عمودًا حول المعبد، لكن المعبد لم يكتمل قط. وفي هذه المحاكاة، تظهر الأعمدة التي خُطط لها ولم تُبنَ بلون باهت.",
        "في الداخل، كانت جدران القاعة مكسوة بالرخام الملون، وكان التجويف المقوس في صدرها يضم تمثال الإلهة. وأسقط زلزال في القرن الثاني عشر أو الثالث عشر النصف العلوي من الجدران. حرّك المؤشر لتقارن المعبد اليوم بما ربما كان عليه في الماضي.",
    ],
}

SOURCES = [
    {"title": "Temple of Artemis, Jerash (Wikipedia)", "url": "https://en.wikipedia.org/wiki/Temple_of_Artemis,_Jerash",
     "used_for": "6 x 11 design, 11 standing columns 13.20 m high, Hygeinos signature, marble cladding, thalamos niche, flat terrace roof, altar 12 m square 18 m in front of the steps and north of the axis, earthquake damage, never finished"},
    {"title": "The Sanctuary of Artemis, Gerasa (universes.art)", "url": "https://universes.art/en/art-destinations/jordan/jerash/artemis-sanctuary",
     "used_for": "podium a little more than 4 m high, about 23 x 40 m; 12 of 32 planned columns erected"},
    {"title": "Temple of Artemis (Archnet)", "url": "https://www.archnet.org/sites/14885",
     "used_for": "peristyle of 11 by 6 columns; temple on a high platform with vaults; precinct about 160 x 120 m"},
    {"title": "Temple of Artemis (Column of Jerash project, CUNY)", "url": "https://columnofjerash.commons.gc.cuny.edu/temple-of-artemis/",
     "used_for": "dedicated around AD 150/1, probably completed in AD 180; temenos 162 x 123 m"},
    {"title": "Temple of Artemis (Jordan News)", "url": "https://www.jordannews.jo/Section-121/Travel/Temple-of-Artemis-One-of-the-world-s-largest-still-standing-temples-5580",
     "used_for": "column diameter about 1.5 m"},
    {"title": "TouRathi site photographs, 2026-12-25", "url": "",
     "used_for": "unfluted drum shafts, Attic bases on plinths, podium mouldings, standing wall heights, thalamos arch, doorway frame, empty column base"},
]

ASSUMPTIONS = [
    {"en": "Porch layout: 6 columns across the front, 2 flank columns on each side behind them, and 2 between the antae (6 + 4 + 2 = 12). Sources describe the porch differently; check against a published plan.",
     "ar": "ترتيب الرواق: ستة أعمدة في الواجهة، وعمودان على كل جانب خلفها، وعمودان بين الدعامتين (6 + 4 + 2 = 12). تختلف المصادر في وصف الرواق، لذا يجب مطابقته مع مخطط منشور."},
    {"en": "The position of the missing 12th column is approximated.",
     "ar": "موضع العمود الثاني عشر المفقود تقريبي."},
    {"en": "Column spacing (3.7 m), stair depth, cella size, entablature height and door size are derived from the overall dimensions, not measured.",
     "ar": "المسافة بين الأعمدة (3.7 م) وعمق الدرج وحجم القاعة وارتفاع السطح العلوي وحجم البوابة مستنتجة من الأبعاد العامة وليست مقيسة."},
    {"en": "Today's wall heights are estimated from photographs and vary in a simplified, random pattern.",
     "ar": "ارتفاعات الجدران الحالية مقدّرة من الصور وتتفاوت بنمط مبسّط."},
    {"en": "The front staircase is shown across the full facade; today a narrow modern stair stands there.",
     "ar": "يظهر الدرج الأمامي بعرض الواجهة كاملة، أما اليوم فيوجد مكانه درج حديث ضيق."},
    {"en": "The statue's form is interpretive.",
     "ar": "شكل التمثال تخيلي."},
    {"en": "The sanctuary court's orientation, column count per side (36 and 26), column height (8.5 m) and wall are approximate.",
     "ar": "اتجاه الساحة المقدسة وعدد أعمدة كل جانب (36 و26) وارتفاع الأعمدة (8.5 م) والجدار تقريبية."},
]



META = {
        "name": {"en": "Temple of Artemis", "ar": "معبد أرتميس"},
        "place": {"en": "Jerash", "ar": "جرش"},
        "period": {"en": "Roman Gerasa, 2nd century AD", "ar": "جراسا الرومانية، القرن الثاني للميلاد"},
        "origin": {
            "en": "Stand at the foot of the temple's front steps, in the middle, facing the columns. Tap the ground at your feet.",
            "ar": "قف عند أسفل درج المعبد الأمامي، في المنتصف، ووجهك نحو الأعمدة. ثم اضغط على الأرض عند قدميك.",
        },
        "viewpoint": {
            "en": "For the best view, walk back into the courtyard, staying a little to the left of the altar.",
            "ar": "للحصول على أفضل مشهد، عد إلى الخلف في الساحة، مع الابتعاد قليلًا إلى يسار المذبح.",
        },
}
