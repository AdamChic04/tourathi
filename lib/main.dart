import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:supabase_flutter/supabase_flutter.dart';

import 'app.dart';
import 'core/supabase_config.dart';
import 'data/mock/jordan_place_seed.dart';
import 'features/map/map_point_repository.dart';
import 'features/map/jordan_gis.dart';

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();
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
  runApp(const TouRathiApp());
}
