/// Turns what people type into the international form, or null when it can't be
/// a phone number. Numbers without a country code are read as Jordanian.
String? normalizePhone(String input) {
  const eastern = '٠١٢٣٤٥٦٧٨٩';
  var s = input.trim();
  for (var i = 0; i < 10; i++) {
    s = s.replaceAll(eastern[i], '$i');
  }
  if (!RegExp(r'^[+()\d\s.-]+$').hasMatch(s)) return null;
  s = s.replaceAll(RegExp(r'[^\d+]'), '');
  if (s.startsWith('00')) s = '+${s.substring(2)}';
  if (s.startsWith('07')) s = '+962${s.substring(1)}';
  if (s.startsWith('7') && s.length == 9) s = '+962$s';
  if (s.startsWith('962')) s = '+$s';
  if (s.startsWith('+9620')) s = '+962${s.substring(5)}';
  if (s.startsWith('+962')) {
    return RegExp(r'^\+962(7[789]\d{7}|[2-6]\d{7})$').hasMatch(s) ? s : null;
  }
  return RegExp(r'^\+[1-9]\d{7,14}$').hasMatch(s) ? s : null;
}
