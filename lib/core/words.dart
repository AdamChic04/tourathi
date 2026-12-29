import 'package:flutter/widgets.dart';
import 'package:provider/provider.dart';

import 'i18n/translate.dart';
import 'providers/app_provider.dart';

/// Short access to the current language. `read` is for callbacks, `words` for
/// build methods, which must follow a language change.
extension Words on BuildContext {
  bool get isArabicNow => read<AppProvider>().isArabic;
  String say(String en, String ar) => isArabicNow ? ar : tr(en);
}
