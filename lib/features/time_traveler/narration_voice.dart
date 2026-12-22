/// Voice metadata varies by speech engine and platform.
class NarrationVoice {
  const NarrationVoice(
    this.name,
    this.locale,
    this.quality,
    this.network,
    this.identifier,
  );
  final String name, locale, quality, identifier;
  final bool network;
  String get key => '$locale|$name|$identifier';

  factory NarrationVoice.fromMap(Map map) => NarrationVoice(
    map['name']?.toString() ?? '',
    map['locale']?.toString() ?? '',
    map['quality']?.toString().toLowerCase() ?? '',
    map['network_required']?.toString() == '1' ||
        map['network_required'] == true,
    map['identifier']?.toString() ?? '',
  );

  int get rank {
    final qualityScore = switch (quality) {
      'premium' || 'very high' => 5,
      'enhanced' || 'high' => 4,
      'normal' || 'default' => 3,
      'low' => 2,
      'very low' => 1,
      _ => 0,
    };
    return qualityScore * 2 + (network ? 0 : 1);
  }

  Map<String, String> get selection => {
    'name': name,
    'locale': locale,
    if (identifier.isNotEmpty) 'identifier': identifier,
  };
}

List<NarrationVoice> matchingNarrationVoices(Iterable raw, bool arabic) {
  final language = arabic ? 'ar' : 'en';
  final voices =
      raw
          .whereType<Map>()
          .map(NarrationVoice.fromMap)
          .where(
            (v) =>
                v.name.isNotEmpty &&
                v.locale.toLowerCase().replaceAll('_', '-').split('-').first ==
                    language,
          )
          .toList();
  voices.sort((a, b) {
    final quality = b.rank.compareTo(a.rank);
    return quality != 0 ? quality : a.key.compareTo(b.key);
  });
  final seen = <String>{};
  return voices.where((v) => seen.add(v.key)).toList();
}

/// Keep utterances short enough for Android engines and resume at a sentence boundary.
List<String> narrationChunks(String story, {int maxLength = 260}) {
  if (maxLength < 1) throw ArgumentError.value(maxLength);
  final chunks = <String>[];
  var current = '';
  for (final sentence in story.trim().split(RegExp(r'(?<=[.!?؟])\s+'))) {
    final words = sentence.trim().split(RegExp(r'\s+'));
    final pieces = sentence.length <= maxLength ? [sentence] : words;
    for (var piece in pieces) {
      if (piece.isEmpty) continue;
      if (current.isNotEmpty && current.length + piece.length + 1 > maxLength) {
        chunks.add(current);
        current = '';
      }
      while (piece.length > maxLength) {
        chunks.add(piece.substring(0, maxLength));
        piece = piece.substring(maxLength);
      }
      current = current.isEmpty ? piece : '$current $piece';
    }
  }
  if (current.isNotEmpty) chunks.add(current);
  return chunks;
}
