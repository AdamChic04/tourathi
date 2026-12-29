import 'dart:js_interop';

import 'package:flutter/widgets.dart';
import 'package:web/web.dart' as web;
import 'immersive_document.dart';

class ImmersiveView extends StatefulWidget {
  const ImmersiveView({super.key, required this.site, required this.arabic});
  final String site;
  final bool arabic;
  @override
  State<ImmersiveView> createState() => _ImmersiveViewState();
}

class _ImmersiveViewState extends State<ImmersiveView> {
  late final Future<ImmersiveDocument> _doc = ImmersiveDocument.load(widget.site, widget.arabic);

  @override
  Widget build(BuildContext context) => FutureBuilder<ImmersiveDocument>(
    future: _doc,
    builder: (context, snapshot) {
      if (snapshot.hasError) return Center(child: Text(widget.arabic ? 'تعذر تحميل التجربة.' : 'Unable to load this experience.', style: const TextStyle(color: Color(0xffffffff))));
      final doc = snapshot.data;
      if (doc == null) return const Center(child: Text('Loading…', style: TextStyle(color: Color(0xffffffff))));
      return HtmlElementView.fromTagName(
        tagName: 'iframe',
        onElementCreated: (element) {
          final frame = element as web.HTMLIFrameElement;
          frame.style.width = '100%';
          frame.style.height = '100%';
          frame.style.border = '0';
          frame.title = 'TouRathi immersive reconstruction';
          frame.setAttribute('allow', 'accelerometer; gyroscope');
          frame.setAttribute('sandbox', 'allow-scripts allow-same-origin');
          frame.srcdoc = doc.inlineHtml.toJS;
        },
      );
    },
  );
}
