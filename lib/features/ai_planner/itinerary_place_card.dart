import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:url_launcher/url_launcher.dart';

import '../../core/i18n/translate.dart';
import '../../core/theme/app_colors.dart';
import '../../core/widgets/ai_picture_label.dart';
import '../../data/models/models.dart';
import '../../data/services/place_map_links.dart';
import '../../core/theme/app_typography.dart';

class ItineraryPlaceCard extends StatefulWidget {
  const ItineraryPlaceCard({
    super.key,
    required this.place,
    required this.isArabic,
  });

  final Place place;
  final bool isArabic;

  @override
  State<ItineraryPlaceCard> createState() => _ItineraryPlaceCardState();
}

class _ItineraryPlaceCardState extends State<ItineraryPlaceCard> {
  Future<void> _open(Uri? uri) async {
    try {
      if (uri != null &&
          await launchUrl(uri, mode: LaunchMode.externalApplication)) {
        return;
      }
    } catch (_) {
      // Report launch failures in the screen.
    }
    if (!mounted) return;
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        content: Text(
          widget.isArabic ? 'تعذر فتح الرابط' : tr('Could not open the link'),
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final place = widget.place;
    final ar = widget.isArabic;
    final theme = Theme.of(context);
    final colors = theme.colorScheme;
    final description = ar ? place.descriptionAr : tr(place.description);
    final name = ar ? place.nameAr : place.name;
    final location = ar ? place.locationAr : tr(place.location);
    final category = placeCategoryLabel(place.category, ar);
    return Padding(
      padding: const EdgeInsets.only(bottom: 14),
      child: Material(
        color: colors.surface,
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(20),
          side: BorderSide(color: colors.outlineVariant.withValues(alpha: .65)),
        ),
        clipBehavior: Clip.antiAlias,
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            SizedBox(
              height: 174,
              child: Stack(
                fit: StackFit.expand,
                children: [
                  if (place.imageUrl.isNotEmpty)
                    Image.asset(
                      place.imageUrl,
                      fit: BoxFit.cover,
                      errorBuilder: (_, __, ___) => const _PhotoFallback(),
                    )
                  else
                    const _PhotoFallback(),
                  const DecoratedBox(
                    decoration: BoxDecoration(
                      gradient: LinearGradient(
                        begin: Alignment.topCenter,
                        end: Alignment.bottomCenter,
                        colors: [Color(0x17000000), Color(0xD9000000)],
                        stops: [0.25, 1],
                      ),
                    ),
                  ),
                  PositionedDirectional(
                    top: 12,
                    start: 12,
                    child: _PhotoTag(
                      icon: _categoryIcon(place.category),
                      label: category,
                    ),
                  ),
                  if (place.photoLabel(ar) case final label?)
                    PositionedDirectional(
                      top: 13,
                      end: 12,
                      child: AiPictureLabel(isArabic: ar, label: label),
                    ),
                  PositionedDirectional(
                    start: 15,
                    end: 15,
                    bottom: 13,
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          name,
                          maxLines: 2,
                          overflow: TextOverflow.ellipsis,
                          style: const TextStyle(
                            color: Colors.white,
                            fontFamily: AppTypography.displayFont,
                            fontFamilyFallback: AppTypography.displayFallback,
                            fontSize: 21,
                            height: 1.15,
                            fontWeight: FontWeight.w800,
                          ),
                        ),
                        const SizedBox(height: 4),
                        Row(
                          children: [
                            const Icon(
                              Icons.place_outlined,
                              size: 15,
                              color: Colors.white70,
                            ),
                            const SizedBox(width: 4),
                            Expanded(
                              child: Text(
                                location,
                                maxLines: 1,
                                overflow: TextOverflow.ellipsis,
                                style: const TextStyle(
                                  color: Colors.white70,
                                  fontSize: 12,
                                  fontWeight: FontWeight.w600,
                                ),
                              ),
                            ),
                          ],
                        ),
                      ],
                    ),
                  ),
                ],
              ),
            ),
            Padding(
              padding: const EdgeInsets.fromLTRB(14, 13, 14, 10),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    _briefDescription(description),
                    maxLines: 4,
                    overflow: TextOverflow.ellipsis,
                    style: theme.textTheme.bodyMedium?.copyWith(height: 1.45),
                  ),
                  const SizedBox(height: 10),
                  Row(
                    children: [
                      Expanded(
                        child: TextButton.icon(
                          onPressed:
                              () => context.push(
                                '/place/${Uri.encodeComponent(place.id)}',
                              ),
                          icon: const Icon(
                            Icons.info_outline_rounded,
                            size: 17,
                          ),
                          label: Text(
                            ar ? 'تفاصيل المكان' : tr('Place details'),
                          ),
                        ),
                      ),
                      Expanded(
                        child: FilledButton.tonalIcon(
                          onPressed:
                              () => _open(PlaceMapLinks.directions(place)),
                          icon: const Icon(Icons.directions_rounded, size: 18),
                          label: Text(ar ? 'الاتجاهات' : tr('Directions')),
                        ),
                      ),
                    ],
                  ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}

String _briefDescription(String description) {
  final text = description.trim();
  if (text.length <= 200) return text;
  final endings = RegExp(r'[.!?؟](?:\s|$)').allMatches(text);
  var end = 0;
  for (final match in endings) {
    if (match.end > 220) break;
    end = match.end;
  }
  return end > 0 ? text.substring(0, end).trim() : text;
}

class _PhotoFallback extends StatelessWidget {
  const _PhotoFallback();
  @override
  Widget build(BuildContext context) => const ColoredBox(
    color: AppColors.forest,
    child: Center(
      child: Icon(Icons.landscape_outlined, size: 48, color: Colors.white54),
    ),
  );
}

class _PhotoTag extends StatelessWidget {
  const _PhotoTag({required this.icon, required this.label});
  final IconData icon;
  final String label;
  @override
  Widget build(BuildContext context) => Container(
    padding: const EdgeInsets.symmetric(horizontal: 9, vertical: 6),
    decoration: BoxDecoration(
      color: const Color(0xB8174033),
      borderRadius: BorderRadius.circular(20),
    ),
    child: Row(
      mainAxisSize: MainAxisSize.min,
      children: [
        Icon(icon, color: Colors.white, size: 14),
        const SizedBox(width: 5),
        Text(
          label,
          style: const TextStyle(
            color: Colors.white,
            fontSize: 12,
            fontWeight: FontWeight.w700,
          ),
        ),
      ],
    ),
  );
}

String placeCategoryLabel(String category, bool ar) => switch (category) {
  'all' => ar ? 'الكل' : tr('All'),
  'heritage' => ar ? 'تراث' : tr('Heritage'),
  'museums' => ar ? 'متاحف' : tr('Museums'),
  'religious' => ar ? 'معالم دينية' : tr('Religious sites'),
  'hiking' => ar ? 'طبيعة ومشي' : tr('Nature & trails'),
  'adventure' => ar ? 'مغامرة' : tr('Adventure'),
  'food' => ar ? 'طعام محلي' : tr('Local food'),
  _ => category,
};

IconData _categoryIcon(String category) => switch (category) {
  'heritage' => Icons.account_balance_outlined,
  'museums' => Icons.museum_outlined,
  'religious' => Icons.temple_hindu_outlined,
  'hiking' => Icons.terrain_rounded,
  'adventure' => Icons.hiking_rounded,
  'food' => Icons.restaurant_outlined,
  _ => Icons.place_outlined,
};
