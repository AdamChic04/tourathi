import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';

import '../i18n/translate.dart';

/// The back arrow for a page opened straight from a link or after a refresh.
///
/// Returns null when there is a page to go back to, so the app bar shows its
/// own arrow; otherwise the arrow leads to [to] (Home) and nobody is stranded.
Widget? appBackLeading(BuildContext context, {String to = '/main'}) {
  if (Navigator.of(context).canPop()) return null;
  final router = GoRouter.maybeOf(context);
  if (router == null) return null;
  final arabic = Directionality.of(context) == TextDirection.rtl;
  return IconButton(
    key: const Key('back_to_home'),
    tooltip: arabic ? 'رجوع' : tr('Back'),
    onPressed: () => router.go(to),
    icon: const BackButtonIcon(),
  );
}
