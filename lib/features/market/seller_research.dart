import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:supabase_flutter/supabase_flutter.dart';

import '../../core/providers/app_provider.dart';
import '../../core/services/share_text.dart';
import '../../core/widgets/app_back_leading.dart';
import '../../core/words.dart';
import '../../data/food/restaurant_directory.dart';
import '../food/restaurants_tab.dart';
import '../social/social_repository.dart';
import '../social/social_widgets.dart';

/// Shops and home kitchens found by research, for administrators only.
class SellerResearchScreen extends StatefulWidget {
  const SellerResearchScreen({super.key});
  @override
  State<SellerResearchScreen> createState() => _SellerResearchScreenState();
}

class _SellerResearchScreenState extends State<SellerResearchScreen> {
  List<Map<String, dynamic>>? _leads;
  Map<int, bool> _public = {};
  Object? _error;
  String _query = '', _kind = 'food';
  String? _contact;

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    try {
      final rows = await Supabase.instance.client
          .from('vendor_leads')
          .select()
          .order('kind')
          .order('number');
      final kitchens = await Supabase.instance.client
          .from('home_food')
          .select('number,published');
      if (mounted) {
        setState(() {
          _leads = rows;
          _public = {
            for (final k in kitchens)
              k['number'] as int: k['published'] == true,
          };
          _error = null;
        });
      }
    } catch (e) {
      if (mounted) setState(() => _error = e);
    }
  }

  Future<void> _save(
    Map<String, dynamic> lead,
    Map<String, Object> change,
  ) async {
    try {
      await Supabase.instance.client
          .from('vendor_leads')
          .update(change)
          .eq('id', lead['id'] as Object)
          .select('id')
          .single();
      if (mounted) setState(() => lead.addAll(change));
    } catch (e) {
      if (mounted) socialFailure(context, e);
    }
  }

  Future<void> _show(int number, bool value) async {
    try {
      await Supabase.instance.client
          .from('home_food')
          .update({'published': value})
          .eq('number', number)
          .select('number')
          .single();
      if (mounted) setState(() => _public[number] = value);
    } catch (e) {
      if (mounted) socialFailure(context, e);
    }
  }

  Future<void> _note(Map<String, dynamic> lead) async {
    final text = TextEditingController(text: '${lead['admin_note']}');
    final saved = await showDialog<String>(
      context: context,
      builder:
          (c) => AlertDialog(
            title: Text('${lead['name']}'),
            content: TextField(
              controller: text,
              maxLength: 1000,
              minLines: 3,
              maxLines: 8,
              decoration: InputDecoration(
                labelText: context.say('Your note', 'ملاحظتك'),
              ),
            ),
            actions: [
              TextButton(
                onPressed: () => Navigator.pop(c),
                child: Text(context.say('Cancel', 'إلغاء')),
              ),
              FilledButton(
                onPressed: () => Navigator.pop(c, text.text.trim()),
                child: Text(context.say('Save', 'حفظ')),
              ),
            ],
          ),
    );
    if (saved != null && mounted) await _save(lead, {'admin_note': saved});
  }

  void _invite(Map<String, dynamic> lead) => ShareText.send(
    context,
    context.say(
      'Hello! We are building TouRathi, an app for travelers in Jordan. We would like to invite you to sell in it. If you agree, open the app, choose “Sell food and goods” and create your page. Nothing is shown without your approval.',
      'مرحبًا! نعمل على تطبيق TouRathi للمسافرين في الأردن، ويسعدنا أن ندعوك للبيع من خلاله. إذا وافقت، افتح التطبيق واختر «بيع الطعام والمنتجات» وأنشئ صفحتك. لن نعرض شيئًا دون موافقتك.',
    ),
  );

  String _contactName(String value) => switch (value) {
    'contacted' => context.say('Contacted', 'تم التواصل'),
    'agreed' => context.say('Agreed', 'وافق'),
    'declined' => context.say('Not interested', 'غير مهتم'),
    _ => context.say('Not contacted', 'لم يتم التواصل'),
  };

  Widget _card(Map<String, dynamic> lead, bool ar) {
    final text = Theme.of(context).textTheme;
    Widget line(String? value) =>
        value == null || value.isEmpty
            ? const SizedBox.shrink()
            : Padding(
              padding: const EdgeInsets.only(top: 6),
              child: SelectableText(value),
            );
    final shown = lead['shown'] == true;
    return Card(
      key: ValueKey(lead['id']),
      child: ExpansionTile(
        shape: const Border(),
        title: Text('${lead['number']}. ${lead['name']}'),
        subtitle: Text(
          [
            areaName('${lead['governorate']}', ar),
            '${lead['status']}',
            _contactName('${lead['contact']}'),
          ].join(' · '),
        ),
        childrenPadding: const EdgeInsets.fromLTRB(16, 0, 16, 14),
        expandedCrossAxisAlignment: CrossAxisAlignment.start,
        children: [
          if (lead['kind'] == 'shop')
            Text(
              shown
                  ? context.say(
                    'Travelers can see this shop in the app.',
                    'يستطيع المسافرون رؤية هذا المتجر في التطبيق.',
                  )
                  : context.say(
                    'Hidden from travelers: its location or sales are not confirmed.',
                    'مخفي عن المسافرين: لم يتأكد موقعه أو البيع فيه.',
                  ),
              style: text.bodySmall,
            ),
          if (lead['kind'] == 'food')
            if (_public[lead['number']] case final shown?)
              SwitchListTile(
                contentPadding: EdgeInsets.zero,
                title: Text(
                  context.say('Show to travelers', 'عرض للمسافرين'),
                ),
                value: shown,
                onChanged: (v) => _show(lead['number'] as int, v),
              ),
          line(lead['site'] as String?),
          line(lead['summary'] as String?),
          if (lead['last_post'] != null)
            line(
              '${context.say('Last post', 'آخر منشور')}: ${lead['last_post']}',
            ),
          if ('${lead['to_check']}'.isNotEmpty)
            line(
              '${context.say('Still to check', 'ما يجب التحقق منه')}: ${lead['to_check']}',
            ),
          line(lead['area_ar'] as String?),
          line(lead['note_ar'] as String?),
          if ('${lead['admin_note']}'.isNotEmpty)
            line(
              '${context.say('Your note', 'ملاحظتك')}: ${lead['admin_note']}',
            ),
          Wrap(
            spacing: 4,
            children: [
              for (final s in lead['sources'] as List)
                if (Uri.tryParse('$s') case final uri?)
                  TextButton.icon(
                    onPressed: () => openLink(context, uri),
                    icon: const Icon(Icons.open_in_new_rounded, size: 16),
                    label: Text(uri.host.replaceFirst('www.', '')),
                  ),
            ],
          ),
          Wrap(
            spacing: 8,
            children: [
              for (final c in _contacts)
                ChoiceChip(
                  label: Text(_contactName(c)),
                  selected: lead['contact'] == c,
                  onSelected: (_) => _save(lead, {'contact': c}),
                ),
            ],
          ),
          const SizedBox(height: 8),
          Wrap(
            spacing: 8,
            runSpacing: 8,
            children: [
              FilledButton(
                onPressed: () => _invite(lead),
                child: Text(context.say('Send an invitation', 'إرسال دعوة')),
              ),
              OutlinedButton(
                onPressed: () => _note(lead),
                child: Text(context.say('Write a note', 'كتابة ملاحظة')),
              ),
            ],
          ),
        ],
      ),
    );
  }

  static const _contacts = ['new', 'contacted', 'agreed', 'declined'];

  @override
  Widget build(BuildContext context) {
    final ar = context.watch<AppProvider>().isArabic;
    final all = _leads ?? const [];
    int count(String kind) => all.where((l) => l['kind'] == kind).length;
    final words = _query.toLowerCase().split(RegExp(r'\s+'));
    final found = [
      for (final l in all)
        if (l['kind'] == _kind &&
            (_contact == null || l['contact'] == _contact) &&
            words.every(
              '${l['number']} ${l['name']} ${l['governorate']} ${areaName('${l['governorate']}', true)} ${l['site']} ${l['status']} ${l['summary']} ${l['area_ar']} ${l['note_ar']} ${l['admin_note']}'
                  .toLowerCase()
                  .contains,
            ))
          l,
    ];
    return Scaffold(
      appBar: AppBar(
        leading: appBackLeading(context),
        title: Text(context.say('Seller research', 'بائعون محتملون')),
      ),
      body: Center(
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 760),
          child: CustomScrollView(
            slivers: [
              SliverPadding(
                padding: const EdgeInsets.all(16),
                sliver: SliverList.list(
                  children: [
                    Text(
                      context.say(
                        'Only administrators see this page. Check licences and food safety before you show a kitchen to travelers.',
                        'هذه الصفحة للمسؤولين فقط. تحقق من التراخيص وسلامة الغذاء قبل عرض أي مطبخ للمسافرين.',
                      ),
                    ),
                    const SizedBox(height: 12),
                    if (_error != null)
                      SocialRepository.notInstalled(_error!)
                          ? Text(
                            context.say(
                              'Seller research is not switched on yet.',
                              'قائمة البائعين المحتملين لم تُفعّل بعد.',
                            ),
                          )
                          : SocialRetry(error: _error!, onRetry: _load)
                    else if (_leads == null)
                      const LinearProgressIndicator()
                    else ...[
                      TextField(
                        key: const Key('research_search'),
                        onChanged: (v) => setState(() => _query = v.trim()),
                        decoration: InputDecoration(
                          hintText: context.say(
                            'Search name, city or product',
                            'ابحث بالاسم أو المدينة أو المنتج',
                          ),
                          prefixIcon: const Icon(Icons.search_rounded),
                        ),
                      ),
                      const SizedBox(height: 10),
                      Wrap(
                        spacing: 8,
                        children: [
                          for (final k in ['food', 'shop'])
                            ChoiceChip(
                              label: Text(
                                '${k == 'food' ? context.say('Home food', 'طعام منزلي') : context.say('Heritage shops', 'متاجر تراثية')} (${count(k)})',
                              ),
                              selected: _kind == k,
                              onSelected: (_) => setState(() => _kind = k),
                            ),
                        ],
                      ),
                      Wrap(
                        spacing: 8,
                        children: [
                          for (final c in [null, ..._contacts])
                            ChoiceChip(
                              label: Text(
                                c == null
                                    ? context.say('All', 'الكل')
                                    : _contactName(c),
                              ),
                              selected: _contact == c,
                              onSelected: (_) => setState(() => _contact = c),
                            ),
                        ],
                      ),
                      const SizedBox(height: 8),
                      if (found.isEmpty)
                        Text(
                          context.say('Nothing matches.', 'لا نتائج مطابقة.'),
                        ),
                    ],
                  ],
                ),
              ),
              SliverPadding(
                padding: const EdgeInsets.fromLTRB(12, 0, 12, 30),
                sliver: SliverList.builder(
                  itemCount: found.length,
                  itemBuilder: (_, i) => _card(found[i], ar),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
