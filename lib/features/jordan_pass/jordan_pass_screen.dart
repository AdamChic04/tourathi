import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';
import 'package:shared_preferences/shared_preferences.dart';

import '../../core/i18n/translate.dart';
import '../../core/providers/app_provider.dart';
import '../../core/widgets/app_back_leading.dart';
import '../../core/widgets/heritage_design.dart';
import '../food/restaurants_tab.dart' show openLink;
import 'jordan_pass.dart';

String _jod(double v) =>
    '${v == v.roundToDouble() ? v.toStringAsFixed(0) : v.toStringAsFixed(2)} JOD';

class JordanPassScreen extends StatefulWidget {
  const JordanPassScreen({super.key});
  @override
  State<JordanPassScreen> createState() => _JordanPassScreenState();
}

class _JordanPassScreenState extends State<JordanPassScreen> {
  final _chosen = <String>{'jerash-roman-city', 'maan-wadi-rum'};
  int _petra = 1, _nights = 4;
  bool _visa = true;
  Set<String> _done = {};
  static const _doneKey = 'tourathi.jordan_pass.steps.v1';
  static const _steps = <(String, String)>[
    (
      'Buy the pass on the official site before you land. Bought later, it does not waive the visa fee.',
      'اشترِ البطاقة من الموقع الرسمي قبل الوصول. إن اشتريتها بعده فلا تُعفى من رسوم التأشيرة.',
    ),
    (
      'Check that the name and passport number match your passport.',
      'تأكد من مطابقة الاسم ورقم الجواز لجواز سفرك.',
    ),
    (
      'Save a bright screenshot of the QR code on your phone.',
      'احفظ لقطة شاشة واضحة لرمز QR على هاتفك.',
    ),
    (
      'Print a copy: gate scanners sometimes struggle with a phone screen.',
      'اطبع نسخة: قد تصعب على أجهزة البوابات قراءة شاشة الهاتف.',
    ),
    (
      'Show the pass at passport control when you arrive, and keep your passport with it at the sites.',
      'أظهر البطاقة عند ختم الجوازات لدى الوصول، واحمل جواز سفرك معها في المواقع.',
    ),
  ];

  @override
  void initState() {
    super.initState();
    SharedPreferences.getInstance().then((prefs) {
      if (mounted) {
        setState(() => _done = {...?prefs.getStringList(_doneKey)});
      }
    });
  }

  Future<void> _tick(String step, bool on) async {
    setState(() => on ? _done.add(step) : _done.remove(step));
    await (await SharedPreferences.getInstance()).setStringList(
      _doneKey,
      _done.toList(),
    );
  }

  @override
  Widget build(BuildContext context) {
    final ar = context.watch<AppProvider>().isArabic;
    final tone = HeritageTone.of(context);
    final text = Theme.of(context).textTheme;
    final sites = JordanPassQuote.included;
    final quote = JordanPassQuote(
      sites: sites.where((p) => _chosen.contains(p.id)).toList(),
      petraDays: _petra,
      nights: _nights,
      paysVisa: _visa,
    );
    final worth = quote.saving > 0;
    return Scaffold(
      appBar: AppBar(
        leading: appBackLeading(context),
        title: const Text('Jordan Pass'),
      ),
      body: Center(
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 640),
          child: ListView(
            padding: const EdgeInsets.fromLTRB(18, 8, 18, 36),
            children: [
              Text(
                ar
                    ? 'هل تستحق الشراء لرحلتك؟'
                    : tr('Is it worth it for your trip?'),
                style: tone.heading(ar, 26),
              ),
              const SizedBox(height: 6),
              Text(
                ar
                    ? 'للزوار من خارج الأردن. اختر ما ستزوره ونقارن الأسعار.'
                    : tr(
                      'For visitors from abroad. Pick what you will see and we compare the prices.',
                    ),
              ),
              const SizedBox(height: 18),
              Container(
                key: const Key('pass_answer'),
                padding: const EdgeInsets.all(18),
                decoration: tone.panelDecoration(),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      worth
                          ? (ar
                              ? 'توفر ${_jod(quote.saving)} مع البطاقة'
                              : tr('The pass saves you {0}', [
                                _jod(quote.saving),
                              ]))
                          : quote.saving == 0
                          ? (ar ? 'السعر متساوٍ' : tr('It costs the same'))
                          : (ar
                              ? 'الدفع عند البوابات أرخص بـ ${_jod(-quote.saving)}'
                              : tr('Paying at each gate is {0} cheaper', [
                                _jod(-quote.saving),
                              ])),
                      style: tone.heading(ar, 22),
                    ),
                    const SizedBox(height: 12),
                    _line(
                      ar ? 'الدفع عند كل بوابة' : tr('Paying at each gate'),
                      _jod(quote.separately),
                    ),
                    _line(
                      '${quote.pass.name}${quote.withPass > quote.pass.price ? (ar ? ' + التأشيرة' : tr(' + visa')) : ''}',
                      _jod(quote.withPass),
                    ),
                    if (_visa && _nights == JordanPassQuote.visaNights) ...[
                      const SizedBox(height: 8),
                      Text(
                        ar
                            ? 'تنبيه: يذكر الموقع الرسمي للبطاقة ليلتين للإعفاء من رسوم التأشيرة، ومصادر أخرى تذكر ثلاثًا. تأكد قبل الشراء.'
                            : tr(
                              'Careful: the pass’s own site says 2 nights are enough for the free visa, other sources say 3. Check before you buy.',
                            ),
                        style: text.bodySmall,
                      ),
                    ],
                    if (_visa && !quote.visaWaived) ...[
                      const SizedBox(height: 8),
                      Text(
                        ar
                            ? 'لا يشمل الإعفاء من رسوم التأشيرة إقامة بهذا القصر.'
                            : tr(
                              'A stay this short does not include the free visa.',
                            ),
                        style: text.bodySmall,
                      ),
                    ],
                  ],
                ),
              ),
              const SizedBox(height: 22),
              _count(
                label: ar ? 'الليالي في الأردن' : tr('Nights in Jordan'),
                value: _nights,
                min: 1,
                max: 30,
                id: 'nights',
                onChanged: (v) => setState(() => _nights = v),
              ),
              SwitchListTile(
                contentPadding: EdgeInsets.zero,
                value: _visa,
                onChanged: (v) => setState(() => _visa = v),
                title: Text(
                  ar ? 'سأدفع رسوم التأشيرة' : tr('I have to pay for a visa'),
                ),
                subtitle: Text(
                  ar
                      ? '40 دينارًا لمعظم الجنسيات. أوقفه إن كنت معفى.'
                      : tr(
                        '40 JOD for most nationalities. Turn off if yours is exempt.',
                      ),
                ),
              ),
              const Divider(height: 28),
              _count(
                label: ar ? 'أيام في البتراء' : tr('Days at Petra'),
                value: _petra,
                min: 0,
                max: 3,
                id: 'petra',
                onChanged: (v) => setState(() => _petra = v),
              ),
              const SizedBox(height: 14),
              Text(
                ar ? 'أماكن أخرى ضمن البطاقة' : tr('Other places in the pass'),
                style: text.titleLarge,
              ),
              for (final p in sites)
                CheckboxListTile(
                  key: ValueKey('site_${p.id}'),
                  contentPadding: EdgeInsets.zero,
                  controlAffinity: ListTileControlAffinity.leading,
                  value: _chosen.contains(p.id),
                  onChanged:
                      (v) => setState(
                        () =>
                            v == true
                                ? _chosen.add(p.id)
                                : _chosen.remove(p.id),
                      ),
                  title: Text(ar ? p.nameAr : p.name),
                  secondary: Text(_jod(JordanPassQuote.gatePrice(p)!)),
                ),
              const SizedBox(height: 12),
              Text(
                ar
                    ? 'لا تشمل البطاقة البتراء ليلًا ولا موقع المغطس ولا جبل نيبو. تشتريها من الموقع الرسمي قبل الوصول إلى الأردن حتى تُعفى من رسوم التأشيرة. الأسعار كما نُشرت، وروجعت في ${JordanPassQuote.checkedOn}.'
                    : tr(
                      'Petra by Night, the Baptism Site and Mount Nebo are not included. Buy it on the official site before you arrive, or the visa is not free. Prices as published, checked {0}.',
                      [JordanPassQuote.checkedOn],
                    ),
                style: text.bodySmall,
              ),
              const SizedBox(height: 14),
              Text(
                ar ? 'قبل السفر' : tr('Before you fly'),
                style: text.titleLarge,
              ),
              for (final (i, item) in _steps.indexed)
                CheckboxListTile(
                  key: ValueKey('step_$i'),
                  contentPadding: EdgeInsets.zero,
                  controlAffinity: ListTileControlAffinity.leading,
                  value: _done.contains('$i'),
                  onChanged: (v) => _tick('$i', v ?? false),
                  title: Text(ar ? item.$2 : tr(item.$1)),
                ),
              OutlinedButton.icon(
                onPressed: () => context.push('/offline-pack'),
                icon: const Icon(Icons.qr_code_rounded),
                label: Text(
                  ar
                      ? 'احفظ رمز البطاقة دون اتصال'
                      : tr('Keep the QR code offline'),
                ),
              ),
              const SizedBox(height: 10),
              FilledButton.icon(
                onPressed:
                    () =>
                        openLink(context, Uri.parse(JordanPassQuote.pricesUrl)),
                icon: const Icon(Icons.open_in_new_rounded),
                label: Text(
                  ar
                      ? 'الموقع الرسمي للبطاقة'
                      : tr('Official Jordan Pass site'),
                ),
              ),
              TextButton(
                onPressed:
                    () =>
                        openLink(context, Uri.parse(JordanPassQuote.sitesUrl)),
                child: Text(
                  ar
                      ? 'كل الأماكن المشمولة'
                      : tr('Full list of included places'),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }

  Widget _line(String label, String value) => Padding(
    padding: const EdgeInsets.symmetric(vertical: 3),
    child: Row(
      children: [
        Expanded(child: Text(label)),
        Text(value, style: const TextStyle(fontWeight: FontWeight.w700)),
      ],
    ),
  );

  Widget _count({
    required String label,
    required int value,
    required int min,
    required int max,
    required String id,
    required ValueChanged<int> onChanged,
  }) {
    final ar = context.read<AppProvider>().isArabic;
    return Row(
      children: [
        Expanded(
          child: Text(label, style: Theme.of(context).textTheme.titleMedium),
        ),
        IconButton.outlined(
          key: Key('${id}_less'),
          tooltip: ar ? 'أقل' : tr('Decrease'),
          onPressed: value > min ? () => onChanged(value - 1) : null,
          icon: const Icon(Icons.remove_rounded),
        ),
        SizedBox(
          width: 46,
          child: Text(
            '$value',
            textAlign: TextAlign.center,
            style: Theme.of(context).textTheme.titleLarge,
          ),
        ),
        IconButton.outlined(
          key: Key('${id}_more'),
          tooltip: ar ? 'أكثر' : tr('Increase'),
          onPressed: value < max ? () => onChanged(value + 1) : null,
          icon: const Icon(Icons.add_rounded),
        ),
      ],
    );
  }
}
