import 'package:flutter/material.dart';
import 'package:flutter/services.dart';

import 'ar_experience.dart';
import 'immersive_view_stub.dart'
    if (dart.library.io) 'immersive_view_native.dart'
    if (dart.library.js_interop) 'immersive_view_web.dart';

/// Camera-independent immersive visit. Only monuments with tested local
/// reconstructions are enabled, and the original live AR remains separate.
class ImmersiveVisit extends StatelessWidget {
  const ImmersiveVisit({super.key, required this.experience, required this.arabic});

  static const sites = {
    'jerash-nymphaeum',
    'jerash-temple-of-artemis',
    'jerash-temple-of-zeus',
  };
  static bool supports(ArExperience e) =>
      sites.contains(e.id) && e.bundled && e.json['model']['format'] == 'glb';

  final ArExperience experience;
  final bool arabic;

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: const Color(0xff172b29),
      appBar: AppBar(
        systemOverlayStyle: SystemUiOverlayStyle.light,
        backgroundColor: const Color(0xff172b29),
        foregroundColor: Colors.white,
        title: Text(experience.name(arabic), style: const TextStyle(fontSize: 16)),
      ),
      body: SafeArea(
        top: false,
        child: ImmersiveView(site: experience.id, arabic: arabic),
      ),
    );
  }
}
