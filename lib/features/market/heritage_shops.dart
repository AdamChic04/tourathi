import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';

import '../../core/i18n/translate.dart';
import '../../core/providers/app_provider.dart';
import '../../core/words.dart';
import '../../data/food/restaurant_directory.dart';
import '../../data/heritage_shops.dart';
import '../../data/mock/jordan_place_seed.dart';
import '../food/restaurants_tab.dart';

String _where(BuildContext context, String where) => switch (where) {
  'inside' => context.say('Inside the site', 'داخل الموقع'),
  'venue' => context.say('At this place', 'في المكان نفسه'),
  'entrance' => context.say('At the entrance', 'عند المدخل'),
  _ => context.say('Nearby', 'في الجوار'),
};

Widget _askFirst(BuildContext context) => Text(
  context.say(
    'Shops can close or move. Ask before you make a special trip.',
    'قد تُغلق المتاجر أو تنتقل. اسأل قبل أن تقصدها خصيصًا.',
  ),
  style: Theme.of(context).textTheme.bodySmall,
);

class _ShopTile extends StatelessWidget {
  const _ShopTile(this.shop, {super.key, this.showPlace = false});
  final HeritageShop shop;
  final bool showPlace;

  @override
  Widget build(BuildContext context) {
    final ar = context.watch<AppProvider>().isArabic;
    final text = Theme.of(context).textTheme;
    final place =
        showPlace
            ? JordanPlaceSeed.places
                .where((p) => p.id == shop.placeId)
                .firstOrNull
            : null;
    return Padding(
      padding: const EdgeInsets.only(bottom: 12),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            ar ? shop.nameAr : shop.name,
            style: text.titleMedium?.copyWith(fontWeight: FontWeight.w700),
          ),
          Text(
            [
              _where(context, shop.where),
              if (showPlace) areaName(shop.area, ar),
            ].join(' · '),
            style: text.bodySmall,
          ),
          const SizedBox(height: 4),
          Text(ar ? shop.textAr : tr(shop.text)),
          Wrap(
            spacing: 4,
            children: [
              if (place != null)
                TextButton.icon(
                  onPressed: () => context.push('/place/${place.id}'),
                  icon: const Icon(Icons.place_outlined, size: 18),
                  label: Text(ar ? place.nameAr : place.name),
                ),
              for (final source in shop.sources)
                TextButton.icon(
                  onPressed: () => openLink(context, source),
                  icon: const Icon(Icons.open_in_new_rounded, size: 16),
                  label: Text(source.host.replaceFirst('www.', '')),
                ),
            ],
          ),
        ],
      ),
    );
  }
}

/// Every known shop, by governorate.
class HeritageShopsList extends StatefulWidget {
  const HeritageShopsList({super.key});
  @override
  State<HeritageShopsList> createState() => _HeritageShopsListState();
}

class _HeritageShopsListState extends State<HeritageShopsList> {
  final _shops = HeritageShop.load();
  String? _area;

  @override
  Widget build(BuildContext context) {
    final ar = context.watch<AppProvider>().isArabic;
    return FutureBuilder(
      future: _shops,
      builder: (context, found) {
        if (found.hasError) {
          return Text(
            context.say('This list could not be read.', 'تعذرت قراءة القائمة.'),
          );
        }
        final all = found.data;
        if (all == null) return const LinearProgressIndicator();
        return Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              context.say(
                'Gift and craft shops at Jordan’s heritage sites',
                'متاجر الهدايا والحرف في مواقع الأردن التراثية',
              ),
              style: Theme.of(context).textTheme.titleLarge,
            ),
            const SizedBox(height: 4),
            _askFirst(context),
            const SizedBox(height: 10),
            Wrap(
              spacing: 8,
              children: [
                ChoiceChip(
                  label: Text(context.say('All', 'الكل')),
                  selected: _area == null,
                  onSelected: (_) => setState(() => _area = null),
                ),
                for (final (area, _) in jordanAreas)
                  if (all.any((s) => s.area == area))
                    ChoiceChip(
                      label: Text(areaName(area, ar)),
                      selected: _area == area,
                      onSelected: (_) => setState(() => _area = area),
                    ),
              ],
            ),
            const SizedBox(height: 12),
            for (final (area, _) in jordanAreas)
              if (_area == null || _area == area)
                for (final s in all.where((s) => s.area == area))
                  _ShopTile(s, key: ValueKey(s.number), showPlace: true),
          ],
        );
      },
    );
  }
}

/// The shops of one place, for its page. Takes no room when there are none.
class PlaceShops extends StatefulWidget {
  const PlaceShops({super.key, required this.placeId, required this.frame});
  final String placeId;
  final Widget Function(String title, Widget child) frame;
  @override
  State<PlaceShops> createState() => _PlaceShopsState();
}

class _PlaceShopsState extends State<PlaceShops> {
  final _shops = HeritageShop.load();

  @override
  Widget build(BuildContext context) {
    context.watch<AppProvider>();
    return FutureBuilder(
      future: _shops,
      builder: (context, found) {
        final here = [
          for (final s in found.data ?? const <HeritageShop>[])
            if (s.placeId == widget.placeId) s,
        ];
        if (here.isEmpty) return const SizedBox.shrink();
        return Padding(
          padding: const EdgeInsets.only(top: 12),
          child: widget.frame(
            context.say('Gift and craft shops', 'متاجر الهدايا والحرف'),
            Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                for (final s in here) _ShopTile(s),
                _askFirst(context),
              ],
            ),
          ),
        );
      },
    );
  }
}
