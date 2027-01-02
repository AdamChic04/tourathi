import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:supabase_flutter/supabase_flutter.dart';

import '../../core/i18n/translate.dart';
import '../../core/providers/app_provider.dart';
import '../../core/widgets/app_back_leading.dart';
import '../../core/words.dart';
import '../../data/food/restaurant_directory.dart';
import '../social/social_repository.dart';
import '../social/social_widgets.dart';
import 'restaurants_tab.dart';

/// Home kitchens that agreed to be shown. Ordering happens on their own pages.
class HomeFoodScreen extends StatefulWidget {
  const HomeFoodScreen({super.key});
  @override
  State<HomeFoodScreen> createState() => _HomeFoodScreenState();
}

class _HomeFoodScreenState extends State<HomeFoodScreen> {
  List<Map<String, dynamic>>? _kitchens;
  Object? _error;
  String _query = '';
  String? _area;

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    try {
      final rows = await Supabase.instance.client
          .from('home_food')
          .select()
          .eq('published', true)
          .order('number');
      if (mounted) {
        setState(() {
          _kitchens = rows;
          _error = null;
        });
      }
    } catch (e) {
      if (mounted) setState(() => _error = e);
    }
  }

  Widget _card(Map<String, dynamic> k, bool ar) {
    final text = Theme.of(context).textTheme;
    final last = k['last_post'] as String?;
    return Card(
      key: ValueKey(k['number']),
      child: Padding(
        padding: const EdgeInsets.fromLTRB(16, 14, 16, 6),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              '${ar ? k['name_ar'] : k['name']}',
              style: text.titleMedium?.copyWith(fontWeight: FontWeight.w700),
            ),
            // The name on their own page, to recognise it there.
            if (!ar) Text('${k['name_ar']}', style: text.bodySmall),
            Text(
              [
                areaName('${k['governorate']}', ar),
                if (last != null)
                  '${context.say('Last post', 'آخر منشور')}: $last',
              ].join(' · '),
              style: text.bodySmall,
            ),
            const SizedBox(height: 6),
            Text('${ar ? k['about_ar'] : k['about']}'),
            Wrap(
              spacing: 4,
              children: [
                for (final s in k['sources'] as List)
                  if (Uri.tryParse('$s') case final uri?)
                    TextButton.icon(
                      onPressed: () => openLink(context, uri),
                      icon: const Icon(Icons.open_in_new_rounded, size: 16),
                      label: Text(uri.host.replaceFirst('www.', '')),
                    ),
              ],
            ),
          ],
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final ar = context.watch<AppProvider>().isArabic;
    final all = _kitchens ?? const [];
    final words = _query.toLowerCase().split(RegExp(r'\s+'));
    final found = [
      for (final k in all)
        if ((_area == null || k['governorate'] == _area) &&
            words.every(
              '${k['name']} ${k['name_ar']} ${k['about']} ${k['about_ar']} ${areaName('${k['governorate']}', false)} ${areaName('${k['governorate']}', true)}'
                  .toLowerCase()
                  .contains,
            ))
          k,
    ];
    return Scaffold(
      appBar: AppBar(
        leading: appBackLeading(context),
        title: Text(context.say('Home kitchens', 'مطابخ منزلية')),
      ),
      body: Center(
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 760),
          child: RefreshIndicator(
            onRefresh: _load,
            child: ListView(
              physics: const AlwaysScrollableScrollPhysics(),
              padding: const EdgeInsets.fromLTRB(16, 8, 16, 30),
              children: [
                Text(
                  context.say(
                    'You order from the cook directly. TouRathi has not checked these kitchens. Ask about the price, allergies and pick-up first.',
                    'تطلب من الطاهي مباشرة. لم يفحص TouRathi هذه المطابخ. اسأل أولًا عن السعر والحساسية والاستلام.',
                  ),
                ),
                const SizedBox(height: 12),
                if (_error != null)
                  SocialRepository.notInstalled(_error!)
                      ? Text(
                        ar
                            ? 'تسجيل الطهاة لم يُفعّل بعد.'
                            : tr('Home cooks are not switched on yet.'),
                      )
                      : SocialRetry(error: _error!, onRetry: _load)
                else if (_kitchens == null)
                  const LinearProgressIndicator()
                else ...[
                  TextField(
                    key: const Key('home_food_search'),
                    onChanged: (v) => setState(() => _query = v.trim()),
                    decoration: InputDecoration(
                      prefixIcon: const Icon(Icons.search_rounded),
                      hintText: context.say(
                        'Search name, city or product',
                        'ابحث بالاسم أو المدينة أو المنتج',
                      ),
                    ),
                  ),
                  const SizedBox(height: 10),
                  Wrap(
                    spacing: 8,
                    children: [
                      ChoiceChip(
                        label: Text(context.say('All', 'الكل')),
                        selected: _area == null,
                        onSelected: (_) => setState(() => _area = null),
                      ),
                      for (final (area, _) in jordanAreas)
                        if (all.any((k) => k['governorate'] == area))
                          ChoiceChip(
                            label: Text(areaName(area, ar)),
                            selected: _area == area,
                            onSelected: (_) => setState(() => _area = area),
                          ),
                    ],
                  ),
                  const SizedBox(height: 10),
                  if (found.isEmpty)
                    Text(context.say('Nothing matches.', 'لا نتائج مطابقة.')),
                  for (final k in found) _card(k, ar),
                ],
              ],
            ),
          ),
        ),
      ),
    );
  }
}
