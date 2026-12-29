import 'package:flutter/material.dart';
import 'package:flutter_map/flutter_map.dart';
import 'package:go_router/go_router.dart';
import 'package:latlong2/latlong.dart';
import 'package:provider/provider.dart';
import 'package:url_launcher/url_launcher.dart';
import '../../core/i18n/translate.dart';
import '../../core/providers/app_provider.dart';
import '../../core/services/device_location.dart';
import '../../core/services/place_search.dart';
import '../../data/mock/jordan_place_seed.dart';
import '../../data/models/models.dart';
import '../../data/services/place_map_links.dart';
import '../ai_planner/itinerary_place_card.dart';
import '../ai_planner/saved_plans_store.dart';
import '../../core/widgets/heritage_design.dart';
import '../../core/widgets/app_back_leading.dart';
import 'jordan_base_map.dart';
import 'map_clusters.dart';
import 'destination_map_button.dart';
import 'jordan_gis.dart';
import 'map_point_repository.dart';
import 'map_routing_service.dart';
import 'map_destination_card.dart';

/// Jordan destination map. The Esri street map works without a token. Mapbox and a
/// self-hosted OSRM endpoint can be configured with Dart defines.
class JordanMapScreen extends StatefulWidget {
  const JordanMapScreen({
    super.key,
    this.plan,
    this.onOpenMenu,
    this.onBackToHome,
    this.tileProvider,
    this.routingService = const MapRoutingService(),
  });

  final SavedPlanRecord? plan;
  final VoidCallback? onOpenMenu;
  final VoidCallback? onBackToHome;
  final TileProvider? tileProvider;
  final MapRoutingService routingService;

  @override
  State<JordanMapScreen> createState() => _JordanMapScreenState();
}

class _JordanMapScreenState extends State<JordanMapScreen> {
  static const _token = String.fromEnvironment('MAPBOX_ACCESS_TOKEN');
  static const _imageryTiles = String.fromEnvironment(
    'IMAGERY_TILE_URL',
    defaultValue:
        'https://services.arcgisonline.com/arcgis/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',
  );
  static const _terrainTiles = String.fromEnvironment(
    'TOPOGRAPHIC_TILE_URL',
    defaultValue:
        'https://services.arcgisonline.com/arcgis/rest/services/World_Topo_Map/MapServer/tile/{z}/{y}/{x}',
  );
  static const _jordan = LatLng(31.2, 36.1);
  final _controller = MapController();
  final _search = TextEditingController();
  String _category = 'all';
  bool _satellite = false, _locating = false, _nearby = false;
  bool _terrain = false;
  bool _showSearchResults = false;
  bool _showBoundaries = false, _showHeritage = true;
  GisFeature? _region;
  int? _radiusKm;
  bool _tileError = false;
  int _tileRefresh = 0;
  int _day = 0;
  int _mapZoom = 7;
  late final Map<String, Place> _offlineById = {
    for (final p in JordanPlaceSeed.offlinePlaces) p.id: p,
  };
  LatLng? _location;
  Place? _selected;
  String? _notice;
  MapRoute? _route;
  bool _routeLoading = false;
  String? _routeError;
  int _routeRequest = 0;

  bool get _hasToken => _token.startsWith('pk.');

  String t(String en, String ar) =>
      context.read<AppProvider>().isArabic ? ar : tr(en);

  Future<void> _open(String url) async {
    var opened = false;
    try {
      opened = await launchUrl(
        Uri.parse(url),
        mode: LaunchMode.externalApplication,
      );
    } catch (_) {}
    if (!opened && mounted) {
      setState(
        () =>
            _notice = t(
              'Could not open navigation link.',
              'تعذر فتح رابط الملاحة.',
            ),
      );
    }
  }

  @override
  void dispose() {
    _search.dispose();
    _controller.dispose();
    super.dispose();
  }

  MapPin? _pin(Place p) =>
      MapPointRepository.forPlace(p, fallback: _offlineById[p.id]);

  LatLng? _point(Place p) => _pin(p)?.point;

  void _resetRoute() {
    _routeRequest++;
    _route = null;
    _routeLoading = false;
    _routeError = null;
  }

  Future<void> _showDayRoute() async {
    final stops = _dayStops;
    final plan = widget.plan;
    if (plan == null || plan.days.isEmpty) return;
    final points = stops.map(_point).toList();
    if (stops.length != plan.days[_day].placeIds.length ||
        points.any((point) => point == null)) {
      setState(
        () =>
            _routeError = t(
              'A stop is missing coordinates. Check the itinerary.',
              'إحداثيات إحدى المحطات غير متوفرة. تحقق من الرحلة.',
            ),
      );
      return;
    }
    if (points.length == 1) {
      final url = PlaceMapLinks.directions(stops.first);
      if (url != null) await _open(url.toString());
      return;
    }
    if (points.length < 2 || points.length > 25) {
      setState(
        () =>
            _routeError = t(
              'A driving route needs 2–25 stops.',
              'يتطلب مسار القيادة من محطتين إلى 25 محطة.',
            ),
      );
      return;
    }
    final request = ++_routeRequest;
    setState(() {
      _routeLoading = true;
      _routeError = null;
    });
    try {
      final route = await widget.routingService.driving(points.cast<LatLng>());
      if (!mounted || request != _routeRequest) return;
      setState(() {
        _route = route;
        _routeLoading = false;
      });
      if (route.points.every((point) => point == route.points.first)) {
        _controller.move(route.points.first, 14);
      } else {
        _controller.fitCamera(
          CameraFit.bounds(
            bounds: LatLngBounds.fromPoints(route.points),
            padding: const EdgeInsets.all(36),
          ),
        );
      }
    } catch (_) {
      if (!mounted || request != _routeRequest) return;
      setState(() {
        _routeLoading = false;
        _routeError = t(
          'Could not load the driving route. Check your connection and try again.',
          'تعذر تحميل مسار القيادة. تحقق من الاتصال وحاول مجددًا.',
        );
      });
    }
  }

  bool _inRegion(Place place, GisFeature region) {
    final pin = _pin(place);
    if (pin == null) return false;
    if (!pin.isArea) return region.contains(pin.point);
    final governorate =
        place.sourceData['governorate'] ??
        _offlineById[place.id]?.sourceData['governorate'];
    return governorate is String &&
        JordanGis.normalizeName(governorate) ==
            JordanGis.normalizeName(region.id);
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
    final q = normalizePlaceSearch(_search.text);
    final list =
        (widget.plan == null ? JordanPlaceSeed.places : _dayStops)
            .where(
              (p) =>
                  (_category == 'all' || p.category == _category) &&
                  (_region == null || _inRegion(p, _region!)) &&
                  (_radiusKm == null ||
                      (_location != null &&
                          _pin(p)?.isArea == false &&
                          JordanGis.distanceKm(_location!, _point(p)!) <=
                              _radiusKm!)) &&
                  (q.isEmpty ||
                      [
                        p.name,
                        p.nameAr,
                        p.location,
                        p.locationAr,
                      ].any((s) => matchesPlaceSearch(s, q))) &&
                  _point(p) != null,
            )
            .toList();
    if (_nearby && _location != null) {
      list.removeWhere((p) => _pin(p)?.isArea != false);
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

  void _setRegion(GisFeature? region) {
    setState(() {
      _region = region;
      _selected = null;
    });
    if (region == null) {
      _controller.move(_jordan, 7);
    } else {
      _controller.fitCamera(
        CameraFit.bounds(
          bounds: LatLngBounds.fromPoints(region.outlinePoints.toList()),
          padding: const EdgeInsets.all(36),
        ),
      );
    }
  }

  Future<void> _chooseRegion() async {
    final result = await showDialog<String>(
      context: context,
      builder:
          (context) => SimpleDialog(
            title: Text(t('Choose governorate', 'اختر المحافظة')),
            children: [
              SimpleDialogOption(
                onPressed: () => Navigator.pop(context, ''),
                child: Text(t('All Jordan', 'جميع الأردن')),
              ),
              for (final region in JordanGis.governorates)
                SimpleDialogOption(
                  onPressed: () => Navigator.pop(context, region.id),
                  child: Text(
                    context.read<AppProvider>().isArabic
                        ? region.nameAr
                        : region.name,
                  ),
                ),
            ],
          ),
    );
    if (!mounted || result == null) return;
    _setRegion(
      result.isEmpty
          ? null
          : JordanGis.governorates.firstWhere((r) => r.id == result),
    );
  }

  Future<void> _handleMapTap(LatLng point) async {
    GisFeature? feature;
    if (_showHeritage && _mapZoom >= 10) {
      feature = JordanGis.heritage.where((f) => f.contains(point)).firstOrNull;
    }
    if (feature == null && _showBoundaries) {
      feature =
          JordanGis.governorates.where((f) => f.contains(point)).firstOrNull;
    }
    if (feature == null || !mounted) return;
    final selected = feature;
    final region = selected.kind == 'governorate';
    final arabic = context.read<AppProvider>().isArabic;
    final count =
        region
            ? JordanPlaceSeed.places.where((p) => _inRegion(p, selected)).length
            : 0;
    await showModalBottomSheet<void>(
      context: context,
      builder:
          (sheetContext) => SafeArea(
            child: Padding(
              padding: const EdgeInsets.all(20),
              child: Column(
                mainAxisSize: MainAxisSize.min,
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    arabic ? selected.nameAr : selected.name,
                    style: Theme.of(context).textTheme.titleLarge,
                  ),
                  const SizedBox(height: 8),
                  Text(
                    region
                        ? t(
                          tr('{0} catalog destinations in this governorate', [count]),
                          'وجهات الدليل في هذه المحافظة: $count',
                        )
                        : t(
                          'Mapped feature outline. Boundaries may differ from official heritage limits.',
                          'حدود معلم مرسومة على الخريطة. قد تختلف عن الحدود التراثية الرسمية.',
                        ),
                  ),
                  const SizedBox(height: 12),
                  FilledButton(
                    onPressed: () {
                      Navigator.pop(sheetContext);
                      if (region) {
                        _setRegion(selected);
                      } else {
                        final place =
                            JordanPlaceSeed.places
                                .where((p) => p.id == selected.id)
                                .firstOrNull;
                        if (place != null) _select(place);
                      }
                    },
                    child: Text(
                      region
                          ? t('Show destinations', 'عرض الوجهات')
                          : t('Show destination', 'عرض الوجهة'),
                    ),
                  ),
                  TextButton(
                    onPressed: () => _open(selected.source),
                    child: Text(
                      '${t('Data source', 'مصدر البيانات')} · ${selected.license}',
                    ),
                  ),
                ],
              ),
            ),
          ),
    );
  }

  Future<void> _chooseRadius() async {
    final radius = await showDialog<int>(
      context: context,
      builder:
          (context) => SimpleDialog(
            title: Text(t('Distance from your location', 'المسافة من موقعك')),
            children: [
              SimpleDialogOption(
                onPressed: () => Navigator.pop(context, 0),
                child: Text(t('Any distance', 'أي مسافة')),
              ),
              for (final km in [5, 10, 25, 50, 100])
                SimpleDialogOption(
                  onPressed: () => Navigator.pop(context, km),
                  child: Text('$km km'),
                ),
            ],
          ),
    );
    if (!mounted || radius == null) return;
    if (radius > 0 && _location == null) await _locate();
    if (!mounted) return;
    setState(() {
      _radiusKm = radius == 0 || _location == null ? null : radius;
      if (_radiusKm != null) _nearby = false;
      _selected = null;
    });
    if (_radiusKm != null)
      _controller.move(_location!, _radiusKm! > 50 ? 8 : 10);
  }

  Future<void> _gisControls() async {
    await showModalBottomSheet<void>(
      context: context,
      isScrollControlled: true,
      builder:
          (context) => StatefulBuilder(
            builder:
                (context, refresh) => SafeArea(
                  child: SingleChildScrollView(
                    padding: const EdgeInsets.fromLTRB(16, 12, 16, 20),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      mainAxisSize: MainAxisSize.min,
                      children: [
                        Text(
                          t('GIS map layers', 'طبقات نظم المعلومات الجغرافية'),
                          style: Theme.of(context).textTheme.titleLarge,
                        ),
                        SwitchListTile(
                          contentPadding: EdgeInsets.zero,
                          title: Text(
                            t('Topographic map', 'الخريطة الطبوغرافية'),
                          ),
                          subtitle: Text(
                            t(
                              'Terrain and geographic features',
                              'التضاريس والمعالم الجغرافية',
                            ),
                          ),
                          value: _terrain,
                          onChanged: (v) {
                            setState(() {
                              _terrain = v;
                              if (v) _satellite = false;
                              _tileError = false;
                            });
                            refresh(() {});
                          },
                        ),
                        SwitchListTile(
                          contentPadding: EdgeInsets.zero,
                          title: Text(
                            t('Governorate boundaries', 'حدود المحافظات'),
                          ),
                          secondary: Icon(
                            Icons.map_outlined,
                            color: HeritageTone.of(context).accent,
                          ),
                          value: _showBoundaries,
                          onChanged: (v) {
                            setState(() => _showBoundaries = v);
                            refresh(() {});
                          },
                        ),
                        SwitchListTile(
                          contentPadding: EdgeInsets.zero,
                          secondary: const Icon(
                            Icons.crop_square_rounded,
                            color: Color(0xFFC58122),
                          ),
                          title: Text(
                            t(
                              'Mapped heritage outlines',
                              'حدود المعالم التراثية المرسومة',
                            ),
                          ),
                          subtitle: Text(
                            t(
                              'Community-mapped outlines where available',
                              'حدود مرسومة مجتمعيًا عند توفرها',
                            ),
                          ),
                          value: _showHeritage,
                          onChanged: (v) {
                            setState(() => _showHeritage = v);
                            refresh(() {});
                          },
                        ),
                        ListTile(
                          contentPadding: EdgeInsets.zero,
                          leading: const Icon(Icons.map_outlined),
                          title: Text(
                            t('Filter by governorate', 'تصفية حسب المحافظة'),
                          ),
                          subtitle: Text(
                            _region == null
                                ? t('All Jordan', 'جميع الأردن')
                                : (context.read<AppProvider>().isArabic
                                    ? _region!.nameAr
                                    : _region!.name),
                          ),
                          onTap: () {
                            Navigator.pop(context);
                            _chooseRegion();
                          },
                        ),
                        ListTile(
                          contentPadding: EdgeInsets.zero,
                          leading: const Icon(Icons.radar),
                          title: Text(t('Search radius', 'نطاق البحث')),
                          subtitle: Text(
                            _radiusKm == null
                                ? t('Any distance', 'أي مسافة')
                                : '$_radiusKm km',
                          ),
                          onTap: () {
                            Navigator.pop(context);
                            _chooseRadius();
                          },
                        ),
                        TextButton(
                          onPressed: () {
                            Navigator.pop(context);
                            setState(() {
                              _radiusKm = null;
                              _nearby = false;
                              _category = 'all';
                              _search.clear();
                              _showSearchResults = false;
                            });
                            _setRegion(null);
                          },
                          child: Text(
                            t('Reset map filters', 'إعادة ضبط مرشحات الخريطة'),
                          ),
                        ),
                      ],
                    ),
                  ),
                ),
          ),
    );
  }

  Future<void> _locate() async {
    if (_locating) return;
    setState(() {
      _locating = true;
      _notice = null;
    });
    try {
      final position = await DeviceLocation.locate();
      if (!mounted) return;
      setState(() => _location = position);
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
    FocusScope.of(context).unfocus();
    setState(() {
      _selected = p;
      _showSearchResults = false;
    });
    _controller.move(point, _pin(p)!.isArea ? 8 : 13);
  }

  Future<void> _openGroup(List<Place> group) async {
    final choice = await showModalBottomSheet<Place>(
      context: context,
      isScrollControlled: true,
      builder:
          (context) => SafeArea(
            child: SizedBox(
              height: MediaQuery.sizeOf(context).height * .55,
              child: ListView.builder(
                itemCount: group.length,
                itemBuilder: (context, index) {
                  final p = group[index];
                  return ListTile(
                    leading: const Icon(Icons.place_outlined),
                    title: Text(
                      context.read<AppProvider>().isArabic ? p.nameAr : p.name,
                    ),
                    subtitle:
                        _pin(p)!.isArea
                            ? Text(
                              t(
                                'Governorate reference only',
                                'مرجع المحافظة فقط',
                              ),
                            )
                            : null,
                    onTap: () => Navigator.of(context).pop(p),
                  );
                },
              ),
            ),
          ),
    );
    if (mounted && choice != null) _select(choice);
  }

  bool _highlighted(Place place) =>
      _showHeritage &&
      JordanGis.heritage.any((feature) => feature.id == place.id);

  Marker _placeMarker(Place p, bool arabic) {
    final highlighted = _highlighted(p);
    return Marker(
      point: _point(p)!,
      width: highlighted ? 48 : 38,
      height: highlighted ? 48 : 38,
      child: DestinationMapButton(
        place: p,
        arabic: arabic,
        highlighted: highlighted,
        selected: _selected?.id == p.id,
        onPressed: () => _select(p),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final app = context.watch<AppProvider>();
    final places = _filtered;
    final selected = _selected;
    final groups = MapClusters.group(
      places.where((p) => p.id != selected?.id && !_highlighted(p)),
      (p) => _point(p)!,
      _mapZoom,
    );
    final style =
        _satellite
            ? 'satellite-streets-v12'
            : _terrain
            ? 'outdoors-v12'
            : Theme.of(context).brightness == Brightness.dark
            ? 'dark-v11'
            : 'streets-v12';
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
                ? appBackLeading(context)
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
            tooltip: t('GIS layers and filters', 'الطبقات والمرشحات الجغرافية'),
            onPressed: _gisControls,
            icon: const Icon(Icons.tune_rounded),
          ),
          IconButton(
            tooltip: t('Satellite view', 'عرض الأقمار الصناعية'),
            isSelected: _satellite,
            onPressed:
                () => setState(() {
                  _satellite = !_satellite;
                  if (_satellite) _terrain = false;
                  _tileError = false;
                }),
            icon: const Icon(Icons.layers_outlined),
          ),
        ],
      ),
      body: LayoutBuilder(
        builder: (context, box) {
          // With the keyboard open or in landscape there is not enough height
          // for everything, so the map and search keep the space.
          final roomy = box.maxHeight >= 480 && !_showSearchResults;
          final showSelected = selected != null && roomy;
          final showStrip =
              roomy && (selected == null || box.maxHeight >= 600);
          return Column(
        children: [
          Padding(
            padding: const EdgeInsets.fromLTRB(12, 4, 12, 6),
            child: TextField(
              controller: _search,
              onChanged:
                  (_) => setState(
                    () => _showSearchResults = _search.text.trim().isNotEmpty,
                  ),
              onSubmitted: (_) {
                if (places.isNotEmpty) _select(places.first);
              },
              decoration: InputDecoration(
                prefixIcon: const Icon(Icons.search),
                hintText: t('Search destinations', 'ابحث عن الوجهات'),
                suffixIcon:
                    _search.text.isEmpty
                        ? null
                        : IconButton(
                          tooltip: t('Clear search', 'مسح البحث'),
                          onPressed:
                              () => setState(() {
                                _search.clear();
                                _showSearchResults = false;
                              }),
                          icon: const Icon(Icons.clear),
                        ),
              ),
            ),
          ),
          if (_showSearchResults)
            ConstrainedBox(
              constraints: BoxConstraints(
                maxHeight: (box.maxHeight * .35).clamp(0, 170),
              ),
              child:
                  places.isEmpty
                      ? Padding(
                        padding: const EdgeInsets.all(8),
                        child: Text(
                          t('No destinations found', 'لم يتم العثور على وجهات'),
                        ),
                      )
                      : ListView.builder(
                        shrinkWrap: true,
                        itemCount: places.length,
                        itemBuilder: (context, index) {
                          final p = places[index];
                          return ListTile(
                            dense: true,
                            leading: const Icon(Icons.place_outlined),
                            title: Text(app.isArabic ? p.nameAr : p.name),
                            subtitle: Text(
                              app.isArabic ? p.locationAr : tr(p.location),
                            ),
                            onTap: () => _select(p),
                          );
                        },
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
                              '${t('Day', 'اليوم')} ${i + 1} · ${Place.regionLabel(widget.plan!.days[i].region, app.isArabic)}',
                              overflow: TextOverflow.ellipsis,
                            ),
                          ),
                      ],
                      onChanged: (v) {
                        if (v != null)
                          setState(() {
                            _day = v;
                            _selected = null;
                            _resetRoute();
                          });
                      },
                    ),
                  ),
                ],
              ),
            ),
          if (widget.plan != null && widget.plan!.days.isNotEmpty)
            Padding(
              padding: const EdgeInsets.fromLTRB(12, 4, 12, 6),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  FilledButton.icon(
                    key: const Key('itinerary_route_button'),
                    onPressed:
                        _routeLoading ||
                                widget.plan!.days[_day].placeIds.isEmpty
                            ? null
                            : _route != null
                            ? () => setState(_resetRoute)
                            : _showDayRoute,
                    icon:
                        _routeLoading
                            ? const SizedBox(
                              width: 18,
                              height: 18,
                              child: CircularProgressIndicator(strokeWidth: 2),
                            )
                            : Icon(
                              _route != null
                                  ? Icons.visibility_off
                                  : Icons.route_rounded,
                            ),
                    label: Text(
                      _route != null
                          ? t('Hide route', 'إخفاء المسار')
                          : widget.plan!.days[_day].placeIds.length == 1
                          ? t('Get directions', 'احصل على الاتجاهات')
                          : t('Show day route', 'عرض مسار اليوم'),
                    ),
                  ),
                  if (_route != null)
                    Padding(
                      padding: const EdgeInsets.only(top: 4),
                      child: Text(
                        '${(_route!.distanceMeters / 1000).toStringAsFixed(1)} km · '
                        '${(_route!.durationSeconds / 60).round()} min',
                        textAlign: TextAlign.center,
                        style: Theme.of(context).textTheme.labelMedium,
                      ),
                    ),
                  if (_routeError != null)
                    Text(
                      _routeError!,
                      style: TextStyle(
                        color: Theme.of(context).colorScheme.error,
                      ),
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
                if (_region != null)
                  Padding(
                    padding: const EdgeInsetsDirectional.only(end: 6),
                    child: InputChip(
                      label: Text(
                        app.isArabic ? _region!.nameAr : _region!.name,
                      ),
                      onDeleted: () => _setRegion(null),
                    ),
                  ),
                if (_radiusKm != null)
                  Padding(
                    padding: const EdgeInsetsDirectional.only(end: 6),
                    child: InputChip(
                      label: Text('$_radiusKm km'),
                      onDeleted: () => setState(() => _radiusKm = null),
                    ),
                  ),
                for (final key in ['all', ...JordanPlaceSeed.categories])
                  Padding(
                    padding: const EdgeInsetsDirectional.only(end: 6),
                    child: FilterChip(
                      label: Text(
                        placeCategoryLabel(key, app.isArabic),
                      ),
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
          if (_notice != null)
            Padding(padding: const EdgeInsets.all(8), child: Text(_notice!)),
          Expanded(
            child: Stack(
              children: [
                FlutterMap(
                  mapController: _controller,
                  options: MapOptions(
                    initialCenter: _jordan,
                    initialZoom: 7,
                    minZoom: 5,
                    maxZoom: 20,
                    onTap: (_, point) => _handleMapTap(point),
                    onPositionChanged: (camera, _) {
                      final zoom = camera.zoom.floor();
                      if (mounted && zoom != _mapZoom) {
                        setState(() => _mapZoom = zoom);
                      }
                    },
                  ),
                  children: [
                    TileLayer(
                      key: ValueKey((_satellite, _terrain, _tileRefresh)),
                      tileProvider: widget.tileProvider,
                      errorTileCallback: (_, __, ___) {
                        if (!_tileError) {
                          WidgetsBinding.instance.addPostFrameCallback((_) {
                            if (mounted && !_tileError)
                              setState(() => _tileError = true);
                          });
                        }
                      },
                      urlTemplate:
                          _hasToken
                              ? 'https://api.mapbox.com/styles/v1/mapbox/$style/tiles/256/{z}/{x}/{y}?access_token=$_token'
                              : _satellite
                              ? _imageryTiles
                              : _terrain
                              ? _terrainTiles
                              : jordanStreetTiles,
                      userAgentPackageName: 'com.tourathi.app',
                      maxNativeZoom: 19,
                    ),
                    if (!_satellite) const JordanFocusLayer(),
                    if (_showBoundaries || _showHeritage)
                      PolygonLayer(
                        polygons: [
                          for (final feature in JordanGis.features)
                            if ((feature.kind == 'governorate' &&
                                    _showBoundaries) ||
                                (feature.kind == 'heritage' && _showHeritage))
                              for (final polygon in feature.polygons)
                                Polygon(
                                  points: polygon.first,
                                  holePointsList:
                                      polygon.length > 1
                                          ? polygon.skip(1).toList()
                                          : null,
                                  color:
                                      feature.kind == 'heritage'
                                          ? const Color(0x30D89836)
                                          : _region?.id == feature.id
                                          ? const Color(0x304C9972)
                                          : const Color(0x0C47795C),
                                  borderColor:
                                      feature.kind == 'heritage'
                                          ? const Color(0xFFC58122)
                                          : const Color(0xAA356447),
                                  borderStrokeWidth:
                                      feature.kind == 'heritage' ? 2.5 : 1.5,
                                ),
                        ],
                      ),
                    if (_radiusKm != null && _location != null)
                      CircleLayer(
                        circles: [
                          CircleMarker(
                            point: _location!,
                            radius: _radiusKm! * 1000.0,
                            useRadiusInMeter: true,
                            color: const Color(0x223B82F6),
                            borderColor: const Color(0xFF2563EB),
                            borderStrokeWidth: 2,
                          ),
                        ],
                      ),
                    if (_route != null)
                      PolylineLayer(
                        polylines: [
                          Polyline(
                            points: _route!.points,
                            strokeWidth: 5,
                            color: const Color(0xFF2376D2),
                          ),
                        ],
                      ),
                    MarkerLayer(
                      markers: [
                        for (final group in groups)
                          if (group.length > 1)
                            Marker(
                              point: MapClusters.center(
                                group.map((p) => _point(p)!),
                              ),
                              width: 44,
                              height: 44,
                              child: Semantics(
                                button: true,
                                label:
                                    '${group.length} ${t('destinations', 'وجهة')}',
                                child: GestureDetector(
                                  onTap: () {
                                    final first = _point(group.first)!;
                                    final same = group.every(
                                      (p) => _point(p) == first,
                                    );
                                    if (same || _mapZoom >= 16) {
                                      _openGroup(group);
                                      return;
                                    }
                                    _controller.move(
                                      MapClusters.center(
                                        group.map((p) => _point(p)!),
                                      ),
                                      (_mapZoom + 2.0).clamp(3.0, 19.0),
                                    );
                                  },
                                  child: Container(
                                    alignment: Alignment.center,
                                    decoration: BoxDecoration(
                                      color: const Color(0xFF315B4A),
                                      shape: BoxShape.circle,
                                      border: Border.all(
                                        color: Colors.white,
                                        width: 2,
                                      ),
                                    ),
                                    child: Text(
                                      '${group.every((p) => _pin(p)!.isArea) ? '≈' : ''}${group.length}',
                                      style: const TextStyle(
                                        color: Colors.white,
                                        fontWeight: FontWeight.bold,
                                      ),
                                    ),
                                  ),
                                ),
                              ),
                            )
                          else
                            _placeMarker(group.first, app.isArabic),
                        for (final place in places)
                          if (place.id != selected?.id && _highlighted(place))
                            _placeMarker(place, app.isArabic),
                        if (selected != null && _point(selected) != null)
                          _placeMarker(selected, app.isArabic),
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
                    if (!_hasToken)
                      Align(
                        alignment: Alignment.bottomRight,
                        child: Material(
                          color: Colors.white,
                          child: InkWell(
                            onTap:
                                () => _open(
                                  _satellite
                                      ? 'https://goto.arcgisonline.com/maps/World_Imagery'
                                      : _terrain
                                      ? 'https://services.arcgisonline.com/arcgis/rest/services/World_Topo_Map/MapServer'
                                      : jordanStreetAttributionUrl,
                                ),
                            child: Padding(
                              padding: const EdgeInsets.all(4),
                              child: Text(
                                _satellite
                                    ? 'Esri, Vantor, Earthstar Geographics, GIS User Community'
                                    : _terrain
                                    ? (widget.plan != null
                                        ? 'Esri World Topographic Map · © OpenStreetMap'
                                        : 'Esri World Topographic Map · © OpenStreetMap contributors')
                                    : jordanStreetAttribution,
                                style: const TextStyle(
                                  fontSize: 12,
                                  color: Colors.black87,
                                ),
                              ),
                            ),
                          ),
                        ),
                      ),
                  ],
                ),
                if (_showBoundaries)
                  Positioned(
                    left: 4,
                    bottom: 2,
                    child: Material(
                      color: Colors.white,
                      child: InkWell(
                        onTap:
                            () => _open(
                              'https://www.geoboundaries.org/api/current/gbOpen/JOR/ADM1/',
                            ),
                        child: const Padding(
                          padding: EdgeInsets.all(4),
                          child: Text(
                            'geoBoundaries · CC BY 2.5',
                            style: TextStyle(
                              fontSize: 12,
                              color: Colors.black87,
                            ),
                          ),
                        ),
                      ),
                    ),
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
                if (_tileError)
                  Positioned(
                    left: 12,
                    right: 64,
                    bottom: 30,
                    child: Material(
                      elevation: 2,
                      borderRadius: BorderRadius.circular(10),
                      child: TextButton.icon(
                        onPressed:
                            () => setState(() {
                              _tileError = false;
                              _tileRefresh++;
                            }),
                        icon: const Icon(Icons.refresh),
                        label: Text(
                          t(
                            'Some map tiles failed. Retry',
                            'تعذر تحميل بعض مربعات الخريطة. أعد المحاولة',
                          ),
                        ),
                      ),
                    ),
                  ),
              ],
            ),
          ),
          if (showSelected)
            MapSelectedDestinationCard(
              place: selected,
              arabic: app.isArabic,
              favorite: app.isFavorite(selected.id),
              onFavorite: () => app.toggleFavorite(selected.id),
              onDetails:
                  () => context.push(
                    '/place/${Uri.encodeComponent(selected.id)}',
                  ),
              onNavigate: () async {
                final url = PlaceMapLinks.directions(selected);
                if (url != null) await _open(url.toString());
              },
            ),
          if (showStrip) Padding(
            padding: const EdgeInsets.fromLTRB(16, 10, 16, 6),
            child: Row(
              children: [
                Expanded(
                  child: Text(
                    widget.plan == null
                        ? t('Destinations', 'الوجهات')
                        : t('Itinerary stops', 'محطات الرحلة'),
                    style: Theme.of(context).textTheme.titleMedium?.copyWith(
                      fontWeight: FontWeight.w800,
                    ),
                  ),
                ),
                Text(
                  '${places.length} ${t('places', 'وجهة')}',
                  style: Theme.of(context).textTheme.labelMedium,
                ),
              ],
            ),
          ),
          if (showStrip) SizedBox(
            height: 150,
            child: ListView.separated(
              scrollDirection: Axis.horizontal,
              padding: const EdgeInsets.symmetric(horizontal: 12),
              itemCount: places.length,
              separatorBuilder: (_, __) => const SizedBox(width: 9),
              itemBuilder: (context, i) {
                final p = places[i];
                final distance =
                    _nearby && _location != null
                        ? '${(Distance()(_location!, _point(p)!) / 1000).toStringAsFixed(1)} km'
                        : null;
                return MapDestinationCard(
                  place: p,
                  arabic: app.isArabic,
                  selected: selected?.id == p.id,
                  number: widget.plan != null ? i + 1 : null,
                  distance: distance,
                  onTap: () => _select(p),
                );
              },
            ),
          ),
          const SizedBox(height: 8),
        ],
          );
        },
      ),
    );
  }
}
