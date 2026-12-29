import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:supabase_flutter/supabase_flutter.dart';
import '../../core/i18n/translate.dart';
import '../../core/providers/app_provider.dart';
import '../../core/widgets/app_back_leading.dart';
import '../../core/widgets/example_preview.dart';
import '../../core/auth/sign_in_gate.dart';
import 'creative_workshop_directory.dart';

class MarketplaceWorkspace extends StatefulWidget {
  const MarketplaceWorkspace({super.key, this.manage = false});
  final bool manage;
  @override
  State<MarketplaceWorkspace> createState() => _MarketplaceWorkspaceState();
}

class _MarketplaceWorkspaceState extends State<MarketplaceWorkspace> {
  final db = Supabase.instance.client;
  List<Map<String, dynamic>> products = [], orders = [];
  bool loading = true, busy = false;
  String? error;
  int tab = 0;
  String t(String en, String ar) =>
      context.read<AppProvider>().isArabic ? ar : tr(en);
  @override
  void initState() {
    super.initState();
    load();
  }

  Future<void> load() async {
    if (mounted)
      setState(() {
        loading = true;
        error = null;
      });
    try {
      final user = db.auth.currentUser;
      if (user == null && widget.manage) throw StateError('Sign in required');
      final uid = user?.id;
      final p =
          widget.manage
              ? await db
                  .from('marketplace_products')
                  .select()
                  .eq('organizer_id', uid!)
                  .order('created_at', ascending: false)
              : await db
                  .from('marketplace_products')
                  .select()
                  .eq('published', true)
                  .order('title');
      final o =
          uid == null
              ? <Map<String, dynamic>>[]
              : await db
                  .from('marketplace_orders')
                  .select()
                  .eq(widget.manage ? 'organizer_id' : 'buyer_id', uid)
                  .order('created_at', ascending: false);
      if (mounted)
        setState(() {
          products = p;
          orders = o;
        });
    } catch (_) {
      if (mounted)
        setState(
          () => error = t('Unable to load marketplace', 'تعذر تحميل السوق'),
        );
    } finally {
      if (mounted) setState(() => loading = false);
    }
  }

  Future<void> write(Future<void> Function() fn) async {
    if (busy) return;
    setState(() => busy = true);
    try {
      await fn();
      await load();
    } catch (e) {
      if (mounted)
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text(
              e is PostgrestException
                  ? e.message
                  : t('Unable to save', 'تعذر الحفظ'),
            ),
          ),
        );
    } finally {
      if (mounted) setState(() => busy = false);
    }
  }

  Future<void> edit([Map<String, dynamic>? p]) async {
    final data = await showDialog<Map<String, dynamic>>(
      context: context,
      builder:
          (_) => _ProductEditor(
            product: p,
            arabic: context.read<AppProvider>().isArabic,
          ),
    );
    if (data == null || !mounted) return;
    await write(() async {
      if (p == null) {
        await db.from('marketplace_products').insert(data);
      } else {
        await db
            .from('marketplace_products')
            .update(data)
            .eq('id', p['id'])
            .select()
            .single();
      }
    });
  }

  Future<void> request(Map<String, dynamic> p) async {
    if (!await SignInGate.require(
          context,
          en: 'Create an account to order from local makers',
          ar: 'أنشئ حسابًا للطلب من الصنّاع المحليين',
        ) ||
        !mounted) {
      return;
    }
    final quantity = await showDialog<int>(
      context: context,
      builder:
          (_) => _QuantityDialog(
            product: p,
            arabic: context.read<AppProvider>().isArabic,
          ),
    );
    if (quantity == null || !mounted) return;
    await write(() async {
      await db.from('marketplace_orders').insert({
        'product_id': p['id'],
        'quantity': quantity,
      });
    });
  }

  Future<void> change(Map<String, dynamic> o, String status) async {
    final ok = await showDialog<bool>(
      context: context,
      builder:
          (c) => AlertDialog(
            title: Text(t('Update order?', 'تحديث الطلب؟')),
            content: Text(status),
            actions: [
              TextButton(
                onPressed: () => Navigator.pop(c, false),
                child: Text(t('Back', 'رجوع')),
              ),
              FilledButton(
                onPressed: () => Navigator.pop(c, true),
                child: Text(t('Confirm', 'تأكيد')),
              ),
            ],
          ),
    );
    if (ok == true && mounted)
      await write(() async {
        await db
            .from('marketplace_orders')
            .update({'status': status})
            .eq('id', o['id'])
            .select()
            .single();
      });
  }

  @override
  Widget build(BuildContext context) {
    context.watch<AppProvider>();
    final total = orders
        .where((o) => o['status'] == 'fulfilled')
        .fold<double>(
          0,
          (s, o) =>
              s +
              (o['unit_price_jod'] as num).toDouble() *
                  (o['quantity'] as num).toDouble(),
        );
    return Scaffold(
      appBar: AppBar(
        leading: widget.manage ? null : appBackLeading(context),
        title: Text(
          widget.manage
              ? t('Marketplace seller', 'بائع السوق')
              : t('Jordan marketplace', 'سوق الأردن'),
        ),
        actions: [
          if (!widget.manage)
            IconButton(
              tooltip: t('Creative workshops', 'ورش إبداعية'),
              icon: const Icon(Icons.palette_outlined),
              onPressed:
                  () => Navigator.of(context).push(
                    MaterialPageRoute<void>(
                      builder:
                          (_) => CreativeWorkshopDirectory(
                            arabic: context.read<AppProvider>().isArabic,
                          ),
                    ),
                  ),
            ),
          IconButton(
            onPressed: loading ? null : load,
            icon: const Icon(Icons.refresh),
          ),
        ],
      ),
      floatingActionButton:
          widget.manage && tab == 0
              ? FloatingActionButton.extended(
                onPressed: busy ? null : () => edit(),
                icon: const Icon(Icons.add),
                label: Text(t('Product', 'منتج')),
              )
              : null,
      body:
          loading
              ? const Center(child: CircularProgressIndicator())
              : error != null
              ? Center(child: TextButton(onPressed: load, child: Text(error!)))
              : RefreshIndicator(
                onRefresh: load,
                child: ListView(
                  padding: const EdgeInsets.all(16),
                  children: [
                    if (busy) const LinearProgressIndicator(),
                    if (widget.manage)
                      Card(
                        child: Padding(
                          padding: const EdgeInsets.all(16),
                          child: Column(
                            crossAxisAlignment: CrossAxisAlignment.start,
                            children: [
                              Text(
                                t('Store overview', 'ملخص المتجر'),
                                style: Theme.of(context).textTheme.titleLarge,
                              ),
                              Text(
                                "${products.length} ${t('products', 'منتجات')} · ${orders.where((o) => o['status'] == 'pending').length} ${t('pending requests', 'طلبات معلقة')}",
                              ),
                              Text(
                                "${t('Fulfilled order value (not payments received)', 'قيمة الطلبات المكتملة (ليست مدفوعات)')}: ${total.toStringAsFixed(2)} JOD",
                              ),
                            ],
                          ),
                        ),
                      ),
                    if (tab == 0) ...[
                      if (products.isEmpty && widget.manage)
                        Padding(
                          padding: const EdgeInsets.all(20),
                          child: Text(
                            t('No products yet', 'لا توجد منتجات بعد'),
                          ),
                        ),
                      if (products.isEmpty && !widget.manage) ...[
                        Padding(
                          padding: const EdgeInsets.symmetric(vertical: 14),
                          child: Text(
                            t(
                              'No products are on sale yet.',
                              'لا توجد منتجات معروضة للبيع بعد.',
                            ),
                          ),
                        ),
                        ExamplePreview(
                          arabic: context.read<AppProvider>().isArabic,
                          message: t(
                            'What local makers can sell here',
                            'ما الذي يمكن للصُنّاع المحليين بيعه هنا',
                          ),
                          items: const [
                            ExampleItem(
                              photo:
                                  'assets/images/places/madaba-mosaic-workshops.webp',
                              credit: 'Adamina · CC BY 2.0',
                              title: 'Handmade mosaics',
                              titleAr: 'فسيفساء يدوية',
                              detail: 'A Madaba craft tradition',
                              detailAr: 'حرفة تقليدية في مادبا',
                            ),
                            ExampleItem(
                              photo:
                                  'assets/images/places/example-weaving.webp',
                              credit: 'Ldud · CC BY-SA 3.0',
                              title: 'Handwoven rugs',
                              titleAr: 'سجاد منسوج يدويًا',
                              detail: 'Bani Hamida weaving',
                              detailAr: 'نسيج بني حميدة',
                            ),
                            ExampleItem(
                              photo:
                                  'assets/images/places/example-embroidery.webp',
                              credit: 'RubyGoes · CC BY 4.0',
                              title: 'Embroidery',
                              titleAr: 'تطريز',
                              detail: 'Traditional Jordanian dress',
                              detailAr: 'من الثوب الأردني التقليدي',
                            ),
                          ],
                        ),
                      ],
                      for (final p in products)
                        Card(
                          child: Padding(
                            padding: const EdgeInsets.all(14),
                            child: Column(
                              crossAxisAlignment: CrossAxisAlignment.start,
                              children: [
                                Text(
                                  p['title'].toString(),
                                  style: Theme.of(context).textTheme.titleLarge,
                                ),
                                Text(
                                  "${p['category']} · ${p['price_jod']} JOD",
                                ),
                                Text(p['description'].toString()),
                                Text("${t('Stock', 'المخزون')}: ${p['stock']}"),
                                if (widget.manage)
                                  Text(
                                    p['published'] == true
                                        ? t('Published', 'منشور')
                                        : t('Draft', 'مسودة'),
                                  ),
                                if (widget.manage)
                                  Wrap(
                                    spacing: 8,
                                    children: [
                                      TextButton(
                                        onPressed: busy ? null : () => edit(p),
                                        child: Text(t('Edit', 'تعديل')),
                                      ),
                                      TextButton(
                                        onPressed:
                                            busy
                                                ? null
                                                : () => write(() async {
                                                  await db
                                                      .from(
                                                        'marketplace_products',
                                                      )
                                                      .update({
                                                        'published':
                                                            p['published'] !=
                                                            true,
                                                      })
                                                      .eq('id', p['id'])
                                                      .select()
                                                      .single();
                                                }),
                                        child: Text(
                                          p['published'] == true
                                              ? t('Unpublish', 'إلغاء النشر')
                                              : t('Publish', 'نشر'),
                                        ),
                                      ),
                                    ],
                                  )
                                else
                                  FilledButton(
                                    onPressed:
                                        busy || (p['stock'] as num) <= 0
                                            ? null
                                            : () => request(p),
                                    child: Text(t('Request order', 'طلب شراء')),
                                  ),
                              ],
                            ),
                          ),
                        ),
                      const SizedBox(height: 90),
                    ] else ...[
                      if (orders.isEmpty)
                        Padding(
                          padding: const EdgeInsets.all(20),
                          child: Text(t('No orders yet', 'لا توجد طلبات بعد')),
                        ),
                      for (final o in orders)
                        Card(
                          child: Padding(
                            padding: const EdgeInsets.all(14),
                            child: Column(
                              crossAxisAlignment: CrossAxisAlignment.start,
                              children: [
                                Text(
                                  o['product_name'].toString(),
                                  style:
                                      Theme.of(context).textTheme.titleMedium,
                                ),
                                Text(
                                  "${o['quantity']} × ${o['unit_price_jod']} JOD · ${o['status']}",
                                ),
                                Text(
                                  "${t('Order reference', 'رقم الطلب')}: ${o['id']}",
                                ),
                                Wrap(
                                  spacing: 8,
                                  children: [
                                    if (widget.manage &&
                                        o['status'] == 'pending') ...[
                                      FilledButton(
                                        onPressed:
                                            busy
                                                ? null
                                                : () => change(o, 'accepted'),
                                        child: Text(t('Accept', 'قبول')),
                                      ),
                                      TextButton(
                                        onPressed:
                                            busy
                                                ? null
                                                : () => change(o, 'rejected'),
                                        child: Text(t('Reject', 'رفض')),
                                      ),
                                    ],
                                    if (widget.manage &&
                                        o['status'] == 'accepted')
                                      FilledButton(
                                        onPressed:
                                            busy
                                                ? null
                                                : () => change(o, 'fulfilled'),
                                        child: Text(
                                          t('Mark fulfilled', 'تم التسليم'),
                                        ),
                                      ),
                                    if (!widget.manage &&
                                        o['status'] == 'pending')
                                      TextButton(
                                        onPressed:
                                            busy
                                                ? null
                                                : () => change(o, 'cancelled'),
                                        child: Text(t('Cancel', 'إلغاء')),
                                      ),
                                  ],
                                ),
                              ],
                            ),
                          ),
                        ),
                    ],
                  ],
                ),
              ),
      bottomNavigationBar: NavigationBar(
        selectedIndex: tab,
        onDestinationSelected: (i) => setState(() => tab = i),
        destinations: [
          NavigationDestination(
            icon: const Icon(Icons.storefront),
            label: t('Products', 'المنتجات'),
          ),
          NavigationDestination(
            icon: const Icon(Icons.receipt_long),
            label: t('Orders', 'الطلبات'),
          ),
        ],
      ),
    );
  }
}

class _ProductEditor extends StatefulWidget {
  const _ProductEditor({required this.product, required this.arabic});
  final Map<String, dynamic>? product;
  final bool arabic;
  @override
  State<_ProductEditor> createState() => _ProductEditorState();
}

class _ProductEditorState extends State<_ProductEditor> {
  final form = GlobalKey<FormState>();
  late TextEditingController title, desc, price, stock;
  late String category;
  String t(String en, String ar) => widget.arabic ? ar : tr(en);
  @override
  void initState() {
    super.initState();
    final p = widget.product;
    title = TextEditingController(text: p?['title']?.toString() ?? '');
    desc = TextEditingController(text: p?['description']?.toString() ?? '');
    price = TextEditingController(text: p?['price_jod']?.toString() ?? '0');
    stock = TextEditingController(text: p?['stock']?.toString() ?? '0');
    category = p?['category']?.toString() ?? 'crafts';
  }

  @override
  void dispose() {
    for (final c in [title, desc, price, stock]) {
      c.dispose();
    }
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => AlertDialog(
    title: Text(t('Product details', 'تفاصيل المنتج')),
    content: Form(
      key: form,
      child: SingleChildScrollView(
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            TextFormField(
              controller: title,
              maxLength: 120,
              decoration: InputDecoration(labelText: t('Name', 'الاسم')),
              validator:
                  (v) =>
                      (v ?? '').trim().length < 2
                          ? t('Required', 'مطلوب')
                          : null,
            ),
            TextFormField(
              controller: desc,
              maxLength: 2000,
              maxLines: 3,
              decoration: InputDecoration(labelText: t('Description', 'الوصف')),
            ),
            DropdownButtonFormField<String>(
              value: category,
              items: [
                for (final c in [
                  'crafts',
                  'food',
                  'souvenirs',
                  'clothing',
                  'other',
                ])
                  DropdownMenuItem(value: c, child: Text(c)),
              ],
              onChanged: (v) => setState(() => category = v ?? 'other'),
            ),
            TextFormField(
              controller: price,
              keyboardType: const TextInputType.numberWithOptions(
                decimal: true,
              ),
              decoration: InputDecoration(
                labelText: t('Price (JOD)', 'السعر (د.أ)'),
              ),
              validator: (v) {
                final n = double.tryParse(v ?? '');
                return n == null || !n.isFinite || n < 0 || n > 99999999
                    ? t('Invalid price', 'سعر غير صالح')
                    : null;
              },
            ),
            TextFormField(
              controller: stock,
              keyboardType: TextInputType.number,
              decoration: InputDecoration(labelText: t('Stock', 'المخزون')),
              validator: (v) {
                final n = int.tryParse(v ?? '');
                return n == null || n < 0 || n > 100000
                    ? t('Invalid stock', 'مخزون غير صالح')
                    : null;
              },
            ),
          ],
        ),
      ),
    ),
    actions: [
      TextButton(
        onPressed: () => Navigator.pop(context),
        child: Text(t('Cancel', 'إلغاء')),
      ),
      FilledButton(
        onPressed: () {
          if (form.currentState!.validate())
            Navigator.pop(context, {
              'title': title.text.trim(),
              'description': desc.text.trim(),
              'category': category,
              'price_jod': double.parse(price.text),
              'stock': int.parse(stock.text),
            });
        },
        child: Text(t('Save', 'حفظ')),
      ),
    ],
  );
}

class _QuantityDialog extends StatefulWidget {
  const _QuantityDialog({required this.product, required this.arabic});
  final Map<String, dynamic> product;
  final bool arabic;
  @override
  State<_QuantityDialog> createState() => _QuantityDialogState();
}

class _QuantityDialogState extends State<_QuantityDialog> {
  int qty = 1;
  @override
  Widget build(BuildContext context) {
    final max = (widget.product['stock'] as num).toInt().clamp(1, 100);
    return AlertDialog(
      title: Text(widget.product['title'].toString()),
      content: Column(
        mainAxisSize: MainAxisSize.min,
        children: [
          Row(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              IconButton(
                onPressed: qty > 1 ? () => setState(() => qty--) : null,
                icon: const Icon(Icons.remove),
              ),
              Text('$qty'),
              IconButton(
                onPressed: qty < max ? () => setState(() => qty++) : null,
                icon: const Icon(Icons.add),
              ),
            ],
          ),
          Text(
            "${(qty * (widget.product['price_jod'] as num)).toStringAsFixed(2)} JOD",
          ),
          Text(
            widget.arabic
                ? 'طلب شراء فقط، لا يتم تحصيل أي دفعة.'
                : tr('Order request only. No payment is collected.'),
          ),
        ],
      ),
      actions: [
        TextButton(
          onPressed: () => Navigator.pop(context),
          child: Text(widget.arabic ? 'إلغاء' : tr('Cancel')),
        ),
        FilledButton(
          onPressed: () => Navigator.pop(context, qty),
          child: Text(widget.arabic ? 'طلب' : tr('Request')),
        ),
      ],
    );
  }
}
