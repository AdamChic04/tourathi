import 'i18n/translate.dart';

/// Reads opening hours as OpenStreetMap writes them: "Sa-Th 10:00-22:00;
/// Fr 14:00-22:00", "Nov-Mar 08:00-16:00", "24/7", "Tu off". Anything it does
/// not fully understand gives null, so the app never guesses.
class OpeningHours {
  OpeningHours._(this._rules);
  final List<_Rule> _rules;

  static const _days = ['Mo', 'Tu', 'We', 'Th', 'Fr', 'Sa', 'Su'];
  static const _months = [
    'Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', //
    'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec',
  ];

  /// The time in Jordan, whatever the phone is set to. Jordan stays at UTC+3.
  static DateTime jordanNow() =>
      DateTime.now().toUtc().add(const Duration(hours: 3));

  static OpeningHours? parse(String? text) {
    final source = text?.trim() ?? '';
    if (source.isEmpty) return null;
    if (source == '24/7') {
      return OpeningHours._([
        _Rule(const {}, const {}, const [(0, 1440)]),
      ]);
    }
    final rules = <_Rule>[];
    for (final part in source.split(';')) {
      if (part.trim().isEmpty) continue;
      final rule = _rule(part.trim());
      if (rule == null) return null;
      rules.add(rule);
    }
    return rules.isEmpty ? null : OpeningHours._(rules);
  }

  static _Rule? _rule(String text) {
    var months = <int>{}, days = <int>{};
    final times = <(int, int)>[];
    var closed = false;
    for (final word in text
        .replaceAll(RegExp(r'\s*,\s*'), ',')
        .replaceAll(RegExp(r'\s*-\s*'), '-')
        .split(RegExp(r'\s+'))) {
      if (word == 'off' || word == 'closed') {
        closed = true;
      } else if (RegExp(r'^[A-Z][a-z]{2}').hasMatch(word)) {
        final set = _set(word, _months);
        if (set == null) return null;
        months = set;
      } else if (RegExp(r'^[A-Z][a-z]').hasMatch(word)) {
        final set = _set(word, _days);
        if (set == null) return null;
        days = set;
      } else {
        for (final range in word.split(',')) {
          final m = RegExp(
            r'^(\d{1,2}):(\d\d)-(\d{1,2}):(\d\d)$',
          ).firstMatch(range);
          if (m == null) return null;
          final n = [for (var i = 1; i < 5; i++) int.parse(m.group(i)!)];
          if (n[0] > 24 || n[2] > 30 || n[1] > 59 || n[3] > 59) return null;
          final from = n[0] * 60 + n[1];
          var to = n[2] * 60 + n[3];
          // "Mo-Su 12:00-12:00" is a mapping mistake, not a full day.
          if (from == to) return null;
          if (to < from) to += 1440;
          times.add((from, to));
        }
      }
    }
    if (closed == times.isNotEmpty) return null;
    return _Rule(months, days, times);
  }

  static Set<int>? _set(String word, List<String> names) {
    final found = <int>{};
    for (final part in word.split(',')) {
      final ends = part.split('-');
      final from = names.indexOf(ends.first), to = names.indexOf(ends.last);
      if (ends.length > 2 || from < 0 || to < 0) return null;
      for (var i = from; ; i = (i + 1) % names.length) {
        found.add(i);
        if (i == to) break;
      }
    }
    return found;
  }

  /// The hours of one day in minutes; the last matching rule decides.
  List<(int, int)>? _on(DateTime day) {
    for (final r in _rules.reversed) {
      if ((r.months.isEmpty || r.months.contains(day.month - 1)) &&
          (r.days.isEmpty || r.days.contains(day.weekday - 1))) {
        return r.times;
      }
    }
    return null;
  }

  /// Open or closed at [at] (Jordan time), and when that changes today.
  OpenState stateAt(DateTime at) {
    final minute = at.hour * 60 + at.minute;
    final yesterday =
        _on(DateTime.utc(at.year, at.month, at.day - 1)) ?? const [];
    for (final (_, to) in yesterday) {
      if (to > 1440 && minute < to - 1440) {
        return OpenState(true, closes: to - 1440);
      }
    }
    final today = [...?_on(DateTime.utc(at.year, at.month, at.day))]
      ..sort((a, b) => a.$1.compareTo(b.$1));
    for (final (from, to) in today) {
      if (minute >= from && minute < to) {
        final allDay = from == 0 && to == 1440;
        return OpenState(true, closes: allDay ? null : to % 1440);
      }
      if (minute < from) return OpenState(false, opens: from);
    }
    return const OpenState(false);
  }
}

class _Rule {
  const _Rule(this.months, this.days, this.times);
  final Set<int> months, days;
  final List<(int, int)> times;
}

class OpenState {
  const OpenState(this.open, {this.opens, this.closes});
  final bool open;

  /// Minutes after midnight: the next opening today, or the closing time.
  final int? opens, closes;

  static String clock(int minutes) =>
      '${(minutes ~/ 60).toString().padLeft(2, '0')}:${(minutes % 60).toString().padLeft(2, '0')}';

  String label(bool ar) {
    if (open) {
      if (closes == null)
        return ar ? 'مفتوح على مدار الساعة' : tr('Open all day');
      return ar
          ? 'مفتوح غالبًا حتى ${clock(closes!)}'
          : tr('Likely open until {0}', [clock(closes!)]);
    }
    if (opens != null) {
      return ar ? 'يفتح ${clock(opens!)}' : tr('Opens at {0}', [clock(opens!)]);
    }
    return ar ? 'مغلق غالبًا الآن' : tr('Likely closed now');
  }
}
