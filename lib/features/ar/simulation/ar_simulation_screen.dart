import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:provider/provider.dart';

import '../../../core/providers/app_provider.dart';
import 'ar_simulation.dart';
import 'simulation_view.dart';

/// Plays one simulation, named as such for as long as it is on screen.
class ArSimulationScreen extends StatefulWidget {
  const ArSimulationScreen({super.key, required this.id});
  final String id;

  /// Replaced in tests, which have no web view.
  static Widget Function(SimulationPage page) viewBuilder =
      (page) => SimulationView(page: page);

  @override
  State<ArSimulationScreen> createState() => _ArSimulationScreenState();
}

class _ArSimulationScreenState extends State<ArSimulationScreen> {
  ArSimulation? _item;
  SimulationPage? _page;
  bool _failed = false;
  bool? _arabic;
  int _request = 0;

  @override
  void initState() {
    super.initState();
    // The photos are upright. Sideways the page would be a narrow strip.
    SystemChrome.setPreferredOrientations([DeviceOrientation.portraitUp]);
  }

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    final arabic = context.watch<AppProvider>().isArabic;
    if (_arabic != arabic) {
      _arabic = arabic;
      _open();
    }
  }

  @override
  void didUpdateWidget(covariant ArSimulationScreen oldWidget) {
    super.didUpdateWidget(oldWidget);
    if (oldWidget.id != widget.id) _open();
  }

  @override
  void dispose() {
    SystemChrome.setPreferredOrientations([]);
    super.dispose();
  }

  Future<void> _open() async {
    final ar = context.read<AppProvider>().isArabic;
    final id = widget.id;
    final request = ++_request;
    setState(() {
      _failed = false;
      _item = null;
      _page = null;
    });
    try {
      if (!simulationSupported) throw UnsupportedError('No web view');
      final item = (await ArSimulation.load()).firstWhere((s) => s.id == id);
      if (!mounted || request != _request) return;
      setState(() => _item = item);
      final page = await item.page(ar);
      if (mounted && request == _request) setState(() => _page = page);
    } catch (_) {
      if (mounted && request == _request) setState(() => _failed = true);
    }
  }

  @override
  Widget build(BuildContext context) {
    final ar = context.watch<AppProvider>().isArabic;
    final page = _page;
    return Scaffold(
      backgroundColor: const Color(0xFF0D241C),
      appBar: AppBar(
        backgroundColor: const Color(0xFF15392D),
        foregroundColor: Colors.white,
        title: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              _item?.experience.name(ar) ?? '',
              maxLines: 1,
              overflow: TextOverflow.ellipsis,
              style: const TextStyle(
                color: Colors.white,
                fontSize: 17,
                fontWeight: FontWeight.w800,
              ),
            ),
            Text(
              ar
                  ? 'محاكاة على صورة حقيقية، وليست بثًا من الكاميرا'
                  : 'Simulation on a real photo, not a live camera',
              key: const Key('ar_simulation_label'),
              maxLines: 1,
              overflow: TextOverflow.ellipsis,
              style: const TextStyle(color: Color(0xFFF3CF87), fontSize: 12.5),
            ),
          ],
        ),
      ),
      body: SafeArea(
        top: false,
        child:
            _failed
                ? Center(
                  child: Padding(
                    padding: const EdgeInsets.all(28),
                    child: Column(
                      mainAxisSize: MainAxisSize.min,
                      children: [
                        Text(
                          ar
                              ? 'تعذر فتح المحاكاة على هذا الجهاز.'
                              : 'The simulation could not be opened on this device.',
                          textAlign: TextAlign.center,
                          style: const TextStyle(color: Colors.white),
                        ),
                        const SizedBox(height: 14),
                        FilledButton(
                          onPressed: _open,
                          child: Text(ar ? 'أعد المحاولة' : 'Try again'),
                        ),
                      ],
                    ),
                  ),
                )
                : page == null
                ? const Center(child: CircularProgressIndicator())
                : ArSimulationScreen.viewBuilder(page),
      ),
    );
  }
}
