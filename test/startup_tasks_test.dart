import 'dart:async';

import 'package:flutter_test/flutter_test.dart';
import 'package:tourathi/core/startup/startup_tasks.dart';

void main() {
  test(
    'independent work starts together and pins wait for geography',
    () async {
      final catalog = Completer<void>();
      final geography = Completer<void>();
      final services = Completer<void>();
      final pins = Completer<void>();
      final started = <String>[];
      final startup = initializeStartupTasks(
        loadCatalog: () {
          started.add('catalog');
          return catalog.future;
        },
        loadGeography: () {
          started.add('geography');
          return geography.future;
        },
        restorePins: () {
          started.add('pins');
          return pins.future;
        },
        initializeServices: () {
          started.add('services');
          return services.future;
        },
      );
      expect(started, ['catalog', 'geography', 'services']);
      geography.complete();
      await Future<void>.delayed(Duration.zero);
      expect(started, ['catalog', 'geography', 'services', 'pins']);
      catalog.complete();
      services.complete();
      pins.complete();
      await startup;
    },
  );

  test(
    'startup propagates failures and does not restore pins on GIS failure',
    () async {
      var restored = false;
      await expectLater(
        initializeStartupTasks(
          loadCatalog: () async {},
          loadGeography: () async => throw StateError('geography failed'),
          restorePins: () async {
            restored = true;
          },
          initializeServices: () async {},
        ),
        throwsStateError,
      );
      expect(restored, isFalse);
    },
  );
}
