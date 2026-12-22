import 'package:flutter_test/flutter_test.dart';
import 'package:tourathi/features/time_traveler/extended_story_library.dart';

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  test('Petra has longer stories in both languages', () async {
    final en = await ExtendedStoryLibrary.paragraphs('petra', false);
    final ar = await ExtendedStoryLibrary.paragraphs('petra', true);
    expect(en, isNotNull);
    expect(ar, isNotNull);
    expect(en!.length, greaterThanOrEqualTo(4));
    expect(ar!.length, greaterThanOrEqualTo(4));
    expect(en.join(' ').split(' ').length, greaterThan(180));
  });
}
