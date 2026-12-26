import '../../features/ar/simulation/ar_simulation.dart';

/// Keeps older AR links inside the in-app simulation experience.
class SimulationRoutes {
  SimulationRoutes._();

  static String forSite(String id) {
    final normalized = id == 'jerash-artemis' ? 'jerash-temple-of-artemis' : id;
    return ArSimulation.ids.contains(normalized)
        ? '/ar-simulation/$normalized'
        : '/ar-hub';
  }
}
