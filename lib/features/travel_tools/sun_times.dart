import 'dart:math';

/// Sunrise, sunset and the soft light around them, worked out for a place and a
/// day. Minutes after midnight in Jordan time (UTC+3 all year).
class SunTimes {
  const SunTimes(
    this.sunrise,
    this.morningEnds,
    this.eveningStarts,
    this.sunset,
  );
  final int sunrise, morningEnds, eveningStarts, sunset;

  /// NOAA's solar equations; right to about a minute at this latitude.
  static SunTimes of(DateTime day, double lat, double lon) {
    final start = DateTime.utc(day.year);
    final n =
        DateTime.utc(day.year, day.month, day.day).difference(start).inDays;
    final g = 2 * pi / 365 * (n + .5);
    final equation =
        229.18 *
        (.000075 +
            .001868 * cos(g) -
            .032077 * sin(g) -
            .014615 * cos(2 * g) -
            .040849 * sin(2 * g));
    final tilt =
        .006918 -
        .399912 * cos(g) +
        .070257 * sin(g) -
        .006758 * cos(2 * g) +
        .000907 * sin(2 * g) -
        .002697 * cos(3 * g) +
        .00148 * sin(3 * g);
    final phi = lat * pi / 180;
    final noon = 720 - 4 * lon - equation + 180;
    int half(double altitude) {
      final h = acos(
        (sin(altitude * pi / 180) - sin(phi) * sin(tilt)) /
            (cos(phi) * cos(tilt)),
      );
      return (4 * h * 180 / pi).round();
    }

    final day0 = half(-.833), soft = half(6);
    return SunTimes(
      noon.round() - day0,
      noon.round() - soft,
      noon.round() + soft,
      noon.round() + day0,
    );
  }
}
