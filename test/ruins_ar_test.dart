import 'dart:convert';
import 'dart:io';
import 'dart:typed_data';

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:provider/provider.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:tourathi/core/providers/app_provider.dart';
import 'package:tourathi/features/ruins_ar/ar_hub_screen.dart';
import 'package:tourathi/features/ruins_ar/ruins_ar_screen.dart';

void main() {
  group('Temple of Artemis AR model', () {
    final json = jsonDecode(File('assets/ar/jerash-artemis/model.json').readAsStringSync()) as Map<String, dynamic>;
    final blob = File('assets/ar/jerash-artemis/model.bin').readAsBytesSync();

    test('every part fits in the binary and indexes its own vertices', () {
      final stride = json['vertexStride'] as int;
      expect(stride, 36);
      final data = ByteData.sublistView(blob);
      for (final p in json['parts'] as List) {
        final vo = p['vertexOffset'] as int, vc = p['vertexCount'] as int;
        final io = p['indexOffset'] as int, ic = p['indexCount'] as int;
        expect(vc, lessThan(65536), reason: 'uint16 indices');
        expect(vo + vc * stride, lessThanOrEqualTo(blob.length));
        expect(io + ic * 2, lessThanOrEqualTo(blob.length));
        expect(ic % 3, 0);
        expect(vo % 4, 0, reason: 'float alignment');
        var maxIndex = 0;
        for (var k = 0; k < ic; k++) {
          final i = data.getUint16(io + k * 2, Endian.little);
          if (i > maxIndex) maxIndex = i;
        }
        expect(maxIndex, lessThan(vc));
        for (var k = 0; k < vc; k += 97) {
          for (var c = 0; c < 9; c++) {
            expect(data.getFloat32(vo + k * stride + c * 4, Endian.little).isFinite, isTrue);
          }
        }
      }
    });

    test('has the layers, labels and narration the viewers expect', () {
      final layers = {for (final p in json['parts'] as List) p['layer'] as String};
      expect(layers, containsAll(['today', 'restored', 'planned', 'sanctuary', 'guide']));
      final labels = json['labels'] as List;
      expect(labels.length, greaterThanOrEqualTo(8));
      for (final l in labels) {
        expect((l['position'] as List).length, 3);
        expect(layers, contains(l['layer']));
        for (final key in ['title', 'detail']) {
          expect((l[key]['en'] as String).trim(), isNotEmpty);
          expect((l[key]['ar'] as String).trim(), isNotEmpty);
        }
      }
      final script = json['guide']['script'];
      expect((script['en'] as List).length, (script['ar'] as List).length);
      for (final a in json['assumptions'] as List) {
        expect((a['en'] as String).trim(), isNotEmpty);
        expect((a['ar'] as String).trim(), isNotEmpty);
      }
      for (final key in ['name', 'place', 'origin', 'viewpoint']) {
        expect((json[key]['en'] as String).trim(), isNotEmpty);
        expect((json[key]['ar'] as String).trim(), isNotEmpty);
      }
    });

    test('keeps the published dimensions', () {
      final b = json['templeBounds'];
      // Podium and staircase about 22-23 m wide and 45 m deep, under 21 m tall.
      final width = (b['max'][0] as num) - (b['min'][0] as num);
      expect(width, inInclusiveRange(22, 25));
      expect(b['max'][1] as num, inInclusiveRange(20, 21.5));
    });
  });

  test('Jerash destination pages link to the Temple of Artemis rebuild', () {
    expect(RuinsArSite.forPlace('jerash-roman-city')?.id, 'jerash-artemis');
    expect(RuinsArSite.forPlace('maan-petra'), isNull);
    expect(RuinsArSite.byId('jerash-artemis')?.route, '/ar-hub/jerash-artemis');
    expect(RuinsArSite.byId('unknown'), isNull);
  });

  testWidgets('AR page lists the Temple of Artemis', (tester) async {
    tester.view.physicalSize = const Size(900, 2000);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.resetPhysicalSize);
    addTearDown(tester.view.resetDevicePixelRatio);
    SharedPreferences.setMockInitialValues({});
    await tester.pumpWidget(ChangeNotifierProvider(
      create: (_) => AppProvider(),
      child: const MaterialApp(home: ArHubScreen()),
    ));
    await tester.pumpAndSettle();
    expect(find.text('Rebuild in AR'), findsOneWidget);
    expect(find.byKey(const ValueKey('ar-hub-site-jerash-artemis')), findsOneWidget);
    expect(find.text('Temple of Artemis'), findsOneWidget);
  });

  testWidgets('AR screen shows both modes and explains when AR is unavailable', (tester) async {
    tester.view.physicalSize = const Size(900, 2400);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.resetPhysicalSize);
    addTearDown(tester.view.resetDevicePixelRatio);
    SharedPreferences.setMockInitialValues({});
    TestDefaultBinaryMessengerBinding.instance.defaultBinaryMessenger.setMockMethodCallHandler(
      const MethodChannel('tourathi/ruins_ar'),
      (call) async => call.method == 'isSupported' ? false : null,
    );
    addTearDown(() => TestDefaultBinaryMessengerBinding.instance.defaultBinaryMessenger
        .setMockMethodCallHandler(const MethodChannel('tourathi/ruins_ar'), null));
    await tester.pumpWidget(ChangeNotifierProvider(
      create: (_) => AppProvider(),
      child: const MaterialApp(home: RuinsArScreen()),
    ));
    await tester.pumpAndSettle();

    expect(find.text('Temple of Artemis'), findsOneWidget);
    expect(find.byKey(const ValueKey('ruins-mode-onsite')), findsOneWidget);
    expect(find.byKey(const ValueKey('ruins-mode-tabletop')), findsOneWidget);
    expect(find.text('This device does not support AR.'), findsOneWidget);
    final start = tester.widget<FilledButton>(find.descendant(
      of: find.byKey(const ValueKey('ruins-mode-onsite')),
      matching: find.byWidgetPredicate((w) => w is FilledButton),
    ));
    expect(start.onPressed, isNull);
    // The model's own origin instruction is shown as the first alignment step.
    expect(find.textContaining('foot of the temple'), findsOneWidget);
    expect(find.text('Planned, never built'), findsOneWidget);
  });

  testWidgets('Supported devices open the chosen mode', (tester) async {
    tester.view.physicalSize = const Size(900, 2400);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.resetPhysicalSize);
    addTearDown(tester.view.resetDevicePixelRatio);
    SharedPreferences.setMockInitialValues({});
    final calls = <MethodCall>[];
    TestDefaultBinaryMessengerBinding.instance.defaultBinaryMessenger.setMockMethodCallHandler(
      const MethodChannel('tourathi/ruins_ar'),
      (call) async {
        calls.add(call);
        return true;
      },
    );
    addTearDown(() => TestDefaultBinaryMessengerBinding.instance.defaultBinaryMessenger
        .setMockMethodCallHandler(const MethodChannel('tourathi/ruins_ar'), null));
    await tester.pumpWidget(ChangeNotifierProvider(
      create: (_) => AppProvider(),
      child: const MaterialApp(home: RuinsArScreen()),
    ));
    await tester.pumpAndSettle();
    await tester.tap(find.text('Place a model'));
    await tester.pumpAndSettle();
    final open = calls.lastWhere((c) => c.method == 'open');
    expect(open.arguments, {'siteId': 'jerash-artemis', 'mode': 'tabletop', 'arabic': false});
  });
}
