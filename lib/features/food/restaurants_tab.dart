import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';
import 'package:url_launcher/url_launcher.dart';

import '../../core/auth/sign_in_gate.dart';
import '../../core/i18n/translate.dart';
import '../../core/providers/app_provider.dart';
import '../../core/services/share_text.dart';
import '../../core/widgets/heritage_design.dart';
import '../../data/food/restaurant_directory.dart';
import '../../data/mock/jordan_place_seed.dart';
import '../../data/models/models.dart';

Future<void> openLink(BuildContext context, Uri url) async {
  try {
    if (await launchUrl(url, mode: LaunchMode.externalApplication)) return;
  } catch (_) {}
  if (context.mounted) {
    showNotice(context, 'Unable to open the link.', 'تعذر فتح الرابط.');
  }
}

/// Opens WhatsApp with the message already written.
Uri whatsAppLink(String phone, String message) => Uri.https(
  'wa.me',
  '/${phone.replaceAll(RegExp(r'\D'), '')}',
  {'text': message},
);

Uri mapLink(double lat, double lon) => Uri.https(
  'www.google.com',
  '/maps/search/',
  {'api': '1', 'query': '$lat,$lon'},
);

/// The places to eat that have a page, with photos, in the app.
List<Place> foodPlaces() => [
  for (final p in JordanPlaceSeed.places)
    if ((p.sourceData['categories']?.toString().toLowerCase() ?? '').contains(
      RegExp('restaurant|food|cafe'),
    ))
      p,
];

String areaOfPlace(Place p) {
  final g = (p.sourceData['governorate']?.toString() ?? '').replaceAll(
    '’',
    "'",
  );
  return g == 'Tafileh' ? 'Tafilah' : g;
}

/// Restaurants, cafés and snack bars all over Jordan.
class RestaurantsTab extends StatefulWidget {
  const RestaurantsTab({super.key, required this.query});
  final String query;
  @override
  State<RestaurantsTab> createState() => _RestaurantsTabState();
}

class _RestaurantsTabState extends State<RestaurantsTab> {
  static const _page = 25;
  late Future<List<Restaurant>> _all = RestaurantDirectory.load();
  String? _area, _kind;
  bool _vegetarian = false;
  int _shown = _page;

  @override
  void didUpdateWidget(RestaurantsTab old) {
    super.didUpdateWidget(old);
    if (old.query != widget.query) _shown = _page;
  }

  @override
  Widget build(BuildContext context) {
    final ar = context.watch<AppProvider>().isArabic;
    final text = Theme.of(context).textTheme;
    final q = widget.query.trim().toLowerCase();
    final featured =
        foodPlaces()
            .where(
              (p) =>
                  (_area == null || areaOfPlace(p) == _area) &&
                  '${p.name} ${p.nameAr} ${p.location} ${p.locationAr}'
                      .toLowerCase()
                      .contains(q),
            )
            .toList();
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        const SizedBox(height: 14),
        SizedBox(
          height: 44,
          child: ListView(
            scrollDirection: Axis.horizontal,
            children: [
              for (final a in [null, for (final x in jordanAreas) x.$1])
                Padding(
                  padding: const EdgeInsetsDirectional.only(end: 8),
                  child: ChoiceChip(
                    key: ValueKey('area_${a ?? 'all'}'),
                    label: Text(
                      a == null
                          ? (ar ? 'كل الأردن' : tr('All Jordan'))
                          : areaName(a, ar),
                    ),
                    selected: _area == a,
                    onSelected:
                        (_) => setState(() {
                          _area = a;
                          _shown = _page;
                        }),
                  ),
                ),
            ],
          ),
        ),
        if (featured.isNotEmpty) ...[
          const SizedBox(height: 16),
          Text(ar ? 'مختاراتنا' : tr('Our picks'), style: text.headlineSmall),
          const SizedBox(height: 10),
          SizedBox(
            height: 176,
            child: ListView.separated(
              scrollDirection: Axis.horizontal,
              itemCount: featured.length,
              separatorBuilder: (_, __) => const SizedBox(width: 12),
              itemBuilder: (context, i) => _Pick(place: featured[i], ar: ar),
            ),
          ),
        ],
        const SizedBox(height: 20),
        Text(
          ar ? 'كل المطاعم والمقاهي' : tr('All restaurants and cafés'),
          style: text.headlineSmall,
        ),
        const SizedBox(height: 8),
        Wrap(
          spacing: 8,
          runSpacing: 4,
          children: [
            for (final (value, en, arabic) in const [
              (null, 'Everything', 'الكل'),
              ('restaurant', 'Restaurants', 'مطاعم'),
              ('cafe', 'Cafés', 'مقاهٍ'),
              ('fast_food', 'Quick bites', 'وجبات سريعة'),
            ])
              ChoiceChip(
                label: Text(ar ? arabic : tr(en)),
                selected: _kind == value,
                onSelected:
                    (_) => setState(() {
                      _kind = value;
                      _shown = _page;
                    }),
              ),
            FilterChip(
              label: Text(ar ? 'خيارات نباتية' : tr('Vegetarian options')),
              selected: _vegetarian,
              onSelected:
                  (v) => setState(() {
                    _vegetarian = v;
                    _shown = _page;
                  }),
            ),
          ],
        ),
        const SizedBox(height: 8),
        FutureBuilder<List<Restaurant>>(
          future: _all,
          builder: (context, s) {
            if (s.hasError) {
              return OutlinedButton.icon(
                onPressed:
                    () => setState(() {
                      _all = RestaurantDirectory.load();
                    }),
                icon: const Icon(Icons.refresh_rounded),
                label: Text(ar ? 'إعادة المحاولة' : tr('Try again')),
              );
            }
            if (!s.hasData) {
              return const Padding(
                padding: EdgeInsets.all(24),
                child: Center(child: CircularProgressIndicator()),
              );
            }
            final found = RestaurantDirectory.search(
              s.data!,
              text: widget.query,
              area: _area,
              kind: _kind,
              vegetarian: _vegetarian,
            );
            return Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  ar
                      ? '${found.length} مكانًا'
                      : tr('{0} places', [found.length]),
                  key: const Key('restaurant_count'),
                  style: text.bodySmall,
                ),
                if (found.isEmpty)
                  Padding(
                    padding: const EdgeInsets.symmetric(vertical: 22),
                    child: Text(
                      ar
                          ? 'لا نتائج. جرّب اسمًا آخر أو محافظة أخرى.'
                          : tr(
                            'Nothing found. Try another name or governorate.',
                          ),
                    ),
                  ),
                for (final r in found.take(_shown)) RestaurantTile(r),
                if (found.length > _shown)
                  Center(
                    child: OutlinedButton(
                      key: const Key('more_restaurants'),
                      onPressed: () => setState(() => _shown += _page),
                      child: Text(ar ? 'عرض المزيد' : tr('Show more')),
                    ),
                  ),
                const SizedBox(height: 12),
                Text(
                  ar
                      ? 'القائمة من المساهمين في OpenStreetMap وقد تتغير. اتصل قبل زيارة بعيدة، واحمل نقدًا للأماكن الصغيرة.'
                      : tr(
                        'The list comes from OpenStreetMap contributors and can change. Call before a long drive, and bring cash for small places.',
                      ),
                  style: text.bodySmall,
                ),
                TextButton(
                  onPressed:
                      () => openLink(
                        context,
                        Uri.parse('https://www.openstreetmap.org/copyright'),
                      ),
                  child: const Text('© OpenStreetMap contributors'),
                ),
              ],
            );
          },
        ),
      ],
    );
  }
}

class _Pick extends StatelessWidget {
  const _Pick({required this.place, required this.ar});
  final Place place;
  final bool ar;

  @override
  Widget build(BuildContext context) => SizedBox(
    width: 216,
    child: Card(
      margin: EdgeInsets.zero,
      clipBehavior: Clip.antiAlias,
      child: InkWell(
        onTap: () => context.push('/place/${place.id}'),
        child: Stack(
          fit: StackFit.expand,
          children: [
            Image.asset(
              place.imageUrl,
              fit: BoxFit.cover,
              errorBuilder:
                  (_, __, ___) => const ColoredBox(color: Heritage.panel),
            ),
            const DecoratedBox(
              decoration: BoxDecoration(
                gradient: LinearGradient(
                  begin: Alignment(0, -.2),
                  end: Alignment.bottomCenter,
                  colors: [Color(0x00000000), Color(0xE6000000)],
                ),
              ),
            ),
            PositionedDirectional(
              start: 14,
              end: 14,
              bottom: 12,
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    ar ? place.nameAr : place.name,
                    maxLines: 2,
                    overflow: TextOverflow.ellipsis,
                    style: const TextStyle(
                      color: Colors.white,
                      fontWeight: FontWeight.w700,
                      fontSize: 15,
                      height: 1.25,
                    ),
                  ),
                  Text(
                    [
                      areaName(areaOfPlace(place), ar),
                      if (place.photoLabel(ar) case final label?) label,
                    ].join(' · '),
                    maxLines: 1,
                    overflow: TextOverflow.ellipsis,
                    style: const TextStyle(color: Colors.white, fontSize: 12),
                  ),
                ],
              ),
            ),
          ],
        ),
      ),
    ),
  );
}

/// One venue. [distance] in metres, when the phone's position is known.
class RestaurantTile extends StatelessWidget {
  const RestaurantTile(this.r, {super.key, this.distance});
  final Restaurant r;
  final double? distance;

  @override
  Widget build(BuildContext context) {
    final ar = context.watch<AppProvider>().isArabic;
    final tone = HeritageTone.of(context);
    final other = ar ? r.en : r.ar;
    final state = r.openNow;
    return Card(
      margin: const EdgeInsets.only(bottom: 10),
      child: Padding(
        padding: const EdgeInsetsDirectional.fromSTEB(14, 12, 6, 6),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Icon(switch (r.kind) {
                  'cafe' => Icons.local_cafe_outlined,
                  'fast_food' => Icons.lunch_dining_outlined,
                  _ => Icons.restaurant_rounded,
                }, color: tone.accent),
                const SizedBox(width: 12),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        r.name(ar),
                        style: Theme.of(context).textTheme.titleMedium
                            ?.copyWith(fontWeight: FontWeight.w700),
                      ),
                      if (other != null && other != r.name(ar))
                        Text(other, style: TextStyle(color: tone.muted)),
                      Text(kindLabel(r, ar)),
                      Text(
                        [
                          if (r.street != null) r.street!,
                          areaName(r.area, ar),
                          if (distance != null) distanceText(distance!, ar),
                        ].join(' · '),
                        style: TextStyle(color: tone.muted),
                      ),
                      if (r.pay != null || r.vegetarian)
                        Text(
                          [
                            if (r.pay == 'cash')
                              ar ? 'نقدًا فقط' : tr('Cash only'),
                            if (r.pay == 'card')
                              ar ? 'يقبل البطاقات' : tr('Takes cards'),
                            if (r.vegetarian)
                              ar ? 'خيارات نباتية' : tr('Vegetarian options'),
                          ].join(' · '),
                          style: const TextStyle(fontWeight: FontWeight.w600),
                        ),
                      if (state != null)
                        Text(
                          state.label(ar),
                          style: TextStyle(
                            color: tone.accent,
                            fontWeight: FontWeight.w600,
                          ),
                        ),
                    ],
                  ),
                ),
              ],
            ),
            Wrap(
              crossAxisAlignment: WrapCrossAlignment.center,
              children: [
                if (r.phone != null)
                  TextButton.icon(
                    onPressed:
                        () => openLink(
                          context,
                          Uri(scheme: 'tel', path: r.phone),
                        ),
                    icon: const Icon(Icons.call_outlined, size: 18),
                    label: Text(ar ? 'اتصال' : tr('Call')),
                  ),
                TextButton.icon(
                  onPressed: () => openLink(context, mapLink(r.lat, r.lon)),
                  icon: const Icon(Icons.directions_outlined, size: 18),
                  label: Text(ar ? 'الاتجاهات' : tr('Directions')),
                ),
                if (r.web != null)
                  TextButton.icon(
                    onPressed: () => openLink(context, Uri.parse(r.web!)),
                    icon: const Icon(Icons.language_rounded, size: 18),
                    label: Text(ar ? 'الموقع' : tr('Website')),
                  ),
                IconButton(
                  tooltip: ar ? 'مشاركة' : tr('Share'),
                  onPressed:
                      () => ShareText.send(
                        context,
                        '${r.name(ar)}\n${areaName(r.area, ar)}\n${mapLink(r.lat, r.lon)}',
                      ),
                  icon: Icon(Icons.adaptive.share, size: 18),
                ),
              ],
            ),
          ],
        ),
      ),
    );
  }
}

String distanceText(double metres, bool ar) =>
    metres < 950
        ? '${(metres / 50).round() * 50} ${ar ? 'م' : 'm'}'
        : '${(metres / 1000).toStringAsFixed(metres < 10000 ? 1 : 0)} ${ar ? 'كم' : tr('km')}';
