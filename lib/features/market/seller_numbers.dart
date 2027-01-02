import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import '../../core/i18n/translate.dart';
import '../../core/providers/app_provider.dart';
import '../../core/widgets/heritage_design.dart';
import '../../core/words.dart';
import 'market_repository.dart';
import 'reviews.dart';

/// What the orders add up to. Only delivered orders count as sales.
class SellerNumbers {
  SellerNumbers(List<MarketRow> orders, {DateTime? now})
    : this._(
        orders,
        now ?? DateTime.now(),
        orders.where((o) => o['status'] == 'fulfilled').toList(),
      );

  SellerNumbers._(List<MarketRow> orders, this.now, this._sold)
    : waiting = orders.where((o) => o['status'] == 'pending').length,
      toDeliver = orders.where((o) => o['status'] == 'accepted').length;

  final DateTime now;
  final List<MarketRow> _sold;
  final int waiting, toDeliver;

  static num _value(MarketRow o) =>
      (o['unit_price_jod'] as num) * (o['quantity'] as num);

  int get delivered => _sold.length;
  num get total => _sold.fold(0, (sum, o) => sum + _value(o));

  /// The last six months, oldest first. Orders count in the month they came in.
  List<(DateTime, num)> get months => [
    for (var back = 5; back >= 0; back--)
      if (DateTime(now.year, now.month - back) case final month)
        (
          month,
          _sold
              .where((o) {
                final at = DateTime.parse('${o['created_at']}').toLocal();
                return at.year == month.year && at.month == month.month;
              })
              .fold<num>(0, (sum, o) => sum + _value(o)),
        ),
  ];

  /// Product names with the number of pieces delivered, best first.
  List<(String, int)> get best {
    final pieces = <String, int>{};
    for (final o in _sold) {
      final name = '${o['product_name']}';
      pieces[name] = (pieces[name] ?? 0) + (o['quantity'] as num).toInt();
    }
    return [
      for (final e
          in pieces.entries.toList()
            ..sort((a, b) => b.value.compareTo(a.value)))
        (e.key, e.value),
    ].take(5).toList();
  }
}

class SellerNumbersScreen extends StatelessWidget {
  const SellerNumbersScreen({
    super.key,
    required this.orders,
    required this.userId,
  });
  final List<MarketRow> orders;
  final String userId;

  @override
  Widget build(BuildContext context) {
    final ar = context.watch<AppProvider>().isArabic;
    final tone = HeritageTone.of(context);
    final n = SellerNumbers(orders);
    final months = n.months;
    final top = months.fold<num>(0, (m, x) => x.$2 > m ? x.$2 : m);
    Widget tile(String label, String value) => Container(
      width: 160,
      padding: const EdgeInsets.all(14),
      decoration: tone.panelDecoration(),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(value, style: tone.heading(ar, 22)),
          Text(label, style: tone.body),
        ],
      ),
    );
    return Scaffold(
      appBar: AppBar(title: Text(context.say('My numbers', 'أرقامي'))),
      body: Center(
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 680),
          child: ListView(
            padding: const EdgeInsets.fromLTRB(18, 10, 18, 30),
            children: [
              Wrap(
                spacing: 12,
                runSpacing: 12,
                children: [
                  tile(
                    context.say('Sold this month', 'مبيعات هذا الشهر'),
                    jod(months.last.$2),
                  ),
                  tile(
                    context.say('Sold in total', 'إجمالي المبيعات'),
                    jod(n.total),
                  ),
                  tile(
                    context.say('Orders delivered', 'طلبات تم تسليمها'),
                    '${n.delivered}',
                  ),
                  tile(
                    context.say('Orders to deliver', 'طلبات بانتظار التسليم'),
                    '${n.toDeliver}',
                  ),
                ],
              ),
              const SizedBox(height: 22),
              Text(
                context.say('The last six months', 'آخر ستة أشهر'),
                style: tone.heading(ar, 19),
              ),
              const SizedBox(height: 10),
              for (final (month, sum) in months)
                Padding(
                  padding: const EdgeInsets.only(bottom: 8),
                  child: Row(
                    children: [
                      SizedBox(
                        width: 64,
                        child: Text('${month.month}/${month.year}'),
                      ),
                      Expanded(
                        child: LinearProgressIndicator(
                          value: top == 0 ? 0 : sum / top,
                          minHeight: 14,
                          borderRadius: BorderRadius.circular(7),
                          color: tone.accent,
                          backgroundColor: tone.accent.withValues(alpha: .15),
                        ),
                      ),
                      SizedBox(
                        width: 92,
                        child: Text(jod(sum), textAlign: TextAlign.end),
                      ),
                    ],
                  ),
                ),
              if (n.best.isNotEmpty) ...[
                const SizedBox(height: 16),
                Text(
                  context.say('Sells best', 'الأكثر مبيعًا'),
                  style: tone.heading(ar, 19),
                ),
                for (final (name, pieces) in n.best)
                  ListTile(
                    contentPadding: EdgeInsets.zero,
                    title: Text(name),
                    trailing: Text(
                      ar ? 'بيع منه $pieces' : tr('{0} sold', [pieces]),
                    ),
                  ),
              ],
              const SizedBox(height: 10),
              Text(
                context.say(
                  'Counted from orders you marked as delivered. Sales outside the app are not included.',
                  'محسوبة من الطلبات التي سجّلت تسليمها. لا تشمل المبيعات خارج التطبيق.',
                ),
                style: Theme.of(context).textTheme.bodySmall,
              ),
              ReviewList(seller: userId),
            ],
          ),
        ),
      ),
    );
  }
}
