import 'dart:convert';
import 'package:flutter/material.dart';
import 'package:flutter_map/flutter_map.dart';
import 'package:geolocator/geolocator.dart';
import 'package:go_router/go_router.dart';
import 'package:http/http.dart' as http;
import 'package:latlong2/latlong.dart';
import 'package:provider/provider.dart';
import 'package:url_launcher/url_launcher.dart';
import '../../core/providers/app_provider.dart';
import '../../data/mock/jordan_place_seed.dart';
import '../../data/models/models.dart';
import '../../data/repositories/place_visit_facts_repository.dart';
import '../ai_planner/saved_plans_store.dart';

/// Mapbox raster maps + Directions API, with the bundled Jordan directory.
/// Only a restricted public Mapbox token belongs in the client.
class JordanMapScreen extends StatefulWidget {
  const JordanMapScreen({
    super.key,
    this.plan,
    this.onOpenMenu,
    this.onBackToHome,
  });
  final SavedPlanRecord? plan;
  final VoidCallback? onOpenMenu;
  final VoidCallback? onBackToHome;
  @override
  State<JordanMapScreen> createState() => _JordanMapScreenState();
}

class _JordanMapScreenState extends State<JordanMapScreen> {
  static const _token = String.fromEnvironment('MAPBOX_ACCESS_TOKEN');
  static const _jordan = LatLng(31.2, 36.1);
  final _controller = MapController();
  final _search = TextEditingController();
  String _category = 'all';
  bool _satellite = false, _locating = false, _routing = false, _nearby = false;
  int _day = 0, _routeRequest = 0;
  LatLng? _location;
  Place? _selected;
  List<LatLng> _route = [];
  String? _routeSummary, _notice;
  bool get _hasToken => _token.startsWith('pk.');
  String t(String en, String ar) =>
      context.read<AppProvider>().isArabic ? ar : en;

  @override
  void dispose() {
    _search.dispose();
    _controller.dispose();
    super.dispose();
  }

  LatLng? _point(Place p) {
    final fact = PlaceVisitFactsRepository.forId(p.id);
    final fallback =
        JordanPlaceSeed.offlinePlaces.where((v) => v.id == p.id).firstOrNull;
    final useFact =
        fact?.hasSourcedCoordinates == true &&
        fact?.gpsPrecision == 'site_point';
    final lat = useFact ? fact!.gpsLat : p.latitude ?? fallback?.latitude;
    final lon = useFact ? fact!.gpsLon : p.longitude ?? fallback?.longitude;
    if (lat == null ||
        lon == null ||
        !lat.isFinite ||
        !lon.isFinite ||
        lat < 29 ||
        lat > 34 ||
        lon < 34 ||
        lon > 40)
      return null;
    return LatLng(lat, lon);
  }

  List<Place> get _dayStops {
    final plan = widget.plan;
    if (plan == null || plan.days.isEmpty) return [];
    final lookup = {for (final p in JordanPlaceSeed.places) p.id: p};
    return [
      for (final id in plan.days[_day].placeIds)
        if (lookup.containsKey(id)) lookup[id]!,
    ];
  }

  List<Place> get _filtered {
    final q = _search.text.trim().toLowerCase();
    final list =
        (widget.plan == null ? JordanPlaceSeed.places : _dayStops)
            .where(
              (p) =>
                  (_category == 'all' || p.category == _category) &&
                  (q.isEmpty ||
                      [
                        p.name,
                        p.nameAr,
                        p.location,
                        p.locationAr,
                      ].any((s) => s.toLowerCase().contains(q))) &&
                  _point(p) != null,
            )
            .toList();
    if (_nearby && _location != null) {
      final distance = Distance();
      list.sort(
        (a, b) => distance(
          _location!,
          _point(a)!,
        ).compareTo(distance(_location!, _point(b)!)),
      );
      return list.take(20).toList();
    }
    return list;
  }

  Future<void> _locate() async {
    if (_locating) return;
    setState(() {
      _locating = true;
      _notice = null;
    });
    try {
      if (!await Geolocator.isLocationServiceEnabled())
        throw StateError(
          t('Enable location services first.', 'فعّل خدمات الموقع أولاً.'),
        );
      var permission = await Geolocator.checkPermission();
      if (permission == LocationPermission.denied)
        permission = await Geolocator.requestPermission();
      if (permission == LocationPermission.denied ||
          permission == LocationPermission.deniedForever)
        throw StateError(
          t('Location permission was not granted.', 'لم يتم منح إذن الموقع.'),
        );
      final position = await Geolocator.getCurrentPosition().timeout(
        const Duration(seconds: 20),
      );
      if (!mounted) return;
      setState(() => _location = LatLng(position.latitude, position.longitude));
      _controller.move(_location!, 12);
    } catch (_) {
      if (mounted)
        setState(
          () =>
              _notice = t(
                'Location unavailable. Check device permissions and GPS.',
                'الموقع غير متاح. تحقق من الأذونات وخدمات الموقع.',
              ),
        );
    } finally {
      if (mounted) setState(() => _locating = false);
    }
  }

  void _select(Place p) {
    final point = _point(p);
    if (point == null) return;
    setState(() => _selected = p);
    _controller.move(point, 13);
  }

  Future<void> _directions(List<LatLng> points) async {
    if (_routing) return;
    if (!_hasToken || points.length < 2 || points.length > 25) {
      setState(
        () =>
            _notice = t(
              'Routes require a Mapbox public token and 2–25 mapped stops.',
              'تحتاج المسارات إلى رمز Mapbox ومن محطتين إلى ٢٥ محطة.',
            ),
      );
      return;
    }
    final request = ++_routeRequest;
    setState(() {
      _routing = true;
      _route = [];
      _routeSummary = null;
      _notice = null;
    });
    try {
      final coordinates = points
          .map((p) => '${p.longitude},${p.latitude}')
          .join(';');
      final uri = Uri.https(
        'api.mapbox.com',
        '/directions/v5/mapbox/driving/$coordinates',
        {
          'geometries': 'geojson',
          'overview': 'full',
          'steps': 'false',
          'access_token': _token,
        },
      );
      final response = await http.get(uri).timeout(const Duration(seconds: 25));
      if (response.statusCode != 200)
        throw StateError('Directions unavailable');
      final json = jsonDecode(response.body) as Map<String, dynamic>;
      final routes = json['routes'] as List;
      if (routes.isEmpty) throw StateError('No route');
      final result = routes.first as Map<String, dynamic>;
      final geometry = result['geometry'] as Map<String, dynamic>;
      final line =
          (geometry['coordinates'] as List)
              .map(
                (p) =>
                    LatLng((p[1] as num).toDouble(), (p[0] as num).toDouble()),
              )
              .toList();
      if (!mounted || request != _routeRequest) return;
      setState(() {
        _route = line;
        _routeSummary =
            '${((result['distance'] as num) / 1000).toStringAsFixed(1)} km · ${((result['duration'] as num) / 60).round()} min';
      });
      if (line.isNotEmpty)
        _controller.fitCamera(
          CameraFit.bounds(
            bounds: LatLngBounds.fromPoints(line),
            padding: const EdgeInsets.all(48),
          ),
        );
    } catch (_) {
      if (mounted && request == _routeRequest)
        setState(
          () =>
              _notice = t(
                'Could not load a driving route. Try again or open external navigation.',
                'تعذر تحميل المسار. حاول مجدداً أو افتح تطبيق الملاحة.',
              ),
        );
    } finally {
      if (mounted && request == _routeRequest) setState(() => _routing = false);
    }
  }

  Future<void> _planRoute() async {
    final stops = _dayStops;
    final points = stops.map(_point).toList();
    if (stops.length != (widget.plan?.days[_day].placeIds.length ?? 0) ||
        points.any((p) => p == null)) {
      setState(
        () =>
            _notice = t(
              'Some itinerary stops have no sourced coordinates. A complete route cannot be calculated.',
              'بعض محطات الرحلة لا تملك إحداثيات موثقة.',
            ),
      );
      return;
    }
    await _directions(points.whereType<LatLng>().toList());
  }

  @override
  Widget build(BuildContext context) {
    final app = context.watch<AppProvider>();
    final places = _filtered;
    final selected = _selected;
    final style =
        _satellite
            ? 'satellite-streets-v12'
            : Theme.of(context).brightness == Brightness.dark
            ? 'dark-v11'
            : 'outdoors-v12';
    return Scaffold(
      appBar: AppBar(
        leading:
            widget.onBackToHome != null
                ? IconButton(
                  key: const Key('map_back_to_home'),
                  tooltip: t('Back to Home', 'العودة للرئيسية'),
                  onPressed: widget.onBackToHome,
                  icon: const Icon(Icons.arrow_back_rounded),
                )
                : widget.onOpenMenu == null
                ? null
                : IconButton(
                  tooltip: t('Open navigation', 'التنقل'),
                  onPressed: widget.onOpenMenu,
                  icon: const Icon(Icons.menu_rounded),
                ),
        title: Text(
          widget.plan == null
              ? t('Map of Jordan', 'خريطة الأردن')
              : t('Itinerary map', 'خريطة الرحلة'),
        ),
        actions: [
          if (widget.onBackToHome != null && widget.onOpenMenu != null)
            IconButton(
              tooltip: t('Open navigation', 'التنقل'),
              onPressed: widget.onOpenMenu,
              icon: const Icon(Icons.menu_rounded),
            ),
          IconButton(
            tooltip: t('Reset map', 'إعادة ضبط الخريطة'),
            onPressed: () => _controller.move(_jordan, 7),
            icon: const Icon(Icons.public),
          ),
          IconButton(
            tooltip: t('Satellite view', 'عرض الأقمار الصناعية'),
            onPressed:
                _hasToken
                    ? () => setState(() => _satellite = !_satellite)
                    : null,
            icon: const Icon(Icons.layers_outlined),
          ),
        ],
      ),
      body: Column(
        children: [
          Padding(
            padding: const EdgeInsets.fromLTRB(12, 4, 12, 6),
            child: TextField(
              controller: _search,
              onChanged: (_) => setState(() {}),
              decoration: InputDecoration(
                prefixIcon: const Icon(Icons.search),
                hintText: t('Search destinations', 'ابحث عن الوجهات'),
                suffixIcon: IconButton(
                  onPressed: () => setState(() => _search.clear()),
                  icon: const Icon(Icons.clear),
                ),
              ),
            ),
          ),
          if (widget.plan != null && widget.plan!.days.isNotEmpty)
            Padding(
              padding: const EdgeInsets.symmetric(horizontal: 12),
              child: Row(
                children: [
                  Expanded(
                    child: DropdownButton<int>(
                      isExpanded: true,
                      value: _day,
                      items: [
                        for (var i = 0; i < widget.plan!.days.length; i++)
                          DropdownMenuItem(
                            value: i,
                            child: Text(
                              '${t('Day', 'اليوم')} ${i + 1} · ${widget.plan!.days[i].region}',
                              overflow: TextOverflow.ellipsis,
                            ),
                          ),
                      ],
                      onChanged: (v) {
                        if (v != null)
                          setState(() {
                            _day = v;
                            _routeRequest++;
                            _routing = false;
                            _route = [];
                            _routeSummary = null;
                            _selected = null;
                          });
                      },
                    ),
                  ),
                  FilledButton(
                    onPressed: _routing ? null : _planRoute,
                    child: Text(t('Route', 'المسار')),
                  ),
                ],
              ),
            ),
          SizedBox(
            height: 44,
            child: ListView(
              scrollDirection: Axis.horizontal,
              padding: const EdgeInsets.symmetric(horizontal: 12),
              children: [
                for (final key in ['all', ...JordanPlaceSeed.categories])
                  Padding(
                    padding: const EdgeInsetsDirectional.only(end: 6),
                    child: FilterChip(
                      label: Text(key == 'all' ? t('All', 'الكل') : key),
                      selected: _category == key,
                      onSelected: (_) => setState(() => _category = key),
                    ),
                  ),
                FilterChip(
                  label: Text(t('Nearest', 'الأقرب')),
                  selected: _nearby,
                  onSelected: (v) async {
                    if (v && _location == null) await _locate();
                    if (mounted)
                      setState(() => _nearby = v && _location != null);
                  },
                ),
              ],
            ),
          ),
          if (!_hasToken)
            Padding(
              padding: const EdgeInsets.all(8),
              child: Text(
                t(
                  'Mapbox token missing. Destination directory and pins are still available; base map and online routes need configuration.',
                  'رمز Mapbox غير متوفر. دليل الوجهات متاح، وتحتاج الخريطة والمسارات إلى الإعداد.',
                ),
              ),
            ),
          if (_notice != null)
            Padding(padding: const EdgeInsets.all(8), child: Text(_notice!)),
          if (_routing) const LinearProgressIndicator(),
          if (_routeSummary != null)
            Padding(
              padding: const EdgeInsets.all(6),
              child: Text(
                '${t('Estimated driving route', 'مسار قيادة تقديري')}: $_routeSummary',
              ),
            ),
          Expanded(
            child: Stack(
              children: [
                FlutterMap(
                  mapController: _controller,
                  options: const MapOptions(
                    initialCenter: _jordan,
                    initialZoom: 7,
                    minZoom: 3,
                    maxZoom: 20,
                  ),
                  children: [
                    if (_hasToken)
                      TileLayer(
                        urlTemplate:
                            'https://api.mapbox.com/styles/v1/mapbox/$style/tiles/256/{z}/{x}/{y}?access_token=$_token',
                        userAgentPackageName: 'com.example.tourathi',
                        maxNativeZoom: 20,
                      ),
                    if (_route.isNotEmpty)
                      PolylineLayer(
                        polylines: [
                          Polyline(
                            points: _route,
                            strokeWidth: 5,
                            color: Colors.blue,
                          ),
                        ],
                      ),
                    MarkerLayer(
                      markers: [
                        for (final p in places)
                          Marker(
                            point: _point(p)!,
                            width: 42,
                            height: 42,
                            child: GestureDetector(
                              onTap: () => _select(p),
                              child: Tooltip(
                                message: app.isArabic ? p.nameAr : p.name,
                                child: Icon(
                                  Icons.location_on,
                                  size: 38,
                                  color:
                                      _selected?.id == p.id
                                          ? Colors.blue
                                          : const Color(0xFF985A37),
                                ),
                              ),
                            ),
                          ),
                        if (_location != null)
                          Marker(
                            point: _location!,
                            width: 26,
                            height: 26,
                            child: const Icon(
                              Icons.my_location,
                              color: Colors.blue,
                              size: 25,
                            ),
                          ),
                      ],
                    ),
                    if (_hasToken)
                      RichAttributionWidget(
                        attributions: [
                          TextSourceAttribution(
                            '© Mapbox',
                            onTap:
                                () => launchUrl(
                                  Uri.parse(
                                    'https://www.mapbox.com/about/maps/',
                                  ),
                                ),
                          ),
                          TextSourceAttribution(
                            '© OpenStreetMap',
                            onTap:
                                () => launchUrl(
                                  Uri.parse(
                                    'https://www.openstreetmap.org/copyright',
                                  ),
                                ),
                          ),
                          TextSourceAttribution(
                            'Improve this map',
                            onTap:
                                () => launchUrl(
                                  Uri.parse(
                                    'https://apps.mapbox.com/feedback/',
                                  ),
                                ),
                          ),
                        ],
                      ),
                  ],
                ),
                Positioned(
                  right: 12,
                  top: 12,
                  child: FloatingActionButton.small(
                    heroTag: 'map_location',
                    onPressed: _locating ? null : _locate,
                    child:
                        _locating
                            ? const SizedBox(
                              width: 18,
                              height: 18,
                              child: CircularProgressIndicator(strokeWidth: 2),
                            )
                            : const Icon(Icons.my_location),
                  ),
                ),
              ],
            ),
          ),
          if (selected != null)
            Card(
              child: Padding(
                padding: const EdgeInsets.all(8),
                child: Column(
                  children: [
                    ListTile(
                      contentPadding: EdgeInsets.zero,
                      leading:
                          selected.imageUrl.startsWith('assets/')
                              ? Image.asset(
                                selected.imageUrl,
                                width: 64,
                                height: 64,
                                fit: BoxFit.cover,
                                errorBuilder:
                                    (_, __, ___) => const Icon(Icons.landscape),
                              )
                              : const Icon(Icons.landscape),
                      title: Text(
                        app.isArabic ? selected.nameAr : selected.name,
                      ),
                      subtitle: Text(
                        app.isArabic ? selected.locationAr : selected.location,
                      ),
                      trailing: IconButton(
                        onPressed: () => app.toggleFavorite(selected.id),
                        icon: Icon(
                          app.isFavorite(selected.id)
                              ? Icons.favorite
                              : Icons.favorite_border,
                        ),
                      ),
                      onTap: () => context.push('/place/${selected.id}'),
                    ),
                    Wrap(
                      spacing: 8,
                      children: [
                        TextButton(
                          onPressed:
                              () => context.push('/place/${selected.id}'),
                          child: Text(t('Details', 'التفاصيل')),
                        ),
                        TextButton(
                          onPressed:
                              _routing
                                  ? null
                                  : () async {
                                    if (_location == null) await _locate();
                                    if (mounted &&
                                        _location != null &&
                                        _point(selected) != null)
                                      await _directions([
                                        _location!,
                                        _point(selected)!,
                                      ]);
                                  },
                          child: Text(t('Driving route', 'مسار القيادة')),
                        ),
                        TextButton(
                          onPressed: () async {
                            final p = _point(selected);
                            if (p != null)
                              await launchUrl(
                                Uri.https('www.google.com', '/maps/dir/', {
                                  'api': '1',
                                  'destination': '${p.latitude},${p.longitude}',
                                }),
                                mode: LaunchMode.externalApplication,
                              );
                          },
                          child: Text(t('Navigate', 'الملاحة')),
                        ),
                      ],
                    ),
                  ],
                ),
              ),
            ),
          SizedBox(
            height: 100,
            child: ListView.builder(
              scrollDirection: Axis.horizontal,
              itemCount: places.length,
              itemBuilder: (context, i) {
                final p = places[i];
                return SizedBox(
                  width: 185,
                  child: Card(
                    child: ListTile(
                      onTap: () => _select(p),
                      title: Text(
                        app.isArabic ? p.nameAr : p.name,
                        maxLines: 2,
                        overflow: TextOverflow.ellipsis,
                      ),
                      subtitle: Text(
                        _nearby && _location != null
                            ? '${(Distance()(_location!, _point(p)!) / 1000).toStringAsFixed(1)} km · ${t('straight line', 'خط مستقيم')}'
                            : app.isArabic
                            ? p.locationAr
                            : p.location,
                        maxLines: 2,
                        overflow: TextOverflow.ellipsis,
                      ),
                    ),
                  ),
                );
              },
            ),
          ),
          Padding(
            padding: const EdgeInsets.only(bottom: 4),
            child: Text(
              '${places.length} ${t('mapped destinations · sourced points, not verified entrances', 'وجهة على الخريطة · نقاط مرجعية وليست مداخل مؤكدة')}',
              style: Theme.of(context).textTheme.labelSmall,
            ),
          ),
        ],
      ),
    );
  }
}
