import '../../core/i18n/translate.dart';
import '../models/models.dart';

/// Food and tourist culture records from the mapped directory. Mapped tags classify
/// records for browsing but do not verify that a venue is open or bookable.
enum FoodExperienceKind { markets, neighborhoods, villages, workshops, farms }

class JordanianDish {
  const JordanianDish({
    required this.name,
    required this.nameAr,
    required this.description,
    required this.descriptionAr,
    required this.symbol,
  });

  final String name;
  final String nameAr;
  final String description;
  final String descriptionAr;
  final String symbol;
}

class FoodDiscoveryCatalog {
  FoodDiscoveryCatalog._();

  static const dishes = <JordanianDish>[
    JordanianDish(
      name: 'Mansaf',
      nameAr: 'المنسف',
      description: 'Rice, lamb and a jameed yogurt sauce',
      descriptionAr: 'أرز ولحم وصلصة اللبن الجميد',
      symbol: '🍚',
    ),
    JordanianDish(
      name: 'Maqluba',
      nameAr: 'المقلوبة',
      description: 'Layered rice with vegetables and often meat',
      descriptionAr: 'أرز بالخضار واللحم في طبقات مقلوبة',
      symbol: '🍲',
    ),
    JordanianDish(
      name: 'Falafel',
      nameAr: 'الفلافل',
      description: 'Crispy chickpea fritters',
      descriptionAr: 'أقراص حمص مقلية ومقرمشة',
      symbol: '🧆',
    ),
    JordanianDish(
      name: 'Knafeh',
      nameAr: 'الكنافة',
      description: 'Sweet cheese pastry with syrup',
      descriptionAr: 'حلوى الجبن مع القطر',
      symbol: '🍮',
    ),
    JordanianDish(
      name: 'Zarb',
      nameAr: 'الزرب',
      description: 'Bedouin-style slow cooking in an underground oven',
      descriptionAr: 'طبخ بدوي بطيء في فرن تحت الأرض',
      symbol: '🥘',
    ),
    JordanianDish(
      name: 'Galayet Bandora',
      nameAr: 'قلاية البندورة',
      description: 'Tomatoes cooked with olive oil and seasonings',
      descriptionAr: 'بندورة مطبوخة بزيت الزيتون والتوابل',
      symbol: '🍅',
    ),
  ];

  static FoodExperienceKind kindFor(String id) => switch (id) {
    'amman-al-balad-markets' => FoodExperienceKind.markets,
    'amman-jabal-luweibdeh' => FoodExperienceKind.neighborhoods,
    'jerash-sakib' || 'ajloun-rason' => FoodExperienceKind.villages,
    'balqa-iraq-al-amir' ||
    'madaba-mosaic-workshops' => FoodExperienceKind.workshops,
    'maan-diseh' => FoodExperienceKind.farms,
    _ => FoodExperienceKind.neighborhoods,
  };

  static FoodExperienceKind kindForPlace(Place place) {
    final tags = place.sourceData['source_tags'];
    final categories =
        (place.sourceData['categories'] as List<dynamic>? ?? const [])
            .whereType<String>()
            .toSet();
    if (categories.contains('amenity:marketplace')) {
      return FoodExperienceKind.markets;
    }
    if (categories.contains('place:village') ||
        categories.contains('place:hamlet')) {
      return FoodExperienceKind.villages;
    }
    if (categories.contains('shop:farm')) return FoodExperienceKind.farms;
    if (place.sourceData['record_type'] == 'experience' ||
        categories.any((value) => value.startsWith('shop:')) ||
        categories.any((value) => value.startsWith('amenity:')) ||
        categories.any((value) => value.startsWith('craft:')) ||
        (tags is Map && tags['amenity'] == 'community_centre')) {
      return FoodExperienceKind.workshops;
    }
    if (categories.contains('place:neighbourhood') ||
        categories.contains('place:suburb')) {
      return FoodExperienceKind.neighborhoods;
    }
    return kindFor(place.id);
  }

  static String kindLabel(FoodExperienceKind kind, bool ar) => switch (kind) {
    FoodExperienceKind.markets => ar ? 'الأسواق' : tr('Markets'),
    FoodExperienceKind.neighborhoods => ar ? 'الأحياء' : tr('Neighborhoods'),
    FoodExperienceKind.villages => ar ? 'القرى' : tr('Villages'),
    FoodExperienceKind.workshops =>
      ar ? 'الحرف والمجتمع' : tr('Crafts & culture'),
    FoodExperienceKind.farms => ar ? 'المزارع' : tr('Farms'),
  };

  static bool _isFoodOrCultureRecord(Place place) {
    if (place.category == 'food') return true;
    final categories =
        (place.sourceData['categories'] as List<dynamic>? ?? const [])
            .whereType<String>();
    return categories.any(
          (value) =>
              value == 'place:village' ||
              value == 'place:hamlet' ||
              value == 'place:neighbourhood' ||
              value == 'place:suburb' ||
              value.startsWith('shop:') ||
              value.startsWith('craft:') ||
              value == 'amenity:marketplace' ||
              value == 'amenity:arts_centre',
        ) ||
        place.sourceData['record_type'] == 'experience';
  }

  static List<Place> experiences(Iterable<Place> places) =>
      places.where(_isFoodOrCultureRecord).toList(growable: false);

  static List<String> governorates(Iterable<Place> places) {
    final regions =
        places
            .map((place) => place.location.split(' Governorate').first.trim())
            .toSet()
            .toList()
          ..sort();
    return regions;
  }

  static List<FoodExperienceKind> availableKinds(Iterable<Place> places) {
    final records = experiences(places);
    return FoodExperienceKind.values
        .where((kind) => records.any((place) => kindForPlace(place) == kind))
        .toList(growable: false);
  }

  static List<Place> filter({
    required Iterable<Place> places,
    String query = '',
    String? governorate,
    FoodExperienceKind? kind,
  }) {
    final needle = query.trim().toLowerCase();
    return experiences(places)
        .where((place) {
          if (kind != null && kindForPlace(place) != kind) return false;
          if (governorate != null &&
              !place.location.startsWith('$governorate Governorate')) {
            return false;
          }
          if (needle.isEmpty) return true;
          return [
            place.name,
            place.nameAr,
            place.location,
            place.locationAr,
            place.description,
            place.descriptionAr,
          ].join(' ').toLowerCase().contains(needle);
        })
        .toList(growable: false);
  }
}
