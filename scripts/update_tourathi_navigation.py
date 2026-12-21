from pathlib import Path
import sys

root = Path(sys.argv[1])
path = root / "lib/data/repositories/location_audit_repository.dart"
text = path.read_text(encoding="utf-8")
old = """  bool get navigable =>
      point != null && hasSpecificListing && governorate != null;"""
new = """  /// Owner-reviewed coordinates open a direct point on Google Maps.
  /// They do not establish that a specific Google business listing was matched.
  bool get hasReviewedPoint {
    final p = point;
    final url = mapsUrl;
    if (status != 'user_supplied' || p == null || url == null ||
        url.path != '/maps/search/' || url.queryParameters['api'] != '1') {
      return false;
    }
    final parts = (url.queryParameters['query'] ?? '').split(',');
    if (parts.length != 2) return false;
    final lat = double.tryParse(parts[0].trim());
    final lon = double.tryParse(parts[1].trim());
    return lat != null && lon != null &&
        p.latitude.isFinite && p.longitude.isFinite &&
        p.latitude >= 29 && p.latitude <= 34 &&
        p.longitude >= 34 && p.longitude <= 40 &&
        (lat - p.latitude).abs() < 0.000001 &&
        (lon - p.longitude).abs() < 0.000001;
  }

  bool get navigable =>
      point != null && governorate != null &&
      (hasSpecificListing || hasReviewedPoint);"""
if "bool get hasReviewedPoint" in text:
    raise SystemExit(0)
if old in text:
    text = text.replace(old, new, 1)
elif new not in text:
    raise SystemExit("Navigation source changed; no edits made.")
path.write_text(text, encoding="utf-8")
