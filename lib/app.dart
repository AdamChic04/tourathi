import 'package:flutter/material.dart';
import 'package:flutter_localizations/flutter_localizations.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';

import 'core/auth/auth_router_refresh.dart';
import 'core/i18n/languages.dart';
import 'core/providers/app_provider.dart';
import 'core/router/app_router.dart';
import 'core/theme/app_colors.dart';
import 'core/theme/app_theme.dart';

class TouRathiApp extends StatefulWidget {
  const TouRathiApp({super.key});

  @override
  State<TouRathiApp> createState() => _TouRathiAppState();
}

/// Bounds the application on ultra-wide displays while allowing each portal
/// to adapt to the available viewport width.
class AppFrame extends StatelessWidget {
  const AppFrame({super.key, required this.child});

  static const maxWidth = 1440.0;
  final Widget child;

  @override
  Widget build(BuildContext context) => LayoutBuilder(
    builder: (context, constraints) {
      final media = MediaQuery.of(context);
      return Container(
        color:
            constraints.maxWidth > 520
                ? const Color(0xFF16251F)
                : AppColors.ivoryWhite,
        alignment: Alignment.center,
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: maxWidth),
          child: MediaQuery(
            data: media.copyWith(
              size: Size(
                media.size.width.clamp(0.0, maxWidth),
                media.size.height,
              ),
            ),
            child: child,
          ),
        ),
      );
    },
  );
}

class _TouRathiAppState extends State<TouRathiApp> {
  late final AppProvider _appProvider;
  late final AuthRouterRefresh _authRefresh;
  late final GoRouter _router;

  @override
  void initState() {
    super.initState();
    _appProvider = AppProvider();
    _authRefresh = AuthRouterRefresh();
    _router = AppRouter.router(_authRefresh);
  }

  @override
  void dispose() {
    _router.dispose();
    _authRefresh.dispose();
    _appProvider.dispose();
    super.dispose();
  }

  /// The language of Flutter's own texts, such as the calendar. It knows fewer
  /// languages than the app does.
  static Locale _systemLocale(AppLanguage language) {
    final code = language.code;
    if (code == 'zh-Hant') {
      return const Locale.fromSubtags(languageCode: 'zh', scriptCode: 'Hant');
    }
    return Locale(kMaterialSupportedLanguages.contains(code) ? code : 'en');
  }

  @override
  Widget build(BuildContext context) {
    return ChangeNotifierProvider.value(
      value: _appProvider,
      child: Consumer<AppProvider>(
        builder: (context, app, _) {
          return MaterialApp.router(
            title: 'TouRathi',
            debugShowCheckedModeBanner: false,
            theme: AppTheme.lightTheme(isArabic: app.language.arabicScript),
            darkTheme: AppTheme.darkTheme(isArabic: app.language.arabicScript),
            themeMode: app.themeMode,
            locale: _systemLocale(app.language),
            supportedLocales: [
              for (final code in kMaterialSupportedLanguages) Locale(code),
              const Locale.fromSubtags(languageCode: 'zh', scriptCode: 'Hant'),
            ],
            localizationsDelegates: const [
              GlobalMaterialLocalizations.delegate,
              GlobalWidgetsLocalizations.delegate,
              GlobalCupertinoLocalizations.delegate,
            ],
            routerConfig: _router,
            builder: (context, child) {
              return Directionality(
                textDirection:
                    app.language.rtl ? TextDirection.rtl : TextDirection.ltr,
                child: AppFrame(child: child ?? const SizedBox.shrink()),
              );
            },
          );
        },
      ),
    );
  }
}
