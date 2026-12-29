# Immersive historical visit — first iteration

**User intent:** an interactive historical reconstruction, not a video or an experience requiring the visitor to point at ruins. No joystick, movement buttons, monument alignment or mandatory camera/location access. The camera-free simulation complements the existing separate live AR experience; it is a virtual 3D visit rather than tracked camera AR.

## Models and realism
- Reuses original site-specific metric GLBs for the Jerash Nymphaeum, Artemis and Zeus. The Nymphaeum geometry and materials have been checked against field photographs in the previous change.
- A 64×64 seamless illumination-normalized grayscale detail tile comes from a crop of Adam's actual photo of the Nymphaeum retaining-wall limestone (image SHA-256 a831f85f34257a08322c23abb0a5925691e5485b0eaff014521c3fb11ff1896a, source 1200×1600 pixels, crop (484,1112)-(568,1168)). Raw photo stays private. It supplies representative grain, not a calibrated albedo or 1:1 texture of every surface.
- WebGL2 engine supports baked evidence colors, sunlight and shadow maps, procedural masonry, photo-derived grain, water shading, fog and sky. Missing ancient decoration, roofs and surroundings remain interpretive; this is not a survey-quality or photorealistic digital twin.
- Hypothetical wooden main doors of Artemis and Zeus are shown swung inward in the simulation only so the modeled interior is accessible. No original mesh/landmark file is changed. Dimensions remain in metres.

## Interaction
Swipe to look, pinch or scroll to zoom, hold to walk in the direction of view, double-tap the floor to walk toward it. The scene shows no joystick or movement buttons. Floor triangle sampling supports steps; wall/column collision stops movement. Optional phone orientation uses deviceorientation when permission is available; actual physical translation is not inferred from inertial sensors alone. Touch movement always works. Visitors should stay seated or stationary for the camera-free simulation. The separate live AR mode is for actual physical positioning.

## Integration
Flutter's bundled GLB + HTML/JS makes the native simulation independent of network/camera/GPS. On web, the locally hosted bundle is loaded into an iframe. Direct preview: /immersive/index.html?site=jerash-nymphaeum (also jerash-temple-of-artemis and jerash-temple-of-zeus). Other monuments continue with their existing functionality.

## Tests and remaining work
Local shader check: three programs compile/link on Mesa GLES 3.2; Nymphaeum and Artemis render without GL errors. Local deterministic JS navigation test on the actual meshes: Nymphaeum walks up the steps and stops at basin; Artemis walks through the opened main door to z=-31.55 m and stops at the back; Zeus reaches z=-26.10 m inside. Swiping, pinch zoom and collision checks pass. A separate CI job runs real Chromium WebGL and gestures. Native Flutter builds, iPhone/Android sensor behavior, thermal performance, full-scale phone testing, on-site survey accuracy and archaeological review are not yet verified. Do not claim all monuments, exact historical appearance or native deployment are complete.
