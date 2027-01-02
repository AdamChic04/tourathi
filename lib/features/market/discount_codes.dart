import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:provider/provider.dart';

import '../../core/i18n/translate.dart';
import '../../core/auth/sign_in_gate.dart';
import '../../core/providers/app_provider.dart';
import '../../core/words.dart';
import '../social/social_repository.dart';
import '../social/social_widgets.dart';
import 'market_repository.dart';
import 'product_widgets.dart';

/// A seller's own discount codes, to give to customers.
class DiscountCodesScreen extends StatefulWidget {
  const DiscountCodesScreen({super.key});
  @override
  State<DiscountCodesScreen> createState() => _DiscountCodesScreenState();
}

class _DiscountCodesScreenState extends State<DiscountCodesScreen> {
  final _form = GlobalKey<FormState>();
  final _code = TextEditingController(),
      _percent = TextEditingController(),
      _uses = TextEditingController();
  DateTime? _ends;
  List<MarketRow>? _codes;
  Object? _error;
  bool _busy = false;

  @override
  void initState() {
    super.initState();
    _load();
  }

  @override
  void dispose() {
    for (final c in [_code, _percent, _uses]) {
      c.dispose();
    }
    super.dispose();
  }

  Future<void> _load() async {
    try {
      final codes = await MarketRepository.instance.codes();
      if (mounted) {
        setState(() {
          _codes = codes;
          _error = null;
        });
      }
    } catch (e) {
      if (mounted) setState(() => _error = e);
    }
  }

  Future<void> _do(Future<void> Function() action) async {
    if (_busy) return;
    setState(() => _busy = true);
    try {
      await action();
      await _load();
    } catch (e) {
      if (mounted) marketFailure(context, e);
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  static String _day(DateTime d) => d.toIso8601String().substring(0, 10);

  Future<void> _add() async {
    if (!(_form.currentState?.validate() ?? false)) return;
    await _do(() async {
      await MarketRepository.instance.addCode({
        'code': _code.text.trim().toUpperCase(),
        'percent': wholeNumber(_percent.text),
        if (_ends != null) 'ends_on': _day(_ends!),
        if (_uses.text.trim().isNotEmpty) 'max_uses': wholeNumber(_uses.text),
      });
      _code.clear();
      _percent.clear();
      _uses.clear();
      _ends = null;
    });
  }

  Future<void> _pickDay() async {
    final now = DateTime.now();
    final day = await showDatePicker(
      context: context,
      firstDate: now,
      lastDate: DateTime(now.year + 2),
      initialDate: _ends ?? now,
    );
    if (day != null && mounted) setState(() => _ends = day);
  }

  @override
  Widget build(BuildContext context) {
    final ar = context.watch<AppProvider>().isArabic;
    return Scaffold(
      appBar: AppBar(
        title: Text(context.say('Discount codes', 'رموز الخصم')),
      ),
      body: Center(
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 560),
          child:
              _error != null
                  ? SocialRepository.notInstalled(_error!)
                      ? Padding(
                        padding: const EdgeInsets.all(24),
                        child: Text(
                          context.say(
                            'Discount codes are not switched on yet.',
                            'رموز الخصم لم تُفعّل بعد.',
                          ),
                        ),
                      )
                      : SingleChildScrollView(
                        child: SocialRetry(error: _error!, onRetry: _load),
                      )
                  : ListView(
                    padding: const EdgeInsets.fromLTRB(20, 10, 20, 30),
                    children: [
                      if (_busy || _codes == null)
                        const LinearProgressIndicator(),
                      Text(
                        context.say(
                          'Give a code to your customers. They type it when they order, and the price goes down by itself.',
                          'أعطِ زبائنك رمزًا. يكتبونه عند الطلب فينخفض السعر تلقائيًا.',
                        ),
                      ),
                      const SizedBox(height: 14),
                      Form(
                        key: _form,
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.stretch,
                          children: [
                            TextFormField(
                              key: const Key('code_text'),
                              controller: _code,
                              textCapitalization: TextCapitalization.characters,
                              textDirection: TextDirection.ltr,
                              maxLength: 20,
                              decoration: InputDecoration(
                                labelText: context.say('Discount code', 'رمز الخصم'),
                                hintText: 'WELCOME10',
                              ),
                              validator:
                                  (v) =>
                                      RegExp(
                                            r'^[A-Za-z0-9]{3,20}$',
                                          ).hasMatch((v ?? '').trim())
                                          ? null
                                          : context.say(
                                            'Use 3 to 20 English letters and numbers',
                                            'استخدم من ٣ إلى ٢٠ حرفًا إنجليزيًا أو رقمًا',
                                          ),
                            ),
                            TextFormField(
                              key: const Key('code_percent'),
                              controller: _percent,
                              keyboardType: TextInputType.number,
                              decoration: InputDecoration(
                                labelText: context.say(
                                  'Discount in percent',
                                  'نسبة الخصم',
                                ),
                                suffixText: '%',
                              ),
                              validator: (v) {
                                final n = wholeNumber(v ?? '');
                                return n != null && n >= 5 && n <= 90
                                    ? null
                                    : context.say(
                                      'Between 5 and 90',
                                      'بين ٥ و٩٠',
                                    );
                              },
                            ),
                            const SizedBox(height: 12),
                            TextFormField(
                              controller: _uses,
                              keyboardType: TextInputType.number,
                              decoration: InputDecoration(
                                labelText: context.say(
                                  'How many orders can use it? (optional)',
                                  'كم طلبًا يمكنه استخدامه؟ (اختياري)',
                                ),
                              ),
                              validator: (v) {
                                if ((v ?? '').trim().isEmpty) return null;
                                final n = wholeNumber(v!);
                                return n != null && n >= 1 && n <= 10000
                                    ? null
                                    : context.say(
                                      'Enter a whole number',
                                      'أدخل رقمًا صحيحًا',
                                    );
                              },
                            ),
                            const SizedBox(height: 12),
                            OutlinedButton.icon(
                              onPressed: _pickDay,
                              icon: const Icon(Icons.event_outlined),
                              label: Text(
                                _ends == null
                                    ? context.say(
                                      'Last day (optional)',
                                      'آخر يوم (اختياري)',
                                    )
                                    : '${context.say('Last day', 'آخر يوم')}: ${_day(_ends!)}',
                              ),
                            ),
                            const SizedBox(height: 12),
                            FilledButton(
                              key: const Key('code_add'),
                              onPressed: _busy ? null : _add,
                              child: Text(
                                context.say('Make this code', 'إنشاء الرمز'),
                              ),
                            ),
                          ],
                        ),
                      ),
                      const SizedBox(height: 20),
                      for (final c in _codes ?? const <MarketRow>[])
                        Card(
                          key: ValueKey(c['id']),
                          child: SwitchListTile(
                            title: Text('${c['code']} · ${c['percent']}%'),
                            subtitle: Text(
                              [
                                if (c['ends_on'] != null)
                                  '${context.say('Last day', 'آخر يوم')}: ${c['ends_on']}',
                                if (c['max_uses'] != null)
                                  ar
                                      ? 'حتى ${c['max_uses']} طلب'
                                      : tr('Up to {0} orders', [
                                        c['max_uses'] as Object,
                                      ]),
                              ].join(' · '),
                            ),
                            secondary: Row(
                              mainAxisSize: MainAxisSize.min,
                              children: [
                                IconButton(
                                  tooltip: context.say('Copy', 'نسخ'),
                                  onPressed: () {
                                    Clipboard.setData(
                                      ClipboardData(text: '${c['code']}'),
                                    );
                                    showNotice(
                                      context,
                                      'Copied.',
                                      'تم النسخ.',
                                    );
                                  },
                                  icon: const Icon(Icons.copy_rounded),
                                ),
                                IconButton(
                                  tooltip: context.say('Delete', 'حذف'),
                                  onPressed: () async {
                                    if (await askFirst(
                                      context,
                                      title: context.say(
                                        'Delete this code?',
                                        'حذف هذا الرمز؟',
                                      ),
                                      detail: '${c['code']}',
                                      yes: context.say('Delete', 'حذف'),
                                    )) {
                                      await _do(
                                        () => MarketRepository.instance
                                            .deleteCode(c),
                                      );
                                    }
                                  },
                                  icon: const Icon(Icons.delete_outline),
                                ),
                              ],
                            ),
                            value: c['active'] == true,
                            onChanged:
                                _busy
                                    ? null
                                    : (on) => _do(
                                      () => MarketRepository.instance
                                          .switchCode(c, on),
                                    ),
                          ),
                        ),
                    ],
                  ),
        ),
      ),
    );
  }
}
