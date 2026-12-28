import '../../data/mock/jordan_place_seed.dart';
import '../../data/models/models.dart';
import '../../data/repositories/place_visit_facts_repository.dart';

/// One of the three passes. They differ only in the days at Petra.
class JordanPassType {
  const JordanPassType(this.name, this.price, this.petraDays);
  final String name;
  final double price;
  final int petraDays;
}

/// Compares paying at each gate with buying the pass.
class JordanPassQuote {
  JordanPassQuote({
    required this.sites,
    required this.petraDays,
    required this.nights,
    required this.paysVisa,
  });

  /// Chosen places other than Petra, all covered by the pass.
  final List<Place> sites;
  final int petraDays, nights;
  final bool paysVisa;

  static const checkedOn = '2026-12-28';
  static const pricesUrl = 'https://www.jordanpass.jo/Contents/Prices.aspx';
  static const sitesUrl =
      'https://www.jordanpass.jo/Contents/Jordan_Attractions.aspx';
  static const passes = [
    JordanPassType('Jordan Wanderer', 70, 1),
    JordanPassType('Jordan Explorer', 75, 2),
    JordanPassType('Jordan Expert', 80, 3),
  ];
  static const visaFee = 40.0;

  /// The pass's own page says two nights; many other sources say three.
  static const visaNights = 2;
  static const petraId = 'maan-petra';

  /// For visitors who stay overnight: https://visitpetra.jo/en/Petrafees
  static const petraPrices = {0: 0.0, 1: 50.0, 2: 55.0, 3: 60.0};

  /// Places in the app that the pass includes.
  static const includedIds = {
    'jerash-roman-city',
    'maan-wadi-rum',
    'amman-citadel',
    'amman-roman-theatre',
    'ajloun-castle',
    'ajloun-mar-elias',
    'irbid-umm-qais',
    'osm-node-4788898321',
    'irbid-pella',
    'irbid-dar-saraya',
    'karak-castle',
    'maan-shobak-castle',
    'madaba-umm-ar-rasas',
    'mafraq-umm-al-jimal',
    'mafraq-rehab',
    'zarqa-qasr-azraq',
    'zarqa-qasr-amra',
    'zarqa-qasr-kharana',
    'zarqa-qasr-al-hallabat',
    'amman-qasr-al-mushatta',
    'amman-iraq-al-amir',
    'aqaba-fort',
  };

  static List<Place> get included => [
    for (final p in JordanPlaceSeed.places)
      if (includedIds.contains(p.id) && gatePrice(p) != null) p,
  ];

  /// The foreign visitor's price at the gate, from the app's sourced prices.
  static double? gatePrice(Place p) =>
      PlaceVisitFactsRepository.forId(p.id)?.admissionInternational;

  JordanPassType get pass => passes.firstWhere((p) => p.petraDays >= petraDays);
  bool get visaWaived => paysVisa && nights >= visaNights;
  double get visa => paysVisa ? visaFee : 0;
  double get sitesTotal =>
      sites.fold(0.0, (sum, p) => sum + (gatePrice(p) ?? 0));
  double get separately => sitesTotal + petraPrices[petraDays]! + visa;
  double get withPass => pass.price + (visaWaived ? 0 : visa);
  double get saving => separately - withPass;
}
