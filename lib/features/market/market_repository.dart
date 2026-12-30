import 'package:flutter/material.dart';
import 'package:supabase_flutter/supabase_flutter.dart';

import '../../core/auth/sign_in_gate.dart';
import '../../core/words.dart';
import '../social/social_repository.dart';
import '../social/social_widgets.dart';

typedef MarketRow = Map<String, dynamic>;

/// A person or family that sells goods or home-made food.
class Shop {
  const Shop({
    required this.userId,
    required this.name,
    required this.governorate,
    required this.about,
    required this.status,
    this.area = '',
    this.handover = '',
    this.phone,
    this.photoPath,
  });
  final String userId, name, governorate, area, about, handover, status;

  /// Only when the seller chose to show it, and only to signed-in buyers.
  final String? phone, photoPath;

  factory Shop.fromJson(MarketRow j) => Shop(
    userId: j['user_id'] as String,
    name: j['shop_name'] as String? ?? '',
    governorate: j['governorate'] as String? ?? '',
    area: j['area'] as String? ?? '',
    about: j['about'] as String? ?? '',
    handover: j['handover'] as String? ?? '',
    phone: j['public_phone'] as String?,
    photoPath: j['photo_path'] as String?,
    status: j['status'] as String? ?? 'pending',
  );
}

class MarketRepository {
  MarketRepository._();
  static final instance = MarketRepository._();
  static const bucket = 'market-photos';
  static const categories = ['food', 'crafts', 'souvenirs', 'clothing', 'other'];

  SupabaseClient get _db => Supabase.instance.client;
  String get _me => _db.auth.currentUser!.id;

  // -------------------------------------------------------------- shops
  Future<Shop?> shopOf(String userId) async {
    const open =
        'user_id,shop_name,governorate,area,about,handover,photo_path,status';
    final row =
        await _db
            .from('shops')
            // Without an account the phone may not even be asked for.
            .select(SignInGate.signedIn ? '$open,public_phone' : open)
            .eq('user_id', userId)
            .maybeSingle();
    return row == null ? null : Shop.fromJson(row);
  }

  Future<List<Shop>> shopsToReview() async => [
    for (final r in await _db
        .from('shops')
        .select()
        .inFilter('status', ['pending', 'approved', 'paused'])
        .order('created_at', ascending: false))
      Shop.fromJson(r),
  ];

  Future<void> setShopStatus(String userId, String status) =>
      _db
          .from('shops')
          .update({'status': status})
          .eq('user_id', userId)
          .select('user_id')
          .single();

  Future<void> saveShop({
    required Shop? before,
    required MarketRow data,
    required String phone,
    PickedPhoto? photo,
  }) async {
    await SocialRepository.instance.setPhone(phone);
    if (before == null) {
      await _db.from('shops').insert({...data, 'user_id': _me});
    } else {
      await _db
          .from('shops')
          .update({
            ...data,
            // A shop that was refused may correct the form and ask again.
            if (before.status == 'rejected') 'status': 'pending',
          })
          .eq('user_id', _me)
          .select('user_id')
          .single();
    }
    if (photo != null) {
      final path = await _upload(photo, 'shop');
      await _db
          .from('shops')
          .update({'photo_path': path})
          .eq('user_id', _me)
          .select('user_id')
          .single();
      await _forget(before?.photoPath);
    }
  }

  // -------------------------------------------------------------- goods
  Future<List<MarketRow>> onSale({String? seller}) {
    var query = _db.from('marketplace_products').select().eq('published', true);
    if (seller != null) query = query.eq('organizer_id', seller);
    return query.order('created_at', ascending: false).limit(500);
  }

  Future<List<MarketRow>> mine() => _db
      .from('marketplace_products')
      .select()
      .eq('organizer_id', _me)
      .order('created_at', ascending: false);

  Future<void> saveProduct(
    MarketRow data, {
    MarketRow? before,
    PickedPhoto? photo,
  }) async {
    final path = photo == null ? null : await _upload(photo, 'item');
    final row = {...data, if (path != null) 'photo_path': path};
    try {
      if (before == null) {
        await _db.from('marketplace_products').insert(row);
      } else {
        await updateProduct(before, row);
      }
    } catch (_) {
      await _forget(path);
      rethrow;
    }
    if (path != null) await _forget(before?['photo_path'] as String?);
  }

  Future<void> updateProduct(MarketRow product, MarketRow change) =>
      _db
          .from('marketplace_products')
          .update(change)
          .eq('id', product['id'] as Object)
          .select('id')
          .single();

  Future<void> deleteProduct(MarketRow product) async {
    await _db
        .from('marketplace_products')
        .delete()
        .eq('id', product['id'] as Object)
        .select('id')
        .single();
    await _forget(product['photo_path'] as String?);
  }

  // ------------------------------------------------------------- orders
  Future<List<MarketRow>> orders({required bool selling}) => _db
      .from('marketplace_orders')
      .select()
      .eq(selling ? 'organizer_id' : 'buyer_id', _me)
      .order('created_at', ascending: false);

  Future<void> order(MarketRow product, int quantity, String note) =>
      _db.from('marketplace_orders').insert({
        'product_id': product['id'],
        'quantity': quantity,
        if (note.isNotEmpty) 'note': note,
      });

  Future<void> setOrder(MarketRow order, String status) =>
      _db
          .from('marketplace_orders')
          .update({'status': status})
          .eq('id', order['id'] as Object)
          .select('id')
          .single();

  /// Guests who asked for a seat at one of my home meals.
  Future<int> mealRequests() async =>
      (await _db
              .from('food_meal_bookings')
              .select('id')
              .eq('organizer_id', _me)
              .eq('status', 'pending'))
          .length;

  // ------------------------------------------------------------- photos
  Future<String> _upload(PickedPhoto photo, String kind) async {
    final path =
        '$_me/$kind-${DateTime.now().microsecondsSinceEpoch}.${photo.mime.split('/').last}';
    await _db.storage
        .from(bucket)
        .uploadBinary(
          path,
          photo.bytes,
          fileOptions: FileOptions(contentType: photo.mime),
        );
    return path;
  }

  Future<void> _forget(String? path) async {
    if (path == null || path.isEmpty) return;
    try {
      await _db.storage.from(bucket).remove([path]);
    } catch (_) {
      // An old photo that stays is not worth an error message.
    }
  }
}

String categoryName(BuildContext context, Object? category) =>
    switch (category) {
      'food' => context.say('Home-made food', 'طعام بيتي'),
      'crafts' => context.say('Crafts', 'حِرف يدوية'),
      'souvenirs' => context.say('Souvenirs', 'تذكارات'),
      'clothing' => context.say('Clothing', 'ملابس'),
      _ => context.say('Other', 'أخرى'),
    };

String orderStatusName(BuildContext context, Object? status) =>
    switch (status) {
      'accepted' => context.say('Accepted', 'مقبول'),
      'rejected' => context.say('Declined', 'مرفوض'),
      'cancelled' => context.say('Cancelled', 'ملغى'),
      'fulfilled' => context.say('Handed over', 'تم التسليم'),
      _ => context.say('Waiting for an answer', 'بانتظار الرد'),
    };

String jod(num price) =>
    '${price == price.roundToDouble() ? price.toInt() : price.toStringAsFixed(2)} JOD';

void marketFailure(BuildContext context, Object error) {
  if (error is PostgrestException) {
    if (error.code == '23503') {
      showNotice(
        context,
        'Someone has ordered this, so it cannot be deleted. Hide it instead.',
        'طلب أحدهم هذا المنتج، لذلك لا يمكن حذفه. أخفه بدلًا من ذلك.',
      );
      return;
    }
    if (error.message.contains('stock')) {
      showNotice(
        context,
        'There are not enough left.',
        'الكمية المتبقية لا تكفي.',
      );
      return;
    }
  }
  socialFailure(context, error);
}
