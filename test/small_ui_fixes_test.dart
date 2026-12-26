import 'package:flutter/material.dart';
import 'package:flutter/rendering.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:provider/provider.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:tourathi/core/providers/app_provider.dart';
import 'package:tourathi/core/theme/app_theme.dart';
import 'package:tourathi/core/widgets/heritage_design.dart';
import 'package:tourathi/data/mock/jordan_place_seed.dart';
import 'package:tourathi/features/map/jordan_map_screen.dart';
import 'package:tourathi/features/place_details/place_details_screen.dart';

void main() {
  setUpAll(() async {
    TestWidgetsFlutterBinding.ensureInitialized();
    await JordanPlaceSeed.loadBundledPlaces();
  });
  setUp(() => SharedPreferences.setMockInitialValues({}));

  testWidgets('Photo card button uses the free space beside the arrow', (
    tester,
  ) async {
    await tester.pumpWidget(
      MaterialApp(
        home: Center(
          child: SizedBox(
            width: 320,
            child: HeritagePhotoCard(
              photo: Heritage.petra,
              title: 'Petra',
              cta: 'Explore the site',
              arabic: false,
              height: 282,
              onTap: () {},
            ),
          ),
        ),
      ),
    );
    // 16 letters at 12 px each, plus letter spacing: nothing is cut off.
    expect(
      tester.getSize(find.text('Explore the site')).width,
      greaterThanOrEqualTo(192),
    );
    expect(
      tester.getTopRight(find.byIcon(Icons.arrow_forward_rounded)).dx,
      closeTo(tester.getTopRight(find.byType(HeritagePhotoCard)).dx - 16, 1),
    );
  });

  testWidgets('Titles over place photos are white', (tester) async {
    final place = JordanPlaceSeed.offlinePlaces.first;
    await tester.pumpWidget(
      ChangeNotifierProvider(
        create: (_) => AppProvider(),
        child: MaterialApp(
          theme: AppTheme.lightTheme(),
          home: PlaceDetailsScreen(placeId: place.id),
        ),
      ),
    );
    await tester.pump();
    Color? titleColor(String text) =>
        tester
            .renderObject<RenderParagraph>(
              find.descendant(
                of: find.byType(AppBar).last,
                matching: find.text(text),
              ),
            )
            .text
            .style
            ?.color;
    expect(titleColor('TouRathi'), Colors.white);

    await tester.tapAt(const Offset(400, 150));
    await tester.pump();
    await tester.pump(const Duration(seconds: 1));
    expect(titleColor(place.name), Colors.white);
    await tester.pumpWidget(const SizedBox.shrink());
  });

  testWidgets('Map search offers Clear only when there is text', (
    tester,
  ) async {
    await tester.pumpWidget(
      ChangeNotifierProvider(
        create: (_) => AppProvider(),
        child: const MaterialApp(home: JordanMapScreen()),
      ),
    );
    await tester.pump();
    expect(find.byIcon(Icons.clear), findsNothing);
    await tester.enterText(find.byType(TextField).first, 'Petra');
    await tester.pump();
    await tester.tap(find.byIcon(Icons.clear));
    await tester.pump();
    expect(find.text('Petra'), findsNothing);
    expect(find.byIcon(Icons.clear), findsNothing);
    await tester.pumpWidget(const SizedBox.shrink());
  });
}
