import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:go_router/go_router.dart';
import 'package:latlong2/latlong.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:tourathi/core/providers/app_provider.dart';
import 'package:tourathi/core/widgets/app_back_leading.dart';
import 'package:tourathi/core/widgets/example_preview.dart';
import 'package:tourathi/core/widgets/heritage_design.dart';
import 'package:tourathi/features/map/jordan_base_map.dart';
import 'package:tourathi/features/map/jordan_gis.dart';
import 'package:tourathi/features/map/jordan_outline.dart';

bool _insideJordan(double lat, double lon) => GisFeature(
  id: 'jordan',
  name: '',
  nameAr: '',
  kind: '',
  source: '',
  license: '',
  polygons: const [
    [jordanOutline],
  ],
).contains(LatLng(lat, lon));

void main() {
  test('the app opens in its own dark look unless light was chosen', () async {
    SharedPreferences.setMockInitialValues({});
    final fresh = AppProvider();
    await Future<void>.delayed(const Duration(milliseconds: 50));
    expect(fresh.themeMode, ThemeMode.dark);
    SharedPreferences.setMockInitialValues({'tourathi.theme': 'light'});
    final light = AppProvider();
    await Future<void>.delayed(const Duration(milliseconds: 50));
    expect(light.themeMode, ThemeMode.light);
  });

  test('the map cover leaves Jordan open and hides across the border', () {
    expect(_insideJordan(29.527, 35.006), isTrue, reason: 'Aqaba');
    expect(_insideJordan(32.655, 35.680), isTrue, reason: 'Umm Qais');
    expect(_insideJordan(30.329, 35.444), isTrue, reason: 'Petra');
    expect(_insideJordan(29.558, 34.952), isFalse);
    expect(JordanFocusLayer.coverFor(7), lessThan(.5));
    // Street labels in other languages start at about zoom 10.
    expect(JordanFocusLayer.coverFor(10), 1);
  });

  testWidgets('a page opened from a link leads back to Home', (tester) async {
    Widget page(BuildContext context) => Scaffold(
      appBar: AppBar(leading: appBackLeading(context), title: const Text('P')),
    );
    final router = GoRouter(
      initialLocation: '/page',
      routes: [
        GoRoute(path: '/main', builder: (_, __) => const Text('Home screen')),
        GoRoute(path: '/page', builder: (context, _) => page(context)),
      ],
    );
    await tester.pumpWidget(MaterialApp.router(routerConfig: router));
    await tester.pumpAndSettle();
    await tester.tap(find.byKey(const Key('back_to_home')));
    await tester.pumpAndSettle();
    expect(find.text('Home screen'), findsOneWidget);
  });

  testWidgets('example cards say that they are examples', (tester) async {
    await tester.pumpWidget(
      const MaterialApp(
        home: Scaffold(
          body: SingleChildScrollView(
            child: ExamplePreview(
              arabic: false,
              message: 'What you can find here',
              items: [
                ExampleItem(
                  photo: Heritage.rum,
                  title: 'Desert camp',
                  titleAr: 'مخيم',
                  detail: 'Wadi Rum',
                  detailAr: 'وادي رم',
                ),
              ],
            ),
          ),
        ),
      ),
    );
    expect(find.text('EXAMPLE'), findsOneWidget);
    expect(find.textContaining('not real offers'), findsOneWidget);
  });
}
