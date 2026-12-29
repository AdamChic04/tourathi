/// Every language the app can show, in the order of the language page.
///
/// English and Arabic are written in the code. The languages marked [checked]
/// were written for the app; the others were translated by a computer.
class AppLanguage {
  const AppLanguage(
    this.code,
    this.name,
    this.english, {
    this.checked = false,
    this.rtl = false,
  });

  /// Also the name of the file in assets/i18n.
  final String code;

  /// The language's own name, and its name in English for searching.
  final String name, english;
  final bool checked, rtl;

  bool get builtIn => code == 'en' || code == 'ar';

  /// Written with Arabic letters, which must never be spaced apart.
  bool get arabicScript => rtl && code != 'he' && code != 'yi';
}

const appLanguages = <AppLanguage>[
  AppLanguage('en', 'English', 'English', checked: true),
  AppLanguage('ar', 'العربية', 'Arabic', checked: true, rtl: true),
  AppLanguage('fr', 'Français', 'French', checked: true),
  AppLanguage('de', 'Deutsch', 'German', checked: true),
  AppLanguage('es', 'Español', 'Spanish', checked: true),
  AppLanguage('it', 'Italiano', 'Italian', checked: true),
  AppLanguage('ru', 'Русский', 'Russian', checked: true),
  AppLanguage('zh', '简体中文', 'Chinese (Simplified)', checked: true),
  AppLanguage('zh-Hant', '繁體中文', 'Chinese (Traditional)', checked: true),
  AppLanguage('tr', 'Türkçe', 'Turkish', checked: true),
  AppLanguage('fa', 'فارسی', 'Persian', rtl: true),
  AppLanguage('hi', 'हिन्दी', 'Hindi'),
  AppLanguage('id', 'Bahasa Indonesia', 'Indonesian'),
  AppLanguage('ja', '日本語', 'Japanese'),
  AppLanguage('ko', '한국어', 'Korean'),
  AppLanguage('nl', 'Nederlands', 'Dutch'),
  AppLanguage('pl', 'Polski', 'Polish'),
  AppLanguage('pt', 'Português', 'Portuguese'),
];

/// The language for a saved or phone setting such as "pt-BR" or "zh-Hant-TW".
AppLanguage? appLanguageFor(String? tag) {
  if (tag == null || tag.isEmpty) return null;
  final parts = tag.replaceAll('_', '-').split('-');
  final traditional =
      parts.first == 'zh' &&
      (parts.contains('Hant') ||
          parts.contains('TW') ||
          parts.contains('HK') ||
          parts.contains('MO'));
  const same = {'nb': 'no', 'nn': 'no', 'tl': 'fil', 'iw': 'he', 'in': 'id'};
  final code = traditional ? 'zh-Hant' : same[parts.first] ?? parts.first;
  for (final l in appLanguages) {
    if (l.code == code) return l;
  }
  return null;
}
