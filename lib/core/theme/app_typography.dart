import 'package:flutter/material.dart';

/// All faces ship with the app, so text is measured with the right font from
/// the first frame and looks the same offline.
class AppTypography {
  AppTypography._();

  static const arabicFont = 'Cairo';

  /// Serif heading face. It has no Arabic letters, so
  /// Arabic headings use the bold Cairo fallback.
  static const displayFont = 'TouRathiDisplay';
  static const displayFallback = [arabicFont];

  static TextStyle display({
    double? fontSize,
    FontWeight fontWeight = FontWeight.w600,
    Color? color,
    double height = 1.2,
  }) => TextStyle(
    fontFamily: displayFont,
    fontFamilyFallback: displayFallback,
    fontSize: fontSize,
    fontWeight: fontWeight,
    color: color,
    height: height,
  );

  static TextStyle poppins({
    double? fontSize,
    FontWeight? fontWeight,
    Color? color,
    double? height,
    double? letterSpacing,
  }) {
    return TextStyle(
      fontFamily: 'Poppins',
      fontFamilyFallback: const [arabicFont],
      fontSize: fontSize,
      fontWeight: fontWeight,
      color: color,
      height: height,
      letterSpacing: letterSpacing,
    );
  }

  static TextStyle cairo({
    double? fontSize,
    FontWeight? fontWeight,
    Color? color,
    double? height,
    double? letterSpacing,
  }) {
    return TextStyle(
      fontFamily: arabicFont,
      fontSize: fontSize,
      fontWeight: fontWeight,
      color: color,
      height: height,
      letterSpacing: letterSpacing,
    );
  }

  static TextStyle textStyle({
    required bool isArabic,
    double? fontSize,
    FontWeight? fontWeight,
    Color? color,
    double? height,
    double? letterSpacing,
  }) {
    return isArabic
        ? cairo(
            fontSize: fontSize,
            fontWeight: fontWeight,
            color: color,
            height: height,
            letterSpacing: letterSpacing,
          )
        : poppins(
            fontSize: fontSize,
            fontWeight: fontWeight,
            color: color,
            height: height,
            letterSpacing: letterSpacing,
          );
  }
}
