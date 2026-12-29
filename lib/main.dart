import 'package:flutter/material.dart';
import 'package:flutter/foundation.dart';
import 'package:flutter/services.dart';
import 'package:supabase_flutter/supabase_flutter.dart';

import 'app.dart';
import 'core/supabase_config.dart';
import 'core/startup/startup_tasks.dart';
import 'data/mock/jordan_place_seed.dart';
import 'features/map/map_point_repository.dart';
import 'features/map/jordan_gis.dart';
import 'features/ar/ar_platform.dart';

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();
  LicenseRegistry.addLicense(() async* {
    yield LicenseEntryWithLineBreaks(
      const ['TouRathi Arabic narration'],
      'Arabic narration uses SILMA TTS with a synthetic reference generated '
      'from Piper clartts. The clartts model card credits CLARTTS '
      '(https://www.clartts.com/) and its dataset under CC BY 4.0 '
      '(https://creativecommons.org/licenses/by/4.0/). '
      'Model card: https://huggingface.co/rhasspy/piper-voices/tree/main/ar/ar_JO/clartts/medium. '
      'The narration was synthesized, equalized, level-adjusted and encoded as MP3.',
    );
  });
  LicenseRegistry.addLicense(() async* {
    for (final face in const ['Cairo', 'PlayfairDisplay', 'Poppins']) {
      yield LicenseEntryWithLineBreaks([
        '$face font',
      ], await rootBundle.loadString('assets/fonts/$face-OFL.txt'));
    }
  });
  LicenseRegistry.addLicense(() async* {
    yield LicenseEntryWithLineBreaks(const [
      'TouRathi place photos',
    ], await rootBundle.loadString('assets/images/places/ATTRIBUTION.md'));
  });
  await initializeStartupTasks(
    loadCatalog: JordanPlaceSeed.loadBundledPlaces,
    loadGeography: JordanGis.load,
    restorePins: MapPointRepository.restoreUserPins,
    initializeServices: () async {
      await Supabase.initialize(
        url: SupabaseConfig.url,
        publishableKey: SupabaseConfig.publishableKey,
      );
    },
  );
  // The public experience is now camera-free. Stop opt-in geofence alerts
  // left by installations of the legacy camera AR release.
  if (ArPlatform.android && await ArPlatform.alertsEnabled()) {
    await ArPlatform.disableAlerts();
  }
  SystemChrome.setSystemUIOverlayStyle(
    const SystemUiOverlayStyle(statusBarColor: Colors.transparent),
  );
  runApp(const TouRathiApp());
}
