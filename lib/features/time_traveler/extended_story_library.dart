import 'dart:convert';

import 'package:flutter/services.dart';

class ExtendedStoryLibrary {
  static Future<Map<String, dynamic>>? _catalog;

  static Future<List<String>?> paragraphs(String siteId, bool arabic) async {
    try {
      final catalog = await (_catalog ??= _load());
      final entry = catalog[siteId];
      if (entry is! Map) return null;
      final list = entry[arabic ? 'ar' : 'en'];
      if (list is! List || list.any((p) => p is! String)) return null;
      return List<String>.unmodifiable(list.cast<String>());
    } catch (_) {
      return null;
    }
  }

  static Future<Map<String, dynamic>> _load() async =>
      jsonDecode(
            await rootBundle.loadString('assets/data/story_narratives.json'),
          )
          as Map<String, dynamic>;
}
