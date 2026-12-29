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
  AppLanguage('am', 'አማርኛ', 'Amharic'),
  AppLanguage('as', 'অসমীয়া', 'Assamese'),
  AppLanguage('az', 'Azərbaycanca', 'Azerbaijani'),
  AppLanguage('be', 'Беларуская', 'Belarusian'),
  AppLanguage('bg', 'Български', 'Bulgarian'),
  AppLanguage('bn', 'বাংলা', 'Bengali'),
  AppLanguage('bs', 'Bosanski', 'Bosnian'),
  AppLanguage('ca', 'Català', 'Catalan'),
  AppLanguage('ceb', 'Cebuano', 'Cebuano'),
  AppLanguage('cs', 'Čeština', 'Czech'),
  AppLanguage('cy', 'Cymraeg', 'Welsh'),
  AppLanguage('da', 'Dansk', 'Danish'),
  AppLanguage('el', 'Ελληνικά', 'Greek'),
  AppLanguage('eo', 'Esperanto', 'Esperanto'),
  AppLanguage('et', 'Eesti', 'Estonian'),
  AppLanguage('eu', 'Euskara', 'Basque'),
  AppLanguage('fa', 'فارسی', 'Persian', rtl: true),
  AppLanguage('fi', 'Suomi', 'Finnish'),
  AppLanguage('fil', 'Filipino', 'Filipino'),
  AppLanguage('fy', 'Frysk', 'Frisian'),
  AppLanguage('ga', 'Gaeilge', 'Irish'),
  AppLanguage('gd', 'Gàidhlig', 'Scottish Gaelic'),
  AppLanguage('gl', 'Galego', 'Galician'),
  AppLanguage('gu', 'ગુજરાતી', 'Gujarati'),
  AppLanguage('ha', 'Hausa', 'Hausa'),
  AppLanguage('he', 'עברית', 'Hebrew', rtl: true),
  AppLanguage('hi', 'हिन्दी', 'Hindi'),
  AppLanguage('hr', 'Hrvatski', 'Croatian'),
  AppLanguage('ht', 'Kreyòl ayisyen', 'Haitian Creole'),
  AppLanguage('hu', 'Magyar', 'Hungarian'),
  AppLanguage('hy', 'Հայերեն', 'Armenian'),
  AppLanguage('id', 'Bahasa Indonesia', 'Indonesian'),
  AppLanguage('ig', 'Igbo', 'Igbo'),
  AppLanguage('is', 'Íslenska', 'Icelandic'),
  AppLanguage('ja', '日本語', 'Japanese'),
  AppLanguage('jv', 'Basa Jawa', 'Javanese'),
  AppLanguage('ka', 'ქართული', 'Georgian'),
  AppLanguage('kk', 'Қазақша', 'Kazakh'),
  AppLanguage('km', 'ខ្មែរ', 'Khmer'),
  AppLanguage('kn', 'ಕನ್ನಡ', 'Kannada'),
  AppLanguage('ko', '한국어', 'Korean'),
  AppLanguage('ku', 'Kurdî', 'Kurdish (Kurmanji)'),
  AppLanguage('ky', 'Кыргызча', 'Kyrgyz'),
  AppLanguage('lb', 'Lëtzebuergesch', 'Luxembourgish'),
  AppLanguage('lo', 'ລາວ', 'Lao'),
  AppLanguage('lt', 'Lietuvių', 'Lithuanian'),
  AppLanguage('lv', 'Latviešu', 'Latvian'),
  AppLanguage('mg', 'Malagasy', 'Malagasy'),
  AppLanguage('mk', 'Македонски', 'Macedonian'),
  AppLanguage('ml', 'മലയാളം', 'Malayalam'),
  AppLanguage('mn', 'Монгол', 'Mongolian'),
  AppLanguage('mr', 'मराठी', 'Marathi'),
  AppLanguage('ms', 'Bahasa Melayu', 'Malay'),
  AppLanguage('mt', 'Malti', 'Maltese'),
  AppLanguage('my', 'မြန်မာ', 'Burmese'),
  AppLanguage('ne', 'नेपाली', 'Nepali'),
  AppLanguage('nl', 'Nederlands', 'Dutch'),
  AppLanguage('no', 'Norsk', 'Norwegian'),
  AppLanguage('or', 'ଓଡ଼ିଆ', 'Odia'),
  AppLanguage('pa', 'ਪੰਜਾਬੀ', 'Punjabi'),
  AppLanguage('pl', 'Polski', 'Polish'),
  AppLanguage('ps', 'پښتو', 'Pashto', rtl: true),
  AppLanguage('pt', 'Português', 'Portuguese'),
  AppLanguage('ro', 'Română', 'Romanian'),
  AppLanguage('rw', 'Ikinyarwanda', 'Kinyarwanda'),
  AppLanguage('sd', 'سنڌي', 'Sindhi', rtl: true),
  AppLanguage('si', 'සිංහල', 'Sinhala'),
  AppLanguage('sk', 'Slovenčina', 'Slovak'),
  AppLanguage('sl', 'Slovenščina', 'Slovenian'),
  AppLanguage('sn', 'chiShona', 'Shona'),
  AppLanguage('so', 'Soomaali', 'Somali'),
  AppLanguage('sq', 'Shqip', 'Albanian'),
  AppLanguage('sr', 'Српски', 'Serbian'),
  AppLanguage('su', 'Basa Sunda', 'Sundanese'),
  AppLanguage('sv', 'Svenska', 'Swedish'),
  AppLanguage('sw', 'Kiswahili', 'Swahili'),
  AppLanguage('ta', 'தமிழ்', 'Tamil'),
  AppLanguage('te', 'తెలుగు', 'Telugu'),
  AppLanguage('tg', 'Тоҷикӣ', 'Tajik'),
  AppLanguage('th', 'ไทย', 'Thai'),
  AppLanguage('tk', 'Türkmençe', 'Turkmen'),
  AppLanguage('tt', 'Татарча', 'Tatar'),
  AppLanguage('ug', 'ئۇيغۇرچە', 'Uyghur', rtl: true),
  AppLanguage('uk', 'Українська', 'Ukrainian'),
  AppLanguage('ur', 'اردو', 'Urdu', rtl: true),
  AppLanguage('uz', 'Oʻzbekcha', 'Uzbek'),
  AppLanguage('vi', 'Tiếng Việt', 'Vietnamese'),
  AppLanguage('xh', 'isiXhosa', 'Xhosa'),
  AppLanguage('yi', 'ייִדיש', 'Yiddish', rtl: true),
  AppLanguage('yo', 'Yorùbá', 'Yoruba'),
  AppLanguage('zu', 'isiZulu', 'Zulu'),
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
