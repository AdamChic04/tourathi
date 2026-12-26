import 'dart:convert';

import 'package:flutter/foundation.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:latlong2/latlong.dart';
import 'package:tourathi/features/safety/safety_services.dart';

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  SafetyService service(
    String id,
    String name,
    double lat,
    SafetyServiceType type,
  ) => SafetyService(
    id: id,
    name: name,
    nameAr: name,
    type: type,
    point: LatLng(lat, 35.9),
    source: 'fixture',
  );

  test('Nearby services are sorted, filtered and deduplicated', () {
    final services = [
      service('far', 'City Hospital', 31.99, SafetyServiceType.hospital),
      service('duplicate', 'City  Hospital', 31.95, SafetyServiceType.hospital),
      service('near', 'City Hospital', 31.9505, SafetyServiceType.hospital),
      service('police', 'Central Police', 31.951, SafetyServiceType.police),
    ];
    final origin = LatLng(31.9504, 35.9);
    final hospitals = SafetyServices.nearest(services, origin, police: false);
    expect(hospitals.map((s) => s.id), ['near', 'far']);
    expect(
      SafetyServices.nearest(services, origin, police: true).single.id,
      'police',
    );
  });

  testWidgets('A failed safety asset load can be retried', (tester) async {
    final messenger =
        TestDefaultBinaryMessengerBinding.instance.defaultBinaryMessenger;
    var attempts = 0;
    messenger.setMockMessageHandler('flutter/assets', (message) async {
      attempts++;
      if (attempts == 1) return null;
      final bytes = utf8.encode(
        jsonEncode([
          {
            'id': 'hospital',
            'name': 'Hospital',
            'nameAr': 'مستشفى',
            'type': 'hospital',
            'lat': 31.95,
            'lon': 35.9,
            'source': 'fixture',
          },
        ]),
      );
      return ByteData.sublistView(Uint8List.fromList(bytes));
    });
    addTearDown(() => messenger.setMockMessageHandler('flutter/assets', null));
    await expectLater(SafetyServices.load(), throwsA(isA<FlutterError>()));
    final loaded = await SafetyServices.load();
    expect(loaded.single.id, 'hospital');
    expect(await SafetyServices.load(), same(loaded));
    expect(attempts, 2);
  });
}
