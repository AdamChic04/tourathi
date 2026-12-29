import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';

import '../../core/i18n/translate.dart';
import '../../core/providers/app_provider.dart';

/// Explicit return action for feature pages that are opened from Home.
class HomeBackButton extends StatelessWidget {
  const HomeBackButton({super.key});

  @override
  Widget build(BuildContext context) {
    final isArabic = context.watch<AppProvider>().isArabic;
    return IconButton(
      tooltip: isArabic ? 'العودة إلى الرئيسية' : tr('Back to Home'),
      onPressed: () => context.go('/main'),
      icon: const Icon(Icons.arrow_back_rounded),
    );
  }
}
