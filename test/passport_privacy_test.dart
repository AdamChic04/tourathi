import 'package:flutter_test/flutter_test.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:tourathi/core/auth/demo_session.dart';
import 'package:tourathi/features/passport/jordan_passport_screen.dart';

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  test('passport visits are isolated between local preview roles', () async {
    SharedPreferences.setMockInitialValues({
      'tourathi.passport-stamps.v1': ['legacy-private-visit'],
    });
    await DemoSession.enter('tourist');
    expect(await VisitedPlaces.load(), isEmpty);
    await VisitedPlaces.save({'petra'});
    await DemoSession.enter('organizer');
    expect(await VisitedPlaces.load(), isEmpty);
    await VisitedPlaces.save({'jerash'});
    await DemoSession.enter('tourist');
    expect(await VisitedPlaces.load(), {'petra'});
    await DemoSession.leave();
  });
}
