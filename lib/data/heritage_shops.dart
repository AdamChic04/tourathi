import 'dart:convert';

import 'package:flutter/services.dart';

/// A gift or craft shop a visitor can reach at, or right next to, a site.
class HeritageShop {
  const HeritageShop({
    required this.number,
    required this.where,
    required this.area,
    required this.placeId,
    required this.name,
    required this.nameAr,
    required this.text,
    required this.textAr,
    required this.sources,
  });

  final int number;

  /// 'inside' the site, in a 'venue', at its 'entrance' or 'nearby'.
  final String where;
  final String area, placeId, name, nameAr, text, textAr;
  final List<Uri> sources;

  factory HeritageShop.fromJson(Map<String, dynamic> j) => HeritageShop(
    number: j['no'] as int,
    where: j['kind'] as String,
    area: j['area'] as String,
    placeId: j['place_id'] as String,
    name: j['name'] as String,
    nameAr: j['name_ar'] as String,
    text: j['text'] as String,
    textAr: j['text_ar'] as String,
    sources: [for (final u in j['sources'] as List) Uri.parse(u as String)],
  );

  static const assetPath = 'assets/data/heritage_shops.json';
  static Future<List<HeritageShop>>? _all;

  static Future<List<HeritageShop>> load() =>
      _all ??= _read().catchError((Object e, StackTrace s) {
        _all = null; // A failed read must not last until the next start.
        return Future<List<HeritageShop>>.error(e, s);
      });

  static Future<List<HeritageShop>> _read() async {
    final json =
        jsonDecode(await rootBundle.loadString(assetPath))
            as Map<String, dynamic>;
    return List.unmodifiable([
      for (final s in (json['shops'] as List).cast<Map<String, dynamic>>())
        HeritageShop.fromJson(s),
    ]);
  }
}
