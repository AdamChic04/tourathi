import 'package:flutter/material.dart';

import '../../core/auth/sign_in_gate.dart';
import '../../core/widgets/heritage_design.dart';
import '../../core/words.dart';
import '../social/social_widgets.dart';
import 'market_repository.dart';

String starsText(num rating, int count) =>
    '★ ${rating.toStringAsFixed(1)} ($count)';

/// What buyers said about one product or about everything a seller sells.
class ReviewList extends StatefulWidget {
  const ReviewList({super.key, this.product, this.seller});
  final String? product, seller;
  @override
  State<ReviewList> createState() => _ReviewListState();
}

class _ReviewListState extends State<ReviewList> {
  late final _reviews = MarketRepository.instance.reviews(
    product: widget.product,
    seller: widget.seller,
  );

  @override
  Widget build(BuildContext context) => FutureBuilder(
    future: _reviews,
    builder: (context, found) {
      // Ratings are an extra: without them the page stays as it is.
      final all = found.data ?? const <MarketRow>[];
      if (all.isEmpty) return const SizedBox.shrink();
      final tone = HeritageTone.of(context);
      final ar = context.isArabicNow;
      final mean =
          all.fold<num>(0, (sum, r) => sum + (r['rating'] as num)) / all.length;
      return Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          const SizedBox(height: 18),
          Text(
            '${context.say('Ratings', 'التقييمات')}  ${starsText(mean, all.length)}',
            style: tone.heading(ar, 19),
          ),
          for (final r in all.take(30))
            ListTile(
              key: ValueKey(r['id']),
              contentPadding: EdgeInsets.zero,
              title: Text(
                '${'★' * (r['rating'] as num).toInt()}  ${r['author_name']}',
              ),
              subtitle: Text(
                [
                  if ('${r['comment']}'.isNotEmpty) '${r['comment']}',
                  timeAgo(DateTime.parse('${r['created_at']}').toLocal(), ar),
                ].join('\n'),
              ),
              trailing:
                  SignInGate.signedIn
                      ? IconButton(
                        tooltip: context.say('Report', 'إبلاغ'),
                        onPressed:
                            () => reportContent(
                              context,
                              'product_review',
                              '${r['id']}',
                            ),
                        icon: const Icon(Icons.flag_outlined, size: 18),
                      )
                      : null,
            ),
        ],
      );
    },
  );
}

/// Asks for one to five stars and a few words. True when it was sent.
Future<bool> askRating(BuildContext context, MarketRow order) async {
  final words = TextEditingController();
  var stars = 0;
  final sent = await showDialog<bool>(
    context: context,
    builder:
        (c) => StatefulBuilder(
          builder:
              (c, refresh) => AlertDialog(
                title: Text('${order['product_name']}'),
                content: SingleChildScrollView(
                  child: Column(
                    mainAxisSize: MainAxisSize.min,
                    children: [
                      Wrap(
                        children: [
                          for (var i = 1; i <= 5; i++)
                            IconButton(
                              key: Key('star_$i'),
                              tooltip: '$i / 5',
                              onPressed: () => refresh(() => stars = i),
                              icon: Icon(
                                i <= stars
                                    ? Icons.star_rounded
                                    : Icons.star_border_rounded,
                                size: 32,
                                color: HeritageTone.of(context).accent,
                              ),
                            ),
                        ],
                      ),
                      TextField(
                        controller: words,
                        maxLength: 500,
                        minLines: 2,
                        maxLines: 5,
                        decoration: InputDecoration(
                          labelText: context.say(
                            'How was it? (optional)',
                            'كيف كان؟ (اختياري)',
                          ),
                          helperText: context.say(
                            'Others see your first name.',
                            'يرى الآخرون اسمك الأول.',
                          ),
                        ),
                      ),
                    ],
                  ),
                ),
                actions: [
                  TextButton(
                    onPressed: () => Navigator.pop(c, false),
                    child: Text(context.say('Back', 'رجوع')),
                  ),
                  FilledButton(
                    key: const Key('rating_send'),
                    onPressed: stars == 0 ? null : () => Navigator.pop(c, true),
                    child: Text(context.say('Send rating', 'إرسال التقييم')),
                  ),
                ],
              ),
        ),
  );
  if (sent != true || !context.mounted) return false;
  try {
    await MarketRepository.instance.rate(order, stars, words.text.trim());
    if (context.mounted) {
      showNotice(context, 'Thank you for your rating.', 'شكرًا على تقييمك.');
    }
    return true;
  } catch (e) {
    if (context.mounted) marketFailure(context, e);
    return false;
  }
}
