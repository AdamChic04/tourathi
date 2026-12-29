import 'package:flutter/material.dart';

import '../../core/i18n/translate.dart';
import 'story_narration.dart';
import 'recorded_narration.dart';
import 'story_service.dart';
import 'extended_story_library.dart';

/// A guided story with an offline reading and optional AI narration.
class StorytellingCard extends StatefulWidget {
  const StorytellingCard({
    super.key,
    required this.siteId,
    required this.title,
    required this.story,
    required this.detail,
    required this.sourceUrl,
    required this.arabic,
    this.service,
  });
  final String siteId, title, story, detail, sourceUrl;
  final bool arabic;

  /// Optional service for testing. The card closes the service on disposal.
  final StoryService? service;

  @override
  State<StorytellingCard> createState() => _StorytellingCardState();
}

class _StorytellingCardState extends State<StorytellingCard> {
  late final StoryService _service = widget.service ?? StoryService();
  GeneratedStory? _generated;
  List<String>? _extended;
  bool _opened = false, _loading = false, _failed = false, _storyLoading = true;
  late bool _storyArabic = widget.arabic;
  int _loadVersion = 0;
  int _generationVersion = 0;
  String t(String en, String ar) => widget.arabic ? ar : tr(en);

  @override
  void initState() {
    super.initState();
    _loadStory();
  }

  void _loadStory() {
    final version = ++_loadVersion;
    ExtendedStoryLibrary.paragraphs(widget.siteId, _storyArabic).then((story) {
      if (mounted && version == _loadVersion) {
        setState(() {
          _storyLoading = false;
          _extended = story != null && story.isNotEmpty ? story : null;
        });
      }
    });
  }

  void _changeLanguage(bool arabic) {
    if (_storyArabic == arabic) return;
    _generationVersion++;
    setState(() {
      _loading = false;
      _storyArabic = arabic;
      _extended = null;
      _storyLoading = true;
      _generated = null;
      _failed = false;
    });
    _loadStory();
  }

  @override
  void didUpdateWidget(covariant StorytellingCard oldWidget) {
    super.didUpdateWidget(oldWidget);
    if (oldWidget.siteId != widget.siteId ||
        oldWidget.arabic != widget.arabic) {
      _generationVersion++;
      _loading = false;
      _storyArabic = widget.arabic;
      _extended = null;
      _storyLoading = true;
      _generated = null;
      _opened = false;
      _failed = false;
      _loadStory();
    }
  }

  Future<void> _open({bool generate = false}) async {
    if (_loading) return;
    final request = ++_generationVersion;
    setState(() {
      _opened = true;
      _loading = generate && _service.configured;
      _failed = false;
      _generated = null;
    });
    if (!generate || !_service.configured) return;
    try {
      final story = await _service.generate(widget.siteId, _storyArabic);
      if (mounted && request == _generationVersion) {
        setState(() => _generated = story);
      }
    } catch (_) {
      if (mounted && request == _generationVersion) {
        setState(() {
          _failed = true;
          _generated = null;
        });
      }
    } finally {
      if (mounted && request == _generationVersion) {
        setState(() => _loading = false);
      }
    }
  }

  @override
  void dispose() {
    _service.close();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final colors = Theme.of(context).colorScheme;
    final text = Theme.of(context).textTheme;
    final paragraphs =
        _generated?.paragraphs ?? _extended ?? [widget.story, widget.detail];
    return Container(
      padding: const EdgeInsets.all(20),
      decoration: BoxDecoration(
        color: colors.surfaceContainerLow,
        border: Border.all(color: colors.outlineVariant),
        borderRadius: BorderRadius.circular(24),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              CircleAvatar(
                backgroundColor: colors.primaryContainer,
                child: Icon(
                  Icons.auto_stories_rounded,
                  color: colors.onPrimaryContainer,
                ),
              ),
              const SizedBox(width: 12),
              Expanded(
                child: Text(
                  t('Historical storytelling', 'السرد التاريخي'),
                  style: text.titleLarge?.copyWith(fontWeight: FontWeight.w800),
                ),
              ),
            ],
          ),
          const SizedBox(height: 10),
          Text(
            t(
              'Explore a guided story and listen in your language.',
              'اكتشف قصة إرشادية واستمع إليها بلغتك.',
            ),
            style: text.bodyMedium,
          ),
          if (!_opened) ...[
            const SizedBox(height: 14),
            FilledButton.icon(
              onPressed: () => _open(),
              icon: const Icon(Icons.menu_book_rounded),
              label: Text(
                recordedNarrationSites.contains(widget.siteId)
                    ? t('Open narrated story', 'افتح القصة')
                    : t('Open offline story', 'افتح القصة دون اتصال'),
              ),
            ),
          ] else if (_loading) ...[
            const SizedBox(height: 16),
            const LinearProgressIndicator(),
            const SizedBox(height: 8),
            Text(t('Preparing your story…', 'جارٍ إعداد القصة…')),
          ] else ...[
            const SizedBox(height: 16),
            if (_generated != null)
              Text(
                t(
                  'AI-generated interpretation',
                  'تصور مولّد بالذكاء الاصطناعي',
                ),
                style: text.labelLarge?.copyWith(
                  color: colors.primary,
                  fontWeight: FontWeight.w700,
                ),
              ),
            if (_generated == null &&
                recordedNarrationSites.contains(widget.siteId)) ...[
              const SizedBox(height: 12),
              SegmentedButton<bool>(
                segments: const [
                  ButtonSegment(value: false, label: Text('English')),
                  ButtonSegment(value: true, label: Text('العربية')),
                ],
                selected: {_storyArabic},
                onSelectionChanged:
                    (selection) => _changeLanguage(selection.first),
              ),
            ],
            const SizedBox(height: 6),
            Text(
              _generated?.title ?? widget.title,
              style: text.titleLarge?.copyWith(fontWeight: FontWeight.w800),
            ),
            if (_storyLoading &&
                _generated == null &&
                recordedNarrationSites.contains(widget.siteId))
              const LinearProgressIndicator()
            else if (_generated == null &&
                _extended != null &&
                recordedNarrationSites.contains(widget.siteId))
              RecordedNarration(
                key: ValueKey('${widget.siteId}-$_storyArabic'),
                siteId: widget.siteId,
                arabic: _storyArabic,
              ),
            if (_failed) ...[
              const SizedBox(height: 8),
              Text(
                t(
                  'AI is unavailable. The curated story is shown below.',
                  'الذكاء الاصطناعي غير متاح. تظهر القصة المختارة أدناه.',
                ),
              ),
            ],
            for (final paragraph in paragraphs) ...[
              const SizedBox(height: 10),
              Text(paragraph, style: text.bodyLarge?.copyWith(height: 1.5)),
            ],
            if (_generated != null ||
                !recordedNarrationSites.contains(widget.siteId) ||
                (!_storyLoading && _extended == null))
              ExpansionTile(
                tilePadding: EdgeInsets.zero,
                title: Text(t('Device voice narration', 'السرد بصوت الجهاز')),
                children: [
                  StoryNarration(
                    key: ValueKey(paragraphs.join(' ')),
                    story: paragraphs.join(' '),
                    arabic: _storyArabic,
                  ),
                ],
              ),
            Wrap(
              spacing: 8,
              children: [
                if (_service.configured)
                  TextButton.icon(
                    onPressed: () => _open(generate: true),
                    icon: const Icon(Icons.refresh),
                    label: Text(
                      _generated == null
                          ? t('Generate AI story', 'ولّد قصة بالذكاء الاصطناعي')
                          : t('Generate again', 'ولّد مجددًا'),
                    ),
                  ),
              ],
            ),
            if (_generated != null)
              Text(
                t(
                  'AI-generated stories may contain errors.',
                  'قد تحتوي القصص المولدة على أخطاء.',
                ),
                style: text.bodySmall,
              ),
          ],
        ],
      ),
    );
  }
}
