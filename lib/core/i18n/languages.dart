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
  AppLanguage('af', 'Afrikaans', 'Afrikaans'),
  AppLanguage('az', 'Azərbaycanca', 'Azerbaijani'),
  AppLanguage('bg', 'Български', 'Bulgarian'),
  AppLanguage('bn', 'বাংলা', 'Bengali'),
  AppLanguage('bs', 'Bosanski', 'Bosnian'),
  AppLanguage('ca', 'Català', 'Catalan'),
  AppLanguage('cs', 'Čeština', 'Czech'),
  AppLanguage('da', 'Dansk', 'Danish'),
  AppLanguage('el', 'Ελληνικά', 'Greek'),
  AppLanguage('et', 'Eesti', 'Estonian'),
  AppLanguage('fa', 'فارسی', 'Persian', rtl: true),
  AppLanguage('fi', 'Suomi', 'Finnish'),
  AppLanguage('fil', 'Filipino', 'Filipino'),
  AppLanguage('gu', 'ગુજરાતી', 'Gujarati'),
  AppLanguage('he', 'עברית', 'Hebrew', rtl: true),
  AppLanguage('hi', 'हिन्दी', 'Hindi'),
  AppLanguage('hr', 'Hrvatski', 'Croatian'),
  AppLanguage('hu', 'Magyar', 'Hungarian'),
  AppLanguage('hy', 'Հայերեն', 'Armenian'),
  AppLanguage('id', 'Bahasa Indonesia', 'Indonesian'),
  AppLanguage('ja', '日本語', 'Japanese'),
  AppLanguage('ka', 'ქართული', 'Georgian'),
  AppLanguage('kk', 'Қазақша', 'Kazakh'),
  AppLanguage('kn', 'ಕನ್ನಡ', 'Kannada'),
  AppLanguage('ko', '한국어', 'Korean'),
  AppLanguage('lt', 'Lietuvių', 'Lithuanian'),
  AppLanguage('lv', 'Latviešu', 'Latvian'),
  AppLanguage('mk', 'Македонски', 'Macedonian'),
  AppLanguage('ml', 'മലയാളം', 'Malayalam'),
  AppLanguage('mr', 'मराठी', 'Marathi'),
  AppLanguage('ms', 'Bahasa Melayu', 'Malay'),
  AppLanguage('nl', 'Nederlands', 'Dutch'),
  AppLanguage('no', 'Norsk', 'Norwegian'),
  AppLanguage('pa', 'ਪੰਜਾਬੀ', 'Punjabi'),
  AppLanguage('pl', 'Polski', 'Polish'),
  AppLanguage('pt', 'Português', 'Portuguese'),
  AppLanguage('ro', 'Română', 'Romanian'),
  AppLanguage('sk', 'Slovenčina', 'Slovak'),
  AppLanguage('sl', 'Slovenščina', 'Slovenian'),
  AppLanguage('sq', 'Shqip', 'Albanian'),
  AppLanguage('sr', 'Srpski', 'Serbian'),
  AppLanguage('sv', 'Svenska', 'Swedish'),
  AppLanguage('sw', 'Kiswahili', 'Swahili'),
  AppLanguage('ta', 'தமிழ்', 'Tamil'),
  AppLanguage('te', 'తెలుగు', 'Telugu'),
  AppLanguage('th', 'ไทย', 'Thai'),
  AppLanguage('uk', 'Українська', 'Ukrainian'),
  AppLanguage('ur', 'اردو', 'Urdu', rtl: true),
  AppLanguage('vi', 'Tiếng Việt', 'Vietnamese'),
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
