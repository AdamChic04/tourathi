import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:provider/provider.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:tourathi/core/providers/app_provider.dart';
import 'package:tourathi/features/portals/booking_services.dart';

void main() {
  test('Attendance codes accept UUIDs and reject invalid input', () {
    expect(
      AttendanceEntry.isValidBookingCode(
        ' 123e4567-e89b-12d3-a456-426614174000 ',
      ),
      isTrue,
    );
    expect(AttendanceEntry.isValidBookingCode(''), isFalse);
    expect(AttendanceEntry.isValidBookingCode('not-a-code'), isFalse);
    expect(
      AttendanceEntry.isValidBookingCode(
        '123e4567-e89b-12d3-a456-42661417400z',
      ),
      isFalse,
    );
  });

  testWidgets(
    'Invalid attendance code shows an inline error without a network call',
    (tester) async {
      SharedPreferences.setMockInitialValues({});
      await tester.pumpWidget(
        ChangeNotifierProvider<AppProvider>(
          create: (_) => AppProvider(),
          child: const MaterialApp(home: AttendanceEntry()),
        ),
      );
      await tester.pump();
      await tester.tap(find.text('Verify and check in'));
      await tester.pump();
      expect(find.text('Enter a valid booking code.'), findsOneWidget);
      await tester.enterText(find.byType(TextFormField), 'invalid');
      await tester.tap(find.text('Verify and check in'));
      await tester.pump();
      expect(find.text('Enter a valid booking code.'), findsOneWidget);
      expect(tester.takeException(), isNull);
    },
  );
}
