import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:tourathi/features/time_traveler/recorded_narration.dart';

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  test('Every recorded story has bundled English and Arabic MP3s', () async {
    expect(recordedNarrationSites, hasLength(14));
    for (final site in recordedNarrationSites) {
      for (final language in ['en', 'ar']) {
        final audio = await rootBundle.load(
          'assets/audio/story/$language/$site.mp3',
        );
        expect(
          audio.lengthInBytes,
          greaterThan(10000),
          reason: '$language/$site',
        );
      }
    }
  });
}
