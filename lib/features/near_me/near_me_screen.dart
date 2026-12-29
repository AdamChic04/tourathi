import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:latlong2/latlong.dart';
import 'package:provider/provider.dart';

import '../../core/i18n/translate.dart';
import '../../core/opening_hours.dart';
import '../../core/providers/app_provider.dart';
import '../../core/services/device_location.dart';
import '../../core/widgets/app_back_leading.dart';
import '../../core/widgets/heritage_design.dart';
import '../../data/food/restaurant_directory.dart';
import '../../data/mock/jordan_place_seed.dart';
import '../../data/models/models.dart';
import '../food/restaurants_tab.dart';
import '../map/map_point_repository.dart';
import '../travel_tools/place_tips.dart';
import '../travel_tools/travel_data.dart';

/// Whether a place is likely open, from its written hours. Null when unknown.
OpenState? placeOpenNow(Place place, {DateTime? at}) {
  final hours = JordanPlaceSeed.curatedRecord(place.id)?['opening_hours'];
  return hours is Map
      ? OpeningHours.parse(
        hours['schedule'] as String?,
      )?.stateAt(at ?? OpeningHours.jordanNow())
      : null;
}

List<(Place, double)> placesNear(LatLng from) => [
  for (final p in JordanPlaceSeed.places)
    if (MapPointRepository.forPlace(p) case final pin?)
      (p, const Distance()(from, pin.point)),
]..sort((a, b) => a.$2.compareTo(b.$2));

class NearMeScreen extends StatefulWidget {
  const NearMeScreen({super.key});
  @override
  State<NearMeScreen> createState() => _NearMeScreenState();
}

class _NearMeScreenState extends State<NearMeScreen> {
  static const _towns = <(String, String, LatLng)>[
    ('Downtown Amman', 'وسط البلد، عمّان', LatLng(31.9516, 35.9340)),
    ('Wadi Musa (Petra)', 'وادي موسى (البتراء)', LatLng(30.3216, 35.4801)),
    ('Aqaba', 'العقبة', LatLng(29.5267, 35.0060)),
    ('Jerash', 'جرش', LatLng(32.2747, 35.8961)),
    ('Madaba', 'مادبا', LatLng(31.7165, 35.7939)),
    ('Irbid', 'إربد', LatLng(32.5556, 35.8500)),
    ('Karak', 'الكرك', LatLng(31.1853, 35.7048)),
  ];
  LatLng? _from;
  String? _town;
  Object? _error;
  bool _locating = false, _openOnly = false;

  /// 0 places, 1 food, 2 cash machines.
  int _what = 0;
  int _shown = 15;

  Future<void> _locate() async {
    setState(() {
      _locating = true;
      _error = null;
    });
    try {
      final here = await DeviceLocation.locate();
      if (mounted) {
        setState(() {
          _from = here;
          _town = null;
        });
      }
    } catch (e) {
      if (mounted) setState(() => _error = e);
    } finally {
      if (mounted) setState(() => _locating = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final ar = context.watch<AppProvider>().isArabic;
    final tone = HeritageTone.of(context);
    final from = _from;
    return Scaffold(
      appBar: AppBar(
        leading: appBackLeading(context),
        title: Text(ar ? 'قريب مني الآن' : tr('Near me now')),
      ),
      body: Center(
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 640),
          child: ListView(
            padding: const EdgeInsets.fromLTRB(18, 10, 18, 34),
            children: [
              FilledButton.icon(
                key: const Key('near_me_locate'),
                onPressed: _locating ? null : _locate,
                icon:
                    _locating
                        ? const SizedBox.square(
                          dimension: 18,
                          child: CircularProgressIndicator(strokeWidth: 2),
                        )
                        : const Icon(Icons.my_location_rounded),
                label: Text(ar ? 'استخدم موقعي' : tr('Use my location')),
              ),
              if (_error != null)
                Padding(
                  padding: const EdgeInsets.only(top: 10),
                  child: Text(
                    ar
                        ? 'تعذر تحديد موقعك. اسمح بالموقع في إعدادات الهاتف، أو اختر مدينة.'
                        : tr(
                          'We could not find your location. Allow it in your phone settings, or choose a town.',
                        ),
                  ),
                ),
              const SizedBox(height: 14),
              Text(ar ? 'أو ابدأ من' : tr('Or start from'), style: tone.label),
              const SizedBox(height: 6),
              Wrap(
                spacing: 8,
                runSpacing: 4,
                children: [
                  for (final (en, arabic, point) in _towns)
                    ChoiceChip(
                      key: ValueKey('town_$en'),
                      label: Text(ar ? arabic : tr(en)),
                      selected: _town == en,
                      onSelected:
                          (_) => setState(() {
                            _town = en;
                            _from = point;
                            _error = null;
                          }),
                    ),
                ],
              ),
              if (from != null) ...[
                const Divider(height: 30),
                SegmentedButton<int>(
                  segments: [
                    ButtonSegment(
                      value: 0,
                      icon: const Icon(Icons.place_outlined),
                      label: Text(ar ? 'أماكن' : tr('Places')),
                    ),
                    ButtonSegment(
                      value: 1,
                      icon: const Icon(Icons.restaurant_rounded),
                      label: Text(ar ? 'طعام' : tr('Food')),
                    ),
                    ButtonSegment(
                      value: 2,
                      icon: const Icon(Icons.atm_rounded),
                      label: Text(ar ? 'صراف' : tr('ATMs')),
                    ),
                  ],
                  selected: {_what},
                  onSelectionChanged:
                      (v) => setState(() {
                        _what = v.first;
                        _shown = 15;
                      }),
                ),
                if (_what != 2)
                  SwitchListTile(
                    key: const Key('open_only'),
                    contentPadding: EdgeInsets.zero,
                    value: _openOnly,
                    onChanged: (v) => setState(() => _openOnly = v),
                    title: Text(
                      ar ? 'المفتوح غالبًا الآن' : tr('Likely open now'),
                    ),
                    subtitle: Text(
                      ar
                          ? 'يخفي الأماكن التي لا نعرف ساعاتها.'
                          : tr('Hides places whose hours we do not know.'),
                    ),
                  ),
                switch (_what) {
                  1 => _restaurants(from, ar),
                  2 => _atms(from, ar),
                  _ => _places(from, ar),
                },
                const SizedBox(height: 14),
                Text(
                  ar
                      ? 'المسافات بخط مستقيم، والطريق أطول. الساعات كما نُشرت، وتتغير في رمضان والأعياد.'
                      : tr(
                        'Distances are in a straight line; the road is longer. Hours are as published and change in Ramadan and on holidays.',
                      ),
                  style: Theme.of(context).textTheme.bodySmall,
                ),
              ],
            ],
          ),
        ),
      ),
    );
  }

  Widget _more(int total, bool ar) =>
      total <= _shown
          ? const SizedBox.shrink()
          : Center(
            child: OutlinedButton(
              onPressed: () => setState(() => _shown += 15),
              child: Text(ar ? 'عرض المزيد' : tr('Show more')),
            ),
          );

  Widget _none(bool ar) => Padding(
    padding: const EdgeInsets.symmetric(vertical: 20),
    child: Text(
      ar
          ? 'لا شيء نعرف أنه مفتوح الآن.'
          : tr('Nothing that we know is open right now.'),
    ),
  );

  Widget _places(LatLng from, bool ar) {
    final tone = HeritageTone.of(context);
    final now = OpeningHours.jordanNow();
    final found = [
      for (final (p, d) in placesNear(from))
        if ((p, d, placeOpenNow(p, at: now)) case final row
            when !_openOnly || (row.$3?.open ?? false))
          row,
    ];
    return Column(
      children: [
        if (found.isEmpty) _none(ar),
        for (final (p, d, state) in found.take(_shown))
          Card(
            key: ValueKey('near_${p.id}'),
            margin: const EdgeInsets.only(bottom: 10),
            clipBehavior: Clip.antiAlias,
            child: InkWell(
              onTap: () => context.push('/place/${p.id}'),
              child: Row(
                children: [
                  SizedBox(
                    width: 96,
                    height: 96,
                    child: Image.asset(
                      p.imageUrl,
                      fit: BoxFit.cover,
                      errorBuilder:
                          (_, __, ___) => ColoredBox(color: tone.panel),
                    ),
                  ),
                  Expanded(
                    child: Padding(
                      padding: const EdgeInsets.symmetric(
                        horizontal: 14,
                        vertical: 8,
                      ),
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(
                            ar ? p.nameAr : p.name,
                            maxLines: 2,
                            overflow: TextOverflow.ellipsis,
                            style: const TextStyle(fontWeight: FontWeight.w700),
                          ),
                          Text(
                            distanceText(d, ar),
                            style: TextStyle(color: tone.muted),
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
                  ),
                ],
              ),
            ),
          ),
        _more(found.length, ar),
      ],
    );
  }

  Widget _atms(LatLng from, bool ar) => FutureBuilder<List<MapSpot>>(
    future: TravelData.cashMachines(),
    builder: (context, s) {
      if (!s.hasData) {
        return s.hasError ? _none(ar) : const LinearProgressIndicator();
      }
      final found = nearest(s.data!, from);
      return Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          const SizedBox(height: 10),
          Text(
            ar
                ? 'كثير منها يضيف رسومًا على البطاقات الأجنبية؛ تظهر على الشاشة قبل موافقتك.'
                : tr(
                  'Many add a fee for foreign cards; the screen shows it before you agree.',
                ),
            style: Theme.of(context).textTheme.bodySmall,
          ),
          for (final (atm, d) in found.take(_shown))
            ListTile(
              contentPadding: EdgeInsets.zero,
              leading: const Icon(Icons.atm_rounded),
              title: Text(atm.name(ar) ?? (ar ? 'صراف آلي' : tr('ATM'))),
              subtitle: Text(distanceText(d, ar)),
              trailing: const Icon(Icons.directions_outlined),
              onTap:
                  () => openLink(
                    context,
                    mapLink(atm.at.latitude, atm.at.longitude),
                  ),
            ),
          _more(found.length, ar),
        ],
      );
    },
  );

  Widget _restaurants(LatLng from, bool ar) => FutureBuilder<List<Restaurant>>(
    future: RestaurantDirectory.load(),
    builder: (context, s) {
      if (!s.hasData) {
        return s.hasError ? _none(ar) : const LinearProgressIndicator();
      }
      final found = [
        for (final r in s.data!)
          if (!_openOnly || (r.openNow?.open ?? false))
            (r, const Distance()(from, LatLng(r.lat, r.lon))),
      ]..sort((a, b) => a.$2.compareTo(b.$2));
      return Column(
        children: [
          if (found.isEmpty) _none(ar),
          for (final (r, d) in found.take(_shown))
            RestaurantTile(r, distance: d),
          _more(found.length, ar),
        ],
      );
    },
  );
}
