import 'package:flutter_test/flutter_test.dart';
import 'package:tourathi/features/time_traveler/narration_voice.dart';

void main() {
  test('Selects higher quality voices in the requested language', () {
    final voices = matchingNarrationVoices([
      {'name': 'Basic', 'locale': 'en-US', 'quality': 'normal'},
      {'name': 'Premium', 'locale': 'en-GB', 'quality': 'premium'},
      {'name': 'Arabic', 'locale': 'ar-SA', 'quality': 'enhanced'},
      {'name': 'Premium', 'locale': 'en-GB', 'quality': 'premium'},
    ], false);
    expect(voices.map((v) => v.name), ['Premium', 'Basic']);
    expect(
      matchingNarrationVoices([
        {'name': 'Arabic', 'locale': 'ar-SA', 'quality': 'enhanced'},
      ], true).single.name,
      'Arabic',
    );
  });

  test('Groups sentences into bounded, resumable utterances', () {
    final chunks = narrationChunks(
      'First sentence. Second sentence. Third sentence. Fourth sentence.',
      maxLength: 35,
    );
    expect(chunks.length, greaterThan(1));
    expect(chunks.every((s) => s.length <= 35), isTrue);
    expect(
      chunks.join(' '),
      'First sentence. Second sentence. Third sentence. Fourth sentence.',
    );
    expect(narrationChunks(''), isEmpty);
  });
}
