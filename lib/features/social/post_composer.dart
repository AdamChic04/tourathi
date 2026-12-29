import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';

import '../../core/i18n/translate.dart';
import '../../core/providers/app_provider.dart';
import '../../core/widgets/app_back_leading.dart';
import '../../core/widgets/heritage_design.dart';
import '../../data/models/models.dart';
import '../journal/journal_entry.dart';
import '../journal/journal_repository.dart';
import 'photo_source.dart';
import 'place_field.dart';
import 'social_repository.dart';
import 'social_widgets.dart';

/// Photo, caption, place, share. Closes with true once it is published.
class PostComposer extends StatefulWidget {
  const PostComposer({super.key});
  @override
  State<PostComposer> createState() => _PostComposerState();
}

class _PostComposerState extends State<PostComposer> {
  final _caption = TextEditingController();
  PickedPhoto? _photo;
  Place? _place;
  bool _sending = false;

  @override
  void dispose() {
    _caption.dispose();
    super.dispose();
  }

  bool get _started => _photo != null || _caption.text.trim().isNotEmpty;

  Future<void> _pick() async {
    final photo = await choosePhoto(context);
    if (photo != null && mounted) setState(() => _photo = photo);
  }

  Future<void> _share() async {
    if (_sending || !_started) return;
    setState(() => _sending = true);
    final now = DateTime.now();
    final id = 'j${now.microsecondsSinceEpoch}';
    final journal = JournalRepository.instance;
    try {
      final path =
          _photo == null ? null : await journal.uploadPhoto(id, _photo!.bytes);
      if (_photo != null && path == null) throw StateError('Photo not sent');
      final caption = _caption.text.trim();
      final entry = JournalEntry(
        id: id,
        userId: SocialRepository.instance.myId!,
        title: titleForCaption(caption),
        body: caption,
        visibility: 'shared',
        createdAt: now,
        updatedAt: now,
        placeId: _place?.id,
        placeName: _place?.name,
        photoPath: path,
      );
      if (!await journal.save(entry)) {
        // Do not leave a half-published copy that appears by itself later.
        await journal.discardUnpublished(entry);
        throw StateError('Post not published');
      }
      if (!mounted) return;
      if (context.canPop()) {
        context.pop(true);
      } else {
        context.go('/portal-community');
      }
    } catch (e) {
      if (mounted) {
        setState(() => _sending = false);
        socialFailure(context, e);
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    final ar = context.watch<AppProvider>().isArabic;
    final tone = HeritageTone.of(context);
    return PopScope(
      canPop: !_started || _sending,
      onPopInvokedWithResult: (done, _) async {
        if (done) return;
        final leave = await confirmSheet(
          context,
          title: ar ? 'تجاهل المنشور؟' : tr('Discard this post?'),
          action: ar ? 'تجاهل' : tr('Discard'),
        );
        if (leave && context.mounted) Navigator.of(context).pop();
      },
      child: Scaffold(
        appBar: AppBar(
          leading: appBackLeading(context, to: '/portal-community'),
          title: Text(ar ? 'منشور جديد' : tr('New post')),
          actions: [
            Padding(
              padding: const EdgeInsetsDirectional.only(end: 10),
              child: FilledButton(
                key: const Key('share_post'),
                onPressed: _sending || !_started ? null : _share,
                child: Text(ar ? 'نشر' : tr('Share')),
              ),
            ),
          ],
        ),
        body: Center(
          child: ConstrainedBox(
            constraints: const BoxConstraints(maxWidth: 560),
            child: ListView(
              padding: const EdgeInsets.all(16),
              children: [
                if (_sending) const LinearProgressIndicator(),
                InkWell(
                  borderRadius: BorderRadius.circular(20),
                  onTap: _sending ? null : _pick,
                  child: AspectRatio(
                    aspectRatio: 4 / 5,
                    child: ClipRRect(
                      borderRadius: BorderRadius.circular(20),
                      child:
                          _photo == null
                              ? DecoratedBox(
                                decoration: BoxDecoration(
                                  color: tone.panel.withValues(alpha: .6),
                                ),
                                child: Column(
                                  mainAxisAlignment: MainAxisAlignment.center,
                                  children: [
                                    Icon(
                                      Icons.add_a_photo_outlined,
                                      size: 46,
                                      color: tone.accent,
                                    ),
                                    const SizedBox(height: 10),
                                    Text(
                                      ar ? 'أضف صورة' : tr('Add a photo'),
                                      style:
                                          Theme.of(
                                            context,
                                          ).textTheme.titleMedium,
                                    ),
                                  ],
                                ),
                              )
                              : Stack(
                                fit: StackFit.expand,
                                children: [
                                  Image.memory(
                                    _photo!.bytes,
                                    fit: BoxFit.cover,
                                  ),
                                  PositionedDirectional(
                                    end: 10,
                                    top: 10,
                                    child: IconButton.filled(
                                      tooltip:
                                          ar
                                              ? 'إزالة الصورة'
                                              : tr('Remove photo'),
                                      onPressed:
                                          _sending
                                              ? null
                                              : () =>
                                                  setState(() => _photo = null),
                                      icon: const Icon(Icons.close_rounded),
                                    ),
                                  ),
                                ],
                              ),
                    ),
                  ),
                ),
                const SizedBox(height: 16),
                TextField(
                  key: const Key('post_caption'),
                  controller: _caption,
                  enabled: !_sending,
                  maxLength: 1000,
                  minLines: 3,
                  maxLines: 8,
                  onChanged: (_) => setState(() {}),
                  decoration: InputDecoration(
                    hintText: ar ? 'اكتب وصفًا…' : tr('Write a caption…'),
                  ),
                ),
                PlaceField(
                  place: _place,
                  onChanged: (p) => setState(() => _place = p),
                ),
                const SizedBox(height: 8),
                Text(
                  ar
                      ? 'يراه كل من لديه حساب في تراثي مع اسمك وصورتك. للذكريات الخاصة استخدم مذكرات السفر.'
                      : tr(
                        'Everyone with a TouRathi account can see it, with your name and picture. For private memories use the travel journal.',
                      ),
                  style: Theme.of(context).textTheme.bodySmall,
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}
