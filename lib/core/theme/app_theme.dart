import 'package:flutter/material.dart';
import 'package:flutter/services.dart';

import 'app_colors.dart';
import 'app_typography.dart';
import 'tourathi_page_transitions.dart';

class AppTheme {
  AppTheme._();

  static const double radiusSmall = 12;
  static const double radiusMedium = 20;
  static const double radiusLarge = 28;

  static ThemeData lightTheme({bool isArabic = false}) {
    final base = ThemeData(
      useMaterial3: true,
      brightness: Brightness.light,
      colorScheme: ColorScheme.fromSeed(
        seedColor: AppColors.forest,
        primary: AppColors.forest,
        secondary: AppColors.terracotta,
        surface: AppColors.ivoryWhite,
        onPrimary: Colors.white,
        onSurface: AppColors.darkCharcoal,
      ),
      scaffoldBackgroundColor: const Color(0xFFF6F3EA),
      pageTransitionsTheme: const PageTransitionsTheme(
        builders: {
          TargetPlatform.android: TouRathiPageTransitionsBuilder(),
          TargetPlatform.iOS: TouRathiPageTransitionsBuilder(),
          TargetPlatform.linux: TouRathiPageTransitionsBuilder(),
          TargetPlatform.macOS: TouRathiPageTransitionsBuilder(),
          TargetPlatform.windows: TouRathiPageTransitionsBuilder(),
          TargetPlatform.fuchsia: TouRathiPageTransitionsBuilder(),
        },
      ),
      appBarTheme: AppBarTheme(
        elevation: 0,
        scrolledUnderElevation: 0,
        backgroundColor: Colors.transparent,
        foregroundColor: AppColors.darkCharcoal,
        systemOverlayStyle: SystemUiOverlayStyle.dark,
        titleTextStyle: AppTypography.textStyle(
          isArabic: isArabic,
          fontSize: 18,
          fontWeight: FontWeight.w600,
          color: AppColors.darkCharcoal,
        ),
      ),
      cardTheme: CardThemeData(
        elevation: 0,
        color: AppColors.ivoryWhite,
        margin: EdgeInsets.zero,
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(radiusLarge),
          side: const BorderSide(color: Color(0xFFE9E5DA)),
        ),
      ),
      bottomNavigationBarTheme: const BottomNavigationBarThemeData(
        backgroundColor: Colors.white,
        selectedItemColor: AppColors.desertGold,
        unselectedItemColor: AppColors.warmBrown,
        type: BottomNavigationBarType.fixed,
        elevation: 16,
      ),
      chipTheme: ChipThemeData(
        backgroundColor: AppColors.sandBeige.withValues(alpha: 0.3),
        selectedColor: AppColors.desertGold,
        labelStyle: AppTypography.poppins(fontSize: 13),
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(20)),
      ),
      inputDecorationTheme: InputDecorationTheme(
        filled: true,
        fillColor: Colors.white,
        contentPadding: const EdgeInsets.symmetric(
          horizontal: 20,
          vertical: 16,
        ),
        border: OutlineInputBorder(
          borderRadius: BorderRadius.circular(radiusMedium),
          borderSide: BorderSide.none,
        ),
        enabledBorder: OutlineInputBorder(
          borderRadius: BorderRadius.circular(radiusMedium),
          borderSide: BorderSide(
            color: AppColors.sandBeige.withValues(alpha: 0.5),
          ),
        ),
        focusedBorder: OutlineInputBorder(
          borderRadius: BorderRadius.circular(radiusMedium),
          borderSide: const BorderSide(color: AppColors.desertGold, width: 1.5),
        ),
        hintStyle: AppTypography.poppins(
          fontSize: 14,
          color: AppColors.warmBrown.withValues(alpha: 0.6),
        ),
      ),
      dividerTheme: DividerThemeData(
        color: AppColors.sandBeige.withValues(alpha: 0.4),
        thickness: 1,
      ),
      iconTheme: const IconThemeData(color: AppColors.warmBrown),
      floatingActionButtonTheme: const FloatingActionButtonThemeData(
        backgroundColor: AppColors.forest,
        foregroundColor: Colors.white,
        elevation: 2,
      ),
      filledButtonTheme: FilledButtonThemeData(
        style: FilledButton.styleFrom(
          backgroundColor: AppColors.forest,
          foregroundColor: AppColors.ivoryWhite,
          textStyle: AppTypography.poppins(
            fontSize: 14,
            fontWeight: FontWeight.w600,
          ),
          padding: const EdgeInsets.symmetric(horizontal: 22, vertical: 15),
          shape: RoundedRectangleBorder(
            borderRadius: BorderRadius.circular(18),
          ),
        ),
      ),
      outlinedButtonTheme: OutlinedButtonThemeData(
        style: OutlinedButton.styleFrom(
          foregroundColor: AppColors.forest,
          side: const BorderSide(color: Color(0xFFD8DCCF)),
          textStyle: AppTypography.poppins(
            fontSize: 13,
            fontWeight: FontWeight.w600,
          ),
          padding: const EdgeInsets.symmetric(horizontal: 18, vertical: 13),
          shape: RoundedRectangleBorder(
            borderRadius: BorderRadius.circular(16),
          ),
        ),
      ),
      navigationDrawerTheme: const NavigationDrawerThemeData(
        backgroundColor: AppColors.ivoryWhite,
        indicatorColor: Color(0xFFE3EBDD),
      ),
      snackBarTheme: SnackBarThemeData(
        behavior: SnackBarBehavior.floating,
        backgroundColor: AppColors.darkCharcoal,
        contentTextStyle: AppTypography.poppins(
          fontSize: 13,
          color: Colors.white,
        ),
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
      ),
    );
    return base.copyWith(textTheme: base.textTheme.merge(_textTheme(isArabic, Brightness.light)));
  }

  static ThemeData darkTheme({bool isArabic = false}) {
    final base = ThemeData(
      useMaterial3: true,
      brightness: Brightness.dark,
      colorScheme: ColorScheme.fromSeed(
        seedColor: AppColors.forest,
        brightness: Brightness.dark,
        primary: const Color(0xFF9AB9A4),
        secondary: AppColors.sandBeige,
        surface: AppColors.darkSurface,
        onPrimary: AppColors.darkCharcoal,
        onSurface: Colors.white,
      ),
      scaffoldBackgroundColor: AppColors.darkCharcoal,
      pageTransitionsTheme: const PageTransitionsTheme(
        builders: {
          TargetPlatform.android: TouRathiPageTransitionsBuilder(),
          TargetPlatform.iOS: TouRathiPageTransitionsBuilder(),
          TargetPlatform.linux: TouRathiPageTransitionsBuilder(),
          TargetPlatform.macOS: TouRathiPageTransitionsBuilder(),
          TargetPlatform.windows: TouRathiPageTransitionsBuilder(),
          TargetPlatform.fuchsia: TouRathiPageTransitionsBuilder(),
        },
      ),
      appBarTheme: AppBarTheme(
        elevation: 0,
        scrolledUnderElevation: 0,
        backgroundColor: Colors.transparent,
        foregroundColor: AppColors.ivoryWhite,
        systemOverlayStyle: SystemUiOverlayStyle.light,
        titleTextStyle: AppTypography.textStyle(
          isArabic: isArabic,
          fontSize: 18,
          fontWeight: FontWeight.w600,
          color: Colors.white,
        ),
      ),
      cardTheme: CardThemeData(
        elevation: 0,
        color: AppColors.darkCard,
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(radiusMedium),
        ),
      ),
      bottomNavigationBarTheme: const BottomNavigationBarThemeData(
        backgroundColor: AppColors.darkSurface,
        selectedItemColor: AppColors.desertGold,
        unselectedItemColor: Colors.white,
        type: BottomNavigationBarType.fixed,
        elevation: 16,
      ),
      chipTheme: ChipThemeData(
        backgroundColor: AppColors.darkCard,
        selectedColor: AppColors.desertGold,
        labelStyle: AppTypography.poppins(
          fontSize: 13,
          color: Colors.white,
        ),
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(20)),
      ),
      inputDecorationTheme: InputDecorationTheme(
        filled: true,
        fillColor: AppColors.darkCard,
        contentPadding: const EdgeInsets.symmetric(
          horizontal: 20,
          vertical: 16,
        ),
        border: OutlineInputBorder(
          borderRadius: BorderRadius.circular(radiusMedium),
          borderSide: BorderSide.none,
        ),
        enabledBorder: OutlineInputBorder(
          borderRadius: BorderRadius.circular(radiusMedium),
          borderSide: const BorderSide(color: AppColors.darkBorder),
        ),
        focusedBorder: OutlineInputBorder(
          borderRadius: BorderRadius.circular(radiusMedium),
          borderSide: const BorderSide(color: AppColors.desertGold, width: 1.5),
        ),
        hintStyle: AppTypography.poppins(
          fontSize: 14,
          color: AppColors.sandBeige.withValues(alpha: 0.5),
        ),
      ),
      dividerTheme: const DividerThemeData(
        color: AppColors.darkBorder,
        thickness: 1,
      ),
      iconTheme: const IconThemeData(color: AppColors.sandBeige),
      floatingActionButtonTheme: const FloatingActionButtonThemeData(
        backgroundColor: AppColors.desertGold,
        foregroundColor: AppColors.darkCharcoal,
        elevation: 8,
      ),
    );
    return base.copyWith(textTheme: base.textTheme.merge(_textTheme(isArabic, Brightness.dark)).apply(bodyColor: Colors.white, displayColor: Colors.white));
  }

  static TextTheme _textTheme(bool isArabic, Brightness brightness) {
    final color =
        brightness == Brightness.light
            ? AppColors.darkCharcoal
            : AppColors.ivoryWhite;
    return TextTheme(
      displaySmall: AppTypography.textStyle(
        isArabic: isArabic,
        fontSize: 36,
        fontWeight: FontWeight.w400,
        color: color,
      ),
      headlineSmall: AppTypography.textStyle(
        isArabic: isArabic,
        fontSize: 24,
        fontWeight: FontWeight.w400,
        color: color,
      ),
      titleSmall: AppTypography.textStyle(
        isArabic: isArabic,
        fontSize: 14,
        fontWeight: FontWeight.w500,
        color: color,
      ),
      labelMedium: AppTypography.textStyle(
        isArabic: isArabic,
        fontSize: 12,
        fontWeight: FontWeight.w500,
        color: color,
      ),
      labelSmall: AppTypography.textStyle(
        isArabic: isArabic,
        fontSize: 11,
        fontWeight: FontWeight.w500,
        color: color,
      ),
      displayLarge: AppTypography.textStyle(
        isArabic: isArabic,
        fontSize: 32,
        fontWeight: FontWeight.bold,
        color: color,
      ),
      displayMedium: AppTypography.textStyle(
        isArabic: isArabic,
        fontSize: 28,
        fontWeight: FontWeight.bold,
        color: color,
      ),
      headlineLarge: AppTypography.textStyle(
        isArabic: isArabic,
        fontSize: 24,
        fontWeight: FontWeight.w600,
        color: color,
      ),
      headlineMedium: AppTypography.textStyle(
        isArabic: isArabic,
        fontSize: 20,
        fontWeight: FontWeight.w600,
        color: color,
      ),
      titleLarge: AppTypography.textStyle(
        isArabic: isArabic,
        fontSize: 18,
        fontWeight: FontWeight.w600,
        color: color,
      ),
      titleMedium: AppTypography.textStyle(
        isArabic: isArabic,
        fontSize: 16,
        fontWeight: FontWeight.w500,
        color: color,
      ),
      bodyLarge: AppTypography.textStyle(
        isArabic: isArabic,
        fontSize: 16,
        fontWeight: FontWeight.normal,
        color: color,
      ),
      bodyMedium: AppTypography.textStyle(
        isArabic: isArabic,
        fontSize: 14,
        fontWeight: FontWeight.normal,
        color: color,
      ),
      bodySmall: AppTypography.textStyle(
        isArabic: isArabic,
        fontSize: 12,
        fontWeight: FontWeight.normal,
        color: color.withValues(alpha: 0.7),
      ),
      labelLarge: AppTypography.textStyle(
        isArabic: isArabic,
        fontSize: 14,
        fontWeight: FontWeight.w600,
        color: color,
      ),
    );
  }
}
