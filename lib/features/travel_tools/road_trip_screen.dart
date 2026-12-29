import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import '../../core/i18n/translate.dart';
import '../../core/providers/app_provider.dart';
import '../../core/widgets/app_back_leading.dart';
import '../../core/widgets/heritage_design.dart';
import '../food/restaurants_tab.dart' show mapLink, openLink;
import 'place_tips.dart';
import 'travel_data.dart';

/// Fuel, rest stops and views along the two roads south, town by town.
class RoadTripScreen extends StatefulWidget {
  const RoadTripScreen({super.key});
  @override
  State<RoadTripScreen> createState() => _RoadTripScreenState();
}

class _RoadTripScreenState extends State<RoadTripScreen> {
  int _road = 0;
  late final _roads = TravelData.roads();

  static const _about = <String, List<Tip>>{
    '15': [
      (
        Icons.speed_rounded,
        'The fast way from Amman to Aqaba: a divided highway in good condition, with speed cameras. Trucks are slow; stay alert when tired.',
        'أسرع طريق من عمّان إلى العقبة: طريق مزدوج بحالة جيدة وعليه كاميرات سرعة. الشاحنات بطيئة؛ انتبه عند التعب.',
      ),
      (
        Icons.no_crash_outlined,
        'Trucks and animals can be hard to see at night. Drive this road in daylight if you can.',
        'قد تصعب رؤية الشاحنات والحيوانات ليلًا. اسلك هذا الطريق نهارًا إن أمكن.',
      ),
    ],
    '35': [
      (
        Icons.landscape_outlined,
        'The scenic way, much slower: narrow in places, with sharp bends, above all down into Wadi Mujib and up again. Drive it in daylight.',
        'الطريق الجميل والأبطأ: ضيق في أماكن وفيه منعطفات حادة، خاصة نزولًا إلى وادي الموجب وصعودًا منه. اسلكه نهارًا.',
      ),
      (
        Icons.warning_amber_rounded,
        'Speed bumps at the entrance of almost every village, often without a sign or paint. Slow down as soon as you see houses.',
        'مطبات عند مدخل كل قرية تقريبًا، وكثير منها بلا إشارة أو طلاء. خفف السرعة عند رؤية البيوت.',
      ),
    ],
  };
  static const _both = <Tip>[
    (
      Icons.local_police_outlined,
      'Police checkpoints are normal on main roads and near borders. Slow down, lower the window, and keep your passport, licence and rental papers at hand.',
      'نقاط التفتيش عادية على الطرق الرئيسية وقرب الحدود. خفف السرعة وأنزل النافذة، وأبقِ جواز السفر والرخصة وأوراق السيارة في متناول يدك.',
    ),
    (
      Icons.local_gas_station_outlined,
      'Fill up before the long gaps. An attendant fills the tank; have cash ready in case the card machine is down.',
      'املأ الخزان قبل المسافات الطويلة. يعبئ لك العامل؛ واحمل نقدًا تحسبًا لتعطل جهاز البطاقات.',
    ),
  ];

  @override
  Widget build(BuildContext context) {
    final ar = context.watch<AppProvider>().isArabic;
    final tone = HeritageTone.of(context);
    return Scaffold(
      appBar: AppBar(
        leading: appBackLeading(context),
        title: Text(ar ? 'رحلة بالسيارة' : tr('Road trip')),
      ),
      body: FutureBuilder<List<RoadTrip>>(
        future: _roads,
        builder: (context, s) {
          if (!s.hasData) {
            return const Center(child: CircularProgressIndicator());
          }
          final road = s.data![_road];
          return Center(
            child: ConstrainedBox(
              constraints: const BoxConstraints(maxWidth: 640),
              child: ListView(
                padding: const EdgeInsets.fromLTRB(18, 10, 18, 34),
                children: [
                  SegmentedButton<int>(
                    segments: [
                      for (final (i, r) in s.data!.indexed)
                        ButtonSegment(value: i, label: Text(r.title(ar))),
                    ],
                    selected: {_road},
                    onSelectionChanged: (v) => setState(() => _road = v.first),
                  ),
                  const SizedBox(height: 14),
                  for (final tip in [..._about[road.id]!, ..._both])
                    TipRow(tip, ar: ar),
                  const SizedBox(height: 8),
                  Text(
                    ar ? 'من الشمال إلى الجنوب' : tr('From north to south'),
                    style: tone.label,
                  ),
                  for (final (i, town) in road.towns.indexed) ...[
                    const SizedBox(height: 14),
                    Text(town.name(ar)!, style: tone.heading(ar, 20)),
                    for (final stop in road.stops.where((x) => x.town == i))
                      ListTile(
                        contentPadding: EdgeInsets.zero,
                        dense: true,
                        leading: Icon(switch (stop.kind) {
                          'fuel' => Icons.local_gas_station_rounded,
                          'rest' => Icons.local_cafe_rounded,
                          _ => Icons.photo_camera_rounded,
                        }, color: tone.accent),
                        title: Text(
                          stop.name(ar) ??
                              switch (stop.kind) {
                                'fuel' => ar ? 'محطة وقود' : tr('Fuel station'),
                                'rest' => ar ? 'استراحة' : tr('Rest stop'),
                                _ => ar ? 'إطلالة' : tr('Viewpoint'),
                              },
                        ),
                        subtitle: Text(
                          [
                            if (stop.name(ar) != null)
                              switch (stop.kind) {
                                'fuel' => ar ? 'وقود' : tr('Fuel'),
                                'rest' => ar ? 'استراحة' : tr('Rest stop'),
                                _ => ar ? 'إطلالة' : tr('Viewpoint'),
                              },
                            if (stop.hours == '24/7')
                              ar ? 'مفتوح دائمًا' : tr('Open 24 hours'),
                          ].join(' · '),
                        ),
                        trailing: const Icon(Icons.directions_outlined),
                        onTap:
                            () => openLink(
                              context,
                              mapLink(stop.at.latitude, stop.at.longitude),
                            ),
                      ),
                    if (!road.stops.any((x) => x.town == i && x.kind == 'fuel'))
                      Text(
                        ar
                            ? 'لا محطة وقود على الخريطة هنا.'
                            : tr('No fuel station on the map here.'),
                      ),
                  ],
                  const SizedBox(height: 18),
                  Text(
                    ar
                        ? 'المواقع من المساهمين في OpenStreetMap، كانون الأول 2026. قد تكون محطة مغلقة أو ناقصة.'
                        : tr(
                          'Positions from OpenStreetMap contributors, December 2026. A station may be closed or missing.',
                        ),
                    style: Theme.of(context).textTheme.bodySmall,
                  ),
                ],
              ),
            ),
          );
        },
      ),
    );
  }
}
