import 'dart:math';

import 'package:flutter/material.dart';
import 'package:latlong2/latlong.dart' hide Path;
import 'package:provider/provider.dart';

import '../../core/auth/sign_in_gate.dart';
import '../../core/i18n/translate.dart';
import '../../core/providers/app_provider.dart';
import '../../core/services/device_location.dart';
import '../../core/widgets/app_back_leading.dart';
import '../../core/widgets/heritage_design.dart';
import 'travel_data.dart';

/// Paths of Petra, Dana and Wadi Rum, drawn from the app itself: no internet.
class TrailMapScreen extends StatefulWidget {
  const TrailMapScreen({super.key, this.initial = 'petra'});
  final String initial;
  @override
  State<TrailMapScreen> createState() => _TrailMapScreenState();
}

class _TrailMapScreenState extends State<TrailMapScreen> {
  late String _id = widget.initial;
  late final _areas = TravelData.trails();
  final _view = TransformationController();
  LatLng? _here;
  double _zoom = 1;

  @override
  void initState() {
    super.initState();
    _view.addListener(() {
      final z = _view.value.getMaxScaleOnAxis();
      // Names appear in steps; redrawing on every movement would be slow.
      if ((z - _zoom).abs() > .4) setState(() => _zoom = z);
    });
  }

  @override
  void dispose() {
    _view.dispose();
    super.dispose();
  }

  Future<void> _locate(TrailArea area) async {
    try {
      final here = await DeviceLocation.locate();
      if (!mounted) return;
      setState(() => _here = here);
      if (!area.contains(here)) {
        showNotice(
          context,
          'You are outside this map.',
          'أنت خارج حدود هذه الخريطة.',
        );
      }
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
    final tone = HeritageTone.of(context);
    return Scaffold(
      appBar: AppBar(
        leading: appBackLeading(context),
        title: Text(ar ? 'خرائط المسارات' : tr('Trail maps')),
      ),
      body: FutureBuilder<List<TrailArea>>(
        future: _areas,
        builder: (context, s) {
          if (!s.hasData) {
            return const Center(child: CircularProgressIndicator());
          }
          final area = s.data!.firstWhere(
            (a) => a.id == _id,
            orElse: () => s.data!.first,
          );
          return Column(
            children: [
              Padding(
                padding: const EdgeInsets.fromLTRB(14, 6, 14, 8),
                child: Wrap(
                  spacing: 8,
                  children: [
                    for (final a in s.data!)
                      ChoiceChip(
                        label: Text(a.title(ar)),
                        selected: a.id == area.id,
                        onSelected:
                            (_) => setState(() {
                              _id = a.id;
                              _view.value = Matrix4.identity();
                              _zoom = 1;
                            }),
                      ),
                  ],
                ),
              ),
              Expanded(
                child: ClipRect(
                  child: ColoredBox(
                    color:
                        tone.dark
                            ? const Color(0xFF14302A)
                            : const Color(0xFFF0E8D6),
                    child: InteractiveViewer(
                      transformationController: _view,
                      maxScale: 14,
                      child: SizedBox.expand(
                        child: CustomPaint(
                          painter: _TrailPainter(area, _here, _zoom, tone, ar),
                        ),
                      ),
                    ),
                  ),
                ),
              ),
              SafeArea(
                top: false,
                child: Padding(
                  padding: const EdgeInsets.fromLTRB(16, 10, 16, 10),
                  child: Column(
                    children: [
                      Wrap(
                        spacing: 16,
                        runSpacing: 4,
                        children: [
                          for (final (color, en, arabic) in [
                            (_TrailPainter.path(tone), 'Path', 'ممر مشي'),
                            (_TrailPainter.track(tone), 'Track', 'طريق ترابي'),
                            (_TrailPainter.road(tone), 'Road', 'طريق'),
                          ])
                            Row(
                              mainAxisSize: MainAxisSize.min,
                              children: [
                                Container(width: 18, height: 4, color: color),
                                const SizedBox(width: 6),
                                Text(ar ? arabic : tr(en)),
                              ],
                            ),
                        ],
                      ),
                      const SizedBox(height: 8),
                      OutlinedButton.icon(
                        onPressed: () => _locate(area),
                        icon: const Icon(Icons.my_location_rounded),
                        label: Text(ar ? 'أين أنا؟' : tr('Where am I?')),
                      ),
                      Text(
                        ar
                            ? 'كبّر لرؤية الأسماء. من OpenStreetMap، وقد تنقصها مسارات أو تكون غير سالكة. لا تسلك المسارات الخلفية وحدك.'
                            : tr(
                              'Zoom in for names. From OpenStreetMap; paths can be missing or unsafe. Do not walk back trails alone.',
                            ),
                        textAlign: TextAlign.center,
                        style: Theme.of(context).textTheme.bodySmall,
                      ),
                    ],
                  ),
                ),
              ),
            ],
          );
        },
      ),
    );
  }
}

class _TrailPainter extends CustomPainter {
  _TrailPainter(this.area, this.here, this.zoom, this.tone, this.ar);
  final TrailArea area;
  final LatLng? here;
  final double zoom;
  final HeritageTone tone;
  final bool ar;

  static Color path(HeritageTone t) =>
      t.dark ? const Color(0xFFFFC36B) : const Color(0xFFB3541E);
  static Color track(HeritageTone t) =>
      t.dark ? const Color(0xFF9DB7A4) : const Color(0xFF7D8A5C);
  static Color road(HeritageTone t) =>
      t.dark ? const Color(0xFFF4F1E6) : const Color(0xFF4A4A44);

  @override
  void paint(Canvas canvas, Size size) {
    final squeeze = cos((area.south + area.north) / 2 * pi / 180);
    final scale = min(
      size.width / ((area.east - area.west) * squeeze),
      size.height / (area.north - area.south),
    );
    final midLat = (area.north + area.south) / 2;
    final midLon = (area.east + area.west) / 2;
    Offset at(LatLng p) => Offset(
      size.width / 2 + (p.longitude - midLon) * squeeze * scale,
      size.height / 2 - (p.latitude - midLat) * scale,
    );
    for (final kind in [2, 1, 0]) {
      final all = Path();
      for (final (k, line) in area.lines) {
        if (k != kind) continue;
        all.moveTo(at(line.first).dx, at(line.first).dy);
        for (final p in line.skip(1)) {
          all.lineTo(at(p).dx, at(p).dy);
        }
      }
      canvas.drawPath(
        all,
        Paint()
          ..style = PaintingStyle.stroke
          ..strokeJoin = StrokeJoin.round
          ..strokeWidth = (kind == 0 ? 2.2 : 1.6) / sqrt(zoom)
          ..color = switch (kind) {
            0 => path(tone),
            1 => track(tone),
            _ => road(tone),
          },
      );
    }
    // Names only where they do not cover each other.
    final taken = <Rect>[];
    final order = [...area.points]
      ..sort((a, b) => _rank(a).compareTo(_rank(b)));
    for (final p in order) {
      final spot = at(p.at);
      canvas.drawCircle(
        spot,
        2.6 / zoom.clamp(1, 6),
        Paint()..color = tone.ink,
      );
      final name =
          p.kind == 'toilets'
              ? (ar ? 'دورات مياه' : tr('Toilets'))
              : p.name(ar);
      if (name == null || (_rank(p) > 1 && zoom < 2.5)) continue;
      final text = TextPainter(
        text: TextSpan(
          text: name,
          style: TextStyle(
            color: tone.ink,
            fontSize: 12 / zoom,
            fontWeight: FontWeight.w600,
          ),
        ),
        textDirection: ar ? TextDirection.rtl : TextDirection.ltr,
      )..layout(maxWidth: 150 / zoom);
      final box = Rect.fromLTWH(
        spot.dx + 4 / zoom,
        spot.dy - text.height / 2,
        text.width,
        text.height,
      );
      if (taken.any(box.inflate(2 / zoom).overlaps)) continue;
      taken.add(box);
      text.paint(canvas, box.topLeft);
    }
    if (here case final me? when area.contains(me)) {
      canvas
        ..drawCircle(at(me), 8 / zoom, Paint()..color = Colors.white)
        ..drawCircle(
          at(me),
          6 / zoom,
          Paint()..color = const Color(0xFF2F7BEA),
        );
    }
  }

  static final _famous = RegExp(
    r'treasury|monastery|theat|royal|high place|^(the )?siq\b|visitor|little petra|obelisk|lawrence|khazali|burdah|um fruth|feynan|dana|qasr al-bint|great temple',
    caseSensitive: false,
  );

  static int _rank(MapSpot p) => switch (p.kind) {
    _ when _famous.hasMatch(p.name(false) ?? '') => -1,
    'viewpoint' || 'arch' || 'peak' => 1,
    'site' || 'spring' => 0,
    'camp_site' => 3,
    _ => 2,
  };

  @override
  bool shouldRepaint(_TrailPainter old) =>
      old.area.id != area.id ||
      old.here != here ||
      old.zoom != zoom ||
      old.ar != ar ||
      old.tone.dark != tone.dark;
}
