import 'package:flutter_test/flutter_test.dart';
import 'package:tourathi/core/router/simulation_routes.dart';
import 'package:tourathi/features/ar/simulation/ar_simulation.dart';
import 'package:tourathi/features/ar/immersive_visit.dart';

void main() {
  test('legacy monument links open their available simulation', () {
    for (final id in ArSimulation.ids) {
      expect(SimulationRoutes.forSite(id),
          ImmersiveVisit.sites.contains(id) ? '/ar-simulation/$id' : '/ar-hub');
    }
    expect(
      SimulationRoutes.forSite('jerash-artemis'),
      '/ar-simulation/jerash-temple-of-artemis',
    );
  });

  test('unknown or unavailable monuments return to the simulation list', () {
    expect(SimulationRoutes.forSite('unknown'), '/ar-hub');
    expect(SimulationRoutes.forSite(''), '/ar-hub');
  });
}
