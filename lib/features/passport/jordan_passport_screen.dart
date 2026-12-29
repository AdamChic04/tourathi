import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:supabase_flutter/supabase_flutter.dart';

import '../../core/i18n/translate.dart';
import '../../core/providers/app_provider.dart';
import '../../core/theme/app_colors.dart';
import '../../data/mock/jordan_place_seed.dart';
import '../../data/models/models.dart';
import '../../core/widgets/app_back_leading.dart';
import '../../core/theme/app_typography.dart';

/// The places a traveler has ticked as visited, kept on this phone only.
class VisitedPlaces {
  VisitedPlaces._();
  // A shared device can host several accounts. Never expose one account's
  // visited places to another account or to a local preview session.
  static String get _key {
    String? userId;
    try {
      userId = Supabase.instance.client.auth.currentUser?.id;
    } catch (_) {
      // The local preview and widget tests can run without Supabase initialized.
    }
    final owner = userId == null ? 'local:guest' : 'user:$userId';
    return 'tourathi.passport-stamps.v2.$owner';
  }

  static Future<Set<String>> load() async =>
      ((await SharedPreferences.getInstance()).getStringList(_key) ?? const [])
          .toSet();

  static Future<void> save(Set<String> ids) async {
    final ok = await (await SharedPreferences.getInstance()).setStringList(
      _key,
      ids.toList(),
    );
    if (!ok) throw StateError('The list could not be stored on this device.');
  }
}

/// A personal list of visited places by governorate. The traveler ticks them;
/// nothing here is checked, and the screen says so.
class JordanPassportScreen extends StatefulWidget {
  const JordanPassportScreen({super.key});

  @override
  State<JordanPassportScreen> createState() => _JordanPassportScreenState();
}

class _JordanPassportScreenState extends State<JordanPassportScreen> {
  Set<String>? _visited;

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    final visited = await VisitedPlaces.load();
    if (mounted) setState(() => _visited = visited);
  }

  Future<void> _tick(Place place, bool visited) async {
    final before = _visited!;
    final after = {...before};
    visited ? after.add(place.id) : after.remove(place.id);
    setState(() => _visited = after);
    try {
      await VisitedPlaces.save(after);
    } catch (_) {
      if (!mounted) return;
      setState(() => _visited = before);
      final ar = context.read<AppProvider>().isArabic;
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text(
            ar
                ? 'تعذر الحفظ على هذا الجهاز.'
                : tr('Could not save on this device.'),
          ),
        ),
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    final ar = context.watch<AppProvider>().isArabic;
    final visited = _visited;
    final regions = <String, List<Place>>{};
    for (final place in JordanPlaceSeed.places) {
      regions
          .putIfAbsent(place.location.split(',').first.trim(), () => [])
          .add(place);
    }
    final total = JordanPlaceSeed.places.length;
    // Ticks of places that have left the catalogue are kept but not counted.
    final count =
        visited == null
            ? 0
            : JordanPlaceSeed.places
                .where((place) => visited.contains(place.id))
                .length;
    return Scaffold(
      appBar: AppBar(
        leading: appBackLeading(context),
        title: Text(ar ? 'جواز الأردن' : tr('Jordan passport')),
      ),
      body:
          visited == null
              ? const Center(child: CircularProgressIndicator())
              : ListView(
                padding: const EdgeInsets.fromLTRB(16, 8, 16, 32),
                children: [
                  Card(
                    color: AppColors.forest,
                    child: Padding(
                      padding: const EdgeInsets.all(20),
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(
                            ar
                                ? 'زرت $count من $total مكانًا'
                                : tr('{0} of {1} places visited', [
                                  count,
                                  total,
                                ]),
                            style: const TextStyle(
                              color: Colors.white,
                              fontFamily: AppTypography.displayFont,
                              fontFamilyFallback: AppTypography.displayFallback,
                              fontSize: 21,
                              fontWeight: FontWeight.w800,
                            ),
                          ),
                          const SizedBox(height: 12),
                          LinearProgressIndicator(
                            value: total == 0 ? 0 : count / total,
                            minHeight: 7,
                            color: AppColors.desertGold,
                            backgroundColor: Colors.white24,
                            borderRadius: BorderRadius.circular(9),
                          ),
                          const SizedBox(height: 12),
                          Text(
                            ar
                                ? 'ضع علامة على الأماكن التي زرتها. هذه قائمتك الشخصية على هذا الهاتف، ولا يتحقق التطبيق من الزيارات.'
                                : tr(
                                  'Tick the places you have been to. This is your own list on this phone; the app does not check visits.',
                                ),
                            style: const TextStyle(
                              color: Colors.white,
                              height: 1.4,
                            ),
                          ),
                        ],
                      ),
                    ),
                  ),
                  const SizedBox(height: 8),
                  for (final entry in regions.entries)
                    ExpansionTile(
                      key: PageStorageKey('passport-${entry.key}'),
                      title: Text(
                        Place.regionLabel(entry.key, ar),
                        style: const TextStyle(fontWeight: FontWeight.w700),
                      ),
                      subtitle: Text(
                        ar
                            ? '${entry.value.where((p) => visited.contains(p.id)).length} من ${entry.value.length}'
                            : tr('{0} of {1}', [
                              entry.value
                                  .where((p) => visited.contains(p.id))
                                  .length,
                              entry.value.length,
                            ]),
                      ),
                      children: [
                        for (final place in entry.value)
                          CheckboxListTile(
                            key: ValueKey('visited-${place.id}'),
                            value: visited.contains(place.id),
                            onChanged: (value) => _tick(place, value ?? false),
                            controlAffinity: ListTileControlAffinity.leading,
                            title: Text(ar ? place.nameAr : place.name),
                            secondary: IconButton(
                              tooltip:
                                  ar
                                      ? 'افتح صفحة المكان'
                                      : tr('Open the place'),
                              onPressed:
                                  () => context.push('/place/${place.id}'),
                              icon: const Icon(Icons.info_outline_rounded),
                            ),
                          ),
                      ],
                    ),
                ],
              ),
    );
  }
}
