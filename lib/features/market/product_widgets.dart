import 'package:flutter/material.dart';

import '../../core/i18n/translate.dart';
import '../../core/widgets/heritage_design.dart';
import '../../core/words.dart';
import '../../data/food/restaurant_directory.dart';
import '../social/social_widgets.dart';
import 'market_repository.dart';
import 'reviews.dart';

/// The photo of an item or a shop, or a quiet drawing when there is none.
class MarketPhoto extends StatelessWidget {
  const MarketPhoto(this.path, {super.key, this.food = false});
  final String? path;
  final bool food;

  @override
  Widget build(BuildContext context) {
    final tone = HeritageTone.of(context);
    if (path != null && path!.isNotEmpty) {
      return PrivatePhoto(bucket: MarketRepository.bucket, path: path!);
    }
    return ColoredBox(
      color: tone.panel,
      child: Center(
        child: Icon(
          food ? Icons.bakery_dining_outlined : Icons.shopping_basket_outlined,
          color: tone.accent,
          size: 40,
        ),
      ),
    );
  }
}

/// Photo beside name, price and seller; [actions] go underneath.
class ProductCard extends StatelessWidget {
  const ProductCard({
    super.key,
    required this.product,
    this.onTap,
    this.note,
    this.actions = const [],
    this.saved = false,
    this.onSave,
  });
  final MarketRow product;
  final bool saved;

  /// Shows a heart when given.
  final VoidCallback? onSave;
  final VoidCallback? onTap;
  final String? note;
  final List<Widget> actions;

  @override
  Widget build(BuildContext context) {
    final tone = HeritageTone.of(context);
    final ar = context.isArabicNow;
    final seller = product['seller_name'] as String? ?? '';
    final place = product['seller_governorate'] as String? ?? '';
    final left = (product['stock'] as num?)?.toInt() ?? 0;
    final ratings = (product['rating_count'] as num?)?.toInt() ?? 0;
    return Card(
      margin: const EdgeInsets.only(bottom: 12),
      clipBehavior: Clip.antiAlias,
      child: InkWell(
        onTap: onTap,
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                SizedBox(
                  width: 112,
                  height: 128,
                  child: MarketPhoto(
                    product['photo_path'] as String?,
                    food: product['category'] == 'food',
                  ),
                ),
                Expanded(
                  child: Padding(
                    padding: const EdgeInsets.all(13),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          '${product['title']}',
                          maxLines: 2,
                          overflow: TextOverflow.ellipsis,
                          style: Theme.of(context).textTheme.titleMedium
                              ?.copyWith(fontWeight: FontWeight.w700),
                        ),
                        const SizedBox(height: 3),
                        Text(
                          jod(product['price_jod'] as num),
                          style: TextStyle(
                            color: tone.accent,
                            fontWeight: FontWeight.w800,
                          ),
                        ),
                        const SizedBox(height: 3),
                        Text(
                          [
                            categoryName(context, product['category']),
                            if (note == null && seller.isNotEmpty) seller,
                            if (note == null && place.isNotEmpty)
                              areaName(place, ar),
                          ].join(' · '),
                          maxLines: 2,
                          overflow: TextOverflow.ellipsis,
                          style: tone.body,
                        ),
                        if (ratings > 0)
                          Text(
                            starsText(product['rating'] as num, ratings),
                            style: TextStyle(
                              color: tone.accent,
                              fontWeight: FontWeight.w700,
                            ),
                          ),
                        if (note != null || left == 0)
                          Text(
                            note ?? context.say('Sold out', 'نفدت الكمية'),
                            style: tone.body.copyWith(
                              fontWeight: FontWeight.w700,
                            ),
                          ),
                      ],
                    ),
                  ),
                ),
                if (onSave != null)
                  IconButton(
                    key: Key('save_${product['id']}'),
                    tooltip:
                        saved
                            ? context.say('Remove from saved', 'إزالة من المحفوظات')
                            : context.say('Save', 'حفظ'),
                    onPressed: onSave,
                    icon: Icon(
                      saved
                          ? Icons.favorite_rounded
                          : Icons.favorite_border_rounded,
                      color: tone.accent,
                    ),
                  ),
              ],
            ),
            if (actions.isNotEmpty)
              Padding(
                padding: const EdgeInsets.fromLTRB(8, 4, 8, 6),
                child: Wrap(spacing: 4, children: actions),
              ),
          ],
        ),
      ),
    );
  }
}

/// One order, for the buyer and for the seller.
class OrderCard extends StatelessWidget {
  const OrderCard({
    super.key,
    required this.order,
    required this.onChat,
    this.actions = const [],
  });
  final MarketRow order;
  final VoidCallback onChat;
  final List<Widget> actions;

  @override
  Widget build(BuildContext context) {
    final tone = HeritageTone.of(context);
    final count = (order['quantity'] as num).toInt();
    final price = order['unit_price_jod'] as num;
    final note = order['note'] as String? ?? '';
    final discount = (order['discount_percent'] as num?)?.toInt() ?? 0;
    final made = DateTime.tryParse('${order['created_at']}')?.toLocal();
    return Card(
      margin: const EdgeInsets.only(bottom: 12),
      child: Padding(
        padding: const EdgeInsets.fromLTRB(16, 14, 12, 8),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              '${order['product_name']}',
              style: Theme.of(
                context,
              ).textTheme.titleMedium?.copyWith(fontWeight: FontWeight.w700),
            ),
            const SizedBox(height: 3),
            Text(
              // A sum reads from left to right in Arabic too.
              '\u2066$count × ${jod(price)} = ${jod(price * count)}'
              '${discount > 0 ? '  (−$discount%)' : ''}\u2069',
            ),
            Text(
              [
                orderStatusName(context, order['status']),
                if (made != null) '${made.day}/${made.month}/${made.year}',
              ].join(' · '),
              style: TextStyle(color: tone.accent, fontWeight: FontWeight.w700),
            ),
            if (note.isNotEmpty)
              Padding(
                padding: const EdgeInsets.only(top: 6),
                child: Text(
                  context.isArabicNow
                      ? 'ملاحظة: $note'
                      : tr('Note: {0}', [note]),
                ),
              ),
            const SizedBox(height: 6),
            Wrap(
              spacing: 6,
              crossAxisAlignment: WrapCrossAlignment.center,
              children: [
                ...actions,
                TextButton.icon(
                  onPressed: onChat,
                  icon: const Icon(Icons.forum_outlined, size: 18),
                  label: Text(context.say('Message', 'مراسلة')),
                ),
              ],
            ),
          ],
        ),
      ),
    );
  }
}

/// A question with two answers. True only for [yes].
Future<bool> askFirst(
  BuildContext context, {
  required String title,
  required String detail,
  required String yes,
}) async =>
    await showDialog<bool>(
      context: context,
      builder:
          (c) => AlertDialog(
            title: Text(title),
            content: Text(detail),
            actions: [
              TextButton(
                onPressed: () => Navigator.pop(c, false),
                child: Text(context.say('Back', 'رجوع')),
              ),
              FilledButton(
                onPressed: () => Navigator.pop(c, true),
                child: Text(yes),
              ),
            ],
          ),
    ) ??
    false;
