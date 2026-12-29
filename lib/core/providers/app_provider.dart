import 'dart:async';
import 'dart:ui' show PlatformDispatcher;

import 'package:flutter/material.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:supabase_flutter/supabase_flutter.dart';

import '../../data/mock/jordan_place_seed.dart';
import '../../data/repositories/place_feedback_repository.dart';
import '../../data/repositories/place_repository.dart';
import '../../data/repositories/place_visit_facts_repository.dart';
import '../i18n/languages.dart';
import '../i18n/translate.dart';

/// App-level presentation state. Favorites are session-only in this demo.
class AppProvider extends ChangeNotifier {
  AppProvider() {
    _restorePreferences();
  }
  bool _preferencesChanged = false;
  Future<void> _restorePreferences() async {
    final prefs = await SharedPreferences.getInstance();
    JordanPlaceSeed.setHiddenPlaceIds(prefs.getStringList('tourathi.hidden_places.v1') ?? const <String>[]);
    if (_preferencesChanged) { notifyListeners(); return; }
    // The first time, the app follows the phone's language.
    final saved = prefs.getString('tourathi.language');
    final wanted = appLanguageFor(
      saved ?? PlatformDispatcher.instance.locale.toLanguageTag(),
    );
    if (wanted != null && await AppWords.use(wanted)) {
      if (_preferencesChanged) {
        await AppWords.use(_language);
        notifyListeners();
        return;
      }
      _language = wanted;
    }
    // The theme switch is a two-state light/dark control. The app's own look is
    // dark, so only a saved choice of light turns it off.
    _themeMode =
        prefs.getString('tourathi.theme') == ThemeMode.light.name
            ? ThemeMode.light
            : ThemeMode.dark;
    notifyListeners();
  }

  Future<void> _savePreferences() async {
    try {
      final prefs = await SharedPreferences.getInstance();
      await prefs.setString('tourathi.language', _language.code);
      await prefs.setString('tourathi.theme', _themeMode.name);
    } catch (_) {}
  }

  AppLanguage _language = appLanguages.first;
  ThemeMode _themeMode = ThemeMode.dark;
  final Set<String> _favorites = {};
  String? _loadedFavoritesKey;

  AppLanguage get language => _language;
  bool get isArabic => _language.code == 'ar';
  ThemeMode get themeMode => _themeMode;
  bool isFavorite(String placeId) => _favorites.contains(placeId);

  bool _loadingPlaces = false;

  String get _favoritesStorageKey {
    final owner = _currentUserId ?? 'local-guest';
    return 'tourathi.favorites.v1.${owner.replaceAll(':', '_')}';
  }

  String? get _currentUserId {
    try {
      return Supabase.instance.client.auth.currentUser?.id;
    } catch (_) {
      return null;
    }
  }

  Future<void> _loadFavorites() async {
    final key = _favoritesStorageKey;
    if (_loadedFavoritesKey == key) return;
    _loadedFavoritesKey = key;
    _favorites.clear();
    try {
      final stored = (await SharedPreferences.getInstance()).getStringList(key);
      if (_loadedFavoritesKey != key) return;
      _favorites.addAll(stored ?? const <String>[]);
      notifyListeners();
    } catch (error) {
      debugPrint('Saved places are unavailable offline: $error');
    }
  }

  /// Reloads the catalog after login. Every screen and the planner reads the
  /// same current list; until this succeeds they show the bundled directory.
  Future<void> refreshPlaces() async {
    if (_loadingPlaces) return;
    _loadingPlaces = true;
    await _loadFavorites();
    try {
      final hidden =
          _currentUserId == null
              ? await PlaceRepository.hiddenForGuests()
              : await PlaceRepository.fetchHiddenIds();
      JordanPlaceSeed.setHiddenPlaceIds(hidden);
      notifyListeners();
      try {
        final prefs = await SharedPreferences.getInstance();
        await prefs.setStringList('tourathi.hidden_places.v1', hidden);
      } catch (_) { /* The current catalog still respects online moderation. */ }
    } catch (error) {
      debugPrint('Could not refresh hidden places: $error');
    }
    try {
      if (_currentUserId != null) {
        await PlaceFeedbackRepository.instance.syncPending();
      }
      final places = await PlaceRepository.fetchPublished();
      if (places.isNotEmpty) {
        JordanPlaceSeed.setRemotePlaces(places);
        notifyListeners();
      }
    } catch (error) {
      debugPrint(
        'Could not load places from Supabase; using offline list: $error',
      );
    } finally {
      try {
        // Fact refresh fails independently of the bundled place directory.
        await PlaceVisitFactsRepository.refresh();
        notifyListeners();
      } catch (error) {
        debugPrint(
          'Visitor facts unavailable; offline references remain: $error',
        );
      }
      _loadingPlaces = false;
    }
  }

  void toggleFavorite(String placeId) {
    if (!_favorites.add(placeId)) _favorites.remove(placeId);
    notifyListeners();
    final key = _favoritesStorageKey;
    final values = _favorites.toList(growable: false);
    SharedPreferences.getInstance()
        .then<void>((preferences) async {
          await preferences.setStringList(key, values);
        })
        .catchError((Object error) {
          debugPrint('Could not save favorites on this device: $error');
        });
  }

  void toggleLanguage() => _show(appLanguageFor(isArabic ? 'en' : 'ar')!);

  /// Changes the whole app to [language]. False when its words cannot be read.
  Future<bool> setLanguage(AppLanguage language) async {
    _preferencesChanged = true;
    if (!await AppWords.use(language)) return false;
    _show(language);
    return true;
  }

  void _show(AppLanguage language) {
    _preferencesChanged = true;
    _language = language;
    // English and Arabic need no file, so this ends before the next frame.
    if (language.builtIn) unawaited(AppWords.use(language));
    notifyListeners();
    _savePreferences();
  }

  void toggleTheme() {
    _preferencesChanged = true;
    _themeMode =
        _themeMode == ThemeMode.dark ? ThemeMode.light : ThemeMode.dark;
    notifyListeners();
    _savePreferences();
  }
}
