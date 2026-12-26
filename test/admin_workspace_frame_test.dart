import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:tourathi/features/portals/admin_portal.dart';

void main() {
  for (final width in [360.0, 768.0, 1024.0, 1440.0]) {
    testWidgets('admin workspace fits at ${width.toInt()} pixels', (
      tester,
    ) async {
      tester.view.physicalSize = Size(width, 900);
      tester.view.devicePixelRatio = 1;
      addTearDown(tester.view.resetPhysicalSize);
      addTearDown(tester.view.resetDevicePixelRatio);
      var refreshed = false;
      await tester.pumpWidget(
        MaterialApp(
          home: AdminWorkspaceFrame(
            title: 'Overview',
            administration: 'TouRathi administration',
            refreshLabel: 'Refresh',
            loading: false,
            onRefresh: () => refreshed = true,
            section: 0,
            sidebar:
                (close) => SizedBox(
                  width: 244,
                  child: TextButton(
                    onPressed: close,
                    child: const Text('Accounts'),
                  ),
                ),
            content: const Center(child: Text('Overview content')),
          ),
        ),
      );
      await tester.pumpAndSettle();
      expect(find.text('Overview content'), findsOneWidget);
      if (width < 820) {
        expect(find.text('Accounts'), findsNothing);
        await tester.tap(find.byTooltip('Open navigation menu'));
        await tester.pumpAndSettle();
        expect(find.text('Accounts'), findsOneWidget);
        await tester.tap(find.text('Accounts'));
        await tester.pumpAndSettle();
        expect(find.text('Accounts'), findsNothing);
      } else {
        expect(find.text('Accounts'), findsOneWidget);
      }
      await tester.tap(find.byTooltip('Refresh'));
      expect(refreshed, isTrue);
      expect(tester.takeException(), isNull);
    });
  }
}
