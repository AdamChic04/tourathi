import 'package:flutter/material.dart';

import '../theme/app_colors.dart';
import '../theme/app_typography.dart';

/// TouRathi's visual identity: deep cedar green, gold and serif headings.
///
/// These constants are the fixed dark palette, for photo overlays and the
/// organizer and admin workspaces. Everything else uses [HeritageTone], which
/// follows the light/dark setting.
class Heritage {
  Heritage._();
  static const forest = Color(0xFF112F29);
  static const deep = Color(0xFF0C211D);
  static const panel = Color(0xFF213D33);
  static const gold = Color(0xFFE8C58A);
  static const cream = Color(0xFFFFF4DE);
  static const muted = Color(0xFFD0D8CB);

  static const petra = 'assets/images/places/maan-petra.webp';
  static const rum = 'assets/images/places/maan-wadi-rum.webp';
  static const jerash = 'assets/images/places/jerash-roman-city.webp';
  static const dana = 'assets/images/places/tafilah-dana.webp';
  static const cardo = 'assets/images/places/jerash-cardo.webp';
  static const littlePetra = 'assets/images/places/maan-little-petra.webp';

  static TextStyle heading(bool ar, double size) => AppTypography.display(
    fontSize: size,
    fontWeight: ar ? FontWeight.w700 : FontWeight.w600,
    color: cream,
  );
  static const body = TextStyle(color: muted, fontSize: 13, height: 1.4);
  static const label = TextStyle(
    color: gold,
    fontSize: 11,
    fontWeight: FontWeight.w700,
    letterSpacing: 1.1,
  );
  static BoxDecoration panelDecoration({double radius = 22}) => BoxDecoration(
    gradient: const LinearGradient(
      begin: Alignment.topLeft,
      end: Alignment.bottomRight,
      colors: [Color(0xFF30483B), Color(0xFF152B25)],
    ),
    borderRadius: BorderRadius.circular(radius),
    border: Border.all(color: gold.withValues(alpha: .30)),
    boxShadow: const [
      BoxShadow(
        color: Color(0x33000000),
        blurRadius: 14,
        offset: Offset(0, 5),
      ),
    ],
  );
  static ButtonStyle get goldButton => FilledButton.styleFrom(
    backgroundColor: gold,
    foregroundColor: deep,
    shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(24)),
    padding: const EdgeInsets.symmetric(horizontal: 18, vertical: 13),
  );
}

/// The same identity in the current light or dark setting.
class HeritageTone {
  const HeritageTone._(this.dark);
  factory HeritageTone.of(BuildContext context) =>
      HeritageTone._(Theme.of(context).brightness == Brightness.dark);

  final bool dark;

  Color get page => dark ? Heritage.deep : const Color(0xFFF6F3EA);
  Color get panel => dark ? Heritage.panel : const Color(0xFFEFE7D3);
  Color get ink => dark ? Heritage.cream : AppColors.darkCharcoal;
  Color get muted => dark ? Heritage.muted : const Color(0xFF5E6257);

  /// Icons, links and small labels.
  Color get accent => dark ? Heritage.gold : const Color(0xFF80591B);

  TextStyle heading(bool ar, double size) =>
      Heritage.heading(ar, size).copyWith(color: ink);
  TextStyle get body => Heritage.body.copyWith(color: muted);
  TextStyle get label => Heritage.label.copyWith(color: accent);

  BoxDecoration panelDecoration({double radius = 22}) =>
      dark
          ? Heritage.panelDecoration(radius: radius)
          : BoxDecoration(
            color: AppColors.ivoryWhite,
            borderRadius: BorderRadius.circular(radius),
            border: Border.all(color: const Color(0xFFDCCFAF)),
            boxShadow: const [
              BoxShadow(
                color: Color(0x14000000),
                blurRadius: 12,
                offset: Offset(0, 4),
              ),
            ],
          );
}

class HeritageBackdrop extends StatelessWidget {
  const HeritageBackdrop({super.key, required this.child, this.tone});
  final Widget child;

  /// Follows the light/dark setting when given; always dark otherwise.
  final HeritageTone? tone;
  @override
  Widget build(BuildContext context) => DecoratedBox(
    decoration: BoxDecoration(
      gradient: LinearGradient(
        begin: Alignment.topLeft,
        end: Alignment.bottomRight,
        colors:
            tone?.dark ?? true
                ? const [Heritage.forest, Heritage.deep, Color(0xFF3A3224)]
                : const [
                  Color(0xFFF9F6EE),
                  Color(0xFFF6F3EA),
                  Color(0xFFEFE4CB),
                ],
      ),
    ),
    child: child,
  );
}

class HeritagePhotoCard extends StatelessWidget {
  const HeritagePhotoCard({
    super.key,
    required this.photo,
    required this.title,
    required this.onTap,
    required this.arabic,
    this.subtitle = '',
    this.eyebrow = '',
    this.icon = Icons.arrow_forward_rounded,
    this.height = 150,
    this.cta,
  });
  final String photo, title, subtitle, eyebrow;
  final VoidCallback onTap;
  final bool arabic;
  final IconData icon;
  final double height;
  final String? cta;
  @override
  Widget build(BuildContext context) => Semantics(
    button: true,
    label: title,
    child: Container(
      height: height,
      decoration: Heritage.panelDecoration(radius: 24),
      child: ClipRRect(
        borderRadius: BorderRadius.circular(23),
        child: Material(
          color: Heritage.panel,
          child: InkWell(
            onTap: onTap,
            child: Stack(
              fit: StackFit.expand,
              children: [
                Image.asset(
                  photo,
                  fit: BoxFit.cover,
                  errorBuilder:
                      (_, __, ___) => const ColoredBox(color: Heritage.panel),
                ),
                const DecoratedBox(
                  decoration: BoxDecoration(
                    gradient: LinearGradient(
                      begin: Alignment.topCenter,
                      end: Alignment.bottomCenter,
                      colors: [
                        Color(0x25000000),
                        Color(0x300B201B),
                        Color(0xF0091D18),
                      ],
                      stops: [0, .25, 1],
                    ),
                  ),
                ),
                Padding(
                  padding: const EdgeInsets.all(15),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    mainAxisAlignment: MainAxisAlignment.end,
                    children: [
                      if (eyebrow.isNotEmpty)
                        Container(
                          padding: const EdgeInsets.symmetric(
                            horizontal: 10,
                            vertical: 4,
                          ),
                          decoration: BoxDecoration(
                            color: Heritage.deep.withValues(alpha: .78),
                            borderRadius: BorderRadius.circular(12),
                          ),
                          child: Text(
                            eyebrow,
                            style: Heritage.label,
                            maxLines: 1,
                            overflow: TextOverflow.ellipsis,
                          ),
                        ),
                      const Spacer(),
                      Text(
                        title,
                        style: Heritage.heading(arabic, height >= 230 ? 32 : 19),
                        maxLines: height >= 230 ? 3 : 2,
                        overflow: TextOverflow.ellipsis,
                      ),
                      if (subtitle.isNotEmpty) ...[
                        const SizedBox(height: 5),
                        Text(
                          subtitle,
                          style: Heritage.body,
                          maxLines: 2,
                          overflow: TextOverflow.ellipsis,
                        ),
                      ],
                      const SizedBox(height: 9),
                      Row(
                        children: [
                          if (cta != null)
                            Expanded(
                              child: Align(
                                alignment: AlignmentDirectional.centerStart,
                                child: Container(
                                  padding: const EdgeInsets.symmetric(
                                    horizontal: 13,
                                    vertical: 7,
                                  ),
                                  decoration: BoxDecoration(
                                    color: Heritage.gold,
                                    borderRadius: BorderRadius.circular(20),
                                  ),
                                  child: Text(
                                    cta!,
                                    style: const TextStyle(
                                      color: Heritage.deep,
                                      fontWeight: FontWeight.w700,
                                      fontSize: 12,
                                    ),
                                    maxLines: 1,
                                    overflow: TextOverflow.ellipsis,
                                  ),
                                ),
                              ),
                            )
                          else
                            const Spacer(),
                          const SizedBox(width: 8),
                          Icon(icon, color: Heritage.gold, size: 22),
                        ],
                      ),
                    ],
                  ),
                ),
              ],
            ),
          ),
        ),
      ),
    ),
  );
}

class HeritageNav extends StatelessWidget {
  const HeritageNav({
    super.key,
    required this.index,
    required this.onSelect,
    required this.items,
  });
  final int index;
  final ValueChanged<int> onSelect;
  final List<(IconData, String)> items;
  @override
  Widget build(BuildContext context) {
    final tone = HeritageTone.of(context);
    return ColoredBox(
      color: tone.page,
      child: SafeArea(
        top: false,
        child: Padding(
          padding: const EdgeInsets.fromLTRB(10, 8, 10, 6),
          child: Container(
            padding: const EdgeInsets.all(5),
            decoration: tone.panelDecoration(radius: 25),
            child: Row(
              children: [
                for (var i = 0; i < items.length; i++)
                  Expanded(
                    child: Semantics(
                      selected: i == index,
                      button: true,
                      child: Material(
                        color: Colors.transparent,
                        child: InkWell(
                          borderRadius: BorderRadius.circular(19),
                          onTap: () => onSelect(i),
                          child: AnimatedContainer(
                            duration: const Duration(milliseconds: 200),
                            padding: const EdgeInsets.symmetric(
                              vertical: 9,
                              horizontal: 2,
                            ),
                            decoration: BoxDecoration(
                              color:
                                  i == index
                                      ? Heritage.gold
                                      : Colors.transparent,
                              borderRadius: BorderRadius.circular(18),
                            ),
                            child: Column(
                              mainAxisSize: MainAxisSize.min,
                              children: [
                                Icon(
                                  items[i].$1,
                                  size: 23,
                                  color:
                                      i == index ? Heritage.deep : tone.accent,
                                ),
                                const SizedBox(height: 4),
                                Text(
                                  items[i].$2,
                                  maxLines: 1,
                                  overflow: TextOverflow.ellipsis,
                                  style: TextStyle(
                                    fontSize: 10,
                                    fontWeight: FontWeight.w600,
                                    color:
                                        i == index ? Heritage.deep : tone.ink,
                                  ),
                                ),
                              ],
                            ),
                          ),
                        ),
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
