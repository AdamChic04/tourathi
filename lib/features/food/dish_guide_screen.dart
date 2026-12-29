import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import '../../core/i18n/translate.dart';
import '../../core/providers/app_provider.dart';
import '../../core/widgets/app_back_leading.dart';
import '../../core/widgets/heritage_design.dart';
import '../../data/food/dish_guide.dart';

/// Menu names explained, with filters and a card to show the waiter.
class DishGuideScreen extends StatefulWidget {
  const DishGuideScreen({super.key});
  @override
  State<DishGuideScreen> createState() => _DishGuideScreenState();
}

class _DishGuideScreenState extends State<DishGuideScreen> {
  final _avoid = <Avoid>{};
  static const _vegan = {Avoid.meat, Avoid.dairy, Avoid.eggs};

  void _set(Set<Avoid> values, bool on) =>
      setState(() => on ? _avoid.addAll(values) : _avoid.removeAll(values));

  void _card(bool allergy) => showDialog<void>(
    context: context,
    builder:
        (d) => AlertDialog(
          title: Text(
            d.watch<AppProvider>().isArabic
                ? 'أظهر هذا للنادل'
                : tr('Show this to the waiter'),
          ),
          content: SingleChildScrollView(
            child: Text(
              DishGuide.card(_avoid, allergy: allergy),
              key: const Key('waiter_card'),
              textDirection: TextDirection.rtl,
              style: const TextStyle(
                fontFamily: 'Cairo',
                fontSize: 23,
                height: 1.6,
                fontWeight: FontWeight.w600,
              ),
            ),
          ),
          actions: [const CloseButton()],
        ),
  );

  @override
  Widget build(BuildContext context) {
    final ar = context.watch<AppProvider>().isArabic;
    final tone = HeritageTone.of(context);
    final dishes = [
      for (final d in DishGuide.dishes)
        if (d.fits(_avoid) < 2) d,
    ]..sort((a, b) => a.fits(_avoid).compareTo(b.fits(_avoid)));
    return Scaffold(
      appBar: AppBar(
        leading: appBackLeading(context, to: '/food'),
        title: Text(ar ? 'دليل الأطباق' : tr('Menu guide')),
      ),
      body: Center(
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 640),
          child: ListView(
            padding: const EdgeInsets.fromLTRB(18, 8, 18, 34),
            children: [
              Text(
                ar ? 'لا آكل' : tr('I do not eat'),
                style: tone.heading(ar, 22),
              ),
              const SizedBox(height: 8),
              Wrap(
                spacing: 8,
                runSpacing: 4,
                children: [
                  FilterChip(
                    key: const Key('diet_vegan'),
                    label: Text(ar ? 'نباتي صرف' : trSafe('Vegan')),
                    selected: _avoid.containsAll(_vegan),
                    onSelected: (v) => _set(_vegan, v),
                  ),
                  for (final a in Avoid.values)
                    FilterChip(
                      key: ValueKey('avoid_${a.name}'),
                      label: Text(
                        ar
                            ? DishGuide.names[a]!.$2
                            : trSafe(DishGuide.names[a]!.$1),
                      ),
                      selected: _avoid.contains(a),
                      onSelected: (v) => _set({a}, v),
                    ),
                ],
              ),
              if (_avoid.isNotEmpty) ...[
                const SizedBox(height: 12),
                Wrap(
                  spacing: 8,
                  children: [
                    FilledButton.icon(
                      key: const Key('card_allergy'),
                      onPressed: () => _card(true),
                      icon: const Icon(Icons.warning_amber_rounded),
                      label: Text(ar ? 'لدي حساسية' : tr('I have an allergy')),
                    ),
                    OutlinedButton(
                      onPressed: () => _card(false),
                      child: Text(ar ? 'هذا اختياري' : tr('It is my choice')),
                    ),
                  ],
                ),
                Text(
                  ar
                      ? 'يفتح بطاقة بالعربية تريها للنادل.'
                      : tr('Opens a card in Arabic to show the waiter.'),
                  style: Theme.of(context).textTheme.bodySmall,
                ),
              ],
              const SizedBox(height: 18),
              Text(
                ar
                    ? '${dishes.length} أطباق'
                    : tr('{0} dishes', [dishes.length]),
                key: const Key('dish_count'),
                style: tone.label,
              ),
              for (final d in dishes)
                Card(
                  margin: const EdgeInsets.only(top: 10),
                  child: Padding(
                    padding: const EdgeInsets.all(16),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          ar ? d.ar : '${d.en}  ·  ${d.ar}',
                          style: Theme.of(context).textTheme.titleMedium
                              ?.copyWith(fontWeight: FontWeight.w700),
                        ),
                        if (!ar)
                          Text(
                            tr('Say: {0}', [d.say]),
                            style: TextStyle(color: tone.accent),
                          ),
                        const SizedBox(height: 6),
                        Text(ar ? d.whatAr : tr(d.whatEn)),
                        const SizedBox(height: 8),
                        Text(
                          _contents(d, ar),
                          style: TextStyle(color: tone.muted, fontSize: 13),
                        ),
                        if (_avoid.isNotEmpty && d.fits(_avoid) == 1)
                          Padding(
                            padding: const EdgeInsets.only(top: 6),
                            child: Text(
                              ar
                                  ? 'اسأل أولًا: يختلف حسب الطاهي.'
                                  : tr('Ask first: it depends on the cook.'),
                              style: TextStyle(
                                color: tone.accent,
                                fontWeight: FontWeight.w700,
                              ),
                            ),
                          ),
                      ],
                    ),
                  ),
                ),
              const SizedBox(height: 18),
              Text(
                ar
                    ? 'هكذا تُطهى الأطباق عادة، وكل مطبخ يختلف. إن كانت لديك حساسية فاسأل دائمًا قبل الأكل.'
                    : tr(
                      'This is how the dishes are usually made; every kitchen differs. If you have an allergy, always ask before you eat.',
                    ),
                style: Theme.of(context).textTheme.bodySmall,
              ),
            ],
          ),
        ),
      ),
    );
  }

  String _contents(Dish d, bool ar) {
    String list(Set<Avoid> s) => [
      for (final a in Avoid.values)
        if (s.contains(a))
          (ar ? DishGuide.names[a]!.$2 : trSafe(DishGuide.names[a]!.$1))
              .toLowerCase(),
    ].join(ar ? '، ' : ', ');
    return [
      if (d.contains.isNotEmpty)
        '${ar ? 'يحتوي على' : tr('Contains')}: ${list(d.contains)}',
      if (d.maybe.isNotEmpty)
        '${ar ? 'وأحيانًا' : tr('Sometimes')}: ${list(d.maybe)}',
    ].join('. ');
  }
}
