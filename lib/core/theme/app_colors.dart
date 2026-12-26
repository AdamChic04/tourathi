import 'package:flutter/material.dart';

class AppColors {
  AppColors._();

  // TouRathi's mobile palette: limestone, deep cedar, sage, and copper.
  static const Color sandBeige = Color(0xFFE7E1D2);
  static const Color desertGold = Color(0xFFD7AD60);
  static const Color warmBrown = Color(0xFF77796D);
  static const Color darkCharcoal = Color(0xFF202B25);
  static const Color ivoryWhite = Color(0xFFFBF9F3);
  static const Color forest = Color(0xFF174033);
  static const Color terracotta = Color(0xFFC47757);

  // Accents
  static const Color emerald = Color(0xFF477C64);
  static const Color softRed = Color(0xFFBC6757);
  static const Color royalBlue = Color(0xFF527A83);

  // Gradients
  static const LinearGradient desertGradient = LinearGradient(
    begin: Alignment.topLeft,
    end: Alignment.bottomRight,
    colors: [Color(0xFF174033), Color(0xFF477C64), Color(0xFFD7AD60)],
  );

  static const LinearGradient goldShimmer = LinearGradient(
    begin: Alignment.topLeft,
    end: Alignment.bottomRight,
    colors: [Color(0xFFF1D89E), Color(0xFFD7AD60), Color(0xFFC47757)],
  );

  static const LinearGradient aiGlow = LinearGradient(
    begin: Alignment.topLeft,
    end: Alignment.bottomRight,
    colors: [Color(0xFF477C64), Color(0xFFD7AD60), Color(0xFFC47757)],
  );

  static const LinearGradient nightGradient = LinearGradient(
    begin: Alignment.topCenter,
    end: Alignment.bottomCenter,
    colors: [Color(0xFF16251F), Color(0xFF263A31), Color(0xFF16251F)],
  );

  // Dark mode surfaces, matching the Home screen
  static const Color darkPage = Color(0xFF0C211D);
  static const Color paleGold = Color(0xFFE8C58A);
  static const Color darkSurface = Color(0xFF152B25);
  static const Color darkCard = Color(0xFF1D3A31);
  static const Color darkBorder = Color(0xFF3A5548);
}
