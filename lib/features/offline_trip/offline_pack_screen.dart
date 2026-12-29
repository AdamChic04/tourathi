import 'dart:convert';

import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:intl/intl.dart' show DateFormat;
import 'package:pretty_qr_code/pretty_qr_code.dart';
import 'package:provider/provider.dart';

import '../../core/auth/sign_in_gate.dart';
import '../../core/i18n/translate.dart';
import '../../core/phone_number.dart';
import '../../core/providers/app_provider.dart';
import '../../core/widgets/app_back_leading.dart';
import '../../core/widgets/heritage_design.dart';
import '../ai_planner/saved_plans_store.dart';
import '../food/restaurants_tab.dart' show openLink;
import '../social/photo_source.dart';
import 'offline_pack.dart';
import 'offline_trip.dart';
import 'offline_trip_screen.dart';

class OfflinePackScreen extends StatefulWidget {
  const OfflinePackScreen({super.key});
  @override
  State<OfflinePackScreen> createState() => _OfflinePackScreenState();
}

class _OfflinePackScreenState extends State<OfflinePackScreen> {
  OfflinePack _pack = const OfflinePack();
  List<SavedPlanRecord> _plans = [];
  Set<String> _saved = {};
  bool _loading = true, _busy = false;

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    final pack = await OfflinePackStore.load();
    final plans = await SavedPlansStore.instance.load();
    final saved = <String>{};
    for (final p in plans) {
      if (await OfflineTripStore.load(p.id) != null) saved.add(p.id);
    }
    if (mounted) {
      setState(() {
        _pack = pack;
        _plans = plans;
        _saved = saved;
        _loading = false;
      });
    }
  }

  Future<void> _saveAll() async {
    setState(() => _busy = true);
    try {
      final r = await OfflinePackStore.saveAll();
      await _load();
      if (!mounted) return;
      if (r.ticketsSaved == false || r.tripsFailed > 0) {
        showNotice(
          context,
          'Some of it could not be downloaded. Try again with a better connection.',
          'تعذر تنزيل بعض المحتوى. حاول مجددًا باتصال أفضل.',
        );
      } else {
        showNotice(
          context,
          'Saved. This page works without internet.',
          'تم الحفظ. تعمل هذه الصفحة دون إنترنت.',
        );
      }
    } catch (_) {
      if (mounted) {
        showNotice(context, 'Could not save.', 'تعذر الحفظ.');
      }
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  Future<void> _change(OfflinePack pack) async {
    try {
      await OfflinePackStore.store(pack);
      if (mounted) setState(() => _pack = pack);
    } catch (_) {
      if (mounted) {
        showNotice(
          context,
          'There is not enough space on this phone.',
          'لا توجد مساحة كافية على الهاتف.',
        );
      }
    }
  }

  Future<void> _addPass() async {
    final photo = await choosePhoto(context, maxSide: 1200);
    if (photo != null) {
      await _change(_pack.copyWith(passImage: () => base64Encode(photo.bytes)));
    }
  }

  Future<void> _contact([int? index]) async {
    final result = await showDialog<PackContact>(
      context: context,
      builder:
          (_) => _ContactDialog(
            contact: index == null ? null : _pack.contacts[index],
          ),
    );
    if (result == null) return;
    final all = [..._pack.contacts];
    index == null ? all.add(result) : all[index] = result;
    await _change(_pack.copyWith(contacts: all));
  }

  void _showPass() => Navigator.of(context).push(
    MaterialPageRoute<void>(
      fullscreenDialog: true,
      builder:
          (context) => Scaffold(
            // White, so that a gate scanner has as much light as possible.
            backgroundColor: Colors.white,
            appBar: AppBar(
              backgroundColor: Colors.white,
              foregroundColor: Colors.black,
              title: const Text(
                'Jordan Pass',
                style: TextStyle(color: Colors.black),
              ),
            ),
            body: Center(
              child: InteractiveViewer(
                maxScale: 5,
                child: Image.memory(base64Decode(_pack.passImage!)),
              ),
            ),
          ),
    ),
  );

  @override
  Widget build(BuildContext context) {
    final ar = context.watch<AppProvider>().isArabic;
    final tone = HeritageTone.of(context);
    Widget title(String en, String arabic) => Padding(
      padding: const EdgeInsets.only(top: 24, bottom: 4),
      child: Text(ar ? arabic : tr(en), style: tone.heading(ar, 21)),
    );
    return Scaffold(
      appBar: AppBar(
        leading: appBackLeading(context),
        title: Text(ar ? 'الحزمة دون اتصال' : tr('Offline pack')),
      ),
      body:
          _loading
              ? const Center(child: CircularProgressIndicator())
              : Center(
                child: ConstrainedBox(
                  constraints: const BoxConstraints(maxWidth: 640),
                  child: ListView(
                    padding: const EdgeInsets.fromLTRB(18, 8, 18, 36),
                    children: [
                      Text(
                        ar
                            ? 'لمسة واحدة قبل البتراء أو ضانا أو وادي رم، حيث تختفي الإشارة.'
                            : tr(
                              'One tap before Petra, Dana or Wadi Rum, where the signal disappears.',
                            ),
                      ),
                      const SizedBox(height: 14),
                      if (_busy) const LinearProgressIndicator(),
                      FilledButton.icon(
                        key: const Key('save_pack'),
                        onPressed: _busy ? null : _saveAll,
                        icon: const Icon(Icons.download_for_offline_outlined),
                        label: Text(
                          ar
                              ? 'حفظ كل شيء على الهاتف'
                              : tr('Save everything on this phone'),
                        ),
                      ),
                      if (_pack.savedOn case final on?)
                        Padding(
                          padding: const EdgeInsets.only(top: 8),
                          child: Text(
                            ar
                                ? 'آخر حفظ: ${DateFormat('d/M/y HH:mm').format(on)}'
                                : tr('Last saved {0}', [
                                  DateFormat('d/M/y HH:mm').format(on),
                                ]),
                            textAlign: TextAlign.center,
                            style: Theme.of(context).textTheme.bodySmall,
                          ),
                        ),
                      title('Jordan Pass', 'بطاقة Jordan Pass'),
                      Text(
                        _pack.passImage == null
                            ? (ar
                                ? 'أضف لقطة شاشة لرمز QR لتظهر بسرعة عند البوابة.'
                                : tr(
                                  'Add a screenshot of your QR code to show it quickly at the gate.',
                                ))
                            : (ar
                                ? 'ارفع سطوع الشاشة عند البوابة، واحمل نسخة مطبوعة أيضًا.'
                                : tr(
                                  'Turn your screen brightness up at the gate, and carry a printed copy too.',
                                )),
                      ),
                      Wrap(
                        spacing: 8,
                        children: [
                          if (_pack.passImage != null)
                            FilledButton(
                              onPressed: _showPass,
                              child: Text(
                                ar ? 'عرض الرمز' : tr('Show the code'),
                              ),
                            ),
                          TextButton(
                            key: const Key('add_pass'),
                            onPressed: _addPass,
                            child: Text(
                              _pack.passImage == null
                                  ? (ar ? 'إضافة الرمز' : tr('Add the code'))
                                  : (ar ? 'تغيير' : tr('Change')),
                            ),
                          ),
                          if (_pack.passImage != null)
                            TextButton(
                              onPressed:
                                  () => _change(
                                    _pack.copyWith(passImage: () => null),
                                  ),
                              child: Text(ar ? 'إزالة' : tr('Remove')),
                            ),
                        ],
                      ),
                      title('Tickets', 'التذاكر'),
                      if (_pack.tickets.isEmpty)
                        Text(
                          SignInGate.signedIn
                              ? (ar
                                  ? 'تظهر حجوزاتك هنا بعد الحفظ.'
                                  : tr(
                                    'Your bookings appear here after saving.',
                                  ))
                              : (ar
                                  ? 'سجل الدخول لحفظ حجوزاتك.'
                                  : tr('Sign in to save your bookings.')),
                        ),
                      for (final t in _pack.tickets)
                        ExpansionTile(
                          tilePadding: EdgeInsets.zero,
                          title: Text(t.title),
                          subtitle: Text(
                            [
                              if (t.startsAt != null)
                                DateFormat('d/M/y HH:mm').format(t.startsAt!),
                              t.status == 'confirmed'
                                  ? (ar ? 'مؤكد' : tr('Confirmed'))
                                  : (ar ? 'قيد الانتظار' : tr('Pending')),
                            ].join(' · '),
                          ),
                          children: [
                            if (t.note.isNotEmpty) SelectableText(t.note),
                            Container(
                              width: 180,
                              height: 180,
                              color: Colors.white,
                              margin: const EdgeInsets.all(12),
                              padding: const EdgeInsets.all(12),
                              child: PrettyQrView.data(data: t.id),
                            ),
                          ],
                        ),
                      title(
                        'Hotels, camps and drivers',
                        'الفنادق والمخيمات والسائقون',
                      ),
                      for (final (i, c) in _pack.contacts.indexed)
                        ListTile(
                          contentPadding: EdgeInsets.zero,
                          title: Text(c.name),
                          subtitle: Text(
                            [c.phone, if (c.note.isNotEmpty) c.note].join('\n'),
                          ),
                          onTap: () => _contact(i),
                          trailing: Row(
                            mainAxisSize: MainAxisSize.min,
                            children: [
                              IconButton(
                                tooltip: ar ? 'اتصال' : tr('Call'),
                                onPressed:
                                    () => openLink(
                                      context,
                                      Uri(scheme: 'tel', path: c.phone),
                                    ),
                                icon: const Icon(Icons.call_outlined),
                              ),
                              IconButton(
                                tooltip: ar ? 'إزالة' : tr('Remove'),
                                onPressed:
                                    () => _change(
                                      _pack.copyWith(
                                        contacts: [..._pack.contacts]
                                          ..removeAt(i),
                                      ),
                                    ),
                                icon: const Icon(Icons.close_rounded),
                              ),
                            ],
                          ),
                        ),
                      Align(
                        alignment: AlignmentDirectional.centerStart,
                        child: TextButton.icon(
                          key: const Key('add_contact'),
                          onPressed: _contact,
                          icon: const Icon(Icons.add_rounded),
                          label: Text(
                            ar ? 'إضافة جهة اتصال' : tr('Add a contact'),
                          ),
                        ),
                      ),
                      title('Trips and roads', 'الرحلات والطرق'),
                      if (_plans.isEmpty)
                        Align(
                          alignment: AlignmentDirectional.centerStart,
                          child: TextButton(
                            onPressed: () => context.push('/ai-planner'),
                            child: Text(
                              ar ? 'خطط رحلة أولًا' : tr('Plan a trip first'),
                            ),
                          ),
                        ),
                      for (final p in _plans)
                        ListTile(
                          contentPadding: EdgeInsets.zero,
                          leading: Icon(
                            _saved.contains(p.id)
                                ? Icons.offline_pin_rounded
                                : Icons.cloud_download_outlined,
                            color: tone.accent,
                          ),
                          title: Text(p.displayTitle(ar)),
                          subtitle: Text(
                            _saved.contains(p.id)
                                ? (ar ? 'محفوظة' : tr('Saved'))
                                : (ar ? 'لم تُحفظ بعد' : tr('Not saved yet')),
                          ),
                          onTap: () async {
                            await Navigator.of(context).push(
                              MaterialPageRoute<void>(
                                builder: (_) => OfflineTripScreen(plan: p),
                              ),
                            );
                            await _load();
                          },
                        ),
                      title('Trail maps', 'خرائط المسارات'),
                      ListTile(
                        contentPadding: EdgeInsets.zero,
                        leading: Icon(
                          Icons.offline_pin_rounded,
                          color: tone.accent,
                        ),
                        title: Text(
                          ar
                              ? 'البتراء وضانا ووادي رم'
                              : tr('Petra, Dana and Wadi Rum'),
                        ),
                        subtitle: Text(
                          ar
                              ? 'موجودة دائمًا على الهاتف'
                              : tr('Always on this phone'),
                        ),
                        onTap: () => context.push('/trails'),
                      ),
                      const SizedBox(height: 18),
                      Text(
                        ar
                            ? 'تبقى هذه الحزمة على هذا الهاتف فقط ولا تُرفع إلى أي مكان.'
                            : tr(
                              'This pack stays on this phone only and is not uploaded anywhere.',
                            ),
                        style: Theme.of(context).textTheme.bodySmall,
                      ),
                    ],
                  ),
                ),
              ),
    );
  }
}

class _ContactDialog extends StatefulWidget {
  const _ContactDialog({this.contact});
  final PackContact? contact;
  @override
  State<_ContactDialog> createState() => _ContactDialogState();
}

class _ContactDialogState extends State<_ContactDialog> {
  final _form = GlobalKey<FormState>();
  late final _name = TextEditingController(text: widget.contact?.name);
  late final _phone = TextEditingController(text: widget.contact?.phone);
  late final _note = TextEditingController(text: widget.contact?.note);

  @override
  void dispose() {
    _name.dispose();
    _phone.dispose();
    _note.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final ar = context.watch<AppProvider>().isArabic;
    return AlertDialog(
      title: Text(ar ? 'جهة اتصال' : tr('Contact')),
      scrollable: true,
      content: Form(
        key: _form,
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            TextFormField(
              controller: _name,
              decoration: InputDecoration(
                labelText: ar ? 'الفندق أو الاسم' : tr('Hotel or name'),
              ),
              validator:
                  (v) =>
                      (v ?? '').trim().isEmpty
                          ? (ar ? 'مطلوب' : tr('Required'))
                          : null,
            ),
            const SizedBox(height: 12),
            TextFormField(
              controller: _phone,
              keyboardType: TextInputType.phone,
              textDirection: TextDirection.ltr,
              decoration: InputDecoration(
                labelText: ar ? 'الهاتف' : tr('Phone'),
              ),
              validator:
                  (v) =>
                      normalizePhone(v ?? '') == null
                          ? (ar
                              ? 'أدخل رقمًا صحيحًا'
                              : tr('Enter a valid number'))
                          : null,
            ),
            const SizedBox(height: 12),
            TextFormField(
              controller: _note,
              maxLines: 2,
              decoration: InputDecoration(
                labelText:
                    ar
                        ? 'العنوان أو رقم الحجز'
                        : tr('Address or booking number'),
              ),
            ),
          ],
        ),
      ),
      actions: [
        TextButton(
          onPressed: () => Navigator.pop(context),
          child: Text(ar ? 'إلغاء' : tr('Cancel')),
        ),
        FilledButton(
          onPressed: () {
            if (_form.currentState!.validate()) {
              Navigator.pop(
                context,
                PackContact(
                  _name.text.trim(),
                  normalizePhone(_phone.text)!,
                  _note.text.trim(),
                ),
              );
            }
          },
          child: Text(ar ? 'حفظ' : tr('Save')),
        ),
      ],
    );
  }
}
