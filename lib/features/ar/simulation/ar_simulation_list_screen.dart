import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';
import 'package:url_launcher/url_launcher.dart';

import '../../../core/providers/app_provider.dart';
import '../ar_widgets.dart';
import '../immersive_visit.dart';
import 'ar_simulation.dart';

/// Heritage simulations run on the device without a camera or a site visit.
class ArSimulationListScreen extends StatefulWidget {
  const ArSimulationListScreen({super.key});

  @override
  State<ArSimulationListScreen> createState() => _ArSimulationListScreenState();
}

class _ArSimulationListScreenState extends State<ArSimulationListScreen> {
  late Future<List<ArSimulation>> _simulations = ArSimulation.load();

  /// The chosen governorate's English name, or null for all of them.
  String? _only;

  @override
  Widget build(BuildContext context) {
    final ar = context.watch<AppProvider>().isArabic;
    return Scaffold(
      appBar: AppBar(
        title: Text(ar ? 'استكشف بالواقع المعزز' : 'Explore in AR'),
      ),
      body: Center(
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 900),
          child: FutureBuilder(
            future: _simulations,
            builder: (context, loaded) {
              final all = loaded.data ?? const <ArSimulation>[];
              return ListView(
                padding: const EdgeInsets.all(20),
                children: [
                  Text(
                    ar
                        ? 'استكشف المعالم عبر محاكاة تفاعلية على صور حقيقية. لا تحتاج إلى كاميرا أو زيارة الموقع.'
                        : 'Explore monuments through interactive simulations on real photos. No camera or site visit is needed.',
                    style: const TextStyle(fontSize: 16, height: 1.5),
                  ),
                  const SizedBox(height: 14),
                  if (loaded.connectionState != ConnectionState.done)
                    const Center(child: CircularProgressIndicator()),
                  if (loaded.hasError)
                    Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          ar
                              ? 'تعذر تحميل المحاكاة.'
                              : 'The simulations could not be loaded.',
                          style: TextStyle(
                            color: Theme.of(context).colorScheme.error,
                          ),
                        ),
                        TextButton(
                          key: const Key('ar_retry_list'),
                          onPressed:
                              () => setState(
                                () => _simulations = ArSimulation.load(),
                              ),
                          child: Text(ar ? 'أعد المحاولة' : 'Try again'),
                        ),
                      ],
                    ),
                  if (loaded.connectionState == ConnectionState.done &&
                      !loaded.hasError &&
                      all.isEmpty)
                    Text(
                      ar
                          ? 'لا توجد محاكاة متاحة.'
                          : 'No simulations are available.',
                    ),
                  // One line, so that the first monument shows on small phones.
                  ArGovernorateFilter(
                    of: [for (final s in all) s.experience],
                    selected: _only,
                    onSelected: (name) => setState(() => _only = name),
                  ),
                  for (final s in all.where(
                    (s) => ArGovernorateFilter.shows(s.experience, _only),
                  )) ...[
                    _SimulationCard(key: ValueKey(s.id), item: s, ar: ar),
                    const SizedBox(height: 18),
                  ],
                ],
              );
            },
          ),
        ),
      ),
    );
  }
}

class _SimulationCard extends StatelessWidget {
  const _SimulationCard({super.key, required this.item, required this.ar});
  final ArSimulation item;
  final bool ar;

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    final small = Theme.of(context).textTheme.bodySmall;
    final e = item.experience;
    final immersive = ImmersiveVisit.supports(e);
    void open() {
      if (immersive) {
        Navigator.of(context).push<void>(MaterialPageRoute(
          builder: (_) => ImmersiveVisit(experience: e, arabic: ar),
        ));
      } else {
        context.push('/ar-simulation/${item.id}');
      }
    }
    Widget tag(String text) => DecoratedBox(
      decoration: BoxDecoration(
        color: const Color(0xCC15392D),
        borderRadius: BorderRadius.circular(8),
      ),
      child: Padding(
        padding: const EdgeInsets.symmetric(horizontal: 9, vertical: 4),
        child: Text(
          text,
          style: const TextStyle(
            color: Colors.white,
            fontSize: 12.5,
            fontWeight: FontWeight.w700,
          ),
        ),
      ),
    );
    return Card(
      margin: EdgeInsets.zero,
      elevation: 0,
      clipBehavior: Clip.antiAlias,
      color: scheme.surfaceContainerLow,
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(20),
        side: BorderSide(color: scheme.outlineVariant.withValues(alpha: .5)),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          InkWell(
            onTap: open,
            child: LayoutBuilder(
              builder:
                  (context, constraints) => SizedBox(
                    height: (constraints.maxWidth * 520 / 900).clamp(
                      0.0,
                      320.0,
                    ),
                    // The picture always has the past on its left half.
                    child: Directionality(
                      textDirection: TextDirection.ltr,
                      child: Stack(
                        fit: StackFit.expand,
                        children: [
                          ColoredBox(
                            color: const Color(0xFF15392D),
                            child: Image.asset(item.card, fit: BoxFit.contain),
                          ),
                          Positioned(
                            left: 10,
                            top: 10,
                            child: tag(ar ? 'الماضي' : 'Past'),
                          ),
                          Positioned(
                            right: 10,
                            top: 10,
                            child: tag(ar ? 'اليوم' : 'Today'),
                          ),
                        ],
                      ),
                    ),
                  ),
            ),
          ),
          Padding(
            padding: const EdgeInsets.fromLTRB(18, 16, 18, 8),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                Text(
                  e.name(ar),
                  style: const TextStyle(
                    fontSize: 19,
                    fontWeight: FontWeight.w800,
                  ),
                ),
                const SizedBox(height: 2),
                Text('${item.governorate(ar)} · ${e.period(ar)}', style: small),
                const SizedBox(height: 14),
                FilledButton.icon(
                  key: Key('ar_play_${item.id}'),
                  onPressed: open,
                  icon: const Icon(Icons.play_arrow_rounded),
                  label: Text(immersive
                      ? (ar ? 'ادخل المعلم' : 'Enter the monument')
                      : (ar ? 'شغّل المحاكاة' : 'Play the simulation')),
                ),
                Theme(
                  data: Theme.of(
                    context,
                  ).copyWith(dividerColor: Colors.transparent),
                  child: ExpansionTile(
                    tilePadding: EdgeInsets.zero,
                    childrenPadding: const EdgeInsets.only(bottom: 10),
                    expandedCrossAxisAlignment: CrossAxisAlignment.start,
                    title: Text(
                      ar ? 'عن هذه المحاكاة' : 'About this simulation',
                      style: const TextStyle(
                        fontSize: 14,
                        fontWeight: FontWeight.w700,
                      ),
                    ),
                    children: [
                      Text(
                        '${e.summary(ar)}\n\n${item.note(ar)}',
                        style: const TextStyle(height: 1.5),
                      ),
                      TextButton(
                        style: TextButton.styleFrom(padding: EdgeInsets.zero),
                        onPressed:
                            () => launchUrl(
                              item.photoPage,
                              mode: LaunchMode.externalApplication,
                            ),
                        child: Text(
                          ar
                              ? 'الصورة: ${item.photoBy}، ${item.licence}، ${item.edited ? 'بعد تعديل المنظور و' : ''}${item.cropped ? 'بعد قص الصورة و' : ''}مع إضافة إعادة البناء'
                              : 'Photo: ${item.photoBy}, ${item.licence}, ${item.edited ? 'perspective changed, ' : ''}${item.cropped ? 'cropped, ' : ''}with the reconstruction added',
                        ),
                      ),
                    ],
                  ),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}
