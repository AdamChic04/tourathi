import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import '../../core/auth/sign_in_gate.dart';
import '../../core/phone_number.dart';
import '../../core/providers/app_provider.dart';
import '../../core/words.dart';
import '../../data/food/restaurant_directory.dart';
import '../social/photo_source.dart';
import '../social/social_repository.dart';
import '../social/social_widgets.dart';
import 'market_repository.dart';
import 'product_widgets.dart';

/// Opening a shop, or changing its details. Returns true when it was saved.
class ShopFormScreen extends StatefulWidget {
  const ShopFormScreen({super.key, this.shop});
  final Shop? shop;
  @override
  State<ShopFormScreen> createState() => _ShopFormScreenState();
}

class _ShopFormScreenState extends State<ShopFormScreen> {
  final _form = GlobalKey<FormState>();
  late final _name = TextEditingController(text: widget.shop?.name);
  late final _area = TextEditingController(text: widget.shop?.area);
  late final _about = TextEditingController(text: widget.shop?.about);
  late final _handover = TextEditingController(text: widget.shop?.handover);
  final _phone = TextEditingController();
  late String? _governorate = widget.shop?.governorate;
  late bool _show = widget.shop?.phone != null;
  late bool _rules = widget.shop != null;
  PickedPhoto? _photo;
  bool _busy = true;
  Object? _error;

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    setState(() {
      _busy = true;
      _error = null;
    });
    try {
      final phone = await SocialRepository.instance.myPhone();
      if (mounted) _phone.text = phone ?? '';
    } catch (e) {
      if (mounted) _error = e;
    }
    if (mounted) setState(() => _busy = false);
  }

  @override
  void dispose() {
    for (final c in [_name, _area, _about, _handover, _phone]) {
      c.dispose();
    }
    super.dispose();
  }

  Future<void> _save() async {
    if (_busy || !(_form.currentState?.validate() ?? false)) return;
    if (!_rules) {
      showNotice(
        context,
        'Confirm the seller promise first.',
        'أكد تعهّد البائع أولًا.',
      );
      return;
    }
    setState(() => _busy = true);
    final phone = normalizePhone(_phone.text)!;
    try {
      await MarketRepository.instance.saveShop(
        before: widget.shop,
        phone: phone,
        photo: _photo,
        data: {
          'shop_name': _name.text.trim(),
          'governorate': _governorate,
          'area': _area.text.trim(),
          'about': _about.text.trim(),
          'handover': _handover.text.trim(),
          'public_phone': _show ? phone : null,
          'rules_accepted': true,
        },
      );
      if (mounted) Navigator.of(context).pop(true);
    } catch (e) {
      if (mounted) {
        setState(() => _busy = false);
        marketFailure(context, e);
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    final ar = context.watch<AppProvider>().isArabic;
    String? need(String? v, int min) =>
        (v ?? '').trim().length < min
            ? context.say('Please add a little more', 'أضف تفاصيل أكثر')
            : null;
    return Scaffold(
      appBar: AppBar(
        title: Text(
          widget.shop == null
              ? context.say('Open your shop', 'افتح متجرك')
              : context.say('My shop', 'متجري'),
        ),
      ),
      body: Center(
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 560),
          child:
              _error != null
                  ? SingleChildScrollView(
                    child: SocialRetry(error: _error!, onRetry: _load),
                  )
                  : Form(
                    key: _form,
                    child: ListView(
                      padding: const EdgeInsets.fromLTRB(20, 10, 20, 36),
                      children: [
                        if (_busy) const LinearProgressIndicator(),
                        TextFormField(
                          key: const Key('shop_name'),
                          controller: _name,
                          maxLength: 80,
                          textCapitalization: TextCapitalization.words,
                          decoration: InputDecoration(
                            labelText: context.say(
                              'Name of your shop',
                              'اسم متجرك',
                            ),
                            helperText: context.say(
                              'Your own name is fine too.',
                              'يمكنك استخدام اسمك أيضًا.',
                            ),
                          ),
                          validator: (v) => need(v, 2),
                        ),
                        const SizedBox(height: 12),
                        TextFormField(
                          key: const Key('shop_phone'),
                          controller: _phone,
                          keyboardType: TextInputType.phone,
                          textDirection: TextDirection.ltr,
                          decoration: InputDecoration(
                            labelText: context.say(
                              'Phone number',
                              'رقم الهاتف',
                            ),
                            hintText: '0791234567',
                          ),
                          validator:
                              (v) =>
                                  normalizePhone(v ?? '') == null
                                      ? context.say(
                                        'Enter a valid number, such as 0791234567',
                                        'أدخل رقمًا صحيحًا، مثل 0791234567',
                                      )
                                      : null,
                        ),
                        SwitchListTile(
                          contentPadding: EdgeInsets.zero,
                          value: _show,
                          onChanged: (v) => setState(() => _show = v),
                          title: Text(
                            context.say(
                              'Show my number to buyers',
                              'إظهار رقمي للمشترين',
                            ),
                          ),
                          subtitle: Text(
                            context.say(
                              'For calls and WhatsApp. When off, only the TouRathi team sees it.',
                              'للاتصال وواتساب. إن أوقفته فلن يراه إلا فريق تراثي.',
                            ),
                          ),
                        ),
                        const SizedBox(height: 8),
                        DropdownButtonFormField<String>(
                          key: const Key('shop_governorate'),
                          initialValue: _governorate,
                          isExpanded: true,
                          decoration: InputDecoration(
                            labelText: context.say('Governorate', 'المحافظة'),
                          ),
                          items: [
                            for (final a in jordanAreas)
                              DropdownMenuItem(
                                value: a.$1,
                                child: Text(areaName(a.$1, ar)),
                              ),
                          ],
                          onChanged: (v) => _governorate = v,
                          validator:
                              (v) =>
                                  v == null
                                      ? context.say('Choose one', 'اختر محافظة')
                                      : null,
                        ),
                        const SizedBox(height: 14),
                        TextFormField(
                          controller: _area,
                          maxLength: 80,
                          decoration: InputDecoration(
                            labelText: context.say(
                              'Neighbourhood or village (optional)',
                              'الحي أو القرية (اختياري)',
                            ),
                          ),
                        ),
                        const SizedBox(height: 10),
                        TextFormField(
                          key: const Key('shop_about'),
                          controller: _about,
                          maxLength: 600,
                          minLines: 3,
                          maxLines: 7,
                          decoration: InputDecoration(
                            labelText: context.say(
                              'What do you make or sell?',
                              'ماذا تصنع أو تبيع؟',
                            ),
                          ),
                          validator: (v) => need(v, 20),
                        ),
                        const SizedBox(height: 10),
                        TextFormField(
                          controller: _handover,
                          maxLength: 300,
                          minLines: 1,
                          maxLines: 4,
                          decoration: InputDecoration(
                            labelText: context.say(
                              'Pick-up and delivery (optional)',
                              'الاستلام والتوصيل (اختياري)',
                            ),
                            hintText: context.say(
                              'Pick-up in Madaba, or delivery in Amman for 3 JOD',
                              'استلام في مادبا، أو توصيل داخل عمّان مقابل ٣ دنانير',
                            ),
                          ),
                        ),
                        const SizedBox(height: 10),
                        if (_photo != null || widget.shop?.photoPath != null)
                          Padding(
                            padding: const EdgeInsets.only(bottom: 10),
                            child: ClipRRect(
                              borderRadius: BorderRadius.circular(18),
                              child: SizedBox(
                                height: 180,
                                width: double.infinity,
                                child:
                                    _photo != null
                                        ? Image.memory(
                                          _photo!.bytes,
                                          fit: BoxFit.cover,
                                        )
                                        : MarketPhoto(widget.shop!.photoPath),
                              ),
                            ),
                          ),
                        OutlinedButton.icon(
                          onPressed:
                              _busy
                                  ? null
                                  : () async {
                                    final photo = await choosePhoto(
                                      context,
                                      maxSide: 1400,
                                    );
                                    if (photo != null && mounted) {
                                      setState(() => _photo = photo);
                                    }
                                  },
                          icon: const Icon(Icons.add_a_photo_outlined),
                          label: Text(
                            _photo != null || widget.shop?.photoPath != null
                                ? context.say('Change photo', 'تغيير الصورة')
                                : context.say('Add a photo', 'أضف صورة'),
                          ),
                        ),
                        CheckboxListTile(
                          key: const Key('shop_rules'),
                          contentPadding: EdgeInsets.zero,
                          controlAffinity: ListTileControlAffinity.leading,
                          value: _rules,
                          onChanged: (v) => setState(() => _rules = v ?? false),
                          title: Text(
                            context.say(
                              'What I sell is legal and described honestly. Food is clean, its allergens are named, and I have any permits I need.',
                              'ما أبيعه قانوني وموصوف بصدق. والطعام نظيف ومسببات الحساسية فيه مذكورة، ولدي أي تصاريح مطلوبة.',
                            ),
                          ),
                        ),
                        const SizedBox(height: 12),
                        FilledButton(
                          key: const Key('shop_send'),
                          onPressed: _busy ? null : _save,
                          child: Text(
                            widget.shop == null ||
                                    widget.shop!.status == 'rejected'
                                ? context.say('Send for review', 'إرسال الطلب')
                                : context.say('Save', 'حفظ'),
                          ),
                        ),
                      ],
                    ),
                  ),
        ),
      ),
    );
  }
}
