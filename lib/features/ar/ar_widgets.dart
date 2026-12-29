import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:latlong2/latlong.dart';
import 'package:provider/provider.dart';

import '../../core/providers/app_provider.dart';
import 'ar_experience.dart';
import 'ar_launcher.dart';
import 'ar_platform.dart';
import 'immersive_visit.dart';
import 'simulation/ar_simulation.dart';

/// Rebuilds once the list of AR monuments is available.
class ArCatalogBuilder extends StatefulWidget {
  const ArCatalogBuilder({super.key, required this.builder});
  final Widget Function(BuildContext context, List<ArExperience> items) builder;

  @override
  State<ArCatalogBuilder> createState() => _ArCatalogBuilderState();
}

class _ArCatalogBuilderState extends State<ArCatalogBuilder> {
  @override
  void initState() {
    super.initState();
    ArCatalog.load().ignore();
  }

  @override
  Widget build(BuildContext context) => ValueListenableBuilder(
    valueListenable: ArCatalog.list,
    builder: (context, items, _) => widget.builder(context, items),
  );
}

/// One line of choices: all governorates, or one of them. Shared by the list of
/// monuments and the list of simulations.
class ArGovernorateFilter extends StatelessWidget {
  const ArGovernorateFilter({
    super.key,
    required this.of,
    required this.selected,
    required this.onSelected,
  });

  /// The monuments that are being listed.
  final List<ArExperience> of;

  /// The chosen governorate's English name, or null for all of them.
  final String? selected;
  final ValueChanged<String?> onSelected;

  static bool shows(ArExperience e, String? selected) =>
      selected == null || e.governorate(false) == selected;

  @override
  Widget build(BuildContext context) {
    final ar = context.watch<AppProvider>().isArabic;
    final governorates = {
      for (final e in of)
        if (e.governorate(false).isNotEmpty)
          e.governorate(false): e.governorate(ar),
    };
    if (governorates.length < 2) return const SizedBox.shrink();
    return Padding(
      padding: const EdgeInsets.only(bottom: 18),
      child: SingleChildScrollView(
        scrollDirection: Axis.horizontal,
        clipBehavior: Clip.none,
        child: Row(
          spacing: 8,
          children: [
            for (final MapEntry(:key, :value)
                in {null: ar ? 'الكل' : 'All', ...governorates}.entries)
              ChoiceChip(
                key: Key('ar_filter_${key ?? 'all'}'),
                label: Text(
                  _count(value, of.where((e) => shows(e, key)).length, ar),
                ),
                selected: selected == key,
                onSelected: (_) => onSelected(key),
              ),
          ],
        ),
      ),
    );
  }

  static String _count(String name, int n, bool ar) =>
      ar ? '$name (${arabicDigits('$n')})' : '$name ($n)';
}

/// Small mark on a destination that has an AR monument.
class ArBadge extends StatelessWidget {
  const ArBadge({super.key, required this.placeId});
  final String placeId;

  @override
  Widget build(BuildContext context) => ArCatalogBuilder(
    builder: (context, _) {
      if (!ArCatalog.forPlace(placeId).any(ImmersiveVisit.supports)) {
        return const SizedBox.shrink();
      }
      return Semantics(
        label:
            context.watch<AppProvider>().isArabic
                ? 'متوفر بالواقع المعزز'
                : 'Available in AR',
        child: Container(
          padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
          decoration: BoxDecoration(
            color: const Color(0xFFF3CF87),
            borderRadius: BorderRadius.circular(8),
          ),
          child: const Row(
            mainAxisSize: MainAxisSize.min,
            children: [
              Icon(
                Icons.view_in_ar_rounded,
                size: 13,
                color: Color(0xFF15392D),
              ),
              SizedBox(width: 4),
              Text(
                'AR',
                style: TextStyle(
                  color: Color(0xFF15392D),
                  fontSize: 10,
                  fontWeight: FontWeight.w800,
                ),
              ),
            ],
          ),
        ),
      );
    },
  );
}

/// A monument with its two ways in: real AR on site, or the 3D model anywhere.
class ArExperienceCard extends StatefulWidget {
  const ArExperienceCard({
    super.key,
    required this.experience,
    this.metresAway,
    this.highlighted = false,
    this.simulationOnly = true,
  });
  final ArExperience experience;
  final double? metresAway;
  final bool highlighted;
  final bool simulationOnly;

  @override
  State<ArExperienceCard> createState() => _ArExperienceCardState();
}

class _ArExperienceCardState extends State<ArExperienceCard> {
  bool _busy = false;

  Future<void> _run(Future<void> Function() action) async {
    if (_busy) return;
    setState(() => _busy = true);
    try {
      await action();
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final ar = context.watch<AppProvider>().isArabic;
    final scheme = Theme.of(context).colorScheme;
    final small = Theme.of(context).textTheme.bodySmall;
    final e = widget.experience;
    final away = widget.metresAway;
    final here = away != null && away <= e.alertRadius + 50;
    final (label, icon) = switch (e.confidence) {
      ArConfidence.measured => (
        ar ? 'مبني على قياسات' : 'Based on measurements',
        Icons.straighten_rounded,
      ),
      ArConfidence.mixed => (
        ar ? 'مقيس جزئيًا وافتراضي جزئيًا' : 'Part measured, part hypothetical',
        Icons.rule_rounded,
      ),
      ArConfidence.hypothetical => (
        ar ? 'افتراضي في معظمه' : 'Mostly hypothetical',
        Icons.help_outline_rounded,
      ),
    };
    return Card(
      margin: EdgeInsets.zero,
      elevation: 0,
      color: scheme.surfaceContainerLow,
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(20),
        side: BorderSide(
          color:
              widget.highlighted || here
                  ? scheme.primary
                  : scheme.outlineVariant.withValues(alpha: .5),
          width: widget.highlighted || here ? 2 : 1,
        ),
      ),
      child: Padding(
        padding: const EdgeInsets.all(18),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Text(
              e.name(ar),
              style: const TextStyle(fontSize: 19, fontWeight: FontWeight.w800),
            ),
            const SizedBox(height: 2),
            Text(e.period(ar), style: small),
            const SizedBox(height: 10),
            Wrap(
              spacing: 14,
              runSpacing: 6,
              children: [
                _fact(
                  context,
                  icon,
                  e.confidenceLabel(ar).isEmpty ? label : e.confidenceLabel(ar),
                ),
                if (away != null)
                  _fact(
                    context,
                    Icons.near_me_outlined,
                    here
                        ? (ar ? 'أنت هنا' : "You're here")
                        : (ar
                            ? 'على بعد ${arDistance(away, ar)}'
                            : '${arDistance(away, ar)} away'),
                  ),
                if (!e.bundled)
                  _fact(
                    context,
                    Icons.download_outlined,
                    ar
                        ? arabicDigits(
                          '${(e.downloadBytes / 1048576).toStringAsFixed(1)} ميغابايت',
                        )
                        : '${(e.downloadBytes / 1048576).toStringAsFixed(1)} MB',
                  ),
              ],
            ),
            const SizedBox(height: 10),
            Text(e.summary(ar), style: const TextStyle(height: 1.5)),
            Theme(
              data: Theme.of(
                context,
              ).copyWith(dividerColor: Colors.transparent),
              child: ExpansionTile(
                tilePadding: EdgeInsets.zero,
                childrenPadding: const EdgeInsets.only(bottom: 10),
                expandedCrossAxisAlignment: CrossAxisAlignment.start,
                title: Text(
                  ar ? 'الدقة ومكان الوقوف' : 'Accuracy and where to stand',
                  style: const TextStyle(
                    fontSize: 14,
                    fontWeight: FontWeight.w700,
                  ),
                ),
                children: [
                  Text(
                    e.confidenceNote(ar),
                    style: const TextStyle(height: 1.5),
                  ),
                  const SizedBox(height: 10),
                  Text(e.viewingHint(ar), style: const TextStyle(height: 1.5)),
                ],
              ),
            ),
            if (ArSimulation.ids.contains(e.id)) ...[
              FilledButton.tonalIcon(
                key: Key('ar_simulation_${e.id}'),
                onPressed: () => context.push('/ar-simulation/${e.id}'),
                icon: const Icon(Icons.play_arrow_rounded),
                label: Text(
                  ar
                      ? 'شغّل المحاكاة على أي جهاز'
                      : 'Play the simulation, on any device',
                ),
              ),
              const SizedBox(height: 6),
            ],
            if (!widget.simulationOnly) ...[
              FilledButton.icon(
                key: Key('ar_open_${e.id}'),
                onPressed:
                    _busy
                        ? null
                        : () => _run(() => ArLauncher.openAr(context, e, ar)),
                icon: const Icon(Icons.view_in_ar_rounded),
                label: Text(
                  e.hasAutomaticMap
                      ? (ar ? 'شاهد الماضي بالواقع المعزز' : 'Experience in AR')
                      : (ar ? 'نموذج ثلاثي الأبعاد · التعرف التلقائي قيد التطوير' : '3D preview · automatic AR pending'),
                ),
              ),
              const SizedBox(height: 6),
              if (e.hasAutomaticMap) OutlinedButton.icon(
                key: Key('ar_model_${e.id}'),
                onPressed:
                    _busy
                        ? null
                        : () =>
                            _run(() => ArLauncher.openViewer(context, e, ar)),
                icon: const Icon(Icons.threed_rotation_rounded),
                label: Text(ar ? 'النموذج ثلاثي الأبعاد' : 'View the 3D model'),
              ),
            ],
          ],
        ),
      ),
    );
  }

  Widget _fact(BuildContext context, IconData icon, String text) => Row(
    mainAxisSize: MainAxisSize.min,
    children: [
      Icon(icon, size: 16, color: Theme.of(context).colorScheme.primary),
      const SizedBox(width: 5),
      Flexible(child: Text(text, style: Theme.of(context).textTheme.bodySmall)),
    ],
  );
}

/// Tells a visitor standing at a supported monument that AR is available.
/// Checks the location once per opening, and only if it was already allowed.
class ArNearbyBanner extends StatefulWidget {
  const ArNearbyBanner({super.key});

  @override
  State<ArNearbyBanner> createState() => _ArNearbyBannerState();
}

class _ArNearbyBannerState extends State<ArNearbyBanner>
    with WidgetsBindingObserver {
  LatLng? _here;
  DateTime? _checked;

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addObserver(this);
    ArPlatform.openedSite.addListener(_openFromAlert);
    WidgetsBinding.instance.addPostFrameCallback((_) => _openFromAlert());
    _check();
  }

  @override
  void dispose() {
    WidgetsBinding.instance.removeObserver(this);
    ArPlatform.openedSite.removeListener(_openFromAlert);
    super.dispose();
  }

  @override
  void didChangeAppLifecycleState(AppLifecycleState state) {
    if (state == AppLifecycleState.resumed) _check();
  }

  void _openFromAlert() {
    final id = ArPlatform.openedSite.value;
    if (id == null || !mounted) return;
    ArPlatform.openedSite.value = null;
    context.push('/ar-hub?site=$id');
  }

  Future<void> _check() async {
    if (!ArPlatform.android) return;
    final last = _checked;
    final now = DateTime.now();
    if (last != null && now.difference(last).inMinutes < 5) return;
    _checked = now;
    final here = await ArLauncher.quietPosition();
    if (mounted && here != null) setState(() => _here = here);
  }

  @override
  Widget build(BuildContext context) {
    final here = _here;
    if (here == null) return const SizedBox.shrink();
    return ArCatalogBuilder(
      builder: (context, items) {
        final near = ArCatalog.near(here, items.where((e) => e.hasAutomaticMap).toList());
        return near == null ? const SizedBox.shrink() : _banner(context, near);
      },
    );
  }

  Widget _banner(BuildContext context, ArExperience near) {
    final ar = context.watch<AppProvider>().isArabic;
    return Padding(
      padding: const EdgeInsets.only(top: 17),
      child: Material(
        color: const Color(0xFFF3CF87),
        borderRadius: BorderRadius.circular(18),
        child: ListTile(
          key: const Key('ar_nearby_banner'),
          onTap: () => context.push('/ar-hub?site=${near.id}'),
          leading: const Icon(
            Icons.view_in_ar_rounded,
            color: Color(0xFF15392D),
          ),
          title: Text(
            ar ? 'اكتشف ماضي هذا المكان' : "Discover this place's past",
            style: const TextStyle(
              color: Color(0xFF15392D),
              fontWeight: FontWeight.w800,
            ),
          ),
          subtitle: Text(
            ar
                ? 'إعادة بناء بالواقع المعزز متوفرة هنا: ${near.name(ar)}'
                : 'An AR reconstruction is available here: ${near.name(ar)}',
            style: const TextStyle(color: Color(0xFF15392D)),
          ),
        ),
      ),
    );
  }
}
