import 'dart:math';

import 'package:flutter/material.dart';
import 'package:latlong2/latlong.dart' hide Path;
import 'package:provider/provider.dart';

import '../../core/auth/sign_in_gate.dart';
import '../../core/i18n/translate.dart';
import '../../core/providers/app_provider.dart';
import '../../core/services/device_location.dart';
import '../../core/widgets/heritage_design.dart';
import '../../data/mock/jordan_place_seed.dart';
import '../../data/models/models.dart';
import '../../data/models/place_contact.dart';
import '../../data/repositories/place_visit_facts_repository.dart';
import '../ai_planner/saved_plans_store.dart';
import '../food/restaurants_tab.dart' show distanceText, openLink;
import 'offline_trip.dart';

/// The trip for places without signal: stops, roads drawn from the phone, turn
/// by turn directions, hours and phone numbers.
class OfflineTripScreen extends StatefulWidget {
  const OfflineTripScreen({super.key, required this.plan});
  final SavedPlanRecord plan;
  @override
  State<OfflineTripScreen> createState() => _OfflineTripScreenState();
}

class _OfflineTripScreenState extends State<OfflineTripScreen> {
  OfflineTrip? _trip;
  LatLng? _here;
  bool _loading = true, _busy = false;
  int _day = 0;

  @override
  void initState() {
    super.initState();
    OfflineTripStore.load(widget.plan.id).then((trip) {
      if (mounted) {
        setState(() {
          _trip = trip;
          _loading = false;
        });
      }
    });
  }

  Future<void> _save() async {
    setState(() => _busy = true);
    try {
      final trip = await const OfflineTripStore().save(widget.plan);
      if (!mounted) return;
      setState(() {
        _trip = trip;
        _day = 0;
      });
      showNotice(
        context,
        'Saved. This page now works without internet.',
        'تم الحفظ. تعمل هذه الصفحة الآن دون إنترنت.',
      );
    } catch (_) {
      if (mounted) {
        showNotice(
          context,
          'Could not download the roads. Try again while you have internet.',
          'تعذر تنزيل الطرق. حاول مجددًا أثناء اتصالك بالإنترنت.',
        );
      }
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  Future<void> _locate() async {
    try {
      final here = await DeviceLocation.locate();
      if (mounted) setState(() => _here = here);
    } catch (_) {
      if (mounted) {
        showNotice(
          context,
          'We could not find your location. Allow it in your phone settings.',
          'تعذر تحديد موقعك. اسمح بالموقع في إعدادات الهاتف.',
        );
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    final ar = context.watch<AppProvider>().isArabic;
    final trip = _trip;
    return Scaffold(
      appBar: AppBar(
        title: Text(ar ? 'رحلة دون اتصال' : tr('Offline trip')),
        actions: [
          if (trip != null)
            PopupMenuButton<String>(
              tooltip: ar ? 'خيارات' : tr('Options'),
              onSelected: (v) async {
                if (v == 'update') {
                  await _save();
                } else {
                  await OfflineTripStore.remove(widget.plan.id);
                  if (mounted) setState(() => _trip = null);
                }
              },
              itemBuilder:
                  (_) => [
                    PopupMenuItem(
                      value: 'update',
                      child: Text(ar ? 'تحديث الطرق' : tr('Update the roads')),
                    ),
                    PopupMenuItem(
                      value: 'remove',
                      child: Text(
                        ar ? 'إزالة من الهاتف' : tr('Remove from phone'),
                      ),
                    ),
                  ],
            ),
        ],
      ),
      body:
          _loading
              ? const Center(child: CircularProgressIndicator())
              : Center(
                child: ConstrainedBox(
                  constraints: const BoxConstraints(maxWidth: 680),
                  child: ListView(
                    padding: const EdgeInsets.fromLTRB(18, 10, 18, 36),
                    children: [
                      if (_busy) const LinearProgressIndicator(),
                      Text(
                        widget.plan.displayTitle(ar),
                        style: HeritageTone.of(context).heading(ar, 25),
                      ),
                      const SizedBox(height: 8),
                      if (trip == null) ..._intro(ar) else ..._saved(trip, ar),
                    ],
                  ),
                ),
              ),
    );
  }

  List<Widget> _intro(bool ar) => [
    Text(
      ar
          ? 'في وادي رم وضانا وعلى طريق الصحراء قد لا تجد إشارة. احفظ الرحلة الآن لتبقى معك الطرق والاتجاهات وساعات العمل وأرقام الهواتف.'
          : tr(
            'Wadi Rum, Dana and the Desert Highway often have no signal. Save the trip now to keep the roads, directions, opening hours and phone numbers with you.',
          ),
    ),
    const SizedBox(height: 18),
    FilledButton.icon(
      key: const Key('save_offline'),
      onPressed: _busy ? null : _save,
      icon: const Icon(Icons.download_for_offline_outlined),
      label: Text(ar ? 'حفظ على الهاتف' : tr('Save on this phone')),
    ),
  ];

  List<Widget> _saved(OfflineTrip trip, bool ar) {
    final tone = HeritageTone.of(context);
    final day = trip.days[_day.clamp(0, trip.days.length - 1)];
    final points = [
      for (final id in day.stops)
        if (OfflineTripStore.positionOf(id) case final p?) p,
    ];
    final places = {for (final p in JordanPlaceSeed.places) p.id: p};
    return [
      Row(
        children: [
          Icon(Icons.offline_pin_outlined, color: tone.accent),
          const SizedBox(width: 8),
          Expanded(
            child: Text(
              ar
                  ? 'محفوظة على الهاتف منذ ${trip.savedOn.day}/${trip.savedOn.month}/${trip.savedOn.year}'
                  : tr('On this phone since {0}/{1}/{2}', [
                    trip.savedOn.day,
                    trip.savedOn.month,
                    trip.savedOn.year,
                  ]),
            ),
          ),
        ],
      ),
      const SizedBox(height: 12),
      Wrap(
        spacing: 8,
        children: [
          for (var i = 0; i < trip.days.length; i++)
            ChoiceChip(
              label: Text(ar ? 'اليوم ${i + 1}' : tr('Day {0}', [i + 1])),
              selected: _day == i,
              onSelected: (_) => setState(() => _day = i),
            ),
        ],
      ),
      const SizedBox(height: 12),
      if (points.isNotEmpty) ...[
        Container(
          height: 330,
          clipBehavior: Clip.antiAlias,
          decoration: BoxDecoration(
            color: tone.panel.withValues(alpha: .55),
            borderRadius: BorderRadius.circular(22),
          ),
          child: InteractiveViewer(
            maxScale: 8,
            child: SizedBox.expand(
              child: CustomPaint(
                painter: _RoadPainter(
                  line: day.line,
                  stops: points,
                  here: _here,
                  road: tone.accent,
                  ink: tone.ink,
                  page: tone.page,
                ),
              ),
            ),
          ),
        ),
        const SizedBox(height: 8),
        OutlinedButton.icon(
          onPressed: _locate,
          icon: const Icon(Icons.my_location_rounded),
          label: Text(ar ? 'أين أنا على الطريق؟' : tr('Show where I am')),
        ),
        if (_here != null)
          Text(
            [
              for (final (i, p) in points.indexed)
                '${i + 1}: ${distanceText(const Distance()(_here!, p), ar)}',
            ].join('   '),
            textAlign: TextAlign.center,
            style: Theme.of(context).textTheme.bodySmall,
          ),
      ],
      if (day.hasRoute)
        Padding(
          padding: const EdgeInsets.only(top: 8),
          child: Text(
            ar
                ? 'القيادة: ${distanceText(day.metres, ar)}، نحو ${_time(day.seconds, ar)}'
                : tr('Driving: {0}, about {1}', [
                  distanceText(day.metres, ar),
                  _time(day.seconds, ar),
                ]),
            style: const TextStyle(fontWeight: FontWeight.w700),
          ),
        )
      else if (points.length > 1)
        Padding(
          padding: const EdgeInsets.only(top: 8),
          child: Text(
            ar
                ? 'لم نجد طريقًا لهذا اليوم. تظهر المحطات فقط.'
                : tr(
                  'No road was found for this day. Only the stops are shown.',
                ),
          ),
        ),
      const SizedBox(height: 14),
      for (final (i, id) in day.stops.indexed) ...[
        if (places[id] case final place?) _stop(i, place, ar),
        if (i < day.legs.length) _directions(day.legs[i], ar),
      ],
      if (day.stops.isEmpty)
        Text(
          ar
              ? 'لا محطات بموقع معروف في هذا اليوم.'
              : tr('No stops with a known position on this day.'),
        ),
      const SizedBox(height: 16),
      Text(
        ar
            ? 'الطرق من OpenStreetMap وOSRM وقت الحفظ. اتبع لافتات الطريق، ولا تقد في الصحراء دون مرشد.'
            : tr(
              'Roads from OpenStreetMap and OSRM as of the day you saved. Follow road signs, and do not drive into the desert without a guide.',
            ),
        style: Theme.of(context).textTheme.bodySmall,
      ),
    ];
  }

  String _time(double seconds, bool ar) {
    final m = (seconds / 60).round();
    final h = m ~/ 60, rest = m % 60;
    if (h == 0) return ar ? '$m دقيقة' : tr('{0} min', [m]);
    return ar ? '$h س $rest د' : tr('{0} h {1} min', [h, rest]);
  }

  Widget _stop(int i, Place place, bool ar) {
    final facts = PlaceVisitFactsRepository.forId(place.id);
    final hours =
        ar
            ? facts?.hoursTextAr ?? facts?.hoursTextEn
            : trOrNull(facts?.hoursTextEn);
    final call = PlaceContact.of(place)?.callUri;
    return Card(
      margin: const EdgeInsets.symmetric(vertical: 4),
      child: ListTile(
        leading: CircleAvatar(
          backgroundColor: HeritageTone.of(context).accent,
          foregroundColor: HeritageTone.of(context).page,
          child: Text('${i + 1}'),
        ),
        title: Text(
          ar ? place.nameAr : place.name,
          style: const TextStyle(fontWeight: FontWeight.w700),
        ),
        subtitle:
            hours == null
                ? null
                : Text(hours, maxLines: 4, overflow: TextOverflow.ellipsis),
        trailing:
            call == null
                ? null
                : IconButton(
                  tooltip: ar ? 'اتصال' : tr('Call'),
                  onPressed: () => openLink(context, call),
                  icon: const Icon(Icons.call_outlined),
                ),
      ),
    );
  }

  Widget _directions(List<OfflineStep> steps, bool ar) => ExpansionTile(
    leading: const Icon(Icons.turn_right_rounded),
    title: Text(
      ar ? 'الاتجاهات إلى المحطة التالية' : tr('Directions to the next stop'),
    ),
    children: [
      for (final s in steps)
        ListTile(
          dense: true,
          title: Text(s.text(ar)),
          trailing: s.metres < 1 ? null : Text(distanceText(s.metres, ar)),
        ),
    ],
  );
}

class _RoadPainter extends CustomPainter {
  _RoadPainter({
    required this.line,
    required this.stops,
    required this.here,
    required this.road,
    required this.ink,
    required this.page,
  });
  final List<LatLng> line, stops;
  final LatLng? here;
  final Color road, ink, page;

  @override
  void paint(Canvas canvas, Size size) {
    final all = [...line, ...stops];
    if (all.isEmpty) return;
    final minLat = all.map((p) => p.latitude).reduce(min);
    final maxLat = all.map((p) => p.latitude).reduce(max);
    final minLon = all.map((p) => p.longitude).reduce(min);
    final maxLon = all.map((p) => p.longitude).reduce(max);
    // A degree of longitude is shorter than one of latitude in Jordan.
    final squeeze = cos((minLat + maxLat) / 2 * pi / 180);
    const pad = 34.0;
    final width = max((maxLon - minLon) * squeeze, .004);
    final height = max(maxLat - minLat, .004);
    final scale = min(
      (size.width - pad * 2) / width,
      (size.height - pad * 2) / height,
    );
    final midLon = (minLon + maxLon) / 2, midLat = (minLat + maxLat) / 2;
    Offset at(LatLng p) => Offset(
      size.width / 2 + (p.longitude - midLon) * squeeze * scale,
      size.height / 2 - (p.latitude - midLat) * scale,
    );

    if (line.length > 1) {
      final path = Path()..moveTo(at(line.first).dx, at(line.first).dy);
      for (final p in line.skip(1)) {
        path.lineTo(at(p).dx, at(p).dy);
      }
      canvas.drawPath(
        path,
        Paint()
          ..style = PaintingStyle.stroke
          ..strokeWidth = 4
          ..strokeCap = StrokeCap.round
          ..strokeJoin = StrokeJoin.round
          ..color = road,
      );
    }
    for (final (i, p) in stops.indexed) {
      canvas
        ..drawCircle(at(p), 13, Paint()..color = page)
        ..drawCircle(at(p), 11, Paint()..color = ink);
      final text = TextPainter(
        text: TextSpan(
          text: '${i + 1}',
          style: TextStyle(
            color: page,
            fontSize: 12,
            fontWeight: FontWeight.w800,
          ),
        ),
        textDirection: TextDirection.ltr,
      )..layout();
      text.paint(canvas, at(p) - Offset(text.width / 2, text.height / 2));
    }
    if (here case final me?) {
      final spot = at(me);
      if ((Offset.zero & size).contains(spot)) {
        canvas
          ..drawCircle(spot, 9, Paint()..color = Colors.white)
          ..drawCircle(spot, 6.5, Paint()..color = const Color(0xFF2F7BEA));
      }
    }
    // North, and a scale bar of a round length.
    final arrow = TextPainter(
      text: TextSpan(
        text: 'N ↑',
        style: TextStyle(color: ink, fontSize: 12, fontWeight: FontWeight.w700),
      ),
      textDirection: TextDirection.ltr,
    )..layout();
    arrow.paint(canvas, Offset(size.width - arrow.width - 14, 12));
    final perKm = scale / 111.32;
    final km = [
      1,
      2,
      5,
      10,
      20,
      50,
      100,
    ].lastWhere((k) => k * perKm < size.width * .4, orElse: () => 1);
    final y = size.height - 16;
    canvas.drawLine(
      Offset(16, y),
      Offset(16 + km * perKm, y),
      Paint()
        ..color = ink
        ..strokeWidth = 2,
    );
    final label = TextPainter(
      text: TextSpan(
        text: '$km km',
        style: TextStyle(color: ink, fontSize: 12),
      ),
      textDirection: TextDirection.ltr,
    )..layout();
    label.paint(canvas, Offset(16, y - 18));
  }

  @override
  bool shouldRepaint(_RoadPainter old) =>
      old.line != line || old.here != here || old.road != road;
}
