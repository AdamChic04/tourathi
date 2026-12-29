import 'package:flutter/material.dart';
import 'package:flutter_tts/flutter_tts.dart';
import 'package:shared_preferences/shared_preferences.dart';

import '../../core/i18n/translate.dart';
import 'narration_voice.dart';

class StoryNarration extends StatefulWidget {
  const StoryNarration({super.key, required this.story, required this.arabic});
  final String story;
  final bool arabic;

  @override
  State<StoryNarration> createState() => _StoryNarrationState();
}

class _StoryNarrationState extends State<StoryNarration> {
  final _speech = FlutterTts();
  List<NarrationVoice> _voices = [];
  NarrationVoice? _voice;
  late List<String> _chunks = narrationChunks(widget.story);
  double _rate = .48;
  int _index = 0, _generation = 0;
  bool _playing = false, _starting = false, _loaded = false, _paused = false;
  String t(String en, String ar) => widget.arabic ? ar : tr(en);
  String get _prefKey => widget.arabic ? 'story.voice.ar' : 'story.voice.en';

  Future<void> _load() async {
    if (_loaded) return;
    try {
      final raw = await _speech.getVoices;
      _voices = matchingNarrationVoices(raw is List ? raw : [], widget.arabic);
    } catch (_) {
      _voices = [];
    }
    try {
      final prefs = await SharedPreferences.getInstance();
      final key = prefs.getString(_prefKey);
      _voice =
          _voices.where((v) => v.key == key).firstOrNull ?? _voices.firstOrNull;
      _rate = (prefs.getDouble('story.rate') ?? .48).clamp(.3, .7);
    } catch (_) {
      _voice = _voices.firstOrNull;
    }
    _loaded = true;
  }

  Future<void> _configure(NarrationVoice? voice, double rate) async {
    await _speech.setLanguage(
      voice?.locale ?? (widget.arabic ? 'ar-SA' : 'en-US'),
    );
    if (voice != null) await _speech.setVoice(voice.selection);
    await _speech.setPitch(1.0);
    await _speech.setSpeechRate(rate);
    await _speech.setVolume(1.0);
  }

  void _error() {
    if (!mounted) return;
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        content: Text(
          t(
            'Speech is unavailable. Check your device’s text-to-speech settings.',
            'الصوت غير متاح. تحقق من إعدادات تحويل النص إلى كلام في جهازك.',
          ),
        ),
      ),
    );
  }

  Future<void> _play() async {
    if (_starting || _playing || _chunks.isEmpty) return;
    final run = ++_generation;
    setState(() {
      _starting = true;
      _playing = true;
    });
    try {
      await _load();
      if (!mounted || run != _generation) return;
      await _configure(_voice, _rate);
      await _speech.awaitSpeakCompletion(true);
      if (!mounted || run != _generation) return;
      setState(() {
        _starting = false;
        _paused = false;
      });
      while (mounted && run == _generation && _index < _chunks.length) {
        final result = await _speech.speak(_chunks[_index], focus: true);
        if (!mounted || run != _generation) return;
        if (result != 1) throw StateError('Speech failed');
        setState(() => _index++);
      }
      if (mounted && run == _generation) {
        setState(() {
          _playing = false;
          _index = 0;
          _paused = false;
        });
      }
    } catch (_) {
      if (mounted && run == _generation) {
        setState(() {
          _playing = false;
          _starting = false;
        });
        _error();
      }
    }
  }

  Future<void> _pause() async {
    ++_generation;
    if (mounted) {
      setState(() {
        _playing = false;
        _starting = false;
        _paused = true;
      });
    }
    try {
      await _speech.stop();
    } catch (_) {}
  }

  Future<void> _restart() async {
    await _pause();
    if (mounted) {
      setState(() {
        _index = 0;
        _paused = false;
      });
    }
  }

  Future<void> _preview(NarrationVoice? voice, double rate) async {
    try {
      await _speech.stop();
      await _speech.awaitSpeakCompletion(false);
      await _configure(voice, rate);
      await _speech.speak(
        t(
          'Welcome to your historical audio guide. Take a moment to explore the details.',
          'مرحبًا بك في الدليل الصوتي التاريخي. خذ لحظة لتأمل التفاصيل.',
        ),
      );
    } catch (_) {
      _error();
    }
  }

  Future<void> _settings() async {
    if (_playing) await _pause();
    await _load();
    if (!mounted) return;
    var selected = _voice;
    var rate = _rate;
    final save = await showModalBottomSheet<bool>(
      context: context,
      isScrollControlled: true,
      useSafeArea: true,
      builder:
          (sheet) => StatefulBuilder(
            builder:
                (sheet, update) => Padding(
                  padding: const EdgeInsets.all(22),
                  child: Column(
                    mainAxisSize: MainAxisSize.min,
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        t('Narrator settings', 'إعدادات الراوي'),
                        style: Theme.of(sheet).textTheme.titleLarge?.copyWith(
                          fontWeight: FontWeight.w800,
                        ),
                      ),
                      const SizedBox(height: 12),
                      if (_voices.isEmpty)
                        Text(
                          t(
                            'No matching voices were listed. The system voice will be used.',
                            'لم تظهر أصوات مطابقة. سيُستخدم صوت النظام.',
                          ),
                        )
                      else
                        DropdownButtonFormField<String>(
                          initialValue: selected?.key,
                          isExpanded: true,
                          decoration: InputDecoration(
                            labelText: t('Voice', 'الصوت'),
                          ),
                          items: [
                            for (final v in _voices)
                              DropdownMenuItem(
                                value: v.key,
                                child: Text(
                                  '${v.name} · ${v.locale}${v.quality.isEmpty ? '' : ' · ${v.quality}'}',
                                  overflow: TextOverflow.ellipsis,
                                ),
                              ),
                          ],
                          onChanged:
                              (key) => update(
                                () =>
                                    selected = _voices.firstWhere(
                                      (v) => v.key == key,
                                    ),
                              ),
                        ),
                      const SizedBox(height: 12),
                      Text(t('Speaking speed', 'سرعة السرد')),
                      Slider(
                        value: rate,
                        min: .3,
                        max: .7,
                        onChanged: (v) => update(() => rate = v),
                      ),
                      Wrap(
                        spacing: 10,
                        children: [
                          OutlinedButton.icon(
                            onPressed: () => _preview(selected, rate),
                            icon: const Icon(Icons.volume_up_outlined),
                            label: Text(t('Preview voice', 'جرّب الصوت')),
                          ),
                          FilledButton(
                            onPressed: () => Navigator.pop(sheet, true),
                            child: Text(t('Save', 'حفظ')),
                          ),
                        ],
                      ),
                    ],
                  ),
                ),
          ),
    );
    try {
      await _speech.stop();
    } catch (_) {}
    if (save == true) {
      _voice = selected;
      _rate = rate;
      final prefs = await SharedPreferences.getInstance();
      if (_voice != null) await prefs.setString(_prefKey, _voice!.key);
      await prefs.setDouble('story.rate', _rate);
    }
  }

  @override
  void didUpdateWidget(covariant StoryNarration oldWidget) {
    super.didUpdateWidget(oldWidget);
    if (oldWidget.story != widget.story || oldWidget.arabic != widget.arabic) {
      _pause();
      _chunks = narrationChunks(widget.story);
      _index = 0;
      _loaded = false;
      _paused = false;
    }
  }

  @override
  void dispose() {
    ++_generation;
    _speech.stop();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => Column(
    crossAxisAlignment: CrossAxisAlignment.start,
    children: [
      Wrap(
        crossAxisAlignment: WrapCrossAlignment.center,
        spacing: 4,
        children: [
          TextButton.icon(
            onPressed: _starting ? null : (_playing ? _pause : _play),
            icon: Icon(
              _playing ? Icons.pause_circle_outline : Icons.play_circle_outline,
            ),
            label: Text(
              _playing
                  ? t('Pause narration', 'إيقاف مؤقت للسرد')
                  : _paused
                  ? t('Resume narration', 'متابعة السرد')
                  : t('Listen to the story', 'استمع إلى القصة'),
            ),
          ),
          IconButton(
            tooltip: t('Narrator settings', 'إعدادات الراوي'),
            onPressed: _starting ? null : _settings,
            icon: const Icon(Icons.tune_rounded),
          ),
          if (_playing || _paused)
            IconButton(
              tooltip: t('Restart narration', 'إعادة السرد'),
              onPressed: _restart,
              icon: const Icon(Icons.replay_rounded),
            ),
        ],
      ),
      if (_playing || _paused)
        LinearProgressIndicator(
          value: _chunks.isEmpty ? 0 : _index / _chunks.length,
        ),
    ],
  );
}
