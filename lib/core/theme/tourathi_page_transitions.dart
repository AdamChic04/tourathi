import 'package:flutter/material.dart';

/// A short, quiet transition shared by every route in the app.
class TouRathiPageTransitionsBuilder extends PageTransitionsBuilder {
  const TouRathiPageTransitionsBuilder();

  @override
  Widget buildTransitions<T>(
    PageRoute<T> route,
    BuildContext context,
    Animation<double> animation,
    Animation<double> secondaryAnimation,
    Widget child,
  ) {
    final eased = CurvedAnimation(
      parent: animation,
      curve: Curves.easeOutCubic,
      reverseCurve: Curves.easeInCubic,
    );
    return FadeTransition(
      opacity: Tween<double>(begin: 0, end: 1).animate(eased),
      child: SlideTransition(
        position: Tween<Offset>(
          begin: const Offset(0, .028),
          end: Offset.zero,
        ).animate(eased),
        child: ScaleTransition(
          scale: Tween<double>(begin: .988, end: 1).animate(eased),
          child: child,
        ),
      ),
    );
  }
}
