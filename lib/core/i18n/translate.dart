import 'dart:convert';

import 'package:flutter/services.dart';

import 'languages.dart';

/// The words of the chosen language, for every language except English and
/// Arabic, which are written in the code itself.
///
/// `assets/i18n/en.json` lists the English texts and each other language has a
/// file with the same order, where null means "not translated". See
/// `scripts/translations/README.md` for how the files are made.
class AppWords {
  AppWords._();

  static Map<String, String> _words = const {};
  static AppLanguage _language = appLanguages.first;

  static int _asked = 0;

  static AppLanguage get language => _language;

  /// Whether [en] has a translation in the chosen language.
  static bool has(String en) => _words.containsKey(en);

  /// Reads the words of [language]. Leaves everything as it was, and returns
  /// false, when they cannot be read.
  static Future<bool> use(AppLanguage language, {AssetBundle? bundle}) async {
    final turn = ++_asked;
    var words = const <String, String>{};
    if (!language.builtIn) {
      try {
        final assets = bundle ?? rootBundle;
        final files = await Future.wait([
          assets.loadString('assets/i18n/en.json', cache: false),
          assets.loadString('assets/i18n/${language.code}.json', cache: false),
        ]);
        final en = jsonDecode(files[0]) as List;
        final to = jsonDecode(files[1]) as List;
        if (en.length != to.length) return false;
        words = {
          for (final (i, text) in to.indexed)
            if (text is String) en[i] as String: text,
        };
      } catch (_) {
        return false;
      }
    }
    // Someone chose another language while this one was being read.
    if (turn != _asked) return false;
    _words = words;
    _language = language;
    return true;
  }
}

final _slot = RegExp(r'\{(\d)\}');

/// [en] in the chosen language, or [en] itself when there is no translation.
/// `{0}`, `{1}`… are replaced by [values].
String tr(String en, [List<Object?> values = const []]) {
  final text = AppWords._words[en] ?? en;
  if (values.isEmpty) return text;
  return text.replaceAllMapped(_slot, (m) {
    final i = int.parse(m[1]!);
    return i < values.length ? '${values[i]}' : m[0]!;
  });
}

String? trOrNull(String? en) => en == null ? null : tr(en);

/// For allergies and other words where a mistake can hurt someone: next to a
/// computer's translation the English word is shown as well.
String trSafe(String en) {
  final text = tr(en);
  return AppWords.language.checked || text == en ? text : '$text ($en)';
}
