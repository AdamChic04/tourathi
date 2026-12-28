/// What people avoid, and what the dishes usually contain.
enum Avoid { meat, dairy, eggs, gluten, nuts, sesame }

class Dish {
  const Dish(
    this.en,
    this.ar,
    this.say,
    this.whatEn,
    this.whatAr,
    this.contains, [
    this.maybe = const {},
  ]);
  final String en, ar, say, whatEn, whatAr;

  /// Normally in it, and sometimes in it depending on the cook.
  final Set<Avoid> contains, maybe;

  /// 0 fine as usually made, 1 ask first, 2 not suitable.
  int fits(Set<Avoid> avoid) =>
      contains.any(avoid.contains) ? 2 : (maybe.any(avoid.contains) ? 1 : 0);
}

/// How Jordanian dishes are normally made. Every kitchen differs, so the app
/// always asks people with an allergy to check.
class DishGuide {
  DishGuide._();
  static const dishes = <Dish>[
    Dish(
      'Mansaf',
      'منسف',
      'MAN-saf',
      'Lamb in a sauce of dried yogurt (jameed) over rice and thin bread, often with almonds. The national dish.',
      'لحم ضأن بصلصة الجميد فوق الأرز وخبز الشراك، وغالبًا مع اللوز. الطبق الوطني.',
      {Avoid.meat, Avoid.dairy, Avoid.gluten},
      {Avoid.nuts},
    ),
    Dish(
      'Maqluba',
      'مقلوبة',
      'mak-LOO-beh',
      'Rice cooked with fried aubergine, cauliflower and chicken or lamb, then turned upside down. Served with yogurt.',
      'أرز مع الباذنجان والزهرة المقليين والدجاج أو اللحم، يُقلب عند التقديم. يُقدم مع اللبن.',
      {Avoid.meat},
      {Avoid.dairy, Avoid.nuts},
    ),
    Dish(
      'Zarb',
      'زرب',
      'zarb',
      'Bedouin barbecue: meat and vegetables cooked for hours under the sand. The vegetables share the oven with the meat.',
      'شواء بدوي: لحم وخضار تُطهى لساعات تحت الرمل. الخضار في الفرن نفسه مع اللحم.',
      {Avoid.meat},
    ),
    Dish(
      'Msakhan',
      'مسخّن',
      'moo-SAKH-khan',
      'Roast chicken on flatbread with a lot of onion, olive oil and sumac, topped with pine nuts or almonds.',
      'دجاج مشوي على خبز الطابون مع البصل وزيت الزيتون والسماق، ويعلوه الصنوبر أو اللوز.',
      {Avoid.meat, Avoid.gluten},
      {Avoid.nuts},
    ),
    Dish(
      'Sayadieh',
      'صيادية',
      'say-ya-DEE-yeh',
      'Aqaba’s fish with spiced rice and brown onions, often with a sesame sauce.',
      'سمك العقبة مع أرز متبل وبصل محمر، وغالبًا مع صلصة الطحينة.',
      {Avoid.meat},
      {Avoid.sesame, Avoid.nuts},
    ),
    Dish(
      'Galayet bandora',
      'قلاية بندورة',
      'ga-LAI-et ban-DOO-ra',
      'Tomatoes fried slowly with garlic, chilli and olive oil, eaten with bread. Some cooks add meat.',
      'بندورة مقلية ببطء مع الثوم والفلفل وزيت الزيتون، تؤكل بالخبز. يضيف بعضهم اللحم.',
      {},
      {Avoid.meat, Avoid.nuts, Avoid.gluten},
    ),
    Dish(
      'Rashoof',
      'رشوف',
      'ra-SHOOF',
      'A winter soup of lentils, cracked wheat and yogurt.',
      'شوربة شتوية من العدس وجريش القمح واللبن.',
      {Avoid.dairy, Avoid.gluten},
      {Avoid.meat},
    ),
    Dish(
      'Mujaddara',
      'مجدّرة',
      'moo-JAD-da-ra',
      'Lentils and rice under crisp fried onions. Usually vegan.',
      'عدس وأرز مع بصل مقرمش. نباتية عادة.',
      {},
      {Avoid.dairy, Avoid.gluten},
    ),
    Dish(
      'Falafel',
      'فلافل',
      'fa-LAA-fel',
      'Fried balls of chickpeas and herbs. The sandwich adds bread and sesame sauce.',
      'أقراص مقلية من الحمص والأعشاب. يضاف في الساندويش الخبز والطحينة.',
      {},
      {Avoid.gluten, Avoid.sesame},
    ),
    Dish(
      'Hummus',
      'حمّص',
      'HOM-mos',
      'Chickpeas blended with sesame paste, lemon and olive oil.',
      'حمص مطحون مع الطحينة والليمون وزيت الزيتون.',
      {Avoid.sesame},
      {Avoid.meat, Avoid.nuts},
    ),
    Dish(
      'Foul',
      'فول',
      'fool',
      'Warm fava beans with lemon, garlic and olive oil. A common breakfast.',
      'فول ساخن مع الليمون والثوم وزيت الزيتون. فطور شائع.',
      {},
      {Avoid.sesame, Avoid.gluten},
    ),
    Dish(
      'Mutabbal',
      'متبّل',
      'moo-TAB-bal',
      'Smoky aubergine with sesame paste and often yogurt.',
      'باذنجان مشوي مع الطحينة وغالبًا اللبن.',
      {Avoid.sesame},
      {Avoid.dairy, Avoid.nuts},
    ),
    Dish(
      'Fattoush',
      'فتّوش',
      'fat-TOOSH',
      'Salad with sumac and pieces of crisp bread.',
      'سلطة بالسماق وقطع الخبز المقرمش.',
      {Avoid.gluten},
    ),
    Dish(
      'Manaqeesh',
      'مناقيش',
      'ma-na-EESH',
      'Flatbread from the oven with thyme and sesame (zaatar), or with cheese.',
      'خبز من الفرن مع الزعتر والسمسم أو مع الجبن.',
      {Avoid.gluten},
      {Avoid.sesame, Avoid.dairy},
    ),
    Dish(
      'Shawarma',
      'شاورما',
      'sha-WAR-ma',
      'Chicken or beef sliced from a spit into thin bread with garlic sauce or tahini.',
      'دجاج أو لحم من السيخ في خبز رقيق مع الثوم أو الطحينة.',
      {Avoid.meat, Avoid.gluten},
      {Avoid.eggs, Avoid.dairy, Avoid.sesame},
    ),
    Dish(
      'Warak enab',
      'ورق عنب',
      'WA-ra EH-nab',
      'Vine leaves filled with rice, with or without meat. Ask for “siyami”, the version without.',
      'ورق العنب المحشو بالأرز، مع اللحم أو بدونه. اطلب «صيامي» للنوع الخالي منه.',
      {},
      {Avoid.meat},
    ),
    Dish(
      'Knafeh',
      'كنافة',
      'KNAA-feh',
      'Hot sweet cheese under crisp pastry, with syrup and pistachio.',
      'جبن حلو ساخن تحت عجينة مقرمشة مع القطر والفستق.',
      {Avoid.dairy, Avoid.gluten, Avoid.nuts},
    ),
    Dish(
      'Baklava',
      'بقلاوة',
      'bak-LAA-wa',
      'Thin pastry, nuts and syrup.',
      'رقائق عجين ومكسرات وقطر.',
      {Avoid.gluten, Avoid.nuts, Avoid.dairy},
    ),
  ];

  static const names = <Avoid, (String, String, String)>{
    Avoid.meat: (
      'Meat and fish',
      'اللحم والسمك',
      'اللحم أو الدجاج أو السمك أو مرقتها',
    ),
    Avoid.dairy: ('Dairy', 'الألبان', 'الحليب أو الجبن أو اللبن أو السمنة'),
    Avoid.eggs: ('Eggs', 'البيض', 'البيض'),
    Avoid.gluten: ('Wheat', 'القمح', 'القمح أو الخبز أو البرغل'),
    Avoid.nuts: ('Nuts', 'المكسرات', 'المكسرات مثل اللوز والصنوبر والفستق'),
    Avoid.sesame: ('Sesame', 'السمسم', 'السمسم أو الطحينة'),
  };

  /// A sentence to show the waiter, always in Arabic.
  static String card(Set<Avoid> avoid, {required bool allergy}) {
    final list = [
      for (final a in Avoid.values)
        if (avoid.contains(a)) names[a]!.$3,
    ].join('، ولا ');
    return allergy
        ? 'لدي حساسية خطيرة. لا أستطيع أكل $list. هل يحتوي هذا الطعام على شيء منها، أو طُبخ معها؟ شكرًا.'
        : 'من فضلك، أنا لا آكل $list. ما الأطباق المناسبة لي؟ شكرًا.';
  }
}
