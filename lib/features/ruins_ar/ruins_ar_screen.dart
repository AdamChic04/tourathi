import 'dart:convert';

import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';
import 'package:url_launcher/url_launcher.dart';

import '../../core/providers/app_provider.dart';
import '../../core/widgets/heritage_design.dart';

/// A ruined site that can be rebuilt in AR. Its geometry, labels, narration
/// and sources live in assets/ar/<id>/model.json and model.bin.
class RuinsArSite {
  const RuinsArSite({
    required this.id,
    required this.name,
    required this.nameAr,
    required this.place,
    required this.placeAr,
    required this.photo,
    required this.todayRender,
    required this.rebuiltRender,
    this.placeIds = const [],
  });

  final String id, name, nameAr, place, placeAr;
  final String photo, todayRender, rebuiltRender;

  /// Destination pages that offer this rebuild.
  final List<String> placeIds;

  String get modelPath => 'assets/ar/$id/model.json';
  String get route => '/ar-hub?site=$id';

  static RuinsArSite? byId(String? id) {
    for (final s in all) {
      if (s.id == id) return s;
    }
    return null;
  }

  static RuinsArSite? forPlace(String placeId) {
    for (final s in all) {
      if (s.placeIds.contains(placeId)) return s;
    }
    return null;
  }

  static const all = [
    RuinsArSite(
      id: 'jerash-artemis',
      name: 'Temple of Artemis',
      nameAr: 'معبد أرتميس',
      place: 'Jerash',
      placeAr: 'جرش',
      photo: 'assets/images/ar/jerash-artemis-photo.webp',
      todayRender: 'assets/images/ar/jerash-artemis-today.webp',
      rebuiltRender: 'assets/images/ar/jerash-artemis-rebuilt.webp',
      placeIds: ['jerash-roman-city', 'jerash-cardo'],
    ),
  ];
}

/// Text from model.json that the screen shows before AR opens.
class RuinsArModelInfo {
  RuinsArModelInfo._(this.json);
  final Map<String, dynamic> json;

  static Future<RuinsArModelInfo> load(String path, {AssetBundle? bundle}) async {
    final text = await (bundle ?? rootBundle).loadString(path);
    return RuinsArModelInfo._(jsonDecode(text) as Map<String, dynamic>);
  }

  String _pick(Object? value, bool ar) =>
      value is Map ? (ar ? value['ar'] : value['en']) as String? ?? '' : '';

  String period(bool ar) => _pick(json['period'], ar);
  String origin(bool ar) => _pick(json['origin'], ar);
  String viewpoint(bool ar) => _pick(json['viewpoint'], ar);
  List<String> assumptions(bool ar) => [
        for (final a in json['assumptions'] as List) _pick(a, ar),
      ];
  List<({String title, String url})> get sources => [
        for (final s in json['sources'] as List)
          (title: s['title'] as String, url: s['url'] as String? ?? ''),
      ];
  List<({String id, String name})> layers(bool ar) => [
        for (final l in json['layers'] as List)
          (id: l['id'] as String, name: _pick(l['name'], ar)),
      ];
}

class RuinsArScreen extends StatefulWidget {
  const RuinsArScreen({super.key, this.site});
  final RuinsArSite? site;

  @override
  State<RuinsArScreen> createState() => _RuinsArScreenState();
}

class _RuinsArScreenState extends State<RuinsArScreen> {
  static const _channel = MethodChannel('tourathi/ruins_ar');
  late final RuinsArSite _site = widget.site ?? RuinsArSite.all.first;
  late final Future<RuinsArModelInfo> _info = RuinsArModelInfo.load(_site.modelPath);
  bool? _supported;
  bool _opening = false;
  String? _error;
  double _reveal = 0.5;

  bool get _mobile =>
      !kIsWeb &&
      (defaultTargetPlatform == TargetPlatform.android ||
          defaultTargetPlatform == TargetPlatform.iOS);
  bool get _android => !kIsWeb && defaultTargetPlatform == TargetPlatform.android;
  bool get _ar => context.read<AppProvider>().isArabic;
  String t(String en, String ar) => _ar ? ar : en;

  @override
  void initState() {
    super.initState();
    _checkSupport();
  }

  Future<void> _checkSupport() async {
    if (!_mobile) {
      setState(() => _supported = false);
      return;
    }
    try {
      final ok = await _channel.invokeMethod<bool>('isSupported');
      if (mounted) setState(() => _supported = ok ?? false);
    } on MissingPluginException {
      if (mounted) setState(() => _supported = false);
    } on PlatformException {
      if (mounted) setState(() => _supported = false);
    }
  }

  Future<void> _open(String mode) async {
    if (_opening) return;
    setState(() {
      _opening = true;
      _error = null;
    });
    try {
      await _channel.invokeMethod<bool>('open', {
        'siteId': _site.id,
        'mode': mode,
        'arabic': _ar,
      });
    } on PlatformException {
      if (mounted) setState(() => _error = t('Could not open the AR camera.', 'تعذر فتح كاميرا الواقع المعزز.'));
    } on MissingPluginException {
      if (mounted) setState(() => _error = t('AR is unavailable in this build.', 'الواقع المعزز غير متاح في هذا الإصدار.'));
    } finally {
      if (mounted) setState(() => _opening = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final ar = context.watch<AppProvider>().isArabic;
    final canOpen = _supported == true && !_opening;
    return Scaffold(
      backgroundColor: Heritage.deep,
      appBar: AppBar(
        backgroundColor: Heritage.deep,
        foregroundColor: Heritage.cream,
        title: Text(t('Rebuild in AR', 'أعد البناء بالواقع المعزز')),
      ),
      body: HeritageBackdrop(
        child: FutureBuilder<RuinsArModelInfo>(
          future: _info,
          builder: (context, snapshot) {
            final info = snapshot.data;
            return ListView(
              padding: const EdgeInsets.fromLTRB(18, 8, 18, 32),
              children: [
                _Hero(site: _site, arabic: ar, period: info?.period(ar) ?? ''),
                const SizedBox(height: 18),
                Text(t('THEN AND NOW', 'الماضي والحاضر'), style: Heritage.label),
                const SizedBox(height: 8),
                _CompareSlider(
                  key: const ValueKey('ruins-compare'),
                  today: _site.todayRender,
                  rebuilt: _site.rebuiltRender,
                  value: _reveal,
                  onChanged: (v) => setState(() => _reveal = v),
                  todayLabel: t('Standing today', 'القائم اليوم'),
                  rebuiltLabel: t('Rebuilt', 'المحاكاة'),
                ),
                const SizedBox(height: 6),
                Text(
                  t('Drag to compare. Same viewpoint, from the sacred courtyard.',
                      'اسحب للمقارنة. المشهد نفسه من الساحة المقدسة.'),
                  style: Heritage.body,
                ),
                const SizedBox(height: 22),
                _ModeCard(
                  key: const ValueKey('ruins-mode-onsite'),
                  icon: Icons.place_rounded,
                  title: t('At the temple', 'عند المعبد'),
                  body: t(
                    'See the temple rebuilt at full size over the real ruins. You line it up yourself, so it works without internet.',
                    'شاهد المعبد بحجمه الكامل فوق الآثار الحقيقية. أنت من يضبط موضعه، لذا يعمل دون إنترنت.',
                  ),
                  action: t('Start at the site', 'ابدأ في الموقع'),
                  onPressed: canOpen ? () => _open('onsite') : null,
                ),
                const SizedBox(height: 12),
                _ModeCard(
                  key: const ValueKey('ruins-mode-tabletop'),
                  icon: Icons.table_restaurant_rounded,
                  title: t('Anywhere', 'في أي مكان'),
                  body: t(
                    'Place a scale model on a table or the floor, walk around it and compare today with the reconstruction.',
                    'ضع نموذجًا مصغرًا على طاولة أو على الأرض، وتجول حوله، وقارن بين اليوم والمحاكاة.',
                  ),
                  action: t('Place a model', 'ضع النموذج'),
                  onPressed: canOpen ? () => _open('tabletop') : null,
                ),
                if (_supported == false || _error != null) ...[
                  const SizedBox(height: 10),
                  Text(
                    _error ??
                        (_mobile
                            ? t('This device does not support AR.', 'هذا الجهاز لا يدعم الواقع المعزز.')
                            : t('AR works in the TouRathi app on a supported iPhone or Android phone.',
                                'يعمل الواقع المعزز في تطبيق تراثي على هاتف آيفون أو أندرويد مدعوم.')),
                    style: const TextStyle(color: Heritage.gold),
                  ),
                ],
                const SizedBox(height: 24),
                Text(t('LINING IT UP AT THE SITE', 'ضبط الموضع في الموقع'), style: Heritage.label),
                const SizedBox(height: 8),
                _Steps(steps: [
                  info?.origin(ar) ?? '',
                  t('Walk back until you see the whole temple. A blue outline of the standing columns appears.',
                      'عد إلى الخلف حتى ترى المعبد كاملًا. يظهر مخطط أزرق للأعمدة القائمة.'),
                  t('Drag to slide it and twist with two fingers until the outline sits on the real columns. Use Raise or Lower if it floats or sinks.',
                      'اسحب لتحريكه وأدر بإصبعين حتى ينطبق المخطط على الأعمدة الحقيقية. استخدم ارفع أو أخفض إذا طفا أو غاص.'),
                  t('Tap Done. The missing parts appear. ${info?.viewpoint(ar) ?? ''}',
                      'اضغط انتهت المحاذاة. تظهر الأجزاء المفقودة. ${info?.viewpoint(ar) ?? ''}'),
                ]),
                const SizedBox(height: 24),
                Text(t('WHAT YOU WILL SEE', 'ما ستراه'), style: Heritage.label),
                const SizedBox(height: 8),
                if (info != null) _Legend(layers: info.layers(ar)),
                const SizedBox(height: 10),
                Text(
                  t('Tap a label to read about that part, or tap Guide to hear the temple\'s story in your phone\'s voice.',
                      'اضغط على أي تسمية لتقرأ عن ذلك الجزء، أو اضغط المرشد لتستمع إلى قصة المعبد بصوت هاتفك.'),
                  style: Heritage.body,
                ),
                const SizedBox(height: 24),
                if (info != null)
                  _AboutPanel(info: info, arabic: ar, onOpen: _launch),
                if (_android) ...[
                  const SizedBox(height: 16),
                  Text(
                    t('On Android this uses Google Play Services for AR, which Google provides under its privacy policy.',
                        'على أندرويد تستخدم هذه التجربة خدمات Google Play للواقع المعزز، وتقدمها Google وفق سياسة الخصوصية الخاصة بها.'),
                    style: Heritage.body,
                  ),
                  TextButton.icon(
                    style: TextButton.styleFrom(foregroundColor: Heritage.gold),
                    onPressed: () => _launch('https://support.google.com/ar?p=how-google-play-services-for-ar-handles-your-data'),
                    icon: const Icon(Icons.privacy_tip_outlined),
                    label: Text(t('Google AR privacy information', 'معلومات خصوصية Google AR')),
                  ),
                ],
              ],
            );
          },
        ),
      ),
    );
  }

  Future<void> _launch(String url) async {
    final ok = await launchUrl(Uri.parse(url), mode: LaunchMode.externalApplication);
    if (!ok && mounted) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text(t('Could not open the link.', 'تعذر فتح الرابط.'))),
      );
    }
  }
}

class _Hero extends StatelessWidget {
  const _Hero({required this.site, required this.arabic, required this.period});
  final RuinsArSite site;
  final bool arabic;
  final String period;

  @override
  Widget build(BuildContext context) => ClipRRect(
        borderRadius: BorderRadius.circular(24),
        child: AspectRatio(
          aspectRatio: 4 / 3,
          child: Stack(fit: StackFit.expand, children: [
            Image.asset(site.photo, fit: BoxFit.cover,
                errorBuilder: (_, __, ___) => const ColoredBox(color: Heritage.panel)),
            const DecoratedBox(
              decoration: BoxDecoration(
                gradient: LinearGradient(
                  begin: Alignment.topCenter,
                  end: Alignment.bottomCenter,
                  colors: [Color(0x00000000), Color(0xE6091D18)],
                  stops: [.45, 1],
                ),
              ),
            ),
            PositionedDirectional(
              start: 18,
              end: 18,
              bottom: 16,
              child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                Text(arabic ? site.placeAr : site.place, style: Heritage.label),
                const SizedBox(height: 4),
                Text(arabic ? site.nameAr : site.name, style: Heritage.heading(arabic, 30)),
                if (period.isNotEmpty) Text(period, style: Heritage.body),
              ]),
            ),
          ]),
        ),
      );
}

/// Reveals the rebuilt render over today's render, from the same viewpoint.
class _CompareSlider extends StatelessWidget {
  const _CompareSlider({
    super.key,
    required this.today,
    required this.rebuilt,
    required this.value,
    required this.onChanged,
    required this.todayLabel,
    required this.rebuiltLabel,
  });
  final String today, rebuilt, todayLabel, rebuiltLabel;
  final double value;
  final ValueChanged<double> onChanged;

  @override
  Widget build(BuildContext context) => ClipRRect(
        borderRadius: BorderRadius.circular(20),
        child: AspectRatio(
          aspectRatio: 4 / 3,
          child: LayoutBuilder(builder: (context, box) {
            void update(Offset p) => onChanged((p.dx / box.maxWidth).clamp(0.0, 1.0));
            return Semantics(
              slider: true,
              label: '$todayLabel / $rebuiltLabel',
              value: '${(value * 100).round()}%',
              increasedValue: '${((value + .1).clamp(0.0, 1.0) * 100).round()}%',
              decreasedValue: '${((value - .1).clamp(0.0, 1.0) * 100).round()}%',
              onIncrease: () => onChanged((value + .1).clamp(0.0, 1.0)),
              onDecrease: () => onChanged((value - .1).clamp(0.0, 1.0)),
              child: GestureDetector(
                onHorizontalDragUpdate: (d) => update(d.localPosition),
                onTapDown: (d) => update(d.localPosition),
                child: Stack(fit: StackFit.expand, children: [
                  Image.asset(rebuilt, fit: BoxFit.cover),
                  ClipRect(
                    clipper: _LeftClipper(value),
                    child: Image.asset(today, fit: BoxFit.cover),
                  ),
                  Positioned(
                    left: box.maxWidth * value - 1.5,
                    top: 0,
                    bottom: 0,
                    child: Container(width: 3, color: Heritage.gold),
                  ),
                  Positioned(
                    left: (box.maxWidth * value - 20).clamp(0.0, box.maxWidth - 40),
                    top: box.maxHeight / 2 - 20,
                    child: Container(
                      width: 40,
                      height: 40,
                      decoration: const BoxDecoration(color: Heritage.gold, shape: BoxShape.circle),
                      child: const Icon(Icons.compare_arrows_rounded, color: Heritage.deep),
                    ),
                  ),
                  Positioned(left: 10, top: 10, child: _Tag(todayLabel)),
                  Positioned(right: 10, top: 10, child: _Tag(rebuiltLabel)),
                ]),
              ),
            );
          }),
        ),
      );
}

class _LeftClipper extends CustomClipper<Rect> {
  _LeftClipper(this.fraction);
  final double fraction;
  @override
  Rect getClip(Size size) => Rect.fromLTWH(0, 0, size.width * fraction, size.height);
  @override
  bool shouldReclip(_LeftClipper old) => old.fraction != fraction;
}

class _Tag extends StatelessWidget {
  const _Tag(this.text);
  final String text;
  @override
  Widget build(BuildContext context) => Container(
        padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 5),
        decoration: BoxDecoration(color: const Color(0xCC0C211D), borderRadius: BorderRadius.circular(12)),
        child: Text(text, style: const TextStyle(color: Heritage.cream, fontSize: 12, fontWeight: FontWeight.w700)),
      );
}

class _ModeCard extends StatelessWidget {
  const _ModeCard({
    super.key,
    required this.icon,
    required this.title,
    required this.body,
    required this.action,
    required this.onPressed,
  });
  final IconData icon;
  final String title, body, action;
  final VoidCallback? onPressed;

  @override
  Widget build(BuildContext context) => Container(
        padding: const EdgeInsets.all(16),
        decoration: Heritage.panelDecoration(),
        child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
          Row(children: [
            Icon(icon, color: Heritage.gold),
            const SizedBox(width: 10),
            Expanded(
              child: Text(title,
                  style: const TextStyle(color: Heritage.cream, fontSize: 18, fontWeight: FontWeight.w700)),
            ),
          ]),
          const SizedBox(height: 8),
          Text(body, style: Heritage.body),
          const SizedBox(height: 12),
          FilledButton.icon(
            style: Heritage.goldButton,
            onPressed: onPressed,
            icon: const Icon(Icons.view_in_ar_rounded),
            label: Text(action),
          ),
        ]),
      );
}

class _Steps extends StatelessWidget {
  const _Steps({required this.steps});
  final List<String> steps;
  @override
  Widget build(BuildContext context) => Column(children: [
        for (var i = 0; i < steps.length; i++)
          Padding(
            padding: const EdgeInsets.only(bottom: 10),
            child: Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
              CircleAvatar(
                radius: 13,
                backgroundColor: Heritage.gold,
                child: Text('${i + 1}',
                    style: const TextStyle(color: Heritage.deep, fontWeight: FontWeight.w800, fontSize: 13)),
              ),
              const SizedBox(width: 10),
              Expanded(child: Text(steps[i], style: const TextStyle(color: Heritage.cream, height: 1.4))),
            ]),
          ),
      ]);
}

class _Legend extends StatelessWidget {
  const _Legend({required this.layers});
  final List<({String id, String name})> layers;

  static const _colors = {
    'today': Color(0xFFCCA678),
    'restored': Color(0xFFDBBD94),
    'planned': Color(0xFFEDE3CC),
    'sanctuary': Color(0xFFD4B58C),
    'guide': Color(0xFF9E3329),
  };

  @override
  Widget build(BuildContext context) => Wrap(spacing: 8, runSpacing: 8, children: [
        for (final l in layers)
          Container(
            padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 6),
            decoration: BoxDecoration(
              color: Heritage.panel,
              borderRadius: BorderRadius.circular(14),
              border: Border.all(color: Heritage.gold.withValues(alpha: .25)),
            ),
            child: Row(mainAxisSize: MainAxisSize.min, children: [
              Container(
                width: 12,
                height: 12,
                decoration: BoxDecoration(color: _colors[l.id] ?? Heritage.gold, shape: BoxShape.circle),
              ),
              const SizedBox(width: 6),
              Text(l.name, style: const TextStyle(color: Heritage.cream, fontSize: 13)),
            ]),
          ),
      ]);
}

class _AboutPanel extends StatelessWidget {
  const _AboutPanel({required this.info, required this.arabic, required this.onOpen});
  final RuinsArModelInfo info;
  final bool arabic;
  final void Function(String url) onOpen;

  @override
  Widget build(BuildContext context) => Container(
        decoration: Heritage.panelDecoration(),
        child: Theme(
          data: Theme.of(context).copyWith(dividerColor: Colors.transparent),
          child: ExpansionTile(
            key: const ValueKey('ruins-about'),
            iconColor: Heritage.gold,
            collapsedIconColor: Heritage.gold,
            title: Text(arabic ? 'عن هذه المحاكاة' : 'About this reconstruction',
                style: const TextStyle(color: Heritage.cream, fontWeight: FontWeight.w700)),
            subtitle: Text(
              arabic
                  ? 'محاكاة مبسطة من قياسات منشورة وصور للموقع'
                  : 'A simplified model from published measurements and site photos',
              style: Heritage.body,
            ),
            childrenPadding: const EdgeInsets.fromLTRB(16, 0, 16, 14),
            expandedCrossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(arabic ? 'افتراضات' : 'Assumptions', style: Heritage.label),
              const SizedBox(height: 6),
              for (final a in info.assumptions(arabic))
                Padding(
                  padding: const EdgeInsets.only(bottom: 6),
                  child: Text('• $a', style: Heritage.body),
                ),
              const SizedBox(height: 8),
              Text(arabic ? 'المصادر' : 'Sources', style: Heritage.label),
              for (final s in info.sources)
                s.url.isEmpty
                    ? Padding(
                        padding: const EdgeInsets.symmetric(vertical: 6),
                        child: Text(s.title, style: Heritage.body),
                      )
                    : TextButton(
                        style: TextButton.styleFrom(
                          foregroundColor: Heritage.gold,
                          padding: EdgeInsets.zero,
                          alignment: AlignmentDirectional.centerStart,
                        ),
                        onPressed: () => onOpen(s.url),
                        child: Text(s.title, textAlign: TextAlign.start),
                      ),
            ],
          ),
        ),
      );
}

/// A card on a destination page that opens its AR rebuild.
class RuinsArPromo extends StatelessWidget {
  const RuinsArPromo({super.key, required this.site, required this.arabic});
  final RuinsArSite site;
  final bool arabic;

  @override
  Widget build(BuildContext context) => Semantics(
        button: true,
        label: arabic ? 'أعد بناء ${site.nameAr} بالواقع المعزز' : 'Rebuild the ${site.name} in AR',
        child: Material(
          key: ValueKey('ruins-ar-promo-${site.id}'),
          color: Heritage.deep,
          borderRadius: BorderRadius.circular(20),
          clipBehavior: Clip.antiAlias,
          child: InkWell(
            onTap: () => context.push(site.route),
            child: Row(children: [
              SizedBox(
                width: 118,
                height: 104,
                child: Image.asset(site.rebuiltRender, fit: BoxFit.cover,
                    errorBuilder: (_, __, ___) => const ColoredBox(color: Heritage.panel)),
              ),
              Expanded(
                child: Padding(
                  padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 10),
                  child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                    Text(arabic ? 'واقع معزز' : 'AR REBUILD', style: Heritage.label),
                    const SizedBox(height: 4),
                    Text(
                      arabic ? 'شاهد ${site.nameAr} كما كان' : 'See the ${site.name} rebuilt',
                      style: const TextStyle(color: Heritage.cream, fontWeight: FontWeight.w700, fontSize: 15),
                    ),
                    const SizedBox(height: 3),
                    Text(
                      arabic ? 'بالحجم الكامل في الموقع، أو نموذجًا مصغرًا في أي مكان' : 'Full size at the site, or a scale model anywhere',
                      style: Heritage.body,
                      maxLines: 2,
                      overflow: TextOverflow.ellipsis,
                    ),
                  ]),
                ),
              ),
              const Padding(
                padding: EdgeInsetsDirectional.only(end: 12),
                child: Icon(Icons.view_in_ar_rounded, color: Heritage.gold),
              ),
            ]),
          ),
        ),
      );
}
