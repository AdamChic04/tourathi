/// Normalizes common Arabic spelling variants for local place searches.
String normalizePlaceSearch(String value) => value
    .trim()
    .toLowerCase()
    .replaceAll(RegExp(r'[\u0640\u064B-\u065F\u0670]'), '')
    .replaceAll(RegExp('[أإآٱ]'), 'ا')
    .replaceAll('ى', 'ي')
    .replaceAll(RegExp(r'\s+'), ' ');

bool matchesPlaceSearch(String value, String normalizedQuery) =>
    normalizePlaceSearch(value).contains(normalizedQuery);
