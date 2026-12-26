import 'dart:convert';

import 'package:flutter/services.dart';

import '../ar_experience.dart';

/// An AR monument that can be shown without an AR phone: the app's own model
/// drawn on a real visitor photo. It is a simulation, never live AR.
class ArSimulation {
  ArSimulation._(this.json, this.experience);

  static const folder = 'assets/ar_demo';

  /// Monuments with a simulation. A test keeps this equal to sites.json.
  static const ids = {
    'jerash-nymphaeum',
    'petra-great-temple',
    'petra-qasr-al-bint',
    'amman-temple-of-hercules',
    'mafraq-umm-al-jimal-barracks',
    'mafraq-umm-al-jimal-west-church',
    'petra-treasury',
    'irbid-gadara-octagonal-church',
    'madaba-mount-nebo-basilica',
    'madaba-machaerus-royal-courtyard',
    'amman-qasr-al-abd',
    'irbid-pella-civic-complex-church',
    'aqaba-mamluk-castle',
    'aqaba-wadi-ramm-temple-of-allat',
    'amman-roman-theatre-stage',
    'tafilah-khirbet-edh-dharih-temple',
    'ajloun-castle',
    'mafraq-qasr-burqu',
    'karak-castle-reception-hall',
    'maan-shobak-reception-hall',
    'maan-jabal-haroun-church',
    'amman-darat-al-funun-church',
    'madaba-umm-ar-rasas-st-stephen',
    'jerash-temple-of-artemis',
    'zarqa-hammam-as-sarah',
    'amman-qasr-mushatta',
    'zarqa-hallabat-mosque',
    'mafraq-umm-al-jimal-praetorium',
    'jerash-temple-of-zeus',
    'maan-petra-temple-winged-lions',
    'maan-petra-byzantine-church',
    'amman-nymphaeum',
    'amman-citadel-umayyad-mosque',
    'jerash-church-of-st-theodore',
    'jerash-cathedral',
    'amman-citadel-byzantine-church',
    'mafraq-umm-al-jimal-cathedral',
    'irbid-abila-area-e-church',
  };

  final Map<String, dynamic> json;

  /// The built-in monument. A newer downloaded version is not used here,
  /// because the photo was matched to the built-in model.
  final ArExperience experience;

  String get id => experience.id;

  /// Whether the photo was straightened before the model was added.
  bool get edited => json['edited'] == true;

  /// Whether only a part of the original photo is used.
  bool get cropped => json['cropped'] == true;

  String governorate(bool ar) => experience.governorate(ar);
  String get card => '$folder/$id-card.webp';
  String get photoBy => json['photoBy'] as String;
  String get licence => json['licence'] as String;
  Uri get photoPage => Uri.parse(json['photoPage'] as String);
  String note(bool ar) => (json['note'] as Map)[ar ? 'ar' : 'en'] as String;

  static Future<List<ArSimulation>>? _loading;

  static Future<List<ArSimulation>> load() => _loading ??= _load();

  static Future<List<ArSimulation>> _load() async {
    try {
      final sites =
          jsonDecode(await rootBundle.loadString('$folder/sites.json')) as List;
      final catalog =
          jsonDecode(await rootBundle.loadString(ArCatalog.asset)) as Map;
      final monuments = {
        for (final e in ArCatalog.parse(catalog['experiences'] as List))
          e.id: e,
      };
      return [
        for (final s in sites.cast<Map<String, dynamic>>())
          if (monuments[s['id']] case final e?) ArSimulation._(s, e),
      ];
    } catch (_) {
      _loading = null;
      rethrow;
    }
  }

  /// The whole page, with the photo and model inside it, so that it works
  /// without a connection.
  Future<SimulationPage> page(bool ar) async {
    Future<Uint8List> bytes(String asset) async {
      final d = await rootBundle.load(asset);
      return d.buffer.asUint8List(d.offsetInBytes, d.lengthInBytes);
    }

    // Only the Treasury, which is a scan, has its colours in a picture.
    final texture =
        json['texture'] == true
            ? await bytes('assets/ar/$id/texture.webp')
            : null;
    final marks = experience.json['calibration'] as Map? ?? const {};
    return SimulationPage(
      id: id,
      template: await rootBundle.loadString('$folder/page.html'),
      facts: {
        'ar': ar,
        'site': json['site'],
        'name': experience.json['name'],
        'parts': experience.json['parts'],
        'landmarks': [
          for (final m in marks['landmarks'] as List? ?? const [])
            (m as Map)['name'],
        ],
        'level': marks['level'],
        'edges': marks['marks'] == 'edges',
        'foot': marks['floorLandmark'] ?? 0,
      },
      photo: await bytes('$folder/$id.webp'),
      model: await bytes('assets/ar/$id/model.glb'),
      texture: texture,
      // Stone, plaster, wood and the other surfaces, shared by all other models.
      materials: [
        if (texture == null)
          for (final name in ['color', 'surface'])
            await bytes('assets/ar/materials/$name.webp'),
      ],
    );
  }
}

/// What a simulation page consists of. Putting it together takes a moment, so
/// phones do that away from the screen's own thread and write it piece by piece.
class SimulationPage {
  const SimulationPage({
    required this.id,
    required this.template,
    required this.facts,
    required this.photo,
    required this.model,
    this.texture,
    this.materials = const [],
  });
  final String id, template;
  final Map<String, dynamic> facts;
  final Uint8List photo, model;
  final Uint8List? texture;
  final List<Uint8List> materials;

  static const _place = '/*DEMO*/null';
  static const _picture = 'data:image/webp;base64,';

  Iterable<String> pieces() sync* {
    final at = template.indexOf(_place);
    if (at < 0) throw const FormatException('Unusable simulation page');
    yield template.substring(0, at);
    final text = jsonEncode(facts).replaceAll('</', r'<\/');
    yield text.substring(0, text.length - 1);
    yield ',"photo":"$_picture';
    yield base64Encode(photo);
    yield '","model":"';
    yield base64Encode(model);
    if (texture case final picture?) {
      yield '","texture":"$_picture';
      yield base64Encode(picture);
    }
    yield '"';
    if (materials.isNotEmpty) {
      yield ',"materials":[';
      for (final (i, picture) in materials.indexed) {
        yield '${i > 0 ? ',' : ''}"$_picture';
        yield base64Encode(picture);
        yield '"';
      }
      yield ']';
    }
    yield '}';
    yield template.substring(at + _place.length);
  }

  String build() => (StringBuffer()..writeAll(pieces())).toString();
}
