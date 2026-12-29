import 'dart:async';
import 'dart:io';

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:provider/provider.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:supabase_flutter/supabase_flutter.dart';
import 'package:tourathi/core/auth/role_access.dart';
import 'package:tourathi/core/providers/app_provider.dart';
import 'package:tourathi/data/media/place_photo_credits.dart';
import 'package:tourathi/data/mock/jordan_place_seed.dart';
import 'package:tourathi/data/models/models.dart';
import 'package:tourathi/data/repositories/place_repository.dart';
import 'package:tourathi/features/ai_planner/ai_planner_screen.dart';
import 'package:tourathi/features/ai_planner/jordan_price_catalog.dart';
import 'package:tourathi/features/ai_planner/saved_plans_store.dart';
import 'package:tourathi/features/ai_planner/trip_plan_generator.dart';
import 'package:tourathi/features/ar/ar_experience.dart';
import 'package:tourathi/features/ar/simulation/ar_simulation.dart';
import 'package:tourathi/features/auth/auth_screen.dart';
import 'package:tourathi/features/auth/auth_text.dart';
import 'package:tourathi/features/auth/password_screens.dart';
import 'package:tourathi/features/auth/verify_email_screen.dart';
import 'package:tourathi/features/language/language_screen.dart';
import 'package:tourathi/features/passport/jordan_passport_screen.dart';
import 'package:tourathi/features/place_details/place_details_screen.dart';
import 'package:tourathi/features/portals/role_portal.dart';
import 'package:tourathi/features/shell/more_screen.dart';

Widget _app(Widget home) => ChangeNotifierProvider(
  create: (_) => AppProvider(),
  child: Consumer<AppProvider>(
    builder:
        (_, app, __) => MaterialApp(
          home: Directionality(
            textDirection: app.isArabic ? TextDirection.rtl : TextDirection.ltr,
            child: home,
          ),
        ),
  ),
);

void _screen(WidgetTester tester, Size size) {
  tester.view.physicalSize = size;
  tester.view.devicePixelRatio = 1;
  addTearDown(tester.view.reset);
}

Place _place(String id) =>
    JordanPlaceSeed.places.firstWhere((place) => place.id == id);

PlannerPreferences _wishes({
  double budget = 1000,
  VisitorRateClass visitor = VisitorRateClass.international,
  String place = '',
  Set<String> interests = const {},
}) => PlannerPreferences(
  destination: 'Jordan',
  budget: budget,
  travelers: 2,
  days: 2,
  interests: interests,
  pace: 'relaxed',
  discovery: 'mixed',
  visitorClass: visitor,
  mustVisitId: place,
);

void main() {
  setUpAll(() async {
    TestWidgetsFlutterBinding.ensureInitialized();
    await JordanPlaceSeed.loadBundledPlaces();
    await ArCatalog.load(remote: () async => const []);
  });
  setUp(() => SharedPreferences.setMockInitialValues({}));

  group('AI-made pictures', () {
    test('labels illustrative assets loaded from Supabase', () {
      final place = PlaceRepository.fromRecord({
        'id': 'amman-hashem',
        'name_en': 'Hashem Restaurant',
        'name_ar': 'مطعم هاشم',
        'governorate': 'Amman',
        'category': 'food',
        'image_asset': 'assets/images/places/amman-hashem-falafel-ai.webp',
      });
      expect(place.hasIllustrativeImage, isTrue);
      expect(place.sourceData['id'], 'amman-hashem');
    });

    test('every place shows its own credited real photo', () {
      final places = JordanPlaceSeed.places;
      expect(places.where((place) => place.hasIllustrativeImage), isEmpty);
      expect(
        places.map((place) => place.imageUrl).toSet().length,
        places.length,
      );
      for (final place in places) {
        expect(File(place.imageUrl).existsSync(), isTrue, reason: place.id);
        final credit = PlacePhotoCredits.forId(place.id);
        expect(credit?.creator, isNotEmpty, reason: place.id);
        expect(credit?.sourceUrl, startsWith('https://'), reason: place.id);
      }
    });

    test('a stand-in photo says that it is not the venue', () {
      String? label(String id) => JordanPlaceSeed.places
          .firstWhere((place) => place.id == id)
          .photoLabel(false);
      expect(label('listing-nowwara'), 'Food photo, not this venue');
      expect(label('listing-elan-restaurant'), 'Area photo');
      expect(label('amman-hashem'), isNull);
    });

    testWidgets('a place page shows that label', (tester) async {
      _screen(tester, const Size(412, 915));
      await tester.pumpWidget(
        _app(const PlaceDetailsScreen(placeId: 'listing-nowwara')),
      );
      await tester.pump(const Duration(milliseconds: 500));
      expect(find.text('Food photo, not this venue'), findsWidgets);
    });
  });

  group('Opening without a connection', () {
    Future<RoleAnswer> ask(Future<String> Function() fetch) =>
        RoleAccess.resolve(
          userId: 'someone',
          fetch: fetch,
          limit: const Duration(milliseconds: 50),
        );
    Future<String> offline() async =>
        throw http.ClientException('Failed host lookup');

    test('a visitor confirmed earlier gets in', () async {
      expect((await ask(() async => 'tourist')).offline, isFalse);
      final answer = await ask(offline);
      expect((answer.role, answer.offline), ('tourist', true));
      // A server that never answers counts as no connection.
      expect((await ask(() => Completer<String>().future)).offline, isTrue);
    });

    test('someone never confirmed here does not', () async {
      await expectLater(ask(offline), throwsA(isA<Exception>()));
    });

    test('partner roles always need the server', () async {
      for (final role in ['organizer', 'seller', 'admin']) {
        await ask(() async => role);
        await expectLater(ask(offline), throwsA(isA<Exception>()));
      }
    });

    test('a refusal by the server is obeyed and remembered', () async {
      await ask(() async => 'tourist');
      const no = PostgrestException(message: 'no rows', code: 'PGRST116');
      await expectLater(ask(() async => throw no), throwsA(no));
      await expectLater(ask(offline), throwsA(isA<Exception>()));
    });
  });

  group('Trip planner', () {
    test('uses the prices of the chosen visitor type', () async {
      final costs = <VisitorRateClass, double>{};
      for (final type in VisitorRateClass.values) {
        final plan = await TripPlanGenerator().generate(
          _wishes(visitor: type, place: 'maan-petra'),
        );
        final others = plan.days
            .expand((day) => day.places)
            .where((place) => place.id != 'maan-petra')
            .fold(
              0.0,
              (sum, place) =>
                  sum +
                  2 *
                      (JordanPriceCatalog.forPlace(place).forVisitor(type) ??
                          0),
            );
        costs[type] = (plan.estimatedLow - others) / 2;
      }
      expect(costs, {
        VisitorRateClass.jordanian: 1,
        VisitorRateClass.resident: 10,
        VisitorRateClass.international: 50,
        VisitorRateClass.internationalDayVisitor: 90,
      });
    });

    test('every place can be the start of a trip', () async {
      for (final place in JordanPlaceSeed.places) {
        final plan = await TripPlanGenerator().generate(
          _wishes(place: place.id, interests: {'religious'}),
        );
        expect(
          plan.days.first.places.map((p) => p.id),
          contains(place.id),
          reason: place.id,
        );
        final all = plan.days.expand((day) => day.places).map((p) => p.id);
        expect(all.toSet().length, all.length, reason: place.id);
      }
    });

    test('says so when the chosen place is too expensive', () async {
      final plan = await TripPlanGenerator().generate(
        _wishes(place: 'maan-petra', budget: 40),
      );
      expect(plan.days, isEmpty);
      expect(plan.statusMessage, contains(_place('maan-petra').name));
      expect(plan.suggestedBudget, 100);
    });

    test('a saved plan keeps the chosen place', () {
      final json =
          SavedPlanRecord.fromJson(const {
            'mustVisitId': 'maan-petra',
          }).toJson();
      expect(json['mustVisitId'], 'maan-petra');
      expect(SavedPlanRecord.fromJson(const {}).mustVisitId, '');
    });

    testWidgets('shows the chosen place and asks who is travelling', (
      tester,
    ) async {
      _screen(tester, const Size(412, 1400));
      await tester.pumpWidget(
        _app(const AiPlannerScreen(initialPlaceId: 'maan-petra')),
      );
      await tester.pump(const Duration(milliseconds: 500));
      await tester.pumpAndSettle();
      final chip = find.byKey(const Key('planner_chosen_place'));
      expect(chip, findsOneWidget);
      await tester.tap(find.text('Continue'));
      await tester.pumpAndSettle();
      await tester.tap(find.text('Jordanians'));
      await tester.pumpAndSettle();
      for (var i = 0; i < 4; i++) {
        await tester.tap(find.text('Continue'));
        await tester.pumpAndSettle();
      }
      await tester.tap(find.text('Create my itinerary'));
      await tester.pumpAndSettle();
      expect(find.text('Jordanians'), findsOneWidget);
      expect(find.textContaining(_place('maan-petra').name), findsWidgets);
      expect(tester.takeException(), isNull);
    });
  });

  group('Arabic before signing in', () {
    final english = RegExp('[A-Za-z]{2,}');
    for (final (name, screen) in <(String, Widget)>[
      ('sign in', const AuthScreen(isSignUp: false)),
      ('sign up', const AuthScreen(isSignUp: true)),
      (
        'organizer sign in',
        const AuthScreen(isSignUp: false, portal: 'organizer'),
      ),
      ('forgotten password', const ForgotPasswordScreen()),
      ('new password', const ResetPasswordScreen()),
      ('email check', const VerifyEmailScreen(email: '')),
    ]) {
      testWidgets('$name has no English left', (tester) async {
        SharedPreferences.setMockInitialValues({'tourathi.language': 'ar'});
        _screen(tester, const Size(360, 1100));
        await tester.pumpWidget(_app(screen));
        await tester.pumpAndSettle();
        // Shows the messages under empty fields too.
        final submit = find.byKey(const Key('auth_submit'));
        if (submit.evaluate().isNotEmpty) {
          await tester.tap(submit);
          await tester.pumpAndSettle();
        }
        final left = [
          for (final text in tester.widgetList<Text>(find.byType(Text)))
            if ((text.data ?? '').replaceAll('TouRathi', '').contains(english))
              text.data,
        ];
        expect(left, ['English']);
        expect(tester.takeException(), isNull);
      });
    }

    testWidgets('the language can be changed on the sign-in screen', (
      tester,
    ) async {
      _screen(tester, const Size(360, 1000));
      await tester.pumpWidget(_app(const AuthScreen(isSignUp: false)));
      await tester.pumpAndSettle();
      expect(find.text('Sign in'), findsOneWidget);
      await tester.tap(find.byKey(const Key('auth_language')));
      await tester.pumpAndSettle();
      await tester.tap(find.byKey(const ValueKey('language_ar')));
      await tester.pumpAndSettle();
      Navigator.of(tester.element(find.byType(LanguageScreen))).pop();
      await tester.pumpAndSettle();
      expect(find.text('تسجيل الدخول'), findsOneWidget);
    });

    test('refusals are explained in Arabic', () {
      const wrong = AuthApiException('Invalid', code: 'invalid_credentials');
      const other = AuthApiException('Something new', code: 'something_new');
      expect(authErrorText(wrong, true), contains('غير صحيحة'));
      expect(authErrorText(other, true), isNot(contains(english)));
      expect(authErrorText(other, false), 'Something new');
    });
  });

  group('Unfinished features', () {
    testWidgets('More no longer offers the sample groups', (tester) async {
      _screen(tester, const Size(412, 2600));
      await tester.pumpWidget(_app(const MoreScreen()));
      await tester.pumpAndSettle();
      expect(find.text('Plan together'), findsNothing);
      expect(find.text('Travel groups'), findsNothing);
      expect(find.text('Chats'), findsOneWidget);
      expect(find.text('Jordan passport'), findsOneWidget);
    });

    testWidgets('the passport is a list that can be ticked and unticked', (
      tester,
    ) async {
      _screen(tester, const Size(412, 2600));
      final total = JordanPlaceSeed.places.length;
      final first = JordanPlaceSeed.places.first;
      await tester.pumpWidget(_app(const JordanPassportScreen()));
      await tester.pumpAndSettle();
      expect(find.text('0 of $total places visited'), findsOneWidget);
      await tester.tap(find.byType(ExpansionTile).first);
      await tester.pumpAndSettle();
      final row = find.byKey(ValueKey('visited-${first.id}'));
      await tester.tap(row);
      await tester.pumpAndSettle();
      expect(find.text('1 of $total places visited'), findsOneWidget);
      expect(await VisitedPlaces.load(), {first.id});
      await tester.tap(row);
      await tester.pumpAndSettle();
      expect(await VisitedPlaces.load(), isEmpty);
    });

    testWidgets('sellers are told their tools do not exist yet', (
      tester,
    ) async {
      await tester.pumpWidget(
        _app(SellerNotice(isArabic: false, onSignOut: () {})),
      );
      expect(find.text('Seller tools are not available yet'), findsOneWidget);
    });
  });

  group('AR on the destination page', () {
    testWidgets(
      'destination pages offer simulations without live camera controls',
      (tester) async {
        _screen(tester, const Size(412, 6000));
        final items = ArCatalog.items;
        for (final id in {
          for (final e in items) ...[e.placeId, ...e.alsoAt],
        }) {
          await tester.pumpWidget(
            _app(PlaceDetailsScreen(key: ValueKey(id), placeId: id)),
          );
          await tester.pump(const Duration(milliseconds: 500));
          await tester.pump(const Duration(milliseconds: 500));
          for (final e in ArCatalog.forPlace(id)) {
            expect(
              find.byKey(Key('ar_open_${e.id}')),
              findsNothing,
              reason: id,
            );
            expect(
              find.byKey(Key('ar_simulation_${e.id}')),
              ArSimulation.ids.contains(e.id) ? findsOneWidget : findsNothing,
              reason: id,
            );
          }
          expect(tester.takeException(), isNull, reason: id);
        }
      },
    );

    test('labels say what the guess is about', () {
      final items = ArCatalog.items;
      String label(String id) =>
          items.firstWhere((e) => e.id == id).confidenceLabel(false);
      expect(label('petra-treasury'), 'Hypothetical colours');
      expect(
        label('ajloun-mar-elias-church'),
        'Mostly hypothetical above the columns',
      );
    });
  });
}
