import 'package:flutter/material.dart';

import '../i18n/translate.dart';
import 'heritage_design.dart';

/// One example of the kind of thing an empty section will hold.
class ExampleItem {
  const ExampleItem({
    required this.photo,
    required this.title,
    required this.titleAr,
    required this.detail,
    required this.detailAr,
    this.credit,
    this.onTap,
  });
  final String photo, title, titleAr, detail, detailAr;

  /// Photographer and licence, for a photo with no page of its own.
  final String? credit;
  final VoidCallback? onTap;
}

/// Shows what an empty section is for, with items marked as examples so that
/// nobody takes them for a real offer. They have no price, date or seller.
class ExamplePreview extends StatelessWidget {
  const ExamplePreview({
    super.key,
    required this.arabic,
    required this.message,
    required this.items,
    this.tapLabel,
  });
  final bool arabic;
  final String message;
  final List<ExampleItem> items;

  /// Shown on items that open something.
  final String? tapLabel;

  @override
  Widget build(BuildContext context) {
    final tone = HeritageTone.of(context);
    final text = Theme.of(context).textTheme;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(message, style: text.titleMedium),
        const SizedBox(height: 4),
        Text(
          arabic
              ? 'هذه أمثلة توضيحية فقط، وليست عروضًا حقيقية ولا يمكن حجزها أو شراؤها.'
              : tr(
                'These are examples only. They are not real offers and cannot be booked or bought.',
              ),
          style: text.bodySmall,
        ),
        const SizedBox(height: 12),
        for (final item in items)
          Padding(
            padding: const EdgeInsets.only(bottom: 10),
            child: Card(
              clipBehavior: Clip.antiAlias,
              child: InkWell(
                onTap: item.onTap,
                child: Row(
                  children: [
                    SizedBox(
                      width: 104,
                      height: 112,
                      child: Image.asset(
                        item.photo,
                        fit: BoxFit.cover,
                        errorBuilder:
                            (_, __, ___) => ColoredBox(color: tone.panel),
                      ),
                    ),
                    Expanded(
                      child: Padding(
                        padding: const EdgeInsets.symmetric(
                          horizontal: 14,
                          vertical: 10,
                        ),
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text(
                              arabic ? 'مثال' : tr('EXAMPLE'),
                              style: tone.label.copyWith(fontSize: 12),
                            ),
                            const SizedBox(height: 3),
                            Text(
                              arabic ? item.titleAr : tr(item.title),
                              maxLines: 2,
                              overflow: TextOverflow.ellipsis,
                              style: text.titleSmall?.copyWith(
                                fontWeight: FontWeight.w700,
                              ),
                            ),
                            const SizedBox(height: 2),
                            Text(
                              arabic ? item.detailAr : tr(item.detail),
                              maxLines: 2,
                              overflow: TextOverflow.ellipsis,
                              style: text.bodySmall,
                            ),
                            if (item.credit case final credit?)
                              Text(
                                arabic
                                    ? 'تصوير: $credit'
                                    : tr('Photo: {0}', [credit]),
                                maxLines: 1,
                                overflow: TextOverflow.ellipsis,
                                style: text.labelSmall?.copyWith(
                                  color: tone.muted,
                                ),
                              ),
                            if (item.onTap != null && tapLabel != null)
                              Padding(
                                padding: const EdgeInsets.only(top: 3),
                                child: Text(
                                  tapLabel!,
                                  maxLines: 1,
                                  overflow: TextOverflow.ellipsis,
                                  style: text.labelMedium?.copyWith(
                                    color: tone.accent,
                                    fontWeight: FontWeight.w700,
                                  ),
                                ),
                              ),
                          ],
                        ),
                      ),
                    ),
                  ],
                ),
              ),
            ),
          ),
      ],
    );
  }
}
