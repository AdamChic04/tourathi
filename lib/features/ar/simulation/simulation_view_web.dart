import 'package:flutter/material.dart';
import 'package:web/web.dart' as web;

import 'ar_simulation.dart';

bool get simulationSupported => true;

class SimulationView extends StatelessWidget {
  const SimulationView({super.key, required this.page});
  final SimulationPage page;

  @override
  Widget build(BuildContext context) => HtmlElementView.fromTagName(
    tagName: 'iframe',
    onElementCreated: (element) {
      final frame = element as web.HTMLIFrameElement;
      frame.style
        ..border = '0'
        ..width = '100%'
        ..height = '100%';
      // Scripts only: the page gets no access to the app or its sign-in.
      frame.setAttribute('sandbox', 'allow-scripts');
      frame.setAttribute('srcdoc', page.build());
    },
  );
}
