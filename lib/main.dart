import 'package:flutter/material.dart';
import 'package:flutter/foundation.dart';
import 'package:flutter/services.dart';
import 'package:supabase_flutter/supabase_flutter.dart';

import 'app.dart';
import 'core/supabase_config.dart';
import 'data/mock/jordan_place_seed.dart';
import 'features/ar/ar_platform.dart';
import 'features/map/map_point_repository.dart';
import 'features/map/jordan_gis.dart';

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
  await JordanPlaceSeed.loadBundledPlaces();
  await JordanGis.load();
  await MapPointRepository.restoreUserPins();
  await Supabase.initialize(
    url: SupabaseConfig.url,
    publishableKey: SupabaseConfig.publishableKey,
  );
  SystemChrome.setSystemUIOverlayStyle(
    const SystemUiOverlayStyle(statusBarColor: Colors.transparent),
  );
  await ArPlatform.listen();
  runApp(const TouRathiApp());
}
