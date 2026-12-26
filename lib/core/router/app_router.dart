import '../../features/travel_updates/travel_updates_screen.dart';
import '../../features/ar/ar_hub_screen.dart';
import '../../features/ar/simulation/ar_simulation_list_screen.dart';
import '../../features/ar/simulation/ar_simulation_screen.dart';
import '../../features/petra_ar/petra_ar_screen.dart';
import '../../features/ruins_ar/ruins_ar_screen.dart';
import '../../features/time_traveler/time_traveler_screen.dart';
import 'package:go_router/go_router.dart';
import 'package:supabase_flutter/supabase_flutter.dart';

import '../auth/auth_router_refresh.dart';
import '../../features/account/account_screen.dart';
import '../../features/community/community_portal.dart';
import '../../features/auth/auth_screen.dart';
import '../../features/auth/password_screens.dart';
import '../../features/auth/verify_email_screen.dart';
import '../../features/splash/splash_screen.dart';
import '../../features/portals/role_portal.dart';
import '../../features/portals/booking_services.dart';
import '../../features/portals/marketplace_workspace.dart';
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

class AppRouter {
  AppRouter._();

  static GoRouter router(AuthRouterRefresh authRefresh) => GoRouter(
    initialLocation: '/',
    refreshListenable: authRefresh,
    redirect: (context, state) {
      final path = state.matchedLocation;
      // Always display the original splash animation on a normal launch.
      if (path == '/') return null;

      const portalPaths = {'/tourist': 'tourist', '/organizer': 'organizer', '/admin': 'admin'};
      final requestedPortal = state.uri.queryParameters['portal'];
      final portalTarget = portalPaths.containsValue(requestedPortal) ? '/$requestedPortal' : '/main';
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
        if (portalPaths.containsKey(path)) return '/login?portal=${portalPaths[path]}';
        return signedOutRoutes.contains(path) ? null : '/login';
      }
      if (signedOutRoutes.contains(path)) return portalTarget;
      return null;
    },
    routes: [
      GoRoute(path: '/travel-updates', builder: (context, state) => const TravelUpdatesScreen()),
      GoRoute(path: '/travel-wallet', builder: (context,state)=>const TravelWallet()),
      GoRoute(path: '/organized-trips', builder: (context, state) => const OrganizerDiscoveryScreen()),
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
        builder: (context, state) => const CommunityPortal(),
      ),
      GoRoute(
        path: '/portal-chats',
        builder: (context, state) => const PortalChats(),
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
        builder: (context, state) => AuthScreen(isSignUp: false, portal: state.uri.queryParameters['portal']),
      ),
      GoRoute(
        path: '/signup',
        builder: (context, state) => AuthScreen(isSignUp: true, portal: state.uri.queryParameters['portal']),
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
      GoRoute(path: '/main', builder: (context, state) => const RolePortal()),
      GoRoute(path: '/tourist', builder: (context, state) => const RolePortal(requiredRole: 'tourist')),
      GoRoute(path: '/organizer', builder: (context, state) => const RolePortal(requiredRole: 'organizer')),
      GoRoute(path: '/admin', builder: (context, state) => const RolePortal(requiredRole: 'admin')),
      GoRoute(path: '/home', redirect: (context, state) => '/main'),
      GoRoute(
        path: '/place/:id',
        builder:
            (context, state) =>
                PlaceDetailsScreen(placeId: state.pathParameters['id']!),
      ),
      GoRoute(path: '/food', builder: (context, state) => const TasteJordanScreen()),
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
        redirect: (context, state) =>
            RuinsArSite.byId(state.uri.queryParameters['site'])?.route,
        builder:
            (context, state) =>
                // Alerts name the monument the visitor is standing at: real AR.
                state.uri.queryParameters['site'] == null
                    ? const ArSimulationListScreen()
                    : ArHubScreen(siteId: state.uri.queryParameters['site']),
        routes: [
          GoRoute(
            path: ':site',
            redirect: (context, state) =>
                RuinsArSite.byId(state.pathParameters['site']) == null
                    ? '/ar-hub'
                    : null,
            builder: (context, state) => RuinsArScreen(
              site: RuinsArSite.byId(state.pathParameters['site']),
            ),
          ),
        ],
      ),
      GoRoute(
        path: '/ar-sites',
        builder: (context, state) => const ArHubScreen(),
      ),
      GoRoute(
        path: '/ar-simulation/:id',
        builder:
            (context, state) =>
                ArSimulationScreen(id: state.pathParameters['id']!),
      ),
      GoRoute(
        path: '/ar-demo',
        builder: (context, state) => const PetraArScreen(),
      ),
      GoRoute(
        path: '/social-journal',
        builder: (context, state) => TravelJournalScreen(
          initialCommunity: state.uri.queryParameters['tab'] == 'community',
        ),
      ),
      GoRoute(
        path: '/rewards',
        builder: (context, state) => const AdventureRewardsScreen(),
      ),
      GoRoute(
        path: '/profile',
        builder: (context, state) => const AccountScreen(),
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
        builder: (context, state) => const MarketplaceWorkspace(),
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
