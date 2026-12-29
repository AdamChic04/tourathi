import 'package:flutter/material.dart';
import 'package:webview_flutter/webview_flutter.dart';
import 'immersive_document.dart';

class ImmersiveView extends StatefulWidget {
  const ImmersiveView({super.key, required this.site, required this.arabic});
  final String site;
  final bool arabic;

  @override
  State<ImmersiveView> createState() => _ImmersiveViewState();
}

class _ImmersiveViewState extends State<ImmersiveView> {
  WebViewController? _controller;
  bool _failed = false, _sent = false;

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    try {
      final doc = await ImmersiveDocument.load(widget.site, widget.arabic);
      if (!mounted) return;
      final controller = WebViewController();
      await controller.setJavaScriptMode(JavaScriptMode.unrestricted);
      await controller.setBackgroundColor(const Color(0xff172b29));
      await controller.setNavigationDelegate(NavigationDelegate(
        onNavigationRequest: (request) =>
            request.url == 'about:blank' || request.url.startsWith('data:text/html')
                ? NavigationDecision.navigate : NavigationDecision.prevent,
        onPageFinished: (_) async {
          if (_sent || !mounted) return;
          _sent = true;
          try {
            await controller.runJavaScript(doc.configure);
            // Keep each platform message small; no network or file URL access.
            for (final chunk in doc.chunks) {
              if (!mounted) return;
              await controller.runJavaScript(chunk);
            }
            if (mounted) await controller.runJavaScript('TourathiSimulation.finish();');
          } catch (_) {
            if (mounted) setState(() => _failed = true);
          }
        },
        onWebResourceError: (error) {
          if (error.isForMainFrame == true && mounted) setState(() => _failed = true);
        },
      ));
      if (!mounted) return;
      setState(() => _controller = controller);
      await controller.loadHtmlString(doc.html);
    } catch (_) {
      if (mounted) setState(() => _failed = true);
    }
  }

  @override
  Widget build(BuildContext context) {
    if (_failed) return Center(child: Padding(
      padding: const EdgeInsets.all(24),
      child: Text(widget.arabic ? 'تعذر تحميل التجربة. أعد فتحها.' : 'Unable to load this experience. Reopen it to try again.', style: const TextStyle(color: Colors.white)),
    ));
    final controller = _controller;
    if (controller == null) return const Center(child: CircularProgressIndicator());
    return WebViewWidget(controller: controller);
  }
}
