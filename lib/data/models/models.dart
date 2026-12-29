import '../../core/i18n/translate.dart';
import '../media/place_photo_credits.dart';

/// Minimal destination model for the first two TouRathi screens.
/// Replace the sample data with the supplied dataset after it is reviewed.
class Place {
  const Place({
    required this.id,
    required this.name,
    required this.nameAr,
    required this.description,
    required this.descriptionAr,
    required this.location,
    required this.locationAr,
    required this.rating,
    this.imageUrl = '',
    this.distance,
    this.price,
    this.category = 'heritage',
    this.isFavorite = false,
    this.historicalStory,
    this.historicalStoryAr,
    this.visitingHours,
    this.entryFee,
    this.reviewCount = 0,
    this.discoveryTier = 'unknown',
    this.sourceUrl,
    this.sourceData = const <String, dynamic>{},
    this.latitude,
    this.longitude,
  });

  factory Place.fromOpenStreetMapRecord(Map<String, dynamic> record) {
    final nameEn =
        _nonEmpty(record['name_en']) ??
        _nonEmpty(record['name_native']) ??
        _nonEmpty(record['name_ar']) ??
        'Unnamed place';
    final nameAr =
        _nonEmpty(record['name_ar']) ??
        _nonEmpty(record['name_native']) ??
        nameEn;
    final governorate = _normalizeGovernorate(
      _nonEmpty(record['governorate']) ?? 'Jordan',
    );
    final tags =
        record['source_tags'] is Map
            ? Map<String, dynamic>.from(record['source_tags'] as Map)
            : const <String, dynamic>{};
    final categories =
        (record['categories'] as List<dynamic>? ?? const [])
            .whereType<String>()
            .toSet();
    final category = switch (record['tourism_category']) {
      'heritage' when categories.contains('religious') => 'religious',
      'heritage'
          when categories.contains('museums') ||
              categories.contains('tourism:museum') =>
        'museums',
      'heritage' => 'heritage',
      'tourist_natural' => 'hiking',
      'food_drink' => 'food',
      'activities_events' => 'adventure',
      _ => _tourathiCategory(
        _nonEmpty(record['record_type']) ?? '',
        categories,
        tags,
      ),
    };
    final coords =
        record['coordinates'] is Map
            ? Map<String, dynamic>.from(record['coordinates'] as Map)
            : const <String, dynamic>{};
    final description = record['description'];
    final descriptionEn =
        _nonEmpty(description) ??
        (description is Map ? _nonEmpty(description['en']) : null) ??
        'A description is not available in the mapped source data.';
    final descriptionAr =
        _nonEmpty(record['description_ar']) ??
        (description is Map ? _nonEmpty(description['ar']) : null) ??
        'لا يتوفر وصف في بيانات المصدر الحالية.';

    return Place(
      id: _nonEmpty(record['id']) ?? 'osm-unknown',
      name: nameEn,
      nameAr: nameAr,
      description: descriptionEn,
      descriptionAr: descriptionAr,
      location:
          '$governorate Governorate, ${_nonEmpty(record['locality']) == null ? '' : '${record['locality']}, '}Jordan',
      locationAr: 'محافظة ${_governorateArabic(governorate)}، الأردن',
      rating: 0,
      imageUrl: normalizeLocalImageAsset(
        _nonEmpty(record['image_asset']) ?? '',
      ),
      category: category,
      discoveryTier: _nonEmpty(record['curated_discovery_tier']) ?? 'unknown',
      sourceUrl: _nonEmpty(record['source_url']),
      sourceData: Map<String, dynamic>.unmodifiable(record),
      latitude: _number(coords['latitude']),
      longitude: _number(coords['longitude']),
    );
  }

  static String _tourathiCategory(
    String recordType,
    Set<String> categories,
    Map<String, dynamic> tags,
  ) {
    if (recordType == 'restaurant' || recordType == 'experience') return 'food';
    if (categories.any(
      (value) => value.startsWith('amenity:place_of_worship'),
    )) {
      return 'religious';
    }
    if (categories.any(
      (value) => value == 'tourism:museum' || value == 'amenity:museum',
    )) {
      return 'museums';
    }
    if (categories.any(
      (value) => value.startsWith('historic:') || value == 'tourism:attraction',
    )) {
      return 'heritage';
    }
    if (categories.any(
      (value) =>
          value.startsWith('natural:') ||
          value == 'leisure:park' ||
          value == 'leisure:nature_reserve' ||
          value == 'leisure:garden',
    )) {
      return 'hiking';
    }
    if (categories.any(
      (value) =>
          value == 'tourism:camp_site' ||
          value == 'tourism:caravan_site' ||
          value == 'leisure:beach_resort' ||
          value == 'leisure:swimming_pool' ||
          value == 'leisure:water_park',
    )) {
      return 'adventure';
    }
    if (tags['amenity'] == 'marketplace') return 'food';
    return 'other';
  }

  static String _normalizeGovernorate(String value) => switch (value) {
    "Ma'an" => 'Ma’an',
    'Tafilah' => 'Tafileh',
    _ => value,
  };

  /// Localizes a stored region such as `Amman Governorate` for display.
  static String regionLabel(String region, bool isArabic) {
    const suffix = ' Governorate';
    if (!isArabic) {
      return AppWords.language.builtIn
          ? region
          : tr(region.split(suffix).first);
    }
    if (!region.endsWith(suffix)) return _governorateArabic(region);
    final name = region.substring(0, region.length - suffix.length);
    return 'محافظة ${_governorateArabic(name)}';
  }

  static String _governorateArabic(String value) => switch (value) {
    'Jordan' => 'الأردن',
    'Amman' => 'عمّان',
    'Balqa' => 'البلقاء',
    'Zarqa' => 'الزرقاء',
    'Irbid' => 'إربد',
    'Jerash' => 'جرش',
    'Ajloun' => 'عجلون',
    'Mafraq' => 'المفرق',
    'Madaba' => 'مادبا',
    'Karak' => 'الكرك',
    'Tafileh' => 'الطفيلة',
    'Ma’an' => 'معان',
    'Aqaba' => 'العقبة',
    _ => value,
  };

  static String normalizeLocalImageAsset(String value) =>
      value.replaceFirst(RegExp(r'\.(jpe?g)$', caseSensitive: false), '.webp');

  static String? _nonEmpty(dynamic value) =>
      value is String && value.trim().isNotEmpty ? value.trim() : null;

  static double? _number(dynamic value) =>
      value is num ? value.toDouble() : null;

  final String id;
  final String name;
  final String nameAr;
  final String description;
  final String descriptionAr;
  final String location;
  final String locationAr;

  /// Demo value, not a live visitor rating.
  final double rating;
  final String imageUrl;
  final String? distance;
  final String? price;
  final String category;
  final bool isFavorite;
  final String? historicalStory;
  final String? historicalStoryAr;
  final String? visitingHours;
  final String? entryFee;
  final int reviewCount;
  final String discoveryTier;
  final String? sourceUrl;

  /// Original dataset row, retained so fields not surfaced by the current UI
  /// remain available to future integrations without data loss.
  final Map<String, dynamic> sourceData;
  final double? latitude;
  final double? longitude;

  /// True only when the bundled picture is a generated illustration.
  bool get hasIllustrativeImage =>
      sourceData['image_kind'] == 'ai_generated_illustrative' ||
      imageUrl.endsWith('-ai.webp');

  /// Says what the picture shows when it is not a photo of this place.
  String? photoLabel(bool arabic) =>
      hasIllustrativeImage
          ? (arabic ? 'صورة بالذكاء الاصطناعي' : tr('AI-made picture'))
          : PlacePhotoCredits.forId(id)?.label(arabic);

  /// The directory has both sourced Arabic names and records without one.
  /// Keep the source name as the fallback rather than inventing a translation.
  bool get hasVerifiedArabicName =>
      (sourceData['name_ar'] as String?)?.trim().isNotEmpty == true &&
      sourceData['name_ar_status'] != 'provisional_arabic_display_label';

  bool get hasArabicDisplayName =>
      (sourceData['name_ar'] as String?)?.trim().isNotEmpty ?? false;

  bool get hasSourcedCoordinates => latitude != null && longitude != null;
}
