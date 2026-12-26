# In-app heritage simulations

The TouRathi heritage gallery plays interactive reconstructions on bundled photographs. It works without a camera, GPS, a site visit, or a network connection after installation. A simulation does not establish live tracking accuracy or verify the historical reconstruction.

## Experience

- Open Explore in AR to browse the gallery and filter by governorate.
- Select Play the simulation to view the photo and model. The on-screen controls allow comparison, playback and inspection of individual parts.
- Open About this simulation for the interpretation notes and the photographer's source and licence.
- The gallery contains 38 simulations. Three of the 41 catalogue monuments do not have a simulation photo and are not listed. Do not present their native models as completed photo simulations.
- The historical scenes are interpretations. Their labels and source notes identify uncertainty.

## Verification

The Flutter tests in test/ar_simulation_test.dart check the bundled photos, models, licences, bilingual offline pages, filtering, navigation, language changes, unknown IDs and small-screen layouts. The test in test/storytelling_race_test.dart checks that a late story response cannot replace a newly selected site's content.

The web view needs WebGL support. Physical-device rendering, memory use and performance should be checked on the intended demo device before presentation. Site alignment and field testing are outside the scope of this simulation.
