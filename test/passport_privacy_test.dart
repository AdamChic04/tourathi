import 'package:flutter_test/flutter_test.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:tourathi/features/passport/jordan_passport_screen.dart';

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  test('visits saved before accounts were separated are not shown', () async {
    SharedPreferences.setMockInitialValues({
      'tourathi.passport-stamps.v1': ['legacy-private-visit'],
    });
    expect(await VisitedPlaces.load(), isEmpty);
    await VisitedPlaces.save({'petra'});
    expect(await VisitedPlaces.load(), {'petra'});
  });
}
