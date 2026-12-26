import 'dart:io';
import 'dart:isolate';

import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';
import 'package:path_provider/path_provider.dart';
import 'package:webview_flutter/webview_flutter.dart';

import 'ar_simulation.dart';

bool get simulationSupported =>
    defaultTargetPlatform == TargetPlatform.android ||
    defaultTargetPlatform == TargetPlatform.iOS;

class SimulationView extends StatefulWidget {
  const SimulationView({super.key, required this.page});
  final SimulationPage page;

  @override
  State<SimulationView> createState() => _SimulationViewState();
}

class _SimulationViewState extends State<SimulationView> {
  final _view = WebViewController();
  late Future<void> _ready = _open();

  File? _file;

  @override
  void dispose() {
    // Ten to twenty megabytes that nobody needs any more.
    _file?.delete().ignore();
    super.dispose();
  }

  /// Runs in an isolate, so that the screen does not stand still meanwhile.
  static void _write(SimulationPage page, String path) {
    final folder = File(path).parent;
    // Left over from a visit that Android ended.
    for (final old in folder.listSync().whereType<File>()) {
      final name = old.uri.pathSegments.last;
      if (name.startsWith('ar_simulation') && name.endsWith('.html')) {
        try {
          old.deleteSync();
        } on FileSystemException {
          continue;
        }
      }
    }
    final out = File(path).openSync(mode: FileMode.write);
    try {
      for (final piece in page.pieces()) {
        out.writeStringSync(piece);
      }
    } finally {
      out.closeSync();
    }
  }

  static Future<void> _prepare(SimulationPage page, String path) =>
      Isolate.run(() => _write(page, path));

  Future<void> _open() async {
    await _view.setJavaScriptMode(JavaScriptMode.unrestricted);
    await _view.setBackgroundColor(const Color(0xFF0D241C));
    // The page is too large to pass as text, so it is opened from a file.
    final folder = await getTemporaryDirectory();
    final file = File(
      '${folder.path}/ar_simulation_${widget.page.id}_${DateTime.now().microsecondsSinceEpoch}.html',
    );
    _file = file;
    await _prepare(widget.page, file.path);
    if (!mounted) {
      file.delete().ignore();
      return;
    }
    // The page has no links. Nothing else may open inside this view.
    await _view.setNavigationDelegate(
      NavigationDelegate(
        onNavigationRequest:
            (r) =>
                r.url.startsWith('file:')
                    ? NavigationDecision.navigate
                    : NavigationDecision.prevent,
      ),
    );
    await _view.loadFile(file.path);
  }

  @override
  Widget build(BuildContext context) => FutureBuilder(
    future: _ready,
    builder:
        (_, open) => switch (open.connectionState) {
          ConnectionState.done when open.hasError => Center(
            child: Padding(
              padding: const EdgeInsets.all(24),
              child: Column(
                mainAxisSize: MainAxisSize.min,
                children: [
                  Text(
                    widget.page.facts['ar'] == true
                        ? 'تعذر فتح المحاكاة على هذا الجهاز.'
                        : 'The simulation could not be opened on this device.',
                    textAlign: TextAlign.center,
                    style: const TextStyle(color: Colors.white),
                  ),
                  const SizedBox(height: 12),
                  FilledButton(
                    onPressed:
                        () => setState(() {
                          _file?.delete().ignore();
                          _file = null;
                          _ready = _open();
                        }),
                    child: Text(
                      widget.page.facts['ar'] == true
                          ? 'أعد المحاولة'
                          : 'Try again',
                    ),
                  ),
                ],
              ),
            ),
          ),
          ConnectionState.done => WebViewWidget(controller: _view),
          _ => const Center(child: CircularProgressIndicator()),
        },
  );
}
