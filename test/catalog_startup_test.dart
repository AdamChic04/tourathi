
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:tourathi/data/mock/jordan_place_seed.dart';

class _FailingBundle extends CachingAssetBundle {
  @override
  Future<ByteData> load(String key) =>
      Future<ByteData>.error(StateError('Asset unavailable'));

  @override
  Future<String> loadString(String key, {bool cache = true}) =>
      Future<String>.error(StateError('Asset unavailable'));
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  test('bundled catalog can retry after an asset load failure', () async {
    await expectLater(
      JordanPlaceSeed.loadBundledPlaces(bundle: _FailingBundle()),
      throwsStateError,
    );
    final first = JordanPlaceSeed.loadBundledPlaces();
    final concurrent = JordanPlaceSeed.loadBundledPlaces();
    expect(identical(first, concurrent), isTrue);
    await first;
    expect(JordanPlaceSeed.offlinePlaces, isNotEmpty);
    expect(JordanPlaceSeed.places, isNotEmpty);
  });
}
