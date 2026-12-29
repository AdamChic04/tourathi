import 'dart:async';

import 'package:audioplayers/audioplayers.dart';
import 'package:flutter/material.dart';

import '../../core/i18n/translate.dart';

const recordedNarrationSites = {
  'petra',
  'jerash',
  'ajloun',
  'wadi-rum',
  'amman-citadel',
  'as-salt',
  'madaba',
  'qasr-amra',
  'umm-al-jimal',
  'umm-qais',
  'karak',
  'dana',
  'shobak',
  'aqaba-fort',
};

/// Plays the bundled neural recording matching the selected story language.
class RecordedNarration extends StatefulWidget {
  const RecordedNarration({
    super.key,
    required this.siteId,
    this.arabic = false,
  });
  final String siteId;
  final bool arabic;

  @override
  State<RecordedNarration> createState() => _RecordedNarrationState();
}

class _RecordedNarrationState extends State<RecordedNarration>
    with WidgetsBindingObserver {
  AudioPlayer? _player;
  final _subscriptions = <StreamSubscription<dynamic>>[];
  Duration _position = Duration.zero, _duration = Duration.zero;
  bool _playing = false, _loaded = false, _busy = false, _finished = false;
  late double _volume = widget.arabic ? .85 : 1;

  Future<void> _applyVolume() async {
    try {
      await _player?.setVolume(_volume);
    } catch (_) {
      // Playback errors are reported by the play control.
    }
  }

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addObserver(this);
  }

  AudioPlayer _ensurePlayer() {
    if (_player != null) return _player!;
    final player = AudioPlayer();
    _player = player;
    _subscriptions.addAll([
      player.onPositionChanged.listen((v) {
        if (mounted) setState(() => _position = v);
      }),
      player.onDurationChanged.listen((v) {
        if (mounted) setState(() => _duration = v);
      }),
      player.onPlayerStateChanged.listen((v) {
        if (mounted) setState(() => _playing = v == PlayerState.playing);
      }),
      player.onPlayerComplete.listen((_) {
        if (mounted) {
          setState(() {
            _finished = true;
            _playing = false;
            _position = Duration.zero;
          });
        }
      }),
    ]);
    return player;
  }

  Future<void> _toggle() async {
    if (_busy) return;
    setState(() => _busy = true);
    try {
      final player = _ensurePlayer();
      if (_playing) {
        await player.pause();
      } else if (!_loaded || _finished) {
        final language = widget.arabic ? 'ar' : 'en';
        await player.setVolume(_volume);
        await player.play(
          AssetSource('audio/story/$language/${widget.siteId}.mp3'),
        );
        _loaded = true;
        _finished = false;
      } else {
        await player.resume();
      }
    } catch (_) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text(
              widget.arabic
                  ? 'تعذر تشغيل الدليل الصوتي.'
                  : tr('Could not play the audio guide.'),
            ),
          ),
        );
      }
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  @override
  void didChangeAppLifecycleState(AppLifecycleState state) {
    if (state == AppLifecycleState.paused && _playing) {
      _player?.pause();
    }
  }

  @override
  void dispose() {
    WidgetsBinding.instance.removeObserver(this);
    for (final subscription in _subscriptions) {
      subscription.cancel();
    }
    _player?.dispose();
    super.dispose();
  }

  String _time(Duration d) {
    final seconds = d.inSeconds;
    return '${seconds ~/ 60}:${(seconds % 60).toString().padLeft(2, '0')}';
  }

  @override
  Widget build(BuildContext context) => Container(
    margin: const EdgeInsets.symmetric(vertical: 12),
    padding: const EdgeInsets.all(14),
    decoration: BoxDecoration(
      color: Theme.of(context).colorScheme.primaryContainer,
      borderRadius: BorderRadius.circular(18),
    ),
    child: Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Row(
          children: [
            IconButton.filled(
              onPressed: _busy ? null : _toggle,
              tooltip:
                  widget.arabic
                      ? (_playing ? 'إيقاف مؤقت' : 'تشغيل الدليل الصوتي')
                      : tr(_playing ? 'Pause audio guide' : 'Play audio guide'),
              icon: Icon(
                _playing ? Icons.pause_rounded : Icons.play_arrow_rounded,
              ),
            ),
            const SizedBox(width: 12),
            Expanded(
              child: Text(
                widget.arabic
                    ? 'الدليل الصوتي'
                    : tr('Natural voice audio guide'),
                style: const TextStyle(fontWeight: FontWeight.w800),
              ),
            ),
          ],
        ),
        Slider(
          value:
              _duration.inMilliseconds > 0
                  ? (_position.inMilliseconds / _duration.inMilliseconds).clamp(
                    0.0,
                    1.0,
                  )
                  : 0,
          onChanged:
              _duration.inMilliseconds > 0
                  ? (v) {
                    _player?.seek(
                      Duration(
                        milliseconds: (v * _duration.inMilliseconds).round(),
                      ),
                    );
                  }
                  : null,
        ),
        Row(
          mainAxisAlignment: MainAxisAlignment.spaceBetween,
          children: [Text(_time(_position)), Text(_time(_duration))],
        ),
        Row(
          children: [
            const Icon(Icons.volume_down_rounded),
            Expanded(
              child: Slider(
                value: _volume,
                semanticFormatterCallback: (v) => '${(v * 100).round()}%',
                onChanged: (v) {
                  setState(() => _volume = v);
                  unawaited(_applyVolume());
                },
              ),
            ),
            Text(widget.arabic ? 'الصوت' : tr('Volume')),
          ],
        ),
      ],
    ),
  );
}
