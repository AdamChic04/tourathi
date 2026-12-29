import 'dart:convert';
import 'dart:typed_data';

import 'package:flutter/services.dart';

class ImmersiveDocument {
  const ImmersiveDocument(this.html, this.model, this.site, this.arabic);
  final String html, site;
  final Uint8List model;
  final bool arabic;

  static Future<ImmersiveDocument> load(String site, bool arabic) async {
    if (!const {'jerash-nymphaeum', 'jerash-temple-of-artemis', 'jerash-temple-of-zeus'}.contains(site)) {
      throw ArgumentError('Unsupported immersive monument');
    }
    final template = await rootBundle.loadString('assets/immersive/experience.html');
    final script = await rootBundle.loadString('assets/immersive/experience.js');
    final asset = await rootBundle.load('assets/ar/$site/model.glb');
    final html = template.replaceFirst('/*SIMULATION_SCRIPT*/', script);
    return ImmersiveDocument(
      html,
      asset.buffer.asUint8List(asset.offsetInBytes, asset.lengthInBytes),
      site,
      arabic,
    );
  }

  String get configure =>
      'TourathiSimulation.configure(${jsonEncode(site)}, ${jsonEncode(arabic)});';

  Iterable<String> get chunks sync* {
    final content = base64Encode(model);
    const size = 131072;
    for (var i = 0; i < content.length; i += size) {
      final end = (i + size < content.length) ? i + size : content.length;
      yield 'TourathiSimulation.append(${jsonEncode(content.substring(i, end))});';
    }
  }

  String get inlineHtml => html.replaceFirst(
      '</body>', '<script>$configure${chunks.join()}TourathiSimulation.finish();</script></body>');
}
