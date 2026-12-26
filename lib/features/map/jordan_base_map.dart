import 'package:flutter/material.dart';
import 'package:flutter_map/flutter_map.dart';
import 'package:latlong2/latlong.dart';

import 'jordan_outline.dart';

/// Street tiles with English and Arabic labels, used when no Mapbox token is
/// set. The OpenStreetMap tiles label each country in its own language only.
const jordanStreetTiles = String.fromEnvironment(
  'STREET_TILE_URL',
  defaultValue:
      'https://services.arcgisonline.com/arcgis/rest/services/World_Street_Map/MapServer/tile/{z}/{y}/{x}',
);
const jordanStreetAttribution =
    'Esri World Street Map · © OpenStreetMap contributors';
const jordanStreetAttributionUrl =
    'https://services.arcgisonline.com/arcgis/rest/services/World_Street_Map/MapServer';

/// Keeps attention on Jordan by covering what lies outside its border: lightly
/// when zoomed out, fully once foreign street labels would appear.
class JordanFocusLayer extends StatelessWidget {
  const JordanFocusLayer({super.key});

  static double coverFor(double zoom) => switch (zoom) {
    <= 7 => .45,
    >= 9.5 => 1,
    _ => .45 + (zoom - 7) / 2.5 * .55,
  };

  static const _around = [
    LatLng(5, 0),
    LatLng(5, 75),
    LatLng(58, 75),
    LatLng(58, 0),
  ];

  @override
  Widget build(BuildContext context) {
    final zoom = MapCamera.of(context).zoom;
    return PolygonLayer(
      polygons: [
        Polygon(
          points: _around,
          holePointsList: const [jordanOutline],
          color: const Color(0xFFEFEADB).withValues(alpha: coverFor(zoom)),
          borderColor: const Color(0xFF8A6424),
          borderStrokeWidth: 1.5,
        ),
      ],
    );
  }
}
