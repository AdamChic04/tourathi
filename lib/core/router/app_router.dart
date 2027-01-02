import 'package:flutter/foundation.dart' show ValueKey;
import 'simulation_routes.dart';
import '../../features/travel_updates/travel_updates_screen.dart';
import '../../features/ar/immersive_catalog_screen.dart';
import '../../features/time_traveler/time_traveler_screen.dart';
import 'package:go_router/go_router.dart';
import 'package:supabase_flutter/supabase_flutter.dart';

import '../auth/auth_router_refresh.dart';
import '../../features/account/account_screen.dart';
import '../../features/community/travel_groups.dart';
import '../../features/auth/auth_screen.dart';
import '../../features/auth/password_screens.dart';
import '../../features/auth/verify_email_screen.dart';
import '../../features/splash/splash_screen.dart';
import '../../features/portals/role_portal.dart';
import '../../features/portals/booking_services.dart';
import '../../features/market/marketplace_screen.dart';
import '../../features/notices/notices.dart';
import '../../features/portals/organizer_discovery_screen.dart';
import '../../features/map/jordan_map_screen.dart';
import '../../features/place_details/place_details_screen.dart';
import '../../features/ai_planner/ai_planner_screen.dart';
import '../../features/food/taste_jordan_screen.dart';
import '../../features/ai_planner/my_plans_screen.dart';
import '../../features/ai_planner/saved_plans_store.dart';
import '../../features/rewards/adventure_rewards_screen.dart';
import '../../features/journal/travel_journal_screen.dart';
import '../../features/passport/jordan_passport_screen.dart';
import '../../features/safety/emergency_safety_screen.dart';
import '../../features/shell/more_screen.dart';
import '../../features/account/privacy_policy_screen.dart';
import '../../features/language/language_screen.dart';
import '../../features/food/dish_guide_screen.dart';
import '../../features/food/home_cooks.dart';
import '../../features/offline_trip/offline_pack_screen.dart';
import '../../features/travel_tools/fair_prices_screen.dart';
import '../../features/travel_tools/road_trip_screen.dart';
import '../../features/travel_tools/trail_map_screen.dart';
import '../../features/jordan_pass/jordan_pass_screen.dart';
import '../../features/near_me/near_me_screen.dart';
import '../../features/social/chat_screens.dart';
import '../../features/social/feed_screen.dart';
import '../../features/social/post_composer.dart';
import '../../features/social/post_widgets.dart';
import '../../features/social/profile_screens.dart';
import '../auth/sign_in_gate.dart';

class AppRouter {
  AppRouter._();

  /// Another account, or none, must not keep the previous person's screens.
  static ValueKey<String> get _personKey =>
      ValueKey('person-${SignInGate.userId ?? 'guest'}');

  static GoRouter router(AuthRouterRefresh authRefresh) => GoRouter(
    initialLocation: '/',
    refreshListenable: authRefresh,
    redirect: (context, state) {
      final path = state.matchedLocation;
      // Always display the original splash animation on a normal launch.
      if (path == '/') return null;

      const portalPaths = {
        '/tourist': 'tourist',
        '/organizer': 'organizer',
        '/seller': 'seller',
        '/admin': 'admin',
      };
      final requestedPortal = state.uri.queryParameters['portal'];
      final portalTarget =
          portalPaths.containsValue(requestedPortal)
              ? '/$requestedPortal'
              : SignInGate.safeNext(state.uri.queryParameters['next']) ??
                  '/main';
      final hasSession = Supabase.instance.client.auth.currentSession != null;
      final signedOutRoutes = <String>{
        '/login',
        '/signup',
        '/forgot-password',
        '/verify-email',
      };

      if (authRefresh.isRecoveringPassword &&
          hasSession &&
          path != '/reset-password') {
        return '/reset-password';
      }
      if (!hasSession) {
        if (portalPaths.containsKey(path) && path != '/tourist')
          return '/login?portal=${portalPaths[path]}';
        // Everything else may be browsed without an account.
        return SignInGate.needsAccount(path)
            ? '/login?next=${Uri.encodeComponent(state.uri.toString())}'
            : null;
      }
      if (signedOutRoutes.contains(path)) return portalTarget;
      return null;
    },
    routes: [
      GoRoute(
        path: '/travel-updates',
        builder: (context, state) => const TravelUpdatesScreen(),
      ),
      GoRoute(
        path: '/travel-wallet',
        builder: (context, state) => const TravelWallet(),
      ),
      GoRoute(
        path: '/organized-trips',
        builder: (context, state) => const OrganizerDiscoveryScreen(),
      ),
      GoRoute(
        path: '/map',
        builder:
            (context, state) => JordanMapScreen(
              plan:
                  state.extra is SavedPlanRecord
                      ? state.extra as SavedPlanRecord
                      : null,
            ),
      ),
      GoRoute(path: '/more', builder: (context, state) => const MoreScreen()),
      GoRoute(
        path: '/portal-community',
        builder: (context, state) => const FeedScreen(),
      ),
      GoRoute(
        path: '/portal-chats',
        builder: (context, state) => const InboxScreen(),
      ),
      GoRoute(
        path: '/portal-chats/:id',
        builder:
            (context, state) =>
                PortalGroupChat(groupId: state.pathParameters['id']!),
      ),
      GoRoute(path: '/', builder: (context, state) => const SplashScreen()),
      GoRoute(
        path: '/login',
        builder:
            (context, state) => AuthScreen(
              isSignUp: false,
              portal: state.uri.queryParameters['portal'],
              next: state.uri.queryParameters['next'],
            ),
      ),
      GoRoute(
        path: '/signup',
        builder:
            (context, state) => AuthScreen(
              isSignUp: true,
              portal: state.uri.queryParameters['portal'],
              next: state.uri.queryParameters['next'],
            ),
      ),
      GoRoute(
        path: '/verify-email',
        builder:
            (context, state) => VerifyEmailScreen(
              email: state.uri.queryParameters['email'] ?? '',
            ),
      ),
      GoRoute(
        path: '/forgot-password',
        builder: (context, state) => const ForgotPasswordScreen(),
      ),
      GoRoute(
        path: '/reset-password',
        builder: (context, state) => const ResetPasswordScreen(),
      ),
      GoRoute(
        path: '/main',
        builder: (context, state) => RolePortal(key: _personKey),
      ),
      GoRoute(
        path: '/tourist',
        builder:
            (context, state) =>
                RolePortal(key: _personKey, requiredRole: 'tourist'),
      ),
      GoRoute(
        path: '/organizer',
        builder:
            (context, state) => const RolePortal(requiredRole: 'organizer'),
      ),
      GoRoute(
        path: '/seller',
        builder:
            (context, state) =>
                RolePortal(key: _personKey, requiredRole: 'seller'),
      ),
      GoRoute(
        path: '/admin',
        builder: (context, state) => const RolePortal(requiredRole: 'admin'),
      ),
      GoRoute(path: '/home', redirect: (context, state) => '/main'),
      GoRoute(
        path: '/place/:id',
        builder:
            (context, state) =>
                PlaceDetailsScreen(placeId: state.pathParameters['id']!),
      ),
      GoRoute(
        path: '/food',
        builder:
            (context, state) => TasteJordanScreen(
              key: ValueKey(state.uri.queryParameters['tab']),
              initialTab: switch (state.uri.queryParameters['tab']) {
                'locals' => 1,
                'reservations' => 2,
                _ => 0,
              },
            ),
      ),
      GoRoute(
        path: '/ai-planner',
        builder:
            (context, state) => AiPlannerScreen(
              initialPlaceId: state.uri.queryParameters['place'],
              initialPlan:
                  state.extra is SavedPlanRecord
                      ? state.extra! as SavedPlanRecord
                      : null,
            ),
      ),
      GoRoute(
        path: '/my-plans',
        builder: (context, state) => const MyPlansScreen(),
      ),
      GoRoute(
        path: '/ar-hub',
        redirect: (context, state) {
          final site = state.uri.queryParameters['site'];
          return site == null ? null : SimulationRoutes.forSite(site);
        },
        builder: (context, state) => const ImmersiveCatalogScreen(),
        routes: [
          GoRoute(
            path: ':site',
            redirect:
                (context, state) =>
                    SimulationRoutes.forSite(state.pathParameters['site']!),
          ),
        ],
      ),
      GoRoute(path: '/ar-sites', redirect: (context, state) => '/ar-hub'),
      GoRoute(
        path: '/ar-simulation/:id',
        redirect: (context, state) {
          final target = SimulationRoutes.forSite(state.pathParameters['id']!);
          return target == state.uri.path ? null : target;
        },
        builder: (context, state) => ImmersiveEntryScreen(
          id: state.pathParameters['id']!,
        ),
      ),
      GoRoute(
        path: '/ar-demo',
        redirect: (context, state) => '/ar-hub',
      ),
      GoRoute(
        path: '/social-journal',
        redirect:
            (context, state) =>
                state.uri.queryParameters['tab'] == 'community'
                    ? '/portal-community'
                    : null,
        builder: (context, state) => const TravelJournalScreen(),
      ),
      GoRoute(
        path: '/rewards',
        builder: (context, state) => const AdventureRewardsScreen(),
      ),
      GoRoute(
        path: '/profile',
        builder:
            (context, state) => SocialProfileScreen(
              key: _personKey,
              userId: SignInGate.userId ?? '',
            ),
      ),
      GoRoute(
        path: '/profile/edit',
        builder: (context, state) => const EditProfileScreen(),
      ),
      GoRoute(
        path: '/settings',
        builder: (context, state) => const AccountScreen(),
      ),
      GoRoute(
        path: '/u/:id',
        builder:
            (context, state) => SocialProfileScreen(
              key: ValueKey(state.pathParameters['id']),
              userId: state.pathParameters['id']!,
            ),
      ),
      GoRoute(
        path: '/post/:id',
        builder:
            (context, state) => PostScreen(postId: state.pathParameters['id']!),
      ),
      GoRoute(
        path: '/new-post',
        builder: (context, state) => const PostComposer(),
      ),
      GoRoute(
        path: '/people',
        builder:
            (context, state) =>
                PeopleScreen(picking: state.uri.queryParameters['pick'] == '1'),
      ),
      GoRoute(
        path: '/notices',
        builder: (context, state) => const NoticesScreen(),
      ),
      GoRoute(
        path: '/activity-feed',
        builder: (context, state) => const SocialActivityScreen(),
      ),
      GoRoute(
        path: '/chat/:id',
        builder:
            (context, state) => DirectChatScreen(
              key: ValueKey(state.pathParameters['id']),
              otherId: state.pathParameters['id']!,
            ),
      ),
      GoRoute(
        path: '/home-cook',
        builder: (context, state) => const HomeCookFormScreen(),
      ),
      GoRoute(
        path: '/privacy',
        builder: (context, state) => const PrivacyPolicyScreen(),
      ),
      GoRoute(
        path: '/language',
        builder: (context, state) => const LanguageScreen(),
      ),
      GoRoute(
        path: '/jordan-pass',
        builder: (context, state) => const JordanPassScreen(),
      ),
      GoRoute(
        path: '/offline-pack',
        builder: (context, state) => const OfflinePackScreen(),
      ),
      GoRoute(
        path: '/trails',
        builder:
            (context, state) => TrailMapScreen(
              initial: state.uri.queryParameters['area'] ?? 'petra',
            ),
      ),
      GoRoute(
        path: '/road-trip',
        builder: (context, state) => const RoadTripScreen(),
      ),
      GoRoute(
        path: '/fair-prices',
        builder: (context, state) => const FairPricesScreen(),
      ),
      GoRoute(
        path: '/dishes',
        builder: (context, state) => const DishGuideScreen(),
      ),
      GoRoute(
        path: '/near-me',
        builder: (context, state) => const NearMeScreen(),
      ),
      GoRoute(
        path: '/activities',
        builder: (context, state) => const OrganizerDiscoveryScreen(),
      ),
      GoRoute(
        path: '/activity/:id',
        redirect: (context, state) => '/organized-trips',
      ),
      GoRoute(
        path: '/tickets',
        builder: (context, state) => const TravelWallet(),
      ),
      GoRoute(
        // The real group chats replaced the sample travel groups.
        path: '/travel-groups',
        redirect: (context, state) => '/portal-chats',
      ),
      GoRoute(
        path: '/community/:id',
        redirect: (context, state) => '/portal-chats',
      ),
      GoRoute(
        path: '/group-chat/:id',
        builder:
            (context, state) =>
                PortalGroupChat(groupId: state.pathParameters['id']!),
      ),
      GoRoute(
        path: '/ai-group-planner',
        redirect: (context, state) => '/ai-planner',
      ),
      GoRoute(
        path: '/marketplace',
        builder: (context, state) {
          final tab = state.uri.queryParameters['tab'];
          return MarketplaceScreen(
            key: ValueKey(tab),
            initialTab: tab == 'orders' ? 2 : 0,
          );
        },
      ),
      GoRoute(
        path: '/jordan-passport',
        builder: (context, state) => const JordanPassportScreen(),
      ),
      GoRoute(
        path: '/emergency',
        builder: (context, state) => const EmergencySafetyScreen(),
      ),
      GoRoute(
        path: '/ai-image-generator',
        builder: (context, state) => const TimeTravelerScreen(),
      ),
    ],
  );
}
