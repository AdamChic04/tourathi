import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:provider/provider.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:tourathi/core/providers/app_provider.dart';
import 'package:tourathi/features/time_traveler/time_traveler_screen.dart';
import 'package:tourathi/features/time_traveler/today_photos.dart';

void main() {
  test(
    'Every site has multiple bundled present-day photos with credits',
    () async {
      TestWidgetsFlutterBinding.ensureInitialized();
      expect(todayPhotos, hasLength(14));
      for (final entry in todayPhotos.entries) {
        expect(entry.value.length, greaterThanOrEqualTo(2), reason: entry.key);
        for (final photo in entry.value) {
          expect(
            (await rootBundle.load(photo.asset)).lengthInBytes,
            greaterThan(0),
          );
          expect(Uri.parse(photo.source).host, 'commons.wikimedia.org');
          expect(photo.author, isNotEmpty);
          expect(photo.licenseUrl, isNotEmpty);
        }
      }
    },
  );

  testWidgets('Present-day views open in the full photo viewer', (
    tester,
  ) async {
    tester.view.physicalSize = const Size(900, 1600);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.resetPhysicalSize);
    addTearDown(tester.view.resetDevicePixelRatio);
    SharedPreferences.setMockInitialValues({});
    await tester.pumpWidget(
      ChangeNotifierProvider(
        create: (_) => AppProvider(),
        child: const MaterialApp(home: TimeTravelerScreen()),
      ),
    );
    await tester.pumpAndSettle();
    await tester.tap(find.byKey(const ValueKey('today-photo-1')));
    await tester.pumpAndSettle();
    await tester.tap(find.text('View full photo'));
    await tester.pumpAndSettle();
    expect(find.byType(InteractiveViewer), findsOneWidget);
    expect(
      find.descendant(
        of: find.byType(InteractiveViewer),
        matching: find.byWidgetPredicate(
          (widget) =>
              widget is Image &&
              widget.image is AssetImage &&
              (widget.image as AssetImage).assetName ==
                  todayPhotos['petra']![1].asset,
        ),
      ),
      findsOneWidget,
    );
  });

  testWidgets('Every governorate opens a historical experience', (
    tester,
  ) async {
    tester.view.physicalSize = const Size(900, 1600);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.resetPhysicalSize);
    addTearDown(tester.view.resetDevicePixelRatio);
    SharedPreferences.setMockInitialValues({});
    await tester.pumpWidget(
      ChangeNotifierProvider(
        create: (_) => AppProvider(),
        child: const MaterialApp(home: TimeTravelerScreen()),
      ),
    );
    await tester.pumpAndSettle();
    const sites = <String, String>{
      'Amman': 'Umayyad Amman',
      'Zarqa': 'Umayyad desert retreat',
      'Balqa': 'Ottoman As-Salt',
      'Madaba': 'Byzantine Madaba',
      'Irbid': 'Roman Gadara',
      'Jerash': 'Roman Gerasa',
      'Ajloun': 'Ayyubid Ajloun',
      'Mafraq': 'Late antique Umm al-Jimal',
      'Karak': 'Medieval Karak',
      'Tafileh': 'Traditional Dana',
      'Ma’an': 'Nabataean Petra',
      'Aqaba': 'Ancient desert routes',
    };
    for (final entry in sites.entries) {
      await tester.tap(
        find.byWidgetPredicate((w) => w is DropdownButtonFormField),
      );
      await tester.pumpAndSettle();
      final option = find.text(entry.key).last;
      await tester.ensureVisible(option);
      await tester.tap(option);
      await tester.pumpAndSettle();
      expect(find.text(entry.value), findsOneWidget, reason: entry.key);
      expect(tester.takeException(), isNull, reason: entry.key);
    }
  });

  testWidgets('Time Traveler compares sites and saves bookmarks', (
    tester,
  ) async {
    tester.view.physicalSize = const Size(900, 1600);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.resetPhysicalSize);
    addTearDown(tester.view.resetDevicePixelRatio);
    SharedPreferences.setMockInitialValues({});
    await tester.pumpWidget(
      ChangeNotifierProvider(
        create: (_) => AppProvider(),
        child: const MaterialApp(home: TimeTravelerScreen()),
      ),
    );
    await tester.pumpAndSettle();
    expect(find.text('Nabataean Petra'), findsOneWidget);
    expect(find.byType(Slider), findsOneWidget);
    await tester.tap(find.text('Jerash'));
    await tester.pumpAndSettle();
    expect(find.text('Roman Gerasa'), findsOneWidget);
    await tester.tap(find.byIcon(Icons.bookmark_border_rounded));
    await tester.pumpAndSettle();
    expect(find.byIcon(Icons.bookmark_rounded), findsOneWidget);
    expect(
      (await SharedPreferences.getInstance()).getStringList(
        'tourathi.time_traveler.saved.v1',
      ),
      contains('jerash'),
    );
    await tester.drag(find.byType(Slider), const Offset(90, 0));
    await tester.pumpAndSettle();
  });
}
