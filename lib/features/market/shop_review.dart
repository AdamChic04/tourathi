import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:supabase_flutter/supabase_flutter.dart';

import '../../core/providers/app_provider.dart';
import '../../core/words.dart';
import '../../data/food/restaurant_directory.dart';
import '../social/social_repository.dart';
import '../social/social_widgets.dart';
import 'market_repository.dart';

/// Administrators check each shop once before its goods are shown.
class ShopReviewSection extends StatefulWidget {
  const ShopReviewSection({super.key});
  @override
  State<ShopReviewSection> createState() => _ShopReviewSectionState();
}

class _ShopReviewSectionState extends State<ShopReviewSection> {
  List<Shop>? _shops;
  Map<String, String> _phones = const {};
  Object? _error;
  bool _busy = false;

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    try {
      final shops = await MarketRepository.instance.shopsToReview();
      final contacts =
          shops.isEmpty
              ? const <MarketRow>[]
              : await Supabase.instance.client
                  .from('account_contacts')
                  .select('user_id,phone')
                  .inFilter('user_id', [for (final s in shops) s.userId]);
      if (mounted) {
        setState(() {
          _shops = shops;
          _phones = {
            for (final c in contacts) '${c['user_id']}': '${c['phone']}',
          };
          _error = null;
        });
      }
    } catch (e) {
      if (mounted) setState(() => _error = e);
    }
  }

  Future<void> _decide(Shop shop, String status) async {
    setState(() => _busy = true);
    try {
      await MarketRepository.instance.setShopStatus(shop.userId, status);
      await _load();
    } catch (e) {
      if (mounted) socialFailure(context, e);
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final ar = context.watch<AppProvider>().isArabic;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          context.say('Shops', 'المتاجر'),
          style: Theme.of(context).textTheme.headlineSmall,
        ),
        if (_error != null)
          SocialRepository.notInstalled(_error!)
              ? Text(
                context.say(
                  'Shops are not switched on yet.',
                  'المتاجر لم تُفعّل بعد.',
                ),
              )
              : TextButton(
                onPressed: _load,
                child: Text(context.say('Try again', 'إعادة المحاولة')),
              )
        else if (_shops == null || _busy)
          const LinearProgressIndicator(),
        if (_shops != null && _shops!.isEmpty)
          Text(context.say('No shops have applied.', 'لا طلبات متاجر.')),
        for (final s in _shops ?? const <Shop>[])
          Card(
            child: Padding(
              padding: const EdgeInsets.all(14),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    '${s.name} · ${areaName(s.governorate, ar)}',
                    style: Theme.of(context).textTheme.titleLarge,
                  ),
                  SelectableText(
                    '${context.say('Phone', 'الهاتف')}: ${_phones[s.userId] ?? '–'}',
                  ),
                  Text(s.about),
                  if (s.handover.isNotEmpty) Text(s.handover),
                  Text(switch (s.status) {
                    'approved' => context.say('Approved', 'مقبول'),
                    'paused' => context.say('Paused', 'متوقف مؤقتًا'),
                    _ => context.say('Waiting for review', 'قيد المراجعة'),
                  }),
                  Wrap(
                    spacing: 8,
                    children: [
                      if (s.status == 'pending')
                        FilledButton(
                          onPressed:
                              _busy ? null : () => _decide(s, 'approved'),
                          child: Text(context.say('Approve', 'موافقة')),
                        ),
                      OutlinedButton(
                        onPressed: _busy ? null : () => _decide(s, 'rejected'),
                        child: Text(
                          s.status == 'pending'
                              ? context.say('Reject', 'رفض')
                              : context.say('Remove', 'إزالة'),
                        ),
                      ),
                    ],
                  ),
                ],
              ),
            ),
          ),
        const SizedBox(height: 18),
      ],
    );
  }
}
