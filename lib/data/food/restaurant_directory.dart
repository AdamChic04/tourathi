import 'dart:convert';

import 'package:flutter/services.dart';

import '../../core/i18n/translate.dart';
import '../../core/opening_hours.dart';

/// A real place to eat, as mapped by OpenStreetMap contributors. Names stay in
/// the language they were mapped in; nothing is translated or rated.
class Restaurant {
  const Restaurant({
    required this.id,
    required this.area,
    required this.lat,
    required this.lon,
    required this.kind,
    this.en,
    this.ar,
    this.cuisine = const [],
    this.street,
    this.city,
    this.phone,
    this.web,
    this.hours,
    this.chain = false,
    this.vegetarian = false,
    this.pay,
  });
  final String id, area, kind;
  final String? en, ar, street, city, phone, web, hours;

  /// 'cash' only, 'card' accepted, or null when nobody mapped it.
  final String? pay;
  final double lat, lon;
  final List<String> cuisine;
  final bool chain, vegetarian;

  String name(bool arabic) => (arabic ? ar ?? en : en ?? ar)!;
  OpenState? get openNow =>
      OpeningHours.parse(hours)?.stateAt(OpeningHours.jordanNow());

  factory Restaurant.fromJson(Map<String, dynamic> j) => Restaurant(
    id: j['id'] as String,
    en: j['en'] as String?,
    ar: j['ar'] as String?,
    area: j['area'] as String,
    lat: (j['lat'] as num).toDouble(),
    lon: (j['lon'] as num).toDouble(),
    kind: j['kind'] as String,
    cuisine: List<String>.from(j['cuisine'] as List? ?? const []),
    street: j['street'] as String?,
    city: j['city'] as String?,
    phone: j['phone'] as String?,
    web: j['web'] as String?,
    hours: j['hours'] as String?,
    chain: j['chain'] == true,
    vegetarian: j['veg'] == true,
    pay: j['pay'] as String?,
  );
}

/// The 12 governorates as named in the bundled map, in the order shown.
const jordanAreas = <(String, String)>[
  ('Amman', 'عمّان'),
  ('Aqaba', 'العقبة'),
  ("Ma'an", 'معان والبتراء'),
  ('Madaba', 'مادبا'),
  ('Jerash', 'جرش'),
  ('Irbid', 'إربد'),
  ('Ajloun', 'عجلون'),
  ('Balqa', 'البلقاء والسلط'),
  ('Karak', 'الكرك'),
  ('Tafilah', 'الطفيلة'),
  ('Zarqa', 'الزرقاء'),
  ('Mafraq', 'المفرق'),
];

String areaName(String area, bool ar) {
  if (!ar) return area == "Ma'an" ? "Ma'an & Petra" : area;
  return jordanAreas.where((a) => a.$1 == area).firstOrNull?.$2 ?? area;
}

const _cuisines = <String, (String, String)>{
  'regional': ('Local food', 'طعام محلي'),
  'local': ('Local food', 'طعام محلي'),
  'jordanian': ('Jordanian', 'أردني'),
  'arab': ('Arabic', 'عربي'),
  'arabic': ('Arabic', 'عربي'),
  'middle_eastern': ('Middle Eastern', 'شرق أوسطي'),
  'lebanese': ('Lebanese', 'لبناني'),
  'turkish': ('Turkish', 'تركي'),
  'mansaf': ('Mansaf', 'منسف'),
  'falafel': ('Falafel', 'فلافل'),
  'shawarma': ('Shawarma', 'شاورما'),
  'kebab': ('Kebab', 'كباب'),
  'barbecue': ('Grill', 'مشاوي'),
  'grill': ('Grill', 'مشاوي'),
  'chicken': ('Chicken', 'دجاج'),
  'seafood': ('Seafood', 'مأكولات بحرية'),
  'fish': ('Fish', 'أسماك'),
  'burger': ('Burgers', 'برغر'),
  'pizza': ('Pizza', 'بيتزا'),
  'italian': ('Italian', 'إيطالي'),
  'sandwich': ('Sandwiches', 'ساندويش'),
  'coffee_shop': ('Coffee', 'قهوة'),
  'coffee': ('Coffee', 'قهوة'),
  'tea': ('Tea', 'شاي'),
  'juice': ('Juice', 'عصير'),
  'donut': ('Donuts', 'دونات'),
  'ice_cream': ('Ice cream', 'بوظة'),
  'cake': ('Cakes', 'كيك'),
  'sweets': ('Sweets', 'حلويات'),
  'knafeh': ('Knafeh', 'كنافة'),
  'international': ('International', 'عالمي'),
  'american': ('American', 'أمريكي'),
  'chinese': ('Chinese', 'صيني'),
  'indian': ('Indian', 'هندي'),
  'asian': ('Asian', 'آسيوي'),
  'japanese': ('Japanese', 'ياباني'),
  'sushi': ('Sushi', 'سوشي'),
  'thai': ('Thai', 'تايلندي'),
  'mexican': ('Mexican', 'مكسيكي'),
  'french': ('French', 'فرنسي'),
  'mediterranean': ('Mediterranean', 'متوسطي'),
};

String kindLabel(Restaurant r, bool ar) {
  final kinds = {
    for (final c in r.cuisine)
      if (_cuisines[c] case final label?) ar ? label.$2 : tr(label.$1),
  };
  final base = switch (r.kind) {
    'cafe' => ar ? 'مقهى' : tr('Café'),
    'fast_food' => ar ? 'وجبات سريعة' : tr('Quick bites'),
    _ => ar ? 'مطعم' : tr('Restaurant'),
  };
  return [base, ...kinds.take(2)].join(' · ');
}

class RestaurantDirectory {
  RestaurantDirectory._();
  static const assetPath = 'assets/data/jordan_restaurants.json';
  static Future<List<Restaurant>>? _all;

  static Future<List<Restaurant>> load() =>
      _all ??= _read().catchError((Object e, StackTrace s) {
        _all = null; // A failed read must not last until the next start.
        return Future<List<Restaurant>>.error(e, s);
      });

  static Future<List<Restaurant>> _read() async {
    final json =
        jsonDecode(await rootBundle.loadString(assetPath))
            as Map<String, dynamic>;
    final all = [
      for (final r in (json['places'] as List).cast<Map<String, dynamic>>())
        Restaurant.fromJson(r),
    ];
    return List.unmodifiable([
      for (final (area, _) in jordanAreas) ...all.where((r) => r.area == area),
    ]);
  }

  static List<Restaurant> search(
    List<Restaurant> all, {
    String text = '',
    String? area,
    String? kind,
    bool vegetarian = false,
  }) {
    final words = text
        .toLowerCase()
        .split(RegExp(r'\s+'))
        .where((w) => w.isNotEmpty);
    final found = [
      for (final r in all)
        if ((area == null || r.area == area) &&
            (kind == null || r.kind == kind) &&
            (!vegetarian || r.vegetarian) &&
            words.every(
              [
                r.en,
                r.ar,
                r.street,
                r.city,
                areaName(r.area, false),
                areaName(r.area, true),
                kindLabel(r, false),
                kindLabel(r, true),
              ].join(' ').toLowerCase().contains,
            ))
          r,
    ];
    // Places one can call or knows the hours of come first, international
    // chains last. Within each group the order stays alphabetical.
    bool known(Restaurant r) => r.phone != null || r.hours != null;
    return [
      ...found.where((r) => !r.chain && known(r)),
      ...found.where((r) => !r.chain && !known(r)),
      ...found.where((r) => r.chain),
    ];
  }
}
