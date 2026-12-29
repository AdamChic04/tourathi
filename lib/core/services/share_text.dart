import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:provider/provider.dart';
import 'package:share_plus/share_plus.dart';

import '../../data/mock/jordan_place_seed.dart';
import '../../data/models/models.dart';
import '../../data/services/place_map_links.dart';
import '../../features/ai_planner/saved_plans_store.dart';
import '../i18n/translate.dart';
import '../providers/app_provider.dart';

/// Text for sharing. Links go to the map, which works for everyone, because
/// opening a page of the app needs an account.
class ShareText {
  ShareText._();

  static String place(Place place, bool ar) => [
    ar ? place.nameAr : place.name,
    ar ? place.locationAr : tr(place.location),
    if (PlaceMapLinks.search(place) case final map?)
      '${ar ? 'الموقع' : tr('Map')}: $map',
    ar ? 'من تطبيق TouRathi' : tr('Shared from TouRathi'),
  ].join('\n');

  static String plan(SavedPlanRecord plan, bool ar) {
    final places = {for (final p in JordanPlaceSeed.places) p.id: p};
    return [
      plan.displayTitle(ar),
      if (plan.travelDate.isNotEmpty)
        '${ar ? 'التاريخ' : tr('Date')}: ${plan.travelDate}',
      for (final (index, day) in plan.days.indexed) ...[
        '',
        ar ? 'اليوم ${index + 1}' : tr('Day {0}', [index + 1]),
        for (final id in day.placeIds)
          if (places[id] case final place?)
            '• ${ar ? place.nameAr : place.name}',
      ],
      '',
      ar ? 'خُططت باستخدام TouRathi' : tr('Planned with TouRathi'),
    ].join('\n');
  }

  /// Opens the device's share sheet, or copies the text where there is none.
  static Future<void> send(BuildContext context, String text) async {
    final messenger = ScaffoldMessenger.of(context);
    final ar = context.read<AppProvider>().isArabic;
    final box = context.findRenderObject();
    try {
      final result = await SharePlus.instance.share(
        ShareParams(
          text: text,
          // iPads need to know where the sheet comes from.
          sharePositionOrigin:
              box is RenderBox && box.hasSize
                  ? box.localToGlobal(Offset.zero) & box.size
                  : null,
        ),
      );
      if (result.status != ShareResultStatus.unavailable) return;
    } catch (_) {
      // Falls through to copying.
    }
    await Clipboard.setData(ClipboardData(text: text));
    messenger.showSnackBar(
      SnackBar(
        content: Text(
          ar
              ? 'نُسخ النص. الصقه في أي محادثة.'
              : tr('Copied. Paste it in any chat.'),
        ),
      ),
    );
  }
}

class ShareIconButton extends StatelessWidget {
  const ShareIconButton({super.key, required this.text, this.color});
  final String Function() text;
  final Color? color;

  @override
  Widget build(BuildContext context) => IconButton(
    tooltip: context.watch<AppProvider>().isArabic ? 'مشاركة' : tr('Share'),
    onPressed: () => ShareText.send(context, text()),
    icon: Icon(Icons.adaptive.share),
    color: color,
  );
}
