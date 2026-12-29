import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:latlong2/latlong.dart';

import '../../core/i18n/translate.dart';
import '../../core/opening_hours.dart';
import '../../core/widgets/heritage_design.dart';
import '../../data/models/models.dart';
import '../food/restaurants_tab.dart' show distanceText, mapLink, openLink;
import '../map/map_point_repository.dart';
import 'sun_times.dart';
import 'travel_data.dart';

typedef Tip = (IconData, String, String);

/// What kind of car reaches a place. Places with their own rule come first, then
/// the roads on the map; when neither says anything, nothing is claimed.
Tip? carTip(String id, (String, int)? road) {
  if (const {
    'maan-wadi-rum',
    'listing-climbing-rum-with-salameh',
    'listing-balloons-over-rum',
    'listing-rum-sky',
    'listing-rum-stables',
  }.contains(id)) {
    return (
      Icons.airport_shuttle_outlined,
      'A normal car reaches the visitor center and Rum village. Beyond that you need a 4x4 with a local driver; camps pick you up.',
      'تصل السيارة العادية إلى مركز الزوار وقرية رم. بعدها تحتاج إلى سيارة دفع رباعي مع سائق محلي، والمخيمات تستقبلك من هناك.',
    );
  }
  if (id == 'tafilah-dana') {
    return (
      Icons.directions_car_outlined,
      'A normal car reaches Dana village on a steep road; take care in rain. Feynan, on the other side, needs a 4x4 for the last part.',
      'تصل السيارة العادية إلى قرية ضانا على طريق شديد الانحدار؛ انتبه عند المطر. أما فينان في الجهة الأخرى فآخر الطريق إليها يحتاج إلى دفع رباعي.',
    );
  }
  if (id == 'maan-petra') {
    return (
      Icons.directions_car_outlined,
      'A normal car reaches the visitor center. Inside Petra you walk.',
      'تصل السيارة العادية إلى مركز الزوار. وداخل البتراء تمشي على الأقدام.',
    );
  }
  if (id == 'maan-jabal-haroun') {
    return (
      Icons.hiking_rounded,
      'A long walk from Petra, not a drive. Go with a guide.',
      'مسير طويل من البتراء وليس بالسيارة. اذهب مع دليل.',
    );
  }
  return switch (road?.$1) {
    'paved' => (
      Icons.directions_car_outlined,
      'A normal car is enough: a paved road reaches it on the map.',
      'تكفي السيارة العادية: يصل إليه طريق معبد حسب الخريطة.',
    ),
    'rough' => (
      Icons.airport_shuttle_outlined,
      'The nearest road on the map is unpaved. Ask first whether a normal car can reach it; an SUV or 4x4 is safer.',
      'أقرب طريق على الخريطة غير معبد. اسأل أولًا إن كانت السيارة العادية تصل؛ والدفع الرباعي أكثر أمانًا.',
    ),
    _ => null,
  };
}

/// When the light is best and the buses are elsewhere.
List<Tip> visitTips(Place place, {DateTime? day}) {
  final pin = MapPointRepository.forPlace(place);
  final kinds = place.sourceData['categories']?.toString() ?? '';
  final indoors = RegExp(
    'restaurant|food|museum|crafts|handicraft|gallery|workshop',
  ).hasMatch(kinds);
  final tips = <Tip>[
    if (place.id == 'maan-petra') ...[
      (
        Icons.groups_outlined,
        'Come at opening time: the first two hours are the quietest. Tour buses fill the Siq from about 9:00 to 14:00.',
        'تعال عند الافتتاح: أول ساعتين هما الأهدأ. تملأ الحافلات السياحية السيق من نحو 9:00 حتى 14:00.',
      ),
      (
        Icons.wb_sunny_outlined,
        'The sun falls on the Treasury in mid-morning, on the Monastery in the afternoon, and on the Royal Tombs before sunset.',
        'تسطع الشمس على الخزنة في منتصف الصباح، وعلى الدير بعد الظهر، وعلى المقابر الملكية قبل الغروب.',
      ),
    ],
  ];
  if (pin != null && !indoors) {
    final sun = SunTimes.of(
      day ?? OpeningHours.jordanNow(),
      pin.point.latitude,
      pin.point.longitude,
    );
    String c(int m) => OpenState.clock(m);
    tips.add((
      Icons.wb_twilight_rounded,
      tr(
        day == null
            ? 'Golden light today: {0}–{1} and {2}–{3}. Sunset {3}.'
            : 'Golden light that day: {0}–{1} and {2}–{3}. Sunset {3}.',
        [
          c(sun.sunrise),
          c(sun.morningEnds),
          c(sun.eveningStarts),
          c(sun.sunset),
        ],
      ),
      'الضوء الذهبي ${day == null ? 'اليوم' : 'في ذلك اليوم'}: ${c(sun.sunrise)}–${c(sun.morningEnds)} و${c(sun.eveningStarts)}–${c(sun.sunset)}. الغروب ${c(sun.sunset)}.',
    ));
  }
  return tips;
}

/// What to bring to these places in this month, each thing once.
List<Tip> packingTips(Iterable<Place> places, {int? month}) {
  final m = month ?? OpeningHours.jordanNow().month;
  final all = places.map((p) => p.id).toSet();
  bool any(String ids) => all.any(RegExp(ids).hasMatch);
  bool kind(String k) => places.any(
    (p) => (p.sourceData['categories']?.toString() ?? '').contains(RegExp(k)),
  );
  final desert = any(
    'rum|seven-pillars|burqu|amra|kharana|azraq|shawmari|dayr-al-kahf|hallabat',
  );
  final water = any('wadi-bin-hammad|wadi-hasa|wadi-ziglab|ma-in|afra');
  final sea = any('aqaba-(south|marine|boat)|frog-man');
  final ruins =
      any(
        'petra|citadel|jerash-roman|umm-qais|pella|umm-ar-rasas|umm-al-jimal|castle|mukawir|theatre|iraq-al-amir|qasr|abila|haroun|dana|dibbeen',
      ) ||
      kind('hiking');
  final prayer = any('mosque|shrine|haroun|nebo|mosaic-map|mar-elias|rehab');
  return [
    if (water)
      (
        Icons.water_rounded,
        'Water shoes and a dry bag. Never enter a canyon when rain is forecast: floods come fast.',
        'أحذية مائية وحقيبة مقاومة للماء. لا تدخل واديًا عند توقع المطر: السيول سريعة.',
      ),
    if (sea)
      (
        Icons.scuba_diving_rounded,
        'Reef shoes, a towel and sunscreen that is safe for coral. Do not stand on the reef.',
        'أحذية للشعاب ومنشفة وواقي شمس لا يضر المرجان. لا تقف على الشعاب.',
      ),
    if (desert || any('petra|dana'))
      (
        Icons.battery_charging_full_rounded,
        'A power bank: heat and searching for signal empty the battery.',
        'بطارية متنقلة: الحر والبحث عن الإشارة يفرغان الهاتف.',
      ),
    if (desert && (m >= 10 || m <= 4))
      (
        Icons.ac_unit_rounded,
        'A warm layer: desert nights are cold at this time of year.',
        'ملابس دافئة: ليالي الصحراء باردة في هذا الوقت من السنة.',
      ),
    if (ruins || desert)
      (
        Icons.hiking_rounded,
        'Closed walking shoes, a hat and at least 2 litres of water each.',
        'حذاء مشي مغلق وقبعة ولتران من الماء على الأقل لكل شخص.',
      ),
    if (prayer)
      (
        Icons.checkroom_rounded,
        'Clothes that cover shoulders and knees, and a scarf for women in mosques and shrines.',
        'ملابس تغطي الكتفين والركبتين، ووشاح للنساء في المساجد والمقامات.',
      ),
    if (any('maan-petra'))
      (
        Icons.payments_outlined,
        'Cash in small notes: stalls, rides and tips inside Petra take cash only, and there is no ATM inside.',
        'نقد بفئات صغيرة: الأكشاك والركوب والإكراميات داخل البتراء نقدًا فقط، ولا يوجد صراف في الداخل.',
      )
    else if (any('rum|dana'))
      (
        Icons.payments_outlined,
        'Cash in small notes for camps, drivers and tips. Take it out before you come: ATMs are far away.',
        'نقد بفئات صغيرة للمخيمات والسائقين والإكراميات. اسحبه قبل المجيء، فالصراف الآلي بعيد.',
      ),
  ];
}

class TipRow extends StatelessWidget {
  const TipRow(this.tip, {super.key, required this.ar});
  final Tip tip;
  final bool ar;

  @override
  Widget build(BuildContext context) => Padding(
    padding: const EdgeInsets.symmetric(vertical: 6),
    child: Row(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Icon(tip.$1, size: 21, color: HeritageTone.of(context).accent),
        const SizedBox(width: 12),
        Expanded(
          child: Text(
            ar ? tip.$3 : tr(tip.$2),
            style: const TextStyle(height: 1.4),
          ),
        ),
      ],
    ),
  );
}

/// "Good to know" on a place page: car, light and crowds, what to bring, cash.
class GoodToKnow extends StatelessWidget {
  const GoodToKnow({super.key, required this.place, required this.ar});
  final Place place;
  final bool ar;

  @override
  Widget build(BuildContext context) {
    final pin = MapPointRepository.forPlace(place)?.point;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        FutureBuilder<(String, int)?>(
          future: TravelData.access(place.id),
          builder: (context, s) {
            final tip = carTip(place.id, s.data);
            return tip == null ? const SizedBox.shrink() : TipRow(tip, ar: ar);
          },
        ),
        for (final tip in visitTips(place)) TipRow(tip, ar: ar),
        for (final tip in packingTips([place])) TipRow(tip, ar: ar),
        if (const {
              'maan-petra': 'petra',
              'maan-jabal-haroun': 'petra',
              'tafilah-dana': 'dana',
              'maan-wadi-rum': 'rum',
            }[place.id]
            case final area?)
          TextButton.icon(
            key: const Key('place_trail_map'),
            onPressed: () => context.push('/trails?area=$area'),
            icon: const Icon(Icons.map_outlined),
            label: Text(
              ar
                  ? 'خريطة مسارات تعمل دون إنترنت'
                  : tr('Trail map, works offline'),
            ),
          ),
        if (pin != null)
          FutureBuilder<List<MapSpot>>(
            future: TravelData.cashMachines(),
            builder: (context, s) {
              if (!s.hasData) return const SizedBox.shrink();
              final (atm, d) = nearest(s.data!, pin).first;
              return InkWell(
                onTap:
                    () => openLink(
                      context,
                      mapLink(atm.at.latitude, atm.at.longitude),
                    ),
                child: TipRow((
                  Icons.atm_rounded,
                  tr(
                    'Nearest ATM on the map: {0}, {1} away. Tap for directions.',
                    [atm.name(false) ?? 'ATM', distanceText(d, false)],
                  ),
                  'أقرب صراف على الخريطة: ${atm.name(true) ?? 'صراف'}، على بعد ${distanceText(d, true)}. اضغط للاتجاهات.',
                ), ar: ar),
              );
            },
          ),
      ],
    );
  }
}

List<(MapSpot, double)> nearest(List<MapSpot> all, LatLng from) =>
    [for (final s in all) (s, const Distance()(from, s.at))]
      ..sort((a, b) => a.$2.compareTo(b.$2));
