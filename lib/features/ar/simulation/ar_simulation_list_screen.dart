import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';
import 'package:url_launcher/url_launcher.dart';

import '../../../core/providers/app_provider.dart';
import '../../ruins_ar/ruins_ar_screen.dart';
import '../ar_widgets.dart';
import 'ar_simulation.dart';

/// "Explore in AR" for people who are not at a monument: simulations that play
/// on any device. Real AR stays one tap away.
class ArSimulationListScreen extends StatefulWidget {
  const ArSimulationListScreen({super.key});

  @override
  State<ArSimulationListScreen> createState() => _ArSimulationListScreenState();
}

class _ArSimulationListScreenState extends State<ArSimulationListScreen> {
  final _simulations = ArSimulation.load();

  /// The chosen governorate's English name, or null for all of them.
  String? _only;

  @override
  Widget build(BuildContext context) {
    final ar = context.watch<AppProvider>().isArabic;
    return Scaffold(
      appBar: AppBar(
        title: Text(ar ? 'استكشف بالواقع المعزز' : 'Explore in AR'),
      ),
      body: FutureBuilder(
        future: _simulations,
        builder: (context, loaded) {
          final all = loaded.data ?? const <ArSimulation>[];
          return ListView(
            padding: const EdgeInsets.all(20),
            children: [
              Text(
                ar
                    ? 'شاهد ما يراه الزائر عندما يوجّه هاتفه نحو الآثار. هذه محاكاة على صور حقيقية، وتعمل على أي جهاز.'
                    : 'See what a visitor sees when they point their phone at the ruins. These are simulations on real photos, and they play on any device.',
                style: const TextStyle(fontSize: 16, height: 1.5),
              ),
              const SizedBox(height: 14),
              OutlinedButton.icon(
                key: const Key('ar_live_link'),
                onPressed: () => context.push('/ar-sites'),
                icon: const Icon(Icons.view_in_ar_rounded),
                label: Text(
                  ar
                      ? 'أنت عند معلم؟ استخدم الكاميرا'
                      : 'At a monument? Use the camera',
                ),
              ),
              const SizedBox(height: 14),
              if (loaded.hasError)
                Text(
                  ar
                      ? 'تعذر تحميل المحاكاة.'
                      : 'The simulations could not be loaded.',
                  style: TextStyle(color: Theme.of(context).colorScheme.error),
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
                if (s == all.first)
                  for (final site in RuinsArSite.all) ...[
                    RuinsArPromo(site: site, arabic: ar),
                    const SizedBox(height: 14),
                  ],
              ],
            ],
          );
        },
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
    void open() => context.push('/ar-simulation/${item.id}');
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
            child: AspectRatio(
              aspectRatio: 900 / 520,
              // The picture always has the past on its left half.
              child: Directionality(
                textDirection: TextDirection.ltr,
                child: Stack(
                  fit: StackFit.expand,
                  children: [
                    Image.asset(item.card, fit: BoxFit.cover),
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
                  label: Text(ar ? 'شغّل المحاكاة' : 'Play the simulation'),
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
