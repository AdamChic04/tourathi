/// Reads numbers the way people type them in English and Arabic: Arabic-Indic
/// digits, `1,000` thousands separators and `1,5` or `1٫5` decimals.
String _latinDigits(String value) => value.trim().replaceAllMapped(
  RegExp('[٠-٩۰-۹]'),
  (match) {
    final code = match[0]!.codeUnitAt(0);
    return '${code - (code >= 0x06F0 ? 0x06F0 : 0x0660)}';
  },
);

final _groupedThousands = RegExp(r'^[1-9]\d{0,2}(,\d{3})+(\.\d+)?$');

double? parseAmount(String input) {
  final text = _latinDigits(
    input,
  ).replaceAll('٬', '').replaceAll('٫', '.').replaceAll(' ', '');
  return double.tryParse(
    _groupedThousands.hasMatch(text)
        ? text.replaceAll(',', '')
        : text.replaceAll(',', '.'),
  );
}

int? parseCount(String input) => int.tryParse(_latinDigits(input));

/// Shows a price range, or one price when both ends read the same.
String formatRange(String low, String high) =>
    low == high ? low : '$low–$high';
