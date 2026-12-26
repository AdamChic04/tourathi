# Tourathi map

The map works without a Mapbox token using Esri World Street Map tiles (English and Arabic labels), Esri World Imagery satellite tiles and an OSRM-compatible driving route service. Internet access is required for tiles and route previews. GPS is requested only when the user chooses location or nearby routes.

## GIS layers

Open **Map → GIS layers and filters** to toggle governorate boundaries,
community-mapped heritage outlines and the topographic basemap. Tap a
boundary or outline for information and its data source. Governorate filters
use polygon containment for site pins and the catalog governorate for
approximate markers. The distance filter uses the current GPS position and
excludes approximate area markers. The blue circle shows its radius.

The bundled `assets/data/jordan_gis.geojson` contains 12 geoBoundaries
governorates and 8 OpenStreetMap feature outlines. Heritage outlines represent
mapped features and may differ from official protected boundaries. The
GeoJSON is available offline. Basemap tiles and route previews require internet.

To regenerate the GIS data, install Python's `osmium` package and run
`python scripts/build_gis_layers.py --pbf jordan.osm.pbf --boundaries jordan-adm1.geojson`.
The inputs are the [Geofabrik Jordan extract](https://download.geofabrik.de/asia/jordan.html)
and [geoBoundaries Jordan ADM1](https://www.geoboundaries.org/api/current/gbOpen/JOR/ADM1/).
Boundary data is CC BY 2.5 Generic and OSM data is ODbL.

## Destination pins

The bundled directory contains 323 destinations. The map uses sourced site references where available. A destination without a sourced point appears at its governorate reference with an approximate marker (≈). Tap a cluster to browse its destinations. Select a destination and choose **Set pin**, then tap its actual location on the map. The override stays on that device and can be removed. Area references cannot be used for driving route previews. External navigation searches by destination name when only an area reference is known.

Sourced points can represent a site or a mapped feature's approximate center. They are not verified entrances. User-set pins are not independently verified.

The supplementary OSM references are in `assets/data/tourathi_map_points.json`. OpenStreetMap data is © OpenStreetMap contributors and available under ODbL. Governorate reference points are derived from geoBoundaries Jordan ADM1, CC BY 2.5 Generic. See https://www.geoboundaries.org/api/current/gbOpen/JOR/ADM1/ and https://creativecommons.org/licenses/by/2.5/. The boundary-derived points identify governorates only.

To rebuild supplementary references, install Python's `osmium` package and run `python scripts/build_map_points.py --pbf jordan.osm.pbf --boundaries jordan-adm1.geojson`. Obtain the Jordan PBF from https://download.geofabrik.de/asia/jordan.html and the ADM1 GeoJSON from geoBoundaries. Exact-name matches are restricted to the catalog governorate and ambiguous candidates are excluded.

## Configuration and deployment

Optional Flutter defines:

- `MAPBOX_ACCESS_TOKEN` enables Mapbox maps and directions. Use a restricted public `pk.` token only.
- `OSRM_BASE_URL` changes the OSRM server. The default project-osrm.org endpoint is a public demo, restricted to reasonable non-commercial use. Configure a hosted or self-hosted service for production.
- `STREET_TILE_URL` changes the street tile template. The default is Esri World Street Map. Review Esri terms before a public launch.
- `IMAGERY_TILE_URL` changes the satellite tile template. The default is Esri World Imagery. Review Esri terms and attribution requirements before deployment.
- `TOPOGRAPHIC_TILE_URL` changes the topographic tile template. The default is Esri World Topographic Map. Update attribution when changing providers.

Street, satellite and topographic tiles come from Esri public services. Use an appropriate production tile service for significant traffic, and review https://goto.arcgisonline.com/maps/World_Imagery. On the street and topographic maps, `JordanFocusLayer` covers the area outside Jordan: lightly when zoomed out and fully from zoom 9.5, where street labels in other languages would start. Routing sends the requested coordinates to the selected provider. No offline tile downloads or live turn-by-turn guidance are included. Navigate opens Google Maps.

Run `flutter test` for map, pin coverage and routing tests. Verify GPS permissions and network access on a physical device. Browser GPS requires HTTPS or localhost.
