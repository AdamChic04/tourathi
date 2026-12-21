import 'package:flutter_test/flutter_test.dart';
import 'package:latlong2/latlong.dart';
import 'package:tourathi/features/map/jordan_gis.dart';

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  setUpAll(JordanGis.load);

  test(
    'Bundled GIS includes all governorates and mapped heritage outlines',
    () {
      expect(JordanGis.governorates, hasLength(12));
      expect(JordanGis.heritage, isNotEmpty);
      final amman = JordanGis.governorates.firstWhere((f) => f.id == 'Amman');
      expect(amman.contains(const LatLng(31.954, 35.935)), isTrue);
      expect(amman.contains(const LatLng(29.5, 35.0)), isFalse);
      expect(JordanGis.heritage.any((f) => f.id == 'maan-petra'), isTrue);
      expect(JordanGis.governorates.every((f) => f.source.isNotEmpty), isTrue);
    },
  );

  test('GeoJSON handles longitude first, holes and multiple polygons', () {
    final feature = GisFeature.fromGeoJson({
      'properties': {
        'id': 'test',
        'name': 'Test',
        'nameAr': 'اختبار',
        'kind': 'governorate',
        'source': 'https://example.org',
        'license': 'test',
      },
      'geometry': {
        'type': 'MultiPolygon',
        'coordinates': [
          [
            [
              [35, 31],
              [36, 31],
              [36, 32],
              [35, 32],
              [35, 31],
            ],
            [
              [35.4, 31.4],
              [35.6, 31.4],
              [35.6, 31.6],
              [35.4, 31.6],
              [35.4, 31.4],
            ],
          ],
          [
            [
              [37, 31],
              [38, 31],
              [38, 32],
              [37, 32],
              [37, 31],
            ],
          ],
        ],
      },
    });
    expect(feature.contains(const LatLng(31.2, 35.2)), isTrue);
    expect(feature.contains(const LatLng(31.5, 35.5)), isFalse);
    expect(feature.contains(const LatLng(31.5, 37.5)), isTrue);
    expect(JordanGis.distanceKm(const LatLng(31, 35), const LatLng(31, 35)), 0);
  });
}
