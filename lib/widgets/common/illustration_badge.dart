import 'package:flutter/material.dart';

/// Small disclosure shown over generated place illustrations.
class IllustrationBadge extends StatelessWidget {
  const IllustrationBadge({super.key, required this.isArabic});

  final bool isArabic;

  @override
  Widget build(BuildContext context) => Semantics(
    label:
        isArabic
            ? 'صورة توضيحية مولدة بالذكاء الاصطناعي وليست صورة حقيقية للمكان'
            : 'AI-generated illustration, not a real photo of the place',
    child: ExcludeSemantics(
      child: Container(
        padding: const EdgeInsets.symmetric(horizontal: 9, vertical: 6),
        decoration: BoxDecoration(
          color: const Color(0xD91B1713),
          borderRadius: BorderRadius.circular(18),
        ),
        child: Row(
          mainAxisSize: MainAxisSize.min,
          children: [
            const Icon(
              Icons.auto_awesome_outlined,
              size: 13,
              color: Colors.white,
            ),
            const SizedBox(width: 5),
            Text(
              isArabic ? 'صورة توضيحية بالذكاء الاصطناعي' : 'AI illustration',
              style: const TextStyle(
                color: Colors.white,
                fontSize: 10,
                fontWeight: FontWeight.w700,
              ),
            ),
          ],
        ),
      ),
    ),
  );
}
