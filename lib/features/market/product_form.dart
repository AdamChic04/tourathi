import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:provider/provider.dart';

import '../../core/providers/app_provider.dart';
import '../../core/words.dart';
import '../social/photo_source.dart';
import '../social/social_repository.dart';
import 'market_repository.dart';
import 'product_widgets.dart';

/// Adding or changing one thing for sale. Returns true when it was saved.
class ProductFormScreen extends StatefulWidget {
  const ProductFormScreen({super.key, this.product, this.foodOnly = false});
  final MarketRow? product;

  /// A home cook without a shop sells food only.
  final bool foodOnly;

  @override
  State<ProductFormScreen> createState() => _ProductFormScreenState();
}

class _ProductFormScreenState extends State<ProductFormScreen> {
  final _form = GlobalKey<FormState>();
  late final _title = _field('title');
  late final _about = _field('description');
  late final _allergens = _field('allergens');
  late final _price = _field('price_jod');
  late final _stock = _field('stock');
  late String? _category =
      widget.foodOnly ? 'food' : widget.product?['category'] as String?;
  late bool _published = widget.product?['published'] as bool? ?? true;
  PickedPhoto? _photo;
  bool _busy = false;

  TextEditingController _field(String name) =>
      TextEditingController(text: '${widget.product?[name] ?? ''}');

  @override
  void dispose() {
    for (final c in [_title, _about, _allergens, _price, _stock]) {
      c.dispose();
    }
    super.dispose();
  }

  Future<void> _save() async {
    if (_busy || !(_form.currentState?.validate() ?? false)) return;
    setState(() => _busy = true);
    try {
      await MarketRepository.instance.saveProduct(
        {
          'title': _title.text.trim(),
          'description': _about.text.trim(),
          'category': _category,
          'allergens': _category == 'food' ? _allergens.text.trim() : '',
          'price_jod': _number(_price.text),
          'stock': _number(_stock.text)!.toInt(),
          'published': _published,
        },
        before: widget.product,
        photo: _photo,
      );
      if (mounted) Navigator.of(context).pop(true);
    } catch (e) {
      if (mounted) {
        setState(() => _busy = false);
        marketFailure(context, e);
      }
    }
  }

  /// Also reads Arabic digits and a comma, as phones here often type them.
  static num? _number(String text) {
    const arabic = '٠١٢٣٤٥٦٧٨٩';
    final plain = text
        .trim()
        .split('')
        .map((c) => arabic.contains(c) ? '${arabic.indexOf(c)}' : c)
        .join()
        .replaceAll(RegExp('[,٫]'), '.');
    return num.tryParse(plain);
  }

  @override
  Widget build(BuildContext context) {
    context.watch<AppProvider>();
    final oldPhoto = widget.product?['photo_path'] as String? ?? '';
    return Scaffold(
      appBar: AppBar(
        title: Text(
          widget.product == null
              ? context.say('Add food or goods', 'إضافة طعام أو بضاعة')
              : context.say('Change this item', 'تعديل المنتج'),
        ),
      ),
      body: Center(
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 560),
          child: Form(
            key: _form,
            child: ListView(
              padding: const EdgeInsets.fromLTRB(20, 10, 20, 36),
              children: [
                if (_busy) const LinearProgressIndicator(),
                ClipRRect(
                  borderRadius: BorderRadius.circular(20),
                  child: SizedBox(
                    height: 210,
                    child:
                        _photo != null
                            ? Image.memory(_photo!.bytes, fit: BoxFit.cover)
                            : MarketPhoto(oldPhoto, food: _category == 'food'),
                  ),
                ),
                const SizedBox(height: 8),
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
                    _photo != null || oldPhoto.isNotEmpty
                        ? context.say('Change photo', 'تغيير الصورة')
                        : context.say('Add a photo', 'أضف صورة'),
                  ),
                ),
                const SizedBox(height: 16),
                DropdownButtonFormField<String>(
                  key: const Key('product_category'),
                  initialValue: _category,
                  isExpanded: true,
                  decoration: InputDecoration(
                    labelText: context.say('What is it?', 'ما نوعه؟'),
                  ),
                  items: [
                    for (final c
                        in widget.foodOnly
                            ? const ['food']
                            : MarketRepository.categories)
                      DropdownMenuItem(
                        value: c,
                        child: Text(categoryName(context, c)),
                      ),
                  ],
                  onChanged:
                      widget.foodOnly
                          ? null
                          : (v) => setState(() => _category = v),
                  validator:
                      (v) =>
                          v == null
                              ? context.say('Choose one', 'اختر واحدًا')
                              : null,
                ),
                const SizedBox(height: 14),
                TextFormField(
                  key: const Key('product_title'),
                  controller: _title,
                  maxLength: 120,
                  textCapitalization: TextCapitalization.sentences,
                  decoration: InputDecoration(
                    labelText: context.say('Name', 'الاسم'),
                  ),
                  validator:
                      (v) =>
                          (v ?? '').trim().length < 2
                              ? context.say('Required', 'مطلوب')
                              : null,
                ),
                const SizedBox(height: 10),
                TextFormField(
                  controller: _about,
                  maxLength: 2000,
                  minLines: 3,
                  maxLines: 7,
                  decoration: InputDecoration(
                    labelText: context.say('Description', 'الوصف'),
                    helperText: context.say(
                      'Size, what it is made of, how long an order takes.',
                      'الحجم، ومما صُنع، وكم يستغرق تجهيز الطلب.',
                    ),
                    helperMaxLines: 2,
                  ),
                ),
                if (_category == 'food') ...[
                  const SizedBox(height: 10),
                  TextFormField(
                    key: const Key('product_allergens'),
                    controller: _allergens,
                    maxLength: 500,
                    minLines: 1,
                    maxLines: 3,
                    decoration: InputDecoration(
                      labelText: context.say(
                        'Ingredients and allergens',
                        'المكونات ومسببات الحساسية',
                      ),
                      helperText: context.say(
                        'Always name nuts, sesame, wheat, milk, eggs and fish.',
                        'اذكر دائمًا المكسرات والسمسم والقمح والحليب والبيض والسمك.',
                      ),
                      helperMaxLines: 2,
                    ),
                    validator:
                        (v) =>
                            _category == 'food' && (v ?? '').trim().length < 2
                                ? context.say(
                                  'Buyers need this to eat safely',
                                  'يحتاج المشترون هذا ليأكلوا بأمان',
                                )
                                : null,
                  ),
                ],
                const SizedBox(height: 10),
                Row(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Expanded(
                      child: TextFormField(
                        key: const Key('product_price'),
                        controller: _price,
                        keyboardType: const TextInputType.numberWithOptions(
                          decimal: true,
                        ),
                        inputFormatters: [LengthLimitingTextInputFormatter(9)],
                        decoration: InputDecoration(
                          labelText: context.say('Price (JOD)', 'السعر (د.أ)'),
                        ),
                        validator: (v) {
                          final n = _number(v ?? '');
                          return n == null || n <= 0 || n > 99999
                              ? context.say('Invalid price', 'سعر غير صالح')
                              : null;
                        },
                      ),
                    ),
                    const SizedBox(width: 14),
                    Expanded(
                      child: TextFormField(
                        key: const Key('product_stock'),
                        controller: _stock,
                        keyboardType: TextInputType.number,
                        inputFormatters: [LengthLimitingTextInputFormatter(6)],
                        decoration: InputDecoration(
                          labelText: context.say('How many?', 'كم قطعة؟'),
                        ),
                        validator: (v) {
                          final n = _number(v ?? '');
                          return n == null || n is! int || n < 0 || n > 100000
                              ? context.say('Invalid number', 'عدد غير صالح')
                              : null;
                        },
                      ),
                    ),
                  ],
                ),
                const SizedBox(height: 8),
                SwitchListTile(
                  contentPadding: EdgeInsets.zero,
                  value: _published,
                  onChanged: (v) => setState(() => _published = v),
                  title: Text(context.say('Show to buyers', 'إظهاره للمشترين')),
                ),
                const SizedBox(height: 10),
                FilledButton(
                  key: const Key('product_save'),
                  onPressed: _busy ? null : _save,
                  child: Text(context.say('Save', 'حفظ')),
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}
