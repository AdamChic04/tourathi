import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import '../../core/auth/sign_in_gate.dart' show showNotice;
import '../../core/i18n/languages.dart';
import '../../core/i18n/translate.dart';
import '../../core/providers/app_provider.dart';
import '../../core/widgets/app_back_leading.dart';

/// Every language of the app, each under its own name.
class LanguageScreen extends StatefulWidget {
  const LanguageScreen({super.key});

  @override
  State<LanguageScreen> createState() => _LanguageScreenState();
}

class _LanguageScreenState extends State<LanguageScreen> {
  String _query = '';

  Future<void> _choose(AppLanguage language) async {
    final done = await context.read<AppProvider>().setLanguage(language);
    if (!done && mounted) {
      showNotice(
        context,
        'Could not change the language. Try again.',
        'تعذر تغيير اللغة. حاول مجددًا.',
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    final app = context.watch<AppProvider>();
    final ar = app.isArabic;
    final q = _query.trim().toLowerCase();
    final found = [
      for (final l in appLanguages)
        if (q.isEmpty ||
            l.name.toLowerCase().contains(q) ||
            l.english.toLowerCase().contains(q) ||
            l.code == q)
          l,
    ];
    final ours = found.where((l) => l.checked).toList();
    final others = found.where((l) => !l.checked).toList();
    return Scaffold(
      appBar: AppBar(
        leading: appBackLeading(context),
        title: Text(ar ? 'اللغة' : tr('Language')),
      ),
      body: SafeArea(
        child: Center(
          child: ConstrainedBox(
            constraints: const BoxConstraints(maxWidth: 720),
            child: Column(
              children: [
                Padding(
                  padding: const EdgeInsets.fromLTRB(16, 8, 16, 8),
                  child: TextField(
                    key: const Key('language_search'),
                    onChanged: (v) => setState(() => _query = v),
                    decoration: InputDecoration(
                      prefixIcon: const Icon(Icons.search_rounded),
                      hintText: ar ? 'ابحث عن لغة' : tr('Search languages'),
                    ),
                  ),
                ),
                Expanded(
                  child: ListView(
                    children: [
                      for (final l in ours) _tile(l, app.language),
                      if (others.isNotEmpty)
                        Padding(
                          padding: const EdgeInsets.fromLTRB(16, 18, 16, 6),
                          child: Text(
                            ar
                                ? 'ترجمة آلية: قد تجد فيها أخطاء. أسماء الأماكن ومنشورات الناس تبقى كما كُتبت.'
                                : tr(
                                  'Translated automatically, so you may see mistakes. Place names and people’s posts stay as written.',
                                ),
                            key: const Key('language_automatic'),
                            style: Theme.of(context).textTheme.bodySmall,
                          ),
                        ),
                      for (final l in others) _tile(l, app.language),
                      if (found.isEmpty)
                        Padding(
                          padding: const EdgeInsets.all(32),
                          child: Text(
                            ar
                                ? 'لا توجد لغة بهذا الاسم.'
                                : tr('No language with this name.'),
                            textAlign: TextAlign.center,
                          ),
                        ),
                    ],
                  ),
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }

  Widget _tile(AppLanguage l, AppLanguage current) {
    final chosen = l.code == current.code;
    return ListTile(
      key: ValueKey('language_${l.code}'),
      selected: chosen,
      title: Text(
        l.name,
        style: const TextStyle(fontWeight: FontWeight.w600),
      ),
      subtitle: l.name == l.english ? null : Text(l.english),
      trailing: chosen ? const Icon(Icons.check_rounded) : null,
      onTap: chosen ? null : () => _choose(l),
    );
  }
}
