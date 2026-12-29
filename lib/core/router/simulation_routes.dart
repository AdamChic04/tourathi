import '../../features/ar/immersive_visit.dart';

/// Keeps older AR links inside the new immersive experience when supported.
class SimulationRoutes {
  SimulationRoutes._();

  static String forSite(String id) {
    final normalized = id == 'jerash-artemis' ? 'jerash-temple-of-artemis' : id;
    return ImmersiveVisit.sites.contains(normalized)
        ? '/ar-simulation/$normalized'
        : '/ar-hub';
  }
}
