import 'package:flutter/material.dart';

import '../i18n/translate.dart';

/// Says that a picture was made with AI, so nobody takes it for a real photo.
/// [compact] is for thumbnails, where only two letters fit.
class AiPictureLabel extends StatelessWidget {
  const AiPictureLabel({
    super.key,
    required this.isArabic,
    this.compact = false,
    this.label,
  });
  final bool isArabic;
  final bool compact;

  /// Other wording, for a real photo that does not show the named place.
  final String? label;

  static String text(bool isArabic) =>
      isArabic ? 'صورة بالذكاء الاصطناعي' : tr('AI-made picture');

  @override
  Widget build(BuildContext context) => Semantics(
    label: label ?? text(isArabic),
    excludeSemantics: true,
    child: Container(
      padding: EdgeInsets.symmetric(
        horizontal: compact ? 5 : 8,
        vertical: compact ? 2 : 4,
      ),
      decoration: BoxDecoration(
        color: const Color(0xF0211A15),
        borderRadius: BorderRadius.circular(compact ? 6 : 8),
      ),
      child: Text(
        label ?? (compact ? 'AI' : text(isArabic)),
        maxLines: 1,
        overflow: TextOverflow.ellipsis,
        style: TextStyle(
          color: Colors.white,
          fontSize: compact ? 10 : 12,
          fontWeight: FontWeight.w700,
        ),
      ),
    ),
  );
}

/// Puts the label in a corner of [child] when [show] is true.
class AiPictureFrame extends StatelessWidget {
  const AiPictureFrame({
    super.key,
    required this.show,
    required this.isArabic,
    required this.child,
    this.compact = false,
  });
  final bool show;
  final bool isArabic;
  final bool compact;
  final Widget child;

  @override
  Widget build(BuildContext context) =>
      !show
          ? child
          : Stack(
            fit: StackFit.expand,
            children: [
              child,
              PositionedDirectional(
                end: compact ? 3 : 8,
                bottom: compact ? 3 : 8,
                child: AiPictureLabel(isArabic: isArabic, compact: compact),
              ),
            ],
          );
}
