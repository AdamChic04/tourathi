import 'package:flutter/material.dart';

import '../../core/i18n/translate.dart';
import '../../core/widgets/ai_picture_label.dart';
import '../../data/models/models.dart';

/// A compact, image-led destination selector for the map and itinerary.
class MapDestinationCard extends StatelessWidget {
  const MapDestinationCard({
    super.key,
    required this.place,
    required this.arabic,
    required this.selected,
    required this.onTap,
    this.number,
    this.distance,
  });

  final Place place;
  final bool arabic;
  final bool selected;
  final VoidCallback onTap;
  final int? number;
  final String? distance;

  @override
  Widget build(BuildContext context) {
    final colors = Theme.of(context).colorScheme;
    final name = arabic ? place.nameAr : place.name;
    final location =
        distance ??
        (arabic
            ? place.locationAr
            : '${place.sourceData['governorate'] ?? place.location}');
    final fallback = ColoredBox(
      color: colors.primaryContainer,
      child: Center(
        child: Icon(
          Icons.landscape_rounded,
          color: colors.onPrimaryContainer,
          size: 34,
        ),
      ),
    );
    return SizedBox(
      width: 222,
      child: Semantics(
        selected: selected,
        button: true,
        child: Material(
          color: colors.surface,
          shape: RoundedRectangleBorder(
            borderRadius: BorderRadius.circular(18),
            side: BorderSide(
              color: selected ? colors.primary : colors.outlineVariant,
              width: selected ? 2 : 1,
            ),
          ),
          clipBehavior: Clip.antiAlias,
          child: InkWell(
            onTap: onTap,
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                SizedBox(
                  height: 84,
                  child: Stack(
                    fit: StackFit.expand,
                    children: [
                      if (place.imageUrl.startsWith('assets/'))
                        Image.asset(
                          place.imageUrl,
                          fit: BoxFit.cover,
                          errorBuilder: (_, __, ___) => fallback,
                        )
                      else
                        fallback,
                      if (place.photoLabel(arabic) case final label?)
                        PositionedDirectional(
                          end: 6,
                          bottom: 6,
                          child: AiPictureLabel(isArabic: arabic, label: label),
                        ),
                      if (number != null || selected)
                        PositionedDirectional(
                          top: 8,
                          start: 8,
                          child: Container(
                            padding: const EdgeInsets.symmetric(
                              horizontal: 8,
                              vertical: 4,
                            ),
                            decoration: BoxDecoration(
                              color: colors.primary,
                              borderRadius: BorderRadius.circular(20),
                            ),
                            child:
                                number != null
                                    ? Text(
                                      '$number',
                                      style: TextStyle(
                                        color: colors.onPrimary,
                                        fontWeight: FontWeight.bold,
                                      ),
                                    )
                                    : Icon(
                                      Icons.check_rounded,
                                      size: 16,
                                      color: colors.onPrimary,
                                    ),
                          ),
                        ),
                    ],
                  ),
                ),
                Expanded(
                  child: Padding(
                    padding: const EdgeInsets.symmetric(
                      horizontal: 12,
                      vertical: 8,
                    ),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      mainAxisAlignment: MainAxisAlignment.center,
                      children: [
                        Text(
                          name,
                          maxLines: 1,
                          overflow: TextOverflow.ellipsis,
                          style: Theme.of(
                            context,
                          ).textTheme.titleSmall?.copyWith(
                            fontWeight: FontWeight.w800,
                            color: colors.onSurface,
                          ),
                        ),
                        const SizedBox(height: 4),
                        Row(
                          children: [
                            Icon(
                              Icons.location_on_outlined,
                              size: 15,
                              color: colors.primary,
                            ),
                            const SizedBox(width: 4),
                            Expanded(
                              child: Text(
                                location,
                                maxLines: 1,
                                overflow: TextOverflow.ellipsis,
                                style: Theme.of(context).textTheme.labelMedium
                                    ?.copyWith(color: colors.onSurfaceVariant),
                              ),
                            ),
                          ],
                        ),
                      ],
                    ),
                  ),
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}

class MapSelectedDestinationCard extends StatelessWidget {
  const MapSelectedDestinationCard({
    super.key,
    required this.place,
    required this.arabic,
    required this.favorite,
    required this.onFavorite,
    required this.onDetails,
    required this.onNavigate,
  });
  final Place place;
  final bool arabic, favorite;
  final VoidCallback onFavorite, onDetails, onNavigate;

  @override
  Widget build(BuildContext context) {
    final colors = Theme.of(context).colorScheme;
    final theme = Theme.of(context);
    return Padding(
      padding: const EdgeInsets.fromLTRB(12, 8, 12, 4),
      child: Material(
        color: colors.surfaceContainerLow,
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(20),
          side: BorderSide(color: colors.outlineVariant),
        ),
        child: Padding(
          padding: const EdgeInsets.all(10),
          child: Row(
            children: [
              ClipRRect(
                borderRadius: BorderRadius.circular(13),
                child: SizedBox(
                  width: 66,
                  height: 66,
                  child:
                      place.imageUrl.startsWith('assets/')
                          ? AiPictureFrame(
                            show: place.hasIllustrativeImage,
                            isArabic: arabic,
                            compact: true,
                            child: Image.asset(
                              place.imageUrl,
                              fit: BoxFit.cover,
                              errorBuilder:
                                  (_, __, ___) =>
                                      const Icon(Icons.landscape_rounded),
                            ),
                          )
                          : Icon(
                            Icons.landscape_rounded,
                            color: colors.primary,
                          ),
                ),
              ),
              const SizedBox(width: 12),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      arabic ? place.nameAr : place.name,
                      maxLines: 1,
                      overflow: TextOverflow.ellipsis,
                      style: theme.textTheme.titleMedium?.copyWith(
                        fontWeight: FontWeight.w800,
                      ),
                    ),
                    Text(
                      arabic ? place.locationAr : tr(place.location),
                      maxLines: 1,
                      overflow: TextOverflow.ellipsis,
                      style: theme.textTheme.bodySmall?.copyWith(
                        color: colors.onSurfaceVariant,
                      ),
                    ),
                    Wrap(
                      spacing: 5,
                      children: [
                        TextButton(
                          onPressed: onDetails,
                          child: Text(arabic ? 'التفاصيل' : tr('Details')),
                        ),
                        TextButton.icon(
                          onPressed: onNavigate,
                          icon: const Icon(Icons.navigation_outlined, size: 16),
                          label: Text(arabic ? 'الملاحة' : tr('Navigate')),
                        ),
                      ],
                    ),
                  ],
                ),
              ),
              IconButton(
                tooltip: arabic ? 'المفضلة' : tr('Favorite'),
                onPressed: onFavorite,
                icon: Icon(
                  favorite ? Icons.favorite : Icons.favorite_border_rounded,
                  color: colors.primary,
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
