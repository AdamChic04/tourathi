import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:tourathi/core/providers/app_provider.dart';
import 'package:tourathi/features/community/travel_groups.dart';

void main() {
  testWidgets('Travel groups open the selected conversation', (tester) async {
    SharedPreferences.setMockInitialValues({});
    final router = GoRouter(
      initialLocation: '/portal-chats',
      routes: [
        GoRoute(
          path: '/portal-chats',
          builder: (_, __) => const Scaffold(body: TravelGroupList()),
        ),
        GoRoute(
          path: '/portal-chats/:id',
          builder:
              (_, state) => Scaffold(
                body: Text('Selected: ${state.pathParameters['id']}'),
              ),
        ),
      ],
    );
    addTearDown(router.dispose);
    await tester.pumpWidget(
      ChangeNotifierProvider(
        create: (_) => AppProvider(),
        child: MaterialApp.router(routerConfig: router),
      ),
    );
    await tester.pumpAndSettle();
    expect(find.text('Find your travel group'), findsOneWidget);
    await tester.tap(find.text('Petra Night Photographers'));
    await tester.pumpAndSettle();
    expect(find.text('Selected: petra-night-photographers'), findsOneWidget);
  });
}
