import 'package:flutter/material.dart';
import 'package:flutter_map/flutter_map.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:latlong2/latlong.dart' show LatLng;
import 'package:provider/provider.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:tourathi/core/providers/app_provider.dart';
import 'package:tourathi/data/mock/jordan_place_seed.dart';
import 'package:tourathi/data/models/models.dart';
import 'package:tourathi/features/ai_planner/planner_geography.dart';
import 'package:tourathi/features/map/jordan_gis.dart';
import 'package:tourathi/features/map/map_point_repository.dart';
import 'package:tourathi/features/safety/emergency_safety_screen.dart';
import 'package:tourathi/features/safety/safety_services.dart';

class _Tiles extends TileProvider {
  @override
  ImageProvider getImage(TileCoordinates coordinates, TileLayer options) =>
      const AssetImage('assets/images/places/maan-petra.webp');
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  setUpAll(() async {
    await JordanPlaceSeed.loadBundledPlaces();
    await MapPointRepository.load();
    await JordanGis.load();
    await SafetyServices.load();
  });

  test('Planner accepts valid GPS starts', () {
    expect(
      PlannerGeography.namedStart('GPS:31.95,35.93'),
      const LatLng(31.95, 35.93),
    );
    expect(PlannerGeography.namedStart('GPS:invalid,35'), isNull);
  });

  test(
    'Planner orders mapped stops geographically and leaves area pins last',
    () {
      final places = JordanPlaceSeed.places;
      final amman = places.firstWhere((p) => p.id == 'amman-citadel');
      final petra = places.firstWhere((p) => p.id == 'maan-petra');
      final ajloun = places.firstWhere((p) => p.id == 'ajloun-castle');
      final area = Place.fromOpenStreetMapRecord({
        'id': 'fixture-area',
        'name_en': 'Unmapped test area',
        'categories': ['place:locality'],
      });
      expect(PlannerGeography.point(area), isNull);
      final ordered = PlannerGeography.order([
        petra,
        ajloun,
        area,
        amman,
      ], start: PlannerGeography.point(amman));
      expect(ordered.first.id, amman.id);
      expect(ordered.last.id, area.id);
      expect(PlannerGeography.straightLineKm(ordered), greaterThan(0));
    },
  );

  test(
    'Safety catalog filters and ranks mapped services by distance',
    () async {
      final services = await SafetyServices.load();
      expect(services.length, greaterThan(100));
      final nearest = SafetyServices.nearest(
        services,
        const LatLng(31.95, 35.93),
        police: false,
      );
      expect(nearest, isNotEmpty);
      expect(nearest.every((s) => !s.isPolice), isTrue);
      for (var i = 1; i < nearest.length; i++) {
        expect(
          nearest[i].distanceKm(const LatLng(31.95, 35.93)),
          greaterThanOrEqualTo(
            nearest[i - 1].distanceKm(const LatLng(31.95, 35.93)),
          ),
        );
      }
      expect(
        services.every(
          (s) => s.source.startsWith('https://www.openstreetmap.org/'),
        ),
        isTrue,
      );
    },
  );

  testWidgets(
    'Safety keeps emergency help available and shows nearby services on request',
    (tester) async {
      SharedPreferences.setMockInitialValues({});
      tester.view.physicalSize = const Size(900, 1600);
      tester.view.devicePixelRatio = 1;
      addTearDown(tester.view.resetPhysicalSize);
      addTearDown(tester.view.resetDevicePixelRatio);
      await tester.pumpWidget(
        ChangeNotifierProvider(
          create: (_) => AppProvider(),
          child: MaterialApp(
            home: EmergencySafetyScreen(
              locationProvider: () async => const LatLng(31.95, 35.93),
              tileProvider: _Tiles(),
            ),
          ),
        ),
      );
      await tester.pump();
      expect(find.text('Call 911'), findsOneWidget);
      expect(find.byType(FlutterMap), findsNothing);
      await tester.tap(find.text('Find nearby services'));
      await tester.pump();
      await tester.pump(const Duration(milliseconds: 500));
      expect(find.text('Healthcare'), findsOneWidget);
      await tester.tap(find.text('Show map'));
      await tester.pump();
      await tester.pump(const Duration(milliseconds: 500));
      expect(find.byType(FlutterMap), findsOneWidget);
      expect(find.text('Call 911'), findsOneWidget);
      expect(tester.takeException(), isNull);
    },
  );
}
