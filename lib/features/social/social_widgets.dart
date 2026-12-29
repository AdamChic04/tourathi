import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';

import '../../core/auth/sign_in_gate.dart';
import '../../core/i18n/translate.dart';
import '../../core/theme/app_colors.dart';
import '../../core/widgets/heritage_design.dart';
import '../../core/words.dart';
import 'social_repository.dart';

/// "5 min", "3 h", "2 d", then the date.
String timeAgo(DateTime at, bool ar) {
  final d = DateTime.now().difference(at);
  if (d.inMinutes < 1) return ar ? 'الآن' : tr('now');
  if (d.inHours < 1)
    return ar ? 'قبل ${d.inMinutes} د' : tr('{0} min', [d.inMinutes]);
  if (d.inDays < 1) return ar ? 'قبل ${d.inHours} س' : '${d.inHours} h';
  if (d.inDays < 7) return ar ? 'قبل ${d.inDays} ي' : '${d.inDays} d';
  return '${at.day}/${at.month}/${at.year}';
}

/// What to say when something did not work.
void socialFailure(BuildContext context, Object error) {
  if (error is FormatException) {
    showNotice(
      context,
      'Choose a JPG, PNG or WebP photo under 10 MB.',
      'اختر صورة JPG أو PNG أو WebP أقل من ١٠ ميغابايت.',
    );
  } else if (SocialRepository.notInstalled(error)) {
    showNotice(
      context,
      'This part of TouRathi is not switched on yet.',
      'هذا الجزء من تراثي لم يُفعّل بعد.',
    );
  } else {
    showNotice(
      context,
      'That did not work. Check your connection and try again.',
      'تعذر ذلك. تحقق من الاتصال وحاول مجددًا.',
    );
  }
}

/// A photo that only people who may see it can open.
class PrivatePhoto extends StatelessWidget {
  const PrivatePhoto({
    super.key,
    required this.bucket,
    required this.path,
    this.fit = BoxFit.cover,
  });
  final String bucket, path;
  final BoxFit fit;

  @override
  Widget build(BuildContext context) {
    final tone = HeritageTone.of(context);
    Widget still(IconData? icon) => ColoredBox(
      color: tone.panel,
      child: Center(
        child:
            icon == null
                ? const SizedBox.shrink()
                : Icon(icon, color: tone.accent, size: 34),
      ),
    );
    return FutureBuilder<String>(
      future: SocialRepository.instance.photoUrl(bucket, path),
      builder: (context, s) {
        if (s.hasError) return still(Icons.image_not_supported_outlined);
        if (!s.hasData) return still(null);
        return Image.network(
          s.data!,
          fit: fit,
          gaplessPlayback: true,
          errorBuilder:
              (_, __, ___) => still(Icons.image_not_supported_outlined),
        );
      },
    );
  }
}

class SocialAvatar extends StatelessWidget {
  const SocialAvatar(this.profile, {super.key, this.radius = 20});
  final SocialProfile profile;
  final double radius;

  @override
  Widget build(BuildContext context) {
    final tone = HeritageTone.of(context);
    final letter = profile.name.characters.firstOrNull?.toUpperCase() ?? '?';
    return ExcludeSemantics(
      child: ClipOval(
        child: SizedBox.square(
          dimension: radius * 2,
          child:
              profile.avatarPath == null
                  ? ColoredBox(
                    color: tone.panel,
                    child: Center(
                      child: Text(
                        letter,
                        style: TextStyle(
                          color: tone.accent,
                          fontWeight: FontWeight.w700,
                          fontSize: radius * .85,
                        ),
                      ),
                    ),
                  )
                  : PrivatePhoto(
                    bucket: 'profile-avatars',
                    path: profile.avatarPath!,
                  ),
        ),
      ),
    );
  }
}

/// The ring around a picture: coloured for new stories, grey for watched ones.
class StoryRing extends StatelessWidget {
  const StoryRing({super.key, required this.child, required this.seen});
  final Widget child;
  final bool seen;

  @override
  Widget build(BuildContext context) => Container(
    padding: const EdgeInsets.all(3),
    decoration: BoxDecoration(
      shape: BoxShape.circle,
      gradient: seen ? null : AppColors.goldShimmer,
      color: seen ? Theme.of(context).colorScheme.outlineVariant : null,
    ),
    child: Container(
      padding: const EdgeInsets.all(3),
      decoration: BoxDecoration(
        shape: BoxShape.circle,
        color: Theme.of(context).scaffoldBackgroundColor,
      ),
      child: child,
    ),
  );
}

class PersonTile extends StatelessWidget {
  const PersonTile(this.profile, {super.key, this.onTap, this.trailing});
  final SocialProfile profile;
  final VoidCallback? onTap;
  final Widget? trailing;

  @override
  Widget build(BuildContext context) => ListTile(
    leading: SocialAvatar(profile, radius: 22),
    title: Text(
      profile.name,
      maxLines: 1,
      overflow: TextOverflow.ellipsis,
      style: const TextStyle(fontWeight: FontWeight.w700),
    ),
    subtitle: Text(
      '@${profile.username}',
      textDirection: TextDirection.ltr,
      textAlign:
          Directionality.of(context) == TextDirection.rtl
              ? TextAlign.right
              : TextAlign.left,
    ),
    trailing: trailing,
    onTap: onTap ?? () => openProfile(context, profile.id),
  );
}

void openProfile(BuildContext context, String id) =>
    context.push(id == SocialRepository.instance.myId ? '/profile' : '/u/$id');

/// An icon, a sentence and one thing to do.
class SocialEmpty extends StatelessWidget {
  const SocialEmpty({
    super.key,
    required this.icon,
    required this.title,
    this.detail,
    this.action,
  });
  final IconData icon;
  final String title;
  final String? detail;
  final Widget? action;

  @override
  Widget build(BuildContext context) => Padding(
    padding: const EdgeInsets.symmetric(horizontal: 30, vertical: 44),
    child: Column(
      children: [
        Icon(icon, size: 48, color: HeritageTone.of(context).accent),
        const SizedBox(height: 14),
        Text(
          title,
          textAlign: TextAlign.center,
          style: Theme.of(context).textTheme.titleLarge,
        ),
        if (detail != null) ...[
          const SizedBox(height: 6),
          Text(detail!, textAlign: TextAlign.center),
        ],
        if (action != null) ...[const SizedBox(height: 18), action!],
      ],
    ),
  );
}

/// The list could not be loaded.
class SocialRetry extends StatelessWidget {
  const SocialRetry({super.key, required this.error, required this.onRetry});
  final Object error;
  final VoidCallback onRetry;

  @override
  Widget build(BuildContext context) {
    final off = SocialRepository.notInstalled(error);
    return SocialEmpty(
      icon: off ? Icons.construction_rounded : Icons.cloud_off_outlined,
      title:
          off
              ? context.say(
                'This part is not switched on yet',
                'هذا الجزء لم يُفعّل بعد',
              )
              : context.say('Could not load this', 'تعذر التحميل'),
      detail:
          off
              ? context.say('Please come back soon.', 'يرجى العودة لاحقًا.')
              : context.say(
                'Check your connection and try again.',
                'تحقق من الاتصال وحاول مجددًا.',
              ),
      action: OutlinedButton.icon(
        onPressed: onRetry,
        icon: const Icon(Icons.refresh_rounded),
        label: Text(context.say('Try again', 'إعادة المحاولة')),
      ),
    );
  }
}

Future<bool> confirmSheet(
  BuildContext context, {
  required String title,
  String? detail,
  required String action,
}) async =>
    await showDialog<bool>(
      context: context,
      builder:
          (d) => AlertDialog(
            title: Text(title),
            content: detail == null ? null : Text(detail),
            actions: [
              TextButton(
                onPressed: () => Navigator.pop(d, false),
                child: Text(context.say('Cancel', 'إلغاء')),
              ),
              FilledButton(
                onPressed: () => Navigator.pop(d, true),
                child: Text(action),
              ),
            ],
          ),
    ) ??
    false;

/// Asks for a reason and sends the report to the administrators.
Future<void> reportContent(BuildContext context, String type, String id) async {
  final reasons = <(String, String, String)>[
    ('spam', 'Spam or advertising', 'إزعاج أو إعلان'),
    ('harassment', 'Harassment or hate', 'مضايقة أو كراهية'),
    ('unsafe', 'Dangerous or inappropriate', 'خطر أو غير لائق'),
    ('misinformation', 'False information', 'معلومات خاطئة'),
    ('privacy', 'Shares private information', 'ينشر معلومات خاصة'),
    ('other', 'Something else', 'سبب آخر'),
  ];
  final reason = await showModalBottomSheet<String>(
    context: context,
    showDragHandle: true,
    useSafeArea: true,
    isScrollControlled: true,
    builder:
        (s) => SingleChildScrollView(
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              Text(
                context.say('Why are you reporting this?', 'ما سبب البلاغ؟'),
                style: Theme.of(context).textTheme.titleLarge,
              ),
              for (final r in reasons)
                ListTile(
                  title: Text(context.say(r.$2, r.$3)),
                  onTap: () => Navigator.pop(s, r.$1),
                ),
              const SizedBox(height: 12),
            ],
          ),
        ),
  );
  if (reason == null || !context.mounted) return;
  try {
    await SocialRepository.instance.report(type, id, reason);
    if (context.mounted) {
      showNotice(
        context,
        'Thank you. The TouRathi team will review it.',
        'شكرًا لك. سيراجعه فريق تراثي.',
      );
    }
  } catch (e) {
    if (context.mounted) socialFailure(context, e);
  }
}

/// Blocks after asking. True when the person is now blocked.
Future<bool> blockPerson(BuildContext context, SocialProfile who) async {
  final sure = await confirmSheet(
    context,
    title: context.say(tr('Block {0}?', [who.name]), 'حظر ${who.name}؟'),
    detail: context.say(
      'You will not see each other’s posts, stories or profiles and cannot message each other. They are not told.',
      'لن يرى أي منكما منشورات الآخر أو قصصه أو ملفه، ولن تتمكنا من المراسلة. لن يصله إشعار بذلك.',
    ),
    action: context.say('Block', 'حظر'),
  );
  if (!sure || !context.mounted) return false;
  try {
    await SocialRepository.instance.block(who.id, true);
    if (context.mounted) showNotice(context, 'Blocked.', 'تم الحظر.');
    return true;
  } catch (e) {
    if (context.mounted) socialFailure(context, e);
    return false;
  }
}
