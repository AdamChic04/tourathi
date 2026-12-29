import 'dart:math' as math;

import 'package:flutter/material.dart';
import 'package:latlong2/latlong.dart' show LatLng;

import '../../core/i18n/translate.dart';
import '../../data/models/models.dart';
import '../map/jordan_gis.dart';
import '../../core/theme/app_typography.dart';
import 'planner_geography.dart';

/// A locally rendered geographic overview. Lines connect site references in
/// visit order and represent straight-line estimates.
class PlannerRouteOverview extends StatelessWidget {
  const PlannerRouteOverview({
    super.key,
    required this.days,
    required this.arabic,
    required this.onOpenMap,
  });
  final List<List<Place>> days;
  final bool arabic;
  final VoidCallback onOpenMap;

  @override
  Widget build(BuildContext context) {
    final total = days.fold<int>(0, (n, day) => n + day.length);
    final mapped =
        days
            .expand((day) => day)
            .where((p) => PlannerGeography.point(p) != null)
            .length;
    final distance = days.fold<double>(
      0,
      (n, day) => n + PlannerGeography.straightLineKm(day),
    );
    String t(String en, String ar) => arabic ? ar : tr(en);
    return Container(
      decoration: BoxDecoration(
        color: const Color(0xFF173D31),
        borderRadius: BorderRadius.circular(24),
        border: Border.all(color: const Color(0xFF47705B)),
      ),
      clipBehavior: Clip.antiAlias,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Padding(
            padding: const EdgeInsets.fromLTRB(18, 17, 18, 4),
            child: Row(
              children: [
                const Icon(Icons.route_rounded, color: Color(0xFFE8B76A)),
                const SizedBox(width: 9),
                Expanded(
                  child: Text(
                    t('Journey map', 'خريطة الرحلة'),
                    style: const TextStyle(
                      color: Colors.white,
                      fontFamily: AppTypography.displayFont,
                      fontFamilyFallback: AppTypography.displayFallback,
                      fontSize: 20,
                      fontWeight: FontWeight.w800,
                    ),
                  ),
                ),
              ],
            ),
          ),
          SizedBox(
            height: 165,
            width: double.infinity,
            child: CustomPaint(painter: _RoutePainter(days)),
          ),
          Padding(
            padding: const EdgeInsets.fromLTRB(18, 6, 18, 16),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  t(
                    tr('{0} of {1} stops mapped', [mapped, total]),
                    'تم تحديد $mapped من $total وجهات',
                  ),
                  style: const TextStyle(
                    color: Colors.white,
                    fontWeight: FontWeight.w700,
                  ),
                ),
                const SizedBox(height: 4),
                Text(
                  distance > 0
                      ? t(
                        tr('{0} km between mapped stops · straight line', [
                          distance.toStringAsFixed(1),
                        ]),
                        '${distance.toStringAsFixed(1)} كم بين الوجهات المحددة · خط مستقيم',
                      )
                      : t(
                        'Distances appear when consecutive stops have coordinates.',
                        'تظهر المسافات عند توفر إحداثيات لوجهتين متتاليتين.',
                      ),
                  style: const TextStyle(color: Colors.white70, fontSize: 12),
                ),
                const SizedBox(height: 12),
                FilledButton.icon(
                  style: FilledButton.styleFrom(
                    backgroundColor: const Color(0xFFE8B76A),
                    foregroundColor: const Color(0xFF173D31),
                  ),
                  onPressed: onOpenMap,
                  icon: const Icon(Icons.map_outlined),
                  label: Text(t('Open itinerary map', 'افتح خريطة الرحلة')),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}

class _RoutePainter extends CustomPainter {
  _RoutePainter(this.days);
  final List<List<Place>> days;

  @override
  void paint(Canvas canvas, Size size) {
    final points = [
      for (final day in days)
        [for (final place in day) PlannerGeography.point(place)],
    ];
    final known = points.expand((day) => day).whereType<LatLng>().toList();
    final all =
        known.isEmpty ? const [LatLng(29, 35), LatLng(33.5, 39.5)] : known;
    final minLat = all.map((p) => p.latitude).reduce(math.min) - .08;
    final maxLat = all.map((p) => p.latitude).reduce(math.max) + .08;
    final minLon = all.map((p) => p.longitude).reduce(math.min) - .08;
    final maxLon = all.map((p) => p.longitude).reduce(math.max) + .08;
    final factor = math.cos((minLat + maxLat) / 2 * math.pi / 180);
    final scale = math.min(
      (size.width - 36) / ((maxLon - minLon) * factor),
      (size.height - 28) / (maxLat - minLat),
    );
    Offset project(LatLng p) => Offset(
      size.width / 2 + (p.longitude - (minLon + maxLon) / 2) * factor * scale,
      size.height / 2 - (p.latitude - (minLat + maxLat) / 2) * scale,
    );
    canvas.save();
    canvas.clipRect(Offset.zero & size);
    final grid =
        Paint()
          ..color = const Color(0x224DA17C)
          ..strokeWidth = 1;
    for (var x = 0.0; x < size.width; x += 24) {
      canvas.drawLine(Offset(x, 0), Offset(x, size.height), grid);
    }
    for (var y = 0.0; y < size.height; y += 24) {
      canvas.drawLine(Offset(0, y), Offset(size.width, y), grid);
    }
    final boundary =
        Paint()
          ..color = const Color(0x554E9A72)
          ..style = PaintingStyle.stroke
          ..strokeWidth = 1;
    for (final region in JordanGis.governorates) {
      for (final polygon in region.polygons) {
        final path = Path();
        for (var i = 0; i < polygon.first.length; i++) {
          final p = project(polygon.first[i]);
          if (i == 0) {
            path.moveTo(p.dx, p.dy);
          } else {
            path.lineTo(p.dx, p.dy);
          }
        }
        canvas.drawPath(path..close(), boundary);
      }
    }
    const colors = [
      Color(0xFFE8B76A),
      Color(0xFF77D3B1),
      Color(0xFF87B9F2),
      Color(0xFFE99E89),
    ];
    for (var d = 0; d < points.length; d++) {
      final color = colors[d % colors.length];
      final paint =
          Paint()
            ..color = color
            ..strokeWidth = 2.5
            ..strokeCap = StrokeCap.round;
      for (var i = 1; i < points[d].length; i++) {
        final a = points[d][i - 1], b = points[d][i];
        if (a != null && b != null) {
          canvas.drawLine(project(a), project(b), paint);
        }
      }
      for (final p in points[d].whereType<LatLng>()) {
        canvas.drawCircle(
          project(p),
          5.5,
          Paint()..color = const Color(0xFF173D31),
        );
        canvas.drawCircle(project(p), 3.8, Paint()..color = color);
      }
    }
    canvas.restore();
  }

  @override
  bool shouldRepaint(covariant _RoutePainter oldDelegate) =>
      oldDelegate.days != days;
}
