import 'package:flutter/material.dart';

import '../../data/models/models.dart';

/// A tappable destination control. Mapped heritage sites have their own icon.
class DestinationMapButton extends StatelessWidget {
  const DestinationMapButton({
    super.key,
    required this.place,
    required this.arabic,
    required this.highlighted,
    required this.selected,
    required this.onPressed,
  });

  final Place place;
  final bool arabic, highlighted, selected;
  final VoidCallback onPressed;

  IconData get _icon =>
      highlighted
          ? switch (place.id) {
            'maan-petra' => Icons.landscape_rounded,
            'jerash-roman-city' => Icons.account_balance_rounded,
            'ajloun-castle' => Icons.castle_rounded,
            'karak-castle' => Icons.fort_rounded,
            'maan-shobak-castle' => Icons.shield_rounded,
            'amman-citadel' => Icons.fort_rounded,
            'mafraq-umm-al-jimal' => Icons.volcano_rounded,
            _ => Icons.auto_awesome_rounded,
          }
          : switch (place.category) {
            'museums' => Icons.museum_outlined,
            'food' => Icons.restaurant_outlined,
            'hiking' => Icons.park_outlined,
            'religious' => Icons.account_balance_outlined,
            'adventure' => Icons.explore_outlined,
            _ => Icons.place_outlined,
          };

  @override
  Widget build(BuildContext context) {
    final name = arabic ? place.nameAr : place.name;
    final color =
        highlighted
            ? switch (place.id) {
              'maan-petra' => const Color(0xFF9B472A),
              'jerash-roman-city' => const Color(0xFF655078),
              'ajloun-castle' => const Color(0xFF386044),
              'karak-castle' => const Color(0xFF65503E),
              'maan-shobak-castle' => const Color(0xFF70533A),
              'amman-citadel' => const Color(0xFF355975),
              _ => const Color(0xFF8D4D1D),
            }
            : const Color(0xFF285C48);
    return Tooltip(
      message: name,
      child: Semantics(
        button: true,
        selected: selected,
        label: name,
        child: Material(
          color: selected ? const Color(0xFF176B87) : color,
          shape: CircleBorder(
            side: BorderSide(
              color: highlighted ? const Color(0xFFF3C66E) : Colors.white,
              width: highlighted || selected ? 3 : 2,
            ),
          ),
          elevation: selected ? 5 : 3,
          child: InkWell(
            customBorder: const CircleBorder(),
            onTap: onPressed,
            child: Center(
              child: Icon(
                _icon,
                color: Colors.white,
                size: highlighted ? 25 : 19,
              ),
            ),
          ),
        ),
      ),
    );
  }
}
