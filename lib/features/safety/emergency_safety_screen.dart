import 'package:flutter/material.dart';
import 'package:flutter_map/flutter_map.dart';
import 'package:geolocator/geolocator.dart';
import 'package:latlong2/latlong.dart';
import 'package:provider/provider.dart';
import 'package:url_launcher/url_launcher.dart';

import '../../core/i18n/translate.dart';
import '../../core/providers/app_provider.dart';
import '../../core/widgets/heritage_design.dart';
import '../../core/widgets/app_back_leading.dart';
import '../map/jordan_base_map.dart';
import '../../core/theme/app_typography.dart';
import 'safety_services.dart';

class EmergencySafetyScreen extends StatefulWidget {
  const EmergencySafetyScreen({
    super.key,
    this.locationProvider,
    this.tileProvider,
  });
  final Future<LatLng> Function()? locationProvider;
  final TileProvider? tileProvider;

  @override
  State<EmergencySafetyScreen> createState() => _EmergencySafetyScreenState();
}

class _EmergencySafetyScreenState extends State<EmergencySafetyScreen> {
  LatLng? _location;
  List<SafetyService> _services = const [];
  bool _loading = false;
  bool? _police;
  String? _error;
  bool _settings = false;
  bool _showMap = false;
  bool get _ar => context.read<AppProvider>().isArabic;
  String t(String en, String ar) => _ar ? ar : tr(en);

  Future<void> _open(Uri uri) async {
    var opened = false;
    try {
      opened = await launchUrl(uri, mode: LaunchMode.externalApplication);
    } catch (_) {}
    if (!opened && mounted) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text(
            t('Could not open the requested app.', 'تعذر فتح التطبيق المطلوب.'),
          ),
        ),
      );
    }
  }

  Future<void> _locate() async {
    if (_loading) return;
    setState(() {
      _loading = true;
      _error = null;
      _settings = false;
    });
    try {
      final position =
          await (widget.locationProvider ?? SafetyServices.currentLocation)();
      final services = await SafetyServices.load();
      if (!mounted) return;
      setState(() {
        _location = position;
        _services = services;
      });
    } on LocationFailure catch (error) {
      if (mounted)
        setState(() {
          _settings = error.needsSettings;
          _error = t(
            'Location permission or GPS is unavailable. You can still call 911.',
            'إذن الموقع أو GPS غير متاح. يمكنك الاتصال بـ 911.',
          );
        });
    } catch (_) {
      if (mounted)
        setState(
          () =>
              _error = t(
                'Could not load your location or nearby services. You can still call 911.',
                'تعذر تحميل موقعك أو الخدمات القريبة. يمكنك الاتصال بـ 911.',
              ),
        );
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  String _type(SafetyServiceType type) => switch (type) {
    SafetyServiceType.emergencyHospital => t(
      'Hospital · emergency listed',
      'مستشفى · طوارئ مدرجة',
    ),
    SafetyServiceType.emergencyClinic => t(
      'Clinic · emergency listed',
      'عيادة · طوارئ مدرجة',
    ),
    SafetyServiceType.hospital => t(
      'Hospital · emergency service unverified',
      'مستشفى · خدمة الطوارئ غير مؤكدة',
    ),
    SafetyServiceType.police => t('Police station', 'مركز شرطة'),
  };

  @override
  Widget build(BuildContext context) {
    final ar = context.watch<AppProvider>().isArabic;
    final theme = Theme.of(context);
    final position = _location;
    final nearby =
        position == null
            ? <SafetyService>[]
            : SafetyServices.nearest(
              _services,
              position,
              police: _police,
            ).where((s) => s.distanceKm(position) <= 50).take(6).toList();
    return Scaffold(
      appBar: AppBar(
        leading: appBackLeading(context),
        title: Text(t('Emergency & safety', 'السلامة والطوارئ')),
      ),
      body: ListView(
        padding: const EdgeInsets.fromLTRB(16, 8, 16, 28),
        children: [
          Container(
            padding: const EdgeInsets.all(22),
            decoration: BoxDecoration(
              gradient: const LinearGradient(
                colors: [Color(0xFF9C392E), Color(0xFF63241F)],
                begin: Alignment.topLeft,
                end: Alignment.bottomRight,
              ),
              borderRadius: BorderRadius.circular(28),
            ),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const Icon(
                  Icons.health_and_safety_outlined,
                  color: Colors.white,
                  size: 32,
                ),
                const SizedBox(height: 14),
                Text(
                  t('Need urgent help?', 'هل تحتاج مساعدة عاجلة؟'),
                  style: const TextStyle(
                    color: Colors.white,
                    fontFamily: AppTypography.displayFont,
                    fontFamilyFallback: AppTypography.displayFallback,
                    fontSize: 25,
                    fontWeight: FontWeight.w800,
                  ),
                ),
                const SizedBox(height: 5),
                Text(
                  t(
                    'Jordan’s unified emergency line for ambulance, fire and police.',
                    'رقم الطوارئ الموحد في الأردن للإسعاف والإطفاء والشرطة.',
                  ),
                  style: const TextStyle(color: Colors.white70),
                ),
                const SizedBox(height: 18),
                SizedBox(
                  width: double.infinity,
                  child: FilledButton.icon(
                    style: FilledButton.styleFrom(
                      backgroundColor: Colors.white,
                      foregroundColor: const Color(0xFF762B24),
                      padding: const EdgeInsets.symmetric(vertical: 15),
                    ),
                    onPressed: () => _open(Uri(scheme: 'tel', path: '911')),
                    icon: const Icon(Icons.call_rounded),
                    label: Text(
                      t('Call 911', 'اتصل بـ 911'),
                      style: const TextStyle(fontWeight: FontWeight.w800),
                    ),
                  ),
                ),
              ],
            ),
          ),
          const SizedBox(height: 24),
          Row(
            children: [
              Icon(
                Icons.near_me_outlined,
                color: HeritageTone.of(context).accent,
              ),
              const SizedBox(width: 9),
              Expanded(
                child: Text(
                  t('Nearby safety services', 'خدمات السلامة القريبة'),
                  style: theme.textTheme.titleLarge?.copyWith(
                    fontWeight: FontWeight.w800,
                  ),
                ),
              ),
            ],
          ),
          const SizedBox(height: 8),
          Text(
            t(
              'Find mapped hospitals and police stations around your location.',
              'اعثر على المستشفيات ومراكز الشرطة المرسومة حول موقعك.',
            ),
            style: theme.textTheme.bodyMedium,
          ),
          const SizedBox(height: 12),
          if (position == null)
            FilledButton.icon(
              onPressed: _loading ? null : _locate,
              icon:
                  _loading
                      ? const SizedBox(
                        width: 18,
                        height: 18,
                        child: CircularProgressIndicator(strokeWidth: 2),
                      )
                      : const Icon(Icons.my_location),
              label: Text(t('Find nearby services', 'ابحث عن الخدمات القريبة')),
            )
          else ...[
            Wrap(
              spacing: 8,
              children: [
                for (final option in [null, false, true])
                  ChoiceChip(
                    label: Text(
                      option == null
                          ? t('All', 'الكل')
                          : option
                          ? t('Police', 'الشرطة')
                          : t('Healthcare', 'الرعاية الصحية'),
                    ),
                    selected: _police == option,
                    onSelected: (_) => setState(() => _police = option),
                  ),
              ],
            ),
            const SizedBox(height: 8),
            Row(
              children: [
                Expanded(
                  child: TextButton.icon(
                    onPressed: () => setState(() => _showMap = !_showMap),
                    icon: Icon(
                      _showMap ? Icons.map_outlined : Icons.map_rounded,
                    ),
                    label: Text(
                      _showMap
                          ? t('Hide map', 'إخفاء الخريطة')
                          : t('Show map', 'عرض الخريطة'),
                    ),
                  ),
                ),
                TextButton.icon(
                  onPressed: _loading ? null : _locate,
                  icon: const Icon(Icons.refresh),
                  label: Text(t('Refresh', 'تحديث')),
                ),
              ],
            ),
            if (_showMap)
              _SafetyMap(
                location: position,
                services: nearby,
                tileProvider: widget.tileProvider,
                arabic: ar,
              ),
            if (nearby.isEmpty)
              Text(
                t(
                  'No matching mapped services within 50 km. Call 911 for urgent help.',
                  'لا توجد خدمات مطابقة على الخريطة ضمن 50 كم. اتصل بـ 911 للمساعدة العاجلة.',
                ),
              )
            else
              for (final service in nearby)
                Card(
                  margin: const EdgeInsets.only(bottom: 8),
                  child: ListTile(
                    leading: CircleAvatar(
                      backgroundColor:
                          service.isPolice
                              ? const Color(0xFF315A70)
                              : const Color(0xFF397052),
                      foregroundColor: Colors.white,
                      child: Icon(
                        service.isPolice
                            ? Icons.local_police_outlined
                            : Icons.local_hospital_outlined,
                      ),
                    ),
                    title: Text(
                      ar ? service.nameAr : service.name,
                      style: const TextStyle(fontWeight: FontWeight.w700),
                    ),
                    subtitle: Text(
                      '${_type(service.type)} · ${service.distanceKm(position).toStringAsFixed(1)} km',
                    ),
                    trailing: IconButton(
                      tooltip: t('Navigate', 'الملاحة'),
                      icon: const Icon(Icons.directions_outlined),
                      onPressed:
                          () => _open(
                            Uri.https('www.google.com', '/maps/dir/', {
                              'api': '1',
                              'destination':
                                  '${service.point.latitude},${service.point.longitude}',
                            }),
                          ),
                    ),
                    onTap: () => _open(Uri.parse(service.source)),
                  ),
                ),
            Text(
              t(
                'Distances are straight-line estimates. Hours and emergency availability are unverified. Tap a service to view its OpenStreetMap source.',
                'المسافات تقديرية بخط مستقيم. ساعات العمل وتوفر الطوارئ غير مؤكدة. اضغط على الخدمة لعرض مصدر OpenStreetMap.',
              ),
              style: theme.textTheme.bodySmall,
            ),
          ],
          if (_error != null) ...[
            const SizedBox(height: 8),
            Text(_error!, style: theme.textTheme.bodyMedium),
            if (_settings)
              TextButton(
                onPressed: Geolocator.openAppSettings,
                child: Text(t('Open app settings', 'فتح إعدادات التطبيق')),
              ),
          ],
          const SizedBox(height: 6),
          Text(
            t(
              'Location is requested only when you choose. Opening the map loads third-party map tiles.',
              'يُطلب الموقع عند اختيارك فقط. فتح الخريطة يحمّل خرائط من مزود خارجي.',
            ),
            style: theme.textTheme.bodySmall,
          ),
        ],
      ),
    );
  }
}

class _SafetyMap extends StatelessWidget {
  const _SafetyMap({
    required this.location,
    required this.services,
    required this.arabic,
    this.tileProvider,
  });
  final LatLng location;
  final List<SafetyService> services;
  final bool arabic;
  final TileProvider? tileProvider;

  @override
  Widget build(BuildContext context) {
    final bounds =
        services.isEmpty
            ? null
            : LatLngBounds.fromPoints([
              location,
              ...services.map((s) => s.point),
            ]);
    return ClipRRect(
      borderRadius: BorderRadius.circular(20),
      child: SizedBox(
        height: 220,
        child: FlutterMap(
          key: ValueKey((location, Object.hashAll(services.map((s) => s.id)))),
          options: MapOptions(
            initialCenter: location,
            initialZoom: 12,
            initialCameraFit:
                bounds == null
                    ? null
                    : CameraFit.bounds(
                      bounds: bounds,
                      padding: const EdgeInsets.all(32),
                      maxZoom: 14,
                    ),
          ),
          children: [
            TileLayer(
              urlTemplate: jordanStreetTiles,
              maxNativeZoom: 19,
              userAgentPackageName: 'com.tourathi.app',
              tileProvider: tileProvider,
            ),
            const JordanFocusLayer(),
            MarkerLayer(
              markers: [
                Marker(
                  point: location,
                  width: 30,
                  height: 30,
                  child: const Icon(Icons.my_location, color: Colors.blue),
                ),
                for (final s in services)
                  Marker(
                    point: s.point,
                    width: 30,
                    height: 30,
                    child: Icon(
                      s.isPolice ? Icons.local_police : Icons.local_hospital,
                      color:
                          s.isPolice
                              ? const Color(0xFF315A70)
                              : const Color(0xFF397052),
                      size: 27,
                    ),
                  ),
              ],
            ),
            const Align(
              alignment: Alignment.bottomRight,
              child: ColoredBox(
                color: Colors.white,
                child: Padding(
                  padding: EdgeInsets.all(3),
                  child: Text(
                    jordanStreetAttribution,
                    style: TextStyle(fontSize: 12, color: Colors.black87),
                  ),
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }
}
