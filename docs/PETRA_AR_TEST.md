# Petra AR camera test

The Android prototype uses ARCore and the iOS prototype uses ARKit to place the existing Petra historical illustration as a world-anchored 2D panel. It can be tried indoors or outdoors. The panel is illustrative and does not align to the Treasury. Neither prototype uses geospatial positioning or changes destination coordinates.

## Test on Android

1. Connect an ARCore-supported Android phone and enable USB debugging.
2. Run `flutter devices`, then `flutter run -d <device-id>` from the project root.
3. Sign in, open More features, and select Explore in AR.
4. Open the AR camera, allow camera access, and install or update Google Play Services for AR if prompted.
5. Move slowly while pointing at a well-lit, textured surface. Tap the detected surface to place the illustration.
6. Walk slightly sideways to check tracking. Adjust opacity, reset placement, and exit to return to TouRathi.

If the device cannot track, improve lighting and aim at a textured surface. ARCore support varies by device. Web displays the prototype information without launching a camera session.

## Test on iPhone

1. Copy the project to a Mac with Flutter and Xcode installed.
2. Open `ios/Runner.xcworkspace` in Xcode and configure the Runner signing team for your iPhone.
3. Connect and trust the iPhone, then run `flutter devices` and `flutter run -d <device-id>` on the Mac.
4. Open More → Explore in AR → Open AR camera, and allow camera access.
5. Move slowly, tap a detected surface, and try the opacity slider and reset button.

The iOS source was prepared on Windows. Xcode compilation, signing and physical-device tracking still need verification on a Mac and supported iPhone.

## Next milestone

For actual Petra alignment, obtain a licensed, historically reviewed 3D reconstruction; enable ARCore Geospatial on a Google Cloud project; measure viewing positions, altitude and orientation at the site; and test localization and coverage in person. Add a non-AR viewer for unsupported devices and verify the relevant privacy disclosures before release.
