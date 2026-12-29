import 'dart:convert';

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';

import '../../core/providers/app_provider.dart';
import 'ar_experience.dart';
import 'immersive_visit.dart';

/// Public catalog for the currently completed camera-free reconstructions.
/// Read the bundled catalog only: downloaded legacy models are never offered.
class ImmersiveCatalog {
  ImmersiveCatalog._();

  static Future<List<ArExperience>>? _loading;
  static List<ArExperience>? _cached;
  static List<ArExperience>? get cached => _cached;

  static Future<List<ArExperience>> load() => _loading ??= _read();

  static Future<List<ArExperience>> _read() async {
    try {
      final json = jsonDecode(await rootBundle.loadString(ArCatalog.asset)) as Map;
      final experiences = ArCatalog.parse(json['experiences'] as List);
      return _cached = [
        for (final id in ImmersiveVisit.sites)
          for (final e in experiences)
            if (e.id == id && ImmersiveVisit.supports(e)) e,
      ];
    } catch (_) {
      _loading = null;
      rethrow;
    }
  }
}

/// Replaces the old simulation gallery in the live app.
class ImmersiveCatalogScreen extends StatefulWidget {
  const ImmersiveCatalogScreen({super.key});

  @override
  State<ImmersiveCatalogScreen> createState() => _ImmersiveCatalogScreenState();
}

class _ImmersiveCatalogScreenState extends State<ImmersiveCatalogScreen> {
  late Future<List<ArExperience>> _items = ImmersiveCatalog.load();

  @override
  Widget build(BuildContext context) {
    final ar = context.watch<AppProvider>().isArabic;
    return Scaffold(
      appBar: AppBar(title: Text(ar ? 'استكشف التاريخ' : 'Explore in AR')),
      body: Center(
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 1000),
          child: FutureBuilder<List<ArExperience>>(
            future: _items,
            initialData: ImmersiveCatalog.cached,
            builder: (context, snapshot) {
              if (snapshot.hasError) {
                return Center(child: TextButton(
                  onPressed: () => setState(() => _items = ImmersiveCatalog.load()),
                  child: Text(ar ? 'أعد المحاولة' : 'Try again'),
                ));
              }
              if (!snapshot.hasData) {
                return const Center(child: CircularProgressIndicator());
              }
              final items = snapshot.data!;
              return ListView(
                padding: const EdgeInsets.fromLTRB(20, 16, 20, 32),
                children: [
                  Text(
                    ar ? 'عُد إلى جرش القديمة' : 'Step into ancient Jerash',
                    style: Theme.of(context).textTheme.headlineMedium?.copyWith(
                      fontWeight: FontWeight.w800,
                    ),
                  ),
                  const SizedBox(height: 8),
                  Text(
                    ar
                        ? 'تجوّل داخل المعالم المعاد بناؤها بالحجم التاريخي التقريبي. لا تحتاج إلى كاميرا أو زيارة الموقع.'
                        : 'Walk through reconstructed monuments at approximate historical scale. No camera or site visit is needed.',
                    style: Theme.of(context).textTheme.bodyLarge?.copyWith(height: 1.5),
                  ),
                  const SizedBox(height: 20),
                  if (items.isEmpty)
                    Text(ar ? 'لا توجد تجارب متاحة.' : 'No experiences are available.'),
                  LayoutBuilder(builder: (context, constraints) {
                    final columns = constraints.maxWidth >= 720 ? 2 : 1;
                    final width = (constraints.maxWidth - (columns - 1) * 16) / columns;
                    return Wrap(
                      spacing: 16,
                      runSpacing: 16,
                      children: [
                        for (final e in items)
                          SizedBox(
                            width: width,
                            child: ImmersiveMonumentCard(
                              key: ValueKey(e.id),
                              experience: e,
                              buttonKey: Key('ar_play_${e.id}'),
                            ),
                          ),
                      ],
                    );
                  }),
                  const SizedBox(height: 20),
                  Text(
                    ar
                        ? 'إعادة بناء تفسيرية وليست مسحًا أثريًا دقيقًا. ستُضاف معالم أخرى بعد اكتمالها.'
                        : 'Interpretive reconstructions, not exact archaeological scans. More monuments will be added when ready.',
                    style: Theme.of(context).textTheme.bodySmall,
                  ),
                ],
              );
            },
          ),
        ),
      ),
    );
  }
}

/// Direct routes and destination cards always open the same new renderer.
class ImmersiveEntryScreen extends StatefulWidget {
  const ImmersiveEntryScreen({super.key, required this.id});
  final String id;

  @override
  State<ImmersiveEntryScreen> createState() => _ImmersiveEntryScreenState();
}

class _ImmersiveEntryScreenState extends State<ImmersiveEntryScreen> {
  late Future<List<ArExperience>> _items = ImmersiveCatalog.load();

  @override
  Widget build(BuildContext context) {
    final ar = context.watch<AppProvider>().isArabic;
    return FutureBuilder<List<ArExperience>>(
      future: _items,
            initialData: ImmersiveCatalog.cached,
      builder: (context, snapshot) {
        for (final e in snapshot.data ?? const <ArExperience>[]) {
          if (e.id == widget.id) {
            return ImmersiveVisit(
              key: ValueKey(e.id),
              experience: e,
              arabic: ar,
            );
          }
        }
        return Scaffold(
          appBar: AppBar(title: Text(ar ? 'استكشف التاريخ' : 'Explore in AR')),
          body: Center(
            child: snapshot.connectionState != ConnectionState.done
                ? const CircularProgressIndicator()
                : FilledButton(
                    onPressed: () {
                      if (snapshot.hasError) {
                        setState(() => _items = ImmersiveCatalog.load());
                      } else {
                        context.go('/ar-hub');
                      }
                    },
                    child: Text(snapshot.hasError
                        ? (ar ? 'أعد المحاولة' : 'Try again')
                        : (ar ? 'المعالم المتاحة' : 'Available monuments')),
                  ),
          ),
        );
      },
    );
  }
}

class ImmersiveMonumentCard extends StatelessWidget {
  const ImmersiveMonumentCard({
    super.key,
    required this.experience,
    required this.buttonKey,
  });

  final ArExperience experience;
  final Key buttonKey;

  static const _images = {
    'jerash-nymphaeum': 'nymphaeum',
    'jerash-temple-of-artemis': 'artemis',
    'jerash-temple-of-zeus': 'zeus',
  };

  @override
  Widget build(BuildContext context) {
    final ar = context.watch<AppProvider>().isArabic;
    final scheme = Theme.of(context).colorScheme;
    void open() => context.push('/ar-simulation/${experience.id}');
    return Card(
      margin: EdgeInsets.zero,
      elevation: 0,
      color: scheme.surfaceContainerLow,
      clipBehavior: Clip.antiAlias,
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(20),
        side: BorderSide(color: scheme.outlineVariant),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          InkWell(
            onTap: open,
            child: AspectRatio(
              aspectRatio: 1.6,
              child: Image.asset(
                'assets/immersive/${_images[experience.id]}.webp',
                fit: BoxFit.cover,
                semanticLabel: ar ? 'معاينة إعادة البناء' : 'Reconstruction preview',
              ),
            ),
          ),
          Padding(
            padding: const EdgeInsets.all(16),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                Text(experience.name(ar), style: Theme.of(context).textTheme.titleLarge?.copyWith(fontWeight: FontWeight.w800)),
                const SizedBox(height: 4),
                Text('${experience.governorate(ar)} · ${experience.period(ar)}'),
                const SizedBox(height: 14),
                FilledButton.icon(
                  key: buttonKey,
                  onPressed: open,
                  icon: const Icon(Icons.explore_outlined),
                  label: Text(ar ? 'ادخل المعلم' : 'Enter the monument'),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}
