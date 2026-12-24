import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:url_launcher/url_launcher.dart';

import '../../core/providers/app_provider.dart';
import '../../core/theme/app_colors.dart';
import 'today_photos.dart';
import 'storytelling_card.dart';

enum _Governorate {
  amman('Amman', 'عمّان'),
  zarqa('Zarqa', 'الزرقاء'),
  balqa('Balqa', 'البلقاء'),
  madaba('Madaba', 'مادبا'),
  irbid('Irbid', 'إربد'),
  jerash('Jerash', 'جرش'),
  ajloun('Ajloun', 'عجلون'),
  mafraq('Mafraq', 'المفرق'),
  karak('Karak', 'الكرك'),
  tafileh('Tafileh', 'الطفيلة'),
  maan('Ma’an', 'معان'),
  aqaba('Aqaba', 'العقبة');

  const _Governorate(this.en, this.ar);
  final String en, ar;
}

class _TimeSite {
  const _TimeSite({
    required this.id,
    required this.governorate,
    required this.name,
    required this.nameAr,
    required this.period,
    required this.periodAr,
    required this.story,
    required this.storyAr,
    required this.detail,
    required this.detailAr,
    required this.historyUrl,
  });
  final String id,
      name,
      nameAr,
      period,
      periodAr,
      story,
      storyAr,
      detail,
      detailAr;
  final _Governorate governorate;
  final String historyUrl;
  String get past => 'assets/images/time_traveler/$id-past.webp';
}

const _sites = [
  _TimeSite(
    id: 'petra',
    governorate: _Governorate.maan,
    name: 'Petra',
    nameAr: 'البتراء',
    period: 'Nabataean Petra',
    periodAr: 'البتراء النبطية',
    story:
        'Explore the rock-cut capital of the Nabataeans, a crossroads for long-distance trade. Its carved façades blend local traditions with Hellenistic influences.',
    storyAr:
        'اكتشف عاصمة الأنباط المنحوتة في الصخر، ملتقى طرق التجارة البعيدة. تجمع واجهاتها بين التقاليد المحلية والتأثيرات الهلنستية.',
    detail:
        'Look for the carved columns and pediments of the Treasury. The people and lighting in this scene are imagined.',
    detailAr:
        'تأمل الأعمدة والواجهات المنحوتة في الخزنة. الأشخاص والإضاءة في هذا المشهد من وحي الخيال.',
    historyUrl: 'https://whc.unesco.org/en/list/326/',
  ),
  _TimeSite(
    id: 'jerash',
    governorate: _Governorate.jerash,
    name: 'Jerash',
    nameAr: 'جرش',
    period: 'Roman Gerasa',
    periodAr: 'جرش الرومانية',
    story:
        'Walk through the Roman city of Gerasa. Colonnaded streets, public plazas, temples and theatres shaped its urban landscape.',
    storyAr:
        'تجول في مدينة جراسا الرومانية. شكّلت الشوارع المعمدة والساحات والمعابد والمسارح نسيجها العمراني.',
    detail:
        'The Cardo was a principal colonnaded street. The imagined shopfronts and passersby are interpretive details.',
    detailAr:
        'كان الكاردو من الشوارع الرئيسية المعمدة. واجهات المتاجر والمارة في المشهد تفاصيل تخيلية.',
    historyUrl: 'https://jerash.visitjordan.com/en/Site/169',
  ),
  _TimeSite(
    id: 'ajloun',
    governorate: _Governorate.ajloun,
    name: 'Ajloun Castle',
    nameAr: 'قلعة عجلون',
    period: 'Ayyubid Ajloun',
    periodAr: 'عجلون الأيوبية',
    story:
        'The hilltop castle was built in the late 12th century during the Ayyubid period. Its elevated position overlooks the wooded northern landscape.',
    storyAr:
        'بُنيت القلعة على قمة التل في أواخر القرن الثاني عشر خلال العصر الأيوبي. يشرف موقعها المرتفع على طبيعة شمال الأردن الحرجية.',
    detail:
        'Notice the limestone walls and towers. The scene imagines an early phase of the castle; its exact appearance is uncertain.',
    detailAr:
        'لاحظ الجدران والأبراج الحجرية. يتخيل المشهد مرحلة مبكرة من القلعة، وقد اختلف شكلها الدقيق عبر الزمن.',
    historyUrl: 'https://international.visitjordan.com/wheretogo/ajloun/',
  ),
  _TimeSite(
    id: 'wadi-rum',
    governorate: _Governorate.aqaba,
    name: 'Wadi Rum',
    nameAr: 'وادي رم',
    period: 'Ancient desert routes',
    periodAr: 'طرق الصحراء القديمة',
    story:
        'Rock art, inscriptions and archaeological remains record thousands of years of human activity in this sandstone landscape.',
    storyAr:
        'تروي الرسوم والنقوش والآثار الصخرية آلاف السنين من النشاط البشري في هذا المشهد الصحراوي.',
    detail:
        'The caravan is an imagined scene inspired by evidence of movement and trade in the region.',
    detailAr:
        'القافلة مشهد تخيلي مستوحى من الأدلة على التنقل والتجارة في المنطقة.',
    historyUrl: 'https://whc.unesco.org/en/list/1377/',
  ),
  ..._additionalSites,
];

const _additionalSites = [
  _TimeSite(
    id: "amman-citadel",
    governorate: _Governorate.amman,
    name: "Amman Citadel",
    nameAr: "جبل القلعة",
    period: "Umayyad Amman",
    periodAr: "عمّان الأموية",
    story:
        "The Citadel preserves layers of Amman’s history, including the Umayyad palace complex on the hilltop.",
    storyAr:
        "يحفظ جبل القلعة طبقات من تاريخ عمّان، ومنها مجمع القصور الأموية على قمة الجبل.",
    detail:
        "Look for the palace courtyard and stone arches. The courtyard scene is an interpretation.",
    detailAr: "تأمل فناء القصر والأقواس الحجرية. المشهد تصور تخيلي.",
    historyUrl: "https://international.visitjordan.com/wheretogo/amman/",
  ),
  _TimeSite(
    id: "as-salt",
    governorate: _Governorate.balqa,
    name: "Historic As-Salt",
    nameAr: "السلط التاريخية",
    period: "Ottoman As-Salt",
    periodAr: "السلط العثمانية",
    story:
        "As-Salt flourished as a trading town in the late Ottoman period. Yellow limestone houses and connected stairways shaped its historic streets.",
    storyAr:
        "ازدهرت السلط مركزًا تجاريًا في أواخر العهد العثماني. تميزت شوارعها بالمنازل الحجرية الصفراء والأدراج المتصلة.",
    detail:
        "Notice the arched windows and warm limestone. The street activity is imagined.",
    detailAr:
        "لاحظ النوافذ المقوسة والحجر الأصفر. حركة الشارع في المشهد تخيلية.",
    historyUrl: "https://whc.unesco.org/en/list/689/",
  ),
  _TimeSite(
    id: "madaba",
    governorate: _Governorate.madaba,
    name: "Madaba Mosaic Map",
    nameAr: "خريطة مادبا الفسيفسائية",
    period: "Byzantine Madaba",
    periodAr: "مادبا البيزنطية",
    story:
        "Madaba is known for its Byzantine mosaics. The sixth-century mosaic map depicts places across the region.",
    storyAr:
        "تشتهر مادبا بالفسيفساء البيزنطية. تصور خريطة الفسيفساء من القرن السادس أماكن في المنطقة.",
    detail:
        "The scene imagines a basilica around a mosaic floor. The present-day church houses the surviving map.",
    detailAr:
        "يتخيل المشهد كنيسة حول أرضية فسيفسائية. تحتفظ الكنيسة الحالية بالخريطة الباقية.",
    historyUrl: "https://international.visitjordan.com/wheretogo/madaba/",
  ),
  _TimeSite(
    id: "qasr-amra",
    governorate: _Governorate.zarqa,
    name: "Quseir Amra",
    nameAr: "قصير عمرة",
    period: "Umayyad desert retreat",
    periodAr: "القصير الأموي",
    story:
        "Quseir Amra is an early Islamic desert complex celebrated for its bathhouse and wall paintings.",
    storyAr:
        "قصير عمرة مجمع صحراوي من العصر الإسلامي المبكر يشتهر بحمامه ورسومه الجدارية.",
    detail:
        "Look for the vaulted bathhouse and its painted interiors. The historical setting is interpretive.",
    detailAr:
        "لاحظ قباب الحمام ورسومه الداخلية. البيئة التاريخية في المشهد تصور تخيلي.",
    historyUrl: "https://whc.unesco.org/en/list/327/",
  ),
  _TimeSite(
    id: "umm-al-jimal",
    governorate: _Governorate.mafraq,
    name: "Umm al-Jimal",
    nameAr: "أم الجمال",
    period: "Late antique Umm al-Jimal",
    periodAr: "أم الجمال في العصور القديمة المتأخرة",
    story:
        "This northern settlement developed from an earlier Roman site and remained active into the early Islamic period.",
    storyAr:
        "نشأت هذه البلدة الشمالية فوق موقع روماني أقدم واستمرت حتى العصر الإسلامي المبكر.",
    detail:
        "The dark basalt masonry is characteristic of the settlement. The inhabited courtyard is imagined.",
    detailAr:
        "تتميز البلدة بمباني البازلت الداكن. الفناء المأهول في المشهد تخيلي.",
    historyUrl: "https://whc.unesco.org/en/list/1721/",
  ),
  _TimeSite(
    id: "umm-qais",
    governorate: _Governorate.irbid,
    name: "Umm Qais / Gadara",
    nameAr: "أم قيس / جدارا",
    period: "Roman Gadara",
    periodAr: "جدارا الرومانية",
    story:
        "Gadara was a city of the Decapolis. Its surviving streets and theatres overlook the northern Jordan Valley.",
    storyAr:
        "كانت جدارا إحدى مدن الديكابوليس. تطل شوارعها ومسارحها الباقية على غور الأردن الشمالي.",
    detail:
        "Look for the dark basalt architecture. The street scene is an interpretation of the Roman city.",
    detailAr:
        "تأمل العمارة البازلتية الداكنة. مشهد الشارع تصور للمدينة الرومانية.",
    historyUrl: "https://whc.unesco.org/en/tentativelists/1558/",
  ),
  _TimeSite(
    id: "karak",
    governorate: _Governorate.karak,
    name: "Karak Castle",
    nameAr: "قلعة الكرك",
    period: "Medieval Karak",
    periodAr: "الكرك في العصور الوسطى",
    story:
        "Karak’s hilltop castle was a major Crusader stronghold. Its stone-vaulted halls reflect the town’s fortified past.",
    storyAr:
        "كانت قلعة الكرك على التل حصنًا صليبيًا مهمًا. تعكس قاعاتها الحجرية تاريخ المدينة المحصن.",
    detail:
        "Notice the thick walls and vaulted entrances. The scene imagines the castle in use.",
    detailAr:
        "لاحظ الجدران السميكة والمداخل المقببة. يتخيل المشهد القلعة أثناء استخدامها.",
    historyUrl: "https://international.visitjordan.com/wheretogo/karak/",
  ),
  _TimeSite(
    id: "dana",
    governorate: _Governorate.tafileh,
    name: "Dana Village",
    nameAr: "قرية ضانا",
    period: "Traditional Dana",
    periodAr: "ضانا التراثية",
    story:
        "Dana’s historic stone village sits above a deep valley at the edge of the biosphere reserve. It preserves traditional architecture.",
    storyAr:
        "تقع قرية ضانا الحجرية التاريخية فوق وادٍ عميق على حافة المحمية الحيوية، وتحفظ عمارتها التقليدية.",
    detail:
        "The scene imagines daily life among terraced stone houses. Explore the different views of the village and valley.",
    detailAr:
        "يتخيل المشهد الحياة اليومية بين البيوت الحجرية المدرجة. استكشف المناظر المختلفة للقرية والوادي.",
    historyUrl: "https://international.visitjordan.com/wheretogo/dana-feynan/",
  ),
  _TimeSite(
    id: "shobak",
    governorate: _Governorate.maan,
    name: "Shobak Castle",
    nameAr: "قلعة الشوبك",
    period: "Medieval Shobak",
    periodAr: "الشوبك في العصور الوسطى",
    story:
        "Shobak Castle began as a Crusader fortress known as Montreal. Later rulers added to and restored its stone walls.",
    storyAr:
        "بدأت قلعة الشوبك حصنًا صليبيًا عُرف بمونتريال. أضاف حكام لاحقون إلى جدرانها ورمموها.",
    detail:
        "The layered walls in this scene imagine an earlier phase of the hilltop fortress.",
    detailAr: "تتخيل الجدران المتدرجة في المشهد مرحلة مبكرة من الحصن.",
    historyUrl:
        "https://international.visitjordan.com/uploads/brochures/VGs-English2022.pdf",
  ),
  _TimeSite(
    id: "aqaba-fort",
    governorate: _Governorate.aqaba,
    name: "Aqaba Castle",
    nameAr: "قلعة العقبة",
    period: "Mamluk Aqaba",
    periodAr: "العقبة المملوكية",
    story:
        "Aqaba Castle has Mamluk origins and stands as a reminder of the port city’s long history.",
    storyAr:
        "تعود أصول قلعة العقبة إلى العصر المملوكي، وهي شاهد على تاريخ مدينة الميناء.",
    detail:
        "The coastal setting and period activity are imagined. The surviving castle has changed over time.",
    detailAr:
        "الموقع الساحلي والنشاط في المشهد تخيليان. تغيرت القلعة الباقية عبر الزمن.",
    historyUrl: "https://international.visitjordan.com/wheretogo/aqaba/",
  ),
];

class TimeTravelerScreen extends StatefulWidget {
  const TimeTravelerScreen({super.key});
  @override
  State<TimeTravelerScreen> createState() => _TimeTravelerScreenState();
}

class _TimeTravelerScreenState extends State<TimeTravelerScreen> {
  static const _key = 'tourathi.time_traveler.saved.v1';
  int _selected = 0;
  int _photoIndex = 0;
  _Governorate? _governorate;
  double _position = 0;
  Set<String> _saved = {};

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    final prefs = await SharedPreferences.getInstance();
    if (mounted)
      setState(() => _saved = (prefs.getStringList(_key) ?? []).toSet());
  }

  Future<void> _toggle() async {
    final id = _sites[_selected].id;
    final next = {..._saved};
    if (!next.remove(id)) next.add(id);
    final prefs = await SharedPreferences.getInstance();
    final ok = await prefs.setStringList(_key, next.toList());
    if (!mounted) return;
    if (ok) {
      setState(() => _saved = next);
    } else {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text(
            context.read<AppProvider>().isArabic
                ? 'تعذر الحفظ'
                : 'Could not save bookmark',
          ),
        ),
      );
    }
  }

  Future<void> _open(String url) async {
    var ok = false;
    try {
      ok = await launchUrl(
        Uri.parse(url),
        mode: LaunchMode.externalApplication,
      );
    } catch (_) {}
    if (!ok && mounted) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text(
            context.read<AppProvider>().isArabic
                ? 'تعذر فتح الرابط'
                : 'Could not open link',
          ),
        ),
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    final ar = context.watch<AppProvider>().isArabic;
    String t(String en, String arabic) => ar ? arabic : en;
    final site = _sites[_selected];
    final photos = todayPhotos[site.id]!;
    final photo = photos[_photoIndex];
    final visibleSites =
        _sites
            .where((s) => _governorate == null || s.governorate == _governorate)
            .toList();
    final colors = Theme.of(context).colorScheme;
    final type = Theme.of(context).textTheme;
    return Scaffold(
      appBar: AppBar(
        title: Text(t('Time Traveler', 'مسافر عبر الزمن')),
        actions: [
          IconButton(
            tooltip: t('Image credits', 'حقوق الصور'),
            onPressed: () => _showPhotoCredits(context, photo, ar, _open),
            icon: const Icon(Icons.info_outline_rounded),
          ),
          IconButton(
            tooltip:
                _saved.contains(site.id)
                    ? t('Remove bookmark', 'إزالة الحفظ')
                    : t('Save experience', 'احفظ التجربة'),
            onPressed: _toggle,
            icon: Icon(
              _saved.contains(site.id)
                  ? Icons.bookmark_rounded
                  : Icons.bookmark_border_rounded,
            ),
          ),
        ],
      ),
      body: Center(
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 820),
          child: ListView(
            padding: const EdgeInsets.fromLTRB(16, 8, 16, 32),
            children: [
              Text(
                t('Explore Jordan through time', 'اكتشف الأردن عبر الزمن'),
                style: type.headlineMedium?.copyWith(
                  fontWeight: FontWeight.w800,
                ),
              ),
              const SizedBox(height: 6),
              Text(
                t(
                  'Choose a landmark and compare an imagined historical scene with a present-day view.',
                  'اختر معلمًا وقارن مشهدًا تاريخيًا تخيليًا بمنظر من الحاضر.',
                ),
                style: type.bodyMedium,
              ),
              if (_governorate == null || _governorate == _Governorate.amman) ...[
                const SizedBox(height: 16),
                Container(
                  padding: const EdgeInsets.all(16),
                  decoration: BoxDecoration(
                    color: colors.primaryContainer,
                    borderRadius: BorderRadius.circular(20),
                    border: Border.all(color: colors.outlineVariant),
                  ),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Row(
                        children: [
                          Icon(
                            Icons.view_in_ar_rounded,
                            color: colors.onPrimaryContainer,
                            size: 28,
                          ),
                          const SizedBox(width: 10),
                          Expanded(
                            child: Text(
                              t('Temple of Hercules · 3D & AR', 'معبد هرقل · ثلاثي الأبعاد والواقع المعزز'),
                              style: type.titleMedium?.copyWith(
                                color: colors.onPrimaryContainer,
                                fontWeight: FontWeight.w800,
                              ),
                            ),
                          ),
                        ],
                      ),
                      const SizedBox(height: 8),
                      Text(
                        t(
                          'Explore an interpretive reconstruction. Place a miniature in AR on a compatible phone.',
                          'استكشف نموذجًا تفسيريًا لإعادة بناء المعبد وضع نسخة مصغرة في الواقع المعزز على هاتف متوافق.',
                        ),
                        style: type.bodySmall?.copyWith(
                          color: colors.onPrimaryContainer,
                        ),
                      ),
                      const SizedBox(height: 12),
                      SizedBox(
                        width: double.infinity,
                        child: FilledButton.icon(
                          icon: const Icon(Icons.open_in_new_rounded),
                          label: Text(t('Explore 3D & AR', 'استكشف النموذج والواقع المعزز')),
                          onPressed: () {
                            final base = kIsWeb
                                ? Uri.base.resolve('/ar/index.html')
                                : Uri.parse('https://tourathi.vercel.app/ar/index.html');
                            final url = base.replace(
                              queryParameters: {'lang': ar ? 'ar' : 'en'},
                            );
                            _open(url.toString());
                          },
                        ),
                      ),
                    ],
                  ),
                ),
              ],
              const SizedBox(height: 18),
              DropdownButtonFormField<_Governorate?>(
                initialValue: _governorate,
                hint: Text(t('All governorates', 'جميع المحافظات')),
                isExpanded: true,
                decoration: InputDecoration(
                  labelText: t('Governorate', 'المحافظة'),
                  prefixIcon: const Icon(Icons.map_outlined),
                  border: const OutlineInputBorder(),
                ),
                items: [
                  DropdownMenuItem<_Governorate?>(
                    value: null,
                    child: Text(t('All governorates', 'جميع المحافظات')),
                  ),
                  for (final g in _Governorate.values)
                    DropdownMenuItem<_Governorate?>(
                      value: g,
                      child: Text(ar ? g.ar : g.en),
                    ),
                ],
                onChanged:
                    (g) => setState(() {
                      _governorate = g;
                      _selected = _sites.indexWhere(
                        (s) => g == null || s.governorate == g,
                      );
                      _position = 0;
                      _photoIndex = 0;
                    }),
              ),
              const SizedBox(height: 12),
              SizedBox(
                height: 48,
                child: ListView.separated(
                  scrollDirection: Axis.horizontal,
                  itemCount: visibleSites.length,
                  separatorBuilder: (_, __) => const SizedBox(width: 8),
                  itemBuilder:
                      (context, index) => ChoiceChip(
                        selected: visibleSites[index].id == site.id,
                        avatar: Icon(
                          Icons.place_outlined,
                          size: 17,
                          color:
                              visibleSites[index].id == site.id
                                  ? colors.onPrimaryContainer
                                  : null,
                        ),
                        label: Text(
                          ar
                              ? visibleSites[index].nameAr
                              : visibleSites[index].name,
                        ),
                        onSelected:
                            (_) => setState(() {
                              _selected = _sites.indexOf(visibleSites[index]);
                              _position = 0;
                              _photoIndex = 0;
                            }),
                      ),
                ),
              ),
              const SizedBox(height: 14),
              AnimatedSwitcher(
                duration: const Duration(milliseconds: 300),
                child: _Comparison(
                  key: ValueKey(site.id),
                  site: site,
                  photo: photo,
                  position: _position,
                  ar: ar,
                  onChanged: (v) => setState(() => _position = v),
                ),
              ),
              const SizedBox(height: 10),
              Wrap(
                spacing: 8,
                children: [
                  ChoiceChip(
                    label: Text(t('Today', 'اليوم')),
                    selected: _position == 0,
                    onSelected: (_) => setState(() => _position = 0),
                  ),
                  ChoiceChip(
                    label: Text(t('Compare', 'مقارنة')),
                    selected: _position > 0 && _position < 1,
                    onSelected: (_) => setState(() => _position = .5),
                  ),
                  ChoiceChip(
                    label: Text(t('Past', 'الماضي')),
                    selected: _position == 1,
                    onSelected: (_) => setState(() => _position = 1),
                  ),
                ],
              ),
              const SizedBox(height: 8),
              Row(
                children: [
                  Icon(Icons.swipe_rounded, size: 19, color: colors.primary),
                  const SizedBox(width: 8),
                  Expanded(
                    child: Text(
                      t(
                        'Drag to compare the two views',
                        'اسحب لمقارنة المنظرين',
                      ),
                      style: type.bodySmall,
                    ),
                  ),
                ],
              ),
              const SizedBox(height: 14),
              Row(
                children: [
                  Expanded(
                    child: Text(
                      t('Present-day views', 'مناظر اليوم'),
                      style: type.titleMedium?.copyWith(
                        fontWeight: FontWeight.w800,
                      ),
                    ),
                  ),
                  TextButton.icon(
                    onPressed:
                        () => Navigator.of(context).push<void>(
                          MaterialPageRoute(
                            builder:
                                (_) => _FullPhoto(
                                  photo: photo,
                                  title: ar ? site.nameAr : site.name,
                                  ar: ar,
                                  onOpen: _open,
                                ),
                          ),
                        ),
                    icon: const Icon(Icons.zoom_in_rounded),
                    label: Text(t('View full photo', 'عرض الصورة كاملة')),
                  ),
                ],
              ),
              const SizedBox(height: 8),
              SizedBox(
                height: 76,
                child: ListView.separated(
                  scrollDirection: Axis.horizontal,
                  itemCount: photos.length,
                  separatorBuilder: (_, __) => const SizedBox(width: 8),
                  itemBuilder:
                      (context, index) => Semantics(
                        button: true,
                        selected: index == _photoIndex,
                        label: '${t('View', 'منظر')} ${index + 1}',
                        child: InkWell(
                          key: ValueKey('today-photo-$index'),
                          onTap: () => setState(() => _photoIndex = index),
                          borderRadius: BorderRadius.circular(12),
                          child: Container(
                            width: 108,
                            padding: const EdgeInsets.all(3),
                            decoration: BoxDecoration(
                              borderRadius: BorderRadius.circular(12),
                              border: Border.all(
                                color:
                                    index == _photoIndex
                                        ? colors.primary
                                        : colors.outlineVariant,
                                width: 2,
                              ),
                            ),
                            child: ClipRRect(
                              borderRadius: BorderRadius.circular(8),
                              child: ColoredBox(
                                color: const Color(0xFF202B25),
                                child: Image.asset(
                                  photos[index].asset,
                                  fit: BoxFit.contain,
                                ),
                              ),
                            ),
                          ),
                        ),
                      ),
                ),
              ),
              const SizedBox(height: 20),
              Container(
                padding: const EdgeInsets.all(20),
                decoration: BoxDecoration(
                  color: colors.surfaceContainerLow,
                  border: Border.all(color: colors.outlineVariant),
                  borderRadius: BorderRadius.circular(22),
                ),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      ar ? site.governorate.ar : site.governorate.en,
                      style: type.labelMedium?.copyWith(
                        color: colors.onSurfaceVariant,
                      ),
                    ),
                    const SizedBox(height: 4),
                    Text(
                      ar ? site.periodAr : site.period,
                      style: type.labelLarge?.copyWith(
                        color: colors.primary,
                        fontWeight: FontWeight.w800,
                      ),
                    ),
                    const SizedBox(height: 8),
                    Text(
                      ar ? site.nameAr : site.name,
                      style: type.headlineSmall?.copyWith(
                        fontWeight: FontWeight.w800,
                      ),
                    ),
                    const SizedBox(height: 10),
                    Text(
                      ar ? site.storyAr : site.story,
                      style: type.bodyLarge?.copyWith(height: 1.45),
                    ),
                    const SizedBox(height: 16),
                    Row(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        const Icon(
                          Icons.visibility_outlined,
                          color: AppColors.terracotta,
                        ),
                        const SizedBox(width: 10),
                        Expanded(
                          child: Text(
                            ar ? site.detailAr : site.detail,
                            style: type.bodyMedium?.copyWith(height: 1.4),
                          ),
                        ),
                      ],
                    ),
                  ],
                ),
              ),
              const SizedBox(height: 14),
              StorytellingCard(
                key: ValueKey('${site.id}-$ar'),
                siteId: site.id,
                title: ar ? site.nameAr : site.name,
                story: ar ? site.storyAr : site.story,
                detail: ar ? site.detailAr : site.detail,
                sourceUrl: site.historyUrl,
                arabic: ar,
              ),
              const SizedBox(height: 14),
              Text(
                t(
                  'Historical scenes are AI-generated interpretations. The views use different camera angles and are not exact archaeological reconstructions.',
                  'المشاهد التاريخية تصورات مولدة بالذكاء الاصطناعي. تختلف زوايا التصوير والمناظر ولا تمثل إعادة بناء أثرية دقيقة.',
                ),
                style: type.bodySmall,
              ),
            ],
          ),
        ),
      ),
    );
  }
}

Future<void> _showPhotoCredits(
  BuildContext context,
  TodayPhoto photo,
  bool ar,
  Future<void> Function(String) onOpen,
) => showDialog<void>(
  context: context,
  builder:
      (context) => AlertDialog(
        title: Text(ar ? 'حقوق الصورة' : 'Image credits'),
        content: SingleChildScrollView(
          child: Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(photo.title),
              Text(photo.author),
              Text(
                ar
                    ? 'تم تغيير حجم الصورة وتحويلها إلى WebP.'
                    : 'Resized and converted to WebP.',
              ),
              TextButton(
                onPressed: () => onOpen(photo.source),
                child: Text(ar ? 'الصورة الأصلية' : 'Original photograph'),
              ),
              TextButton(
                onPressed: () => onOpen(photo.licenseUrl),
                child: Text(photo.license),
              ),
            ],
          ),
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.of(context).pop(),
            child: Text(ar ? 'إغلاق' : 'Close'),
          ),
        ],
      ),
);

class _FullPhoto extends StatelessWidget {
  const _FullPhoto({
    required this.photo,
    required this.title,
    required this.ar,
    required this.onOpen,
  });
  final TodayPhoto photo;
  final String title;
  final bool ar;
  final Future<void> Function(String) onOpen;

  @override
  Widget build(BuildContext context) => Scaffold(
    backgroundColor: const Color(0xFF151B18),
    appBar: AppBar(
      backgroundColor: const Color(0xFF151B18),
      foregroundColor: Colors.white,
      title: Text(title),
      actions: [
        IconButton(
          tooltip: ar ? 'حقوق الصورة' : 'Image credits',
          onPressed: () => _showPhotoCredits(context, photo, ar, onOpen),
          icon: const Icon(Icons.info_outline_rounded),
        ),
      ],
    ),
    body: SafeArea(
      child: Column(
        children: [
          Expanded(
            child: InteractiveViewer(
              minScale: 1,
              maxScale: 5,
              child: SizedBox.expand(
                child: Image.asset(photo.asset, fit: BoxFit.contain),
              ),
            ),
          ),
          Padding(
            padding: const EdgeInsets.all(12),
            child: Column(
              children: [
                Text(
                  ar
                      ? 'قرّب الصورة بإصبعين لاستكشاف التفاصيل'
                      : 'Pinch to zoom and explore details',
                  textAlign: TextAlign.center,
                  style: const TextStyle(color: Colors.white70),
                ),
              ],
            ),
          ),
        ],
      ),
    ),
  );
}

class _Comparison extends StatelessWidget {
  const _Comparison({
    super.key,
    required this.site,
    required this.photo,
    required this.position,
    required this.ar,
    required this.onChanged,
  });
  final _TimeSite site;
  final TodayPhoto photo;
  final double position;
  final bool ar;
  final ValueChanged<double> onChanged;

  @override
  Widget build(BuildContext context) => Column(
    children: [
      LayoutBuilder(
        builder: (context, constraints) {
          final width = constraints.maxWidth;
          return GestureDetector(
            onHorizontalDragUpdate:
                (d) =>
                    onChanged((position + d.delta.dx / width).clamp(0.0, 1.0)),
            onTapDown:
                (d) => onChanged((d.localPosition.dx / width).clamp(0.0, 1.0)),
            child: ClipRRect(
              borderRadius: BorderRadius.circular(24),
              child: SizedBox(
                height: (width * 2 / 3).clamp(230.0, 470.0),
                child: Stack(
                  fit: StackFit.expand,
                  children: [
                    ColoredBox(
                      color: const Color(0xFF202B25),
                      child: Image.asset(photo.asset, fit: BoxFit.contain),
                    ),
                    ClipRect(
                      clipper: _FractionClipper(position),
                      child: ColoredBox(
                        color: const Color(0xFF202B25),
                        child: Image.asset(site.past, fit: BoxFit.contain),
                      ),
                    ),
                    if (position > .1)
                      Positioned(
                        left: 10,
                        top: 10,
                        child: _ViewLabel(ar ? 'الماضي' : 'Past'),
                      ),
                    if (position < .9)
                      Positioned(
                        right: 10,
                        top: 10,
                        child: _ViewLabel(ar ? 'اليوم' : 'Today'),
                      ),
                    Positioned(
                      left: (width * position - 1).clamp(0.0, width - 2),
                      top: 0,
                      bottom: 0,
                      child: const ColoredBox(
                        color: Colors.white,
                        child: SizedBox(width: 2),
                      ),
                    ),
                    Positioned(
                      left: (width * position - 20).clamp(0.0, width - 40),
                      top: 0,
                      bottom: 0,
                      child: const Center(
                        child: DecoratedBox(
                          decoration: BoxDecoration(
                            color: Colors.white,
                            shape: BoxShape.circle,
                          ),
                          child: SizedBox(
                            width: 40,
                            height: 40,
                            child: Icon(
                              Icons.swap_horiz_rounded,
                              color: AppColors.forest,
                            ),
                          ),
                        ),
                      ),
                    ),
                  ],
                ),
              ),
            ),
          );
        },
      ),
      Slider(
        value: position,
        onChanged: onChanged,
        semanticFormatterCallback: (v) => '${(v * 100).round()}%',
      ),
    ],
  );
}

class _FractionClipper extends CustomClipper<Rect> {
  const _FractionClipper(this.fraction);
  final double fraction;
  @override
  Rect getClip(Size size) =>
      Rect.fromLTWH(0, 0, size.width * fraction, size.height);
  @override
  bool shouldReclip(_FractionClipper oldClipper) =>
      oldClipper.fraction != fraction;
}

class _ViewLabel extends StatelessWidget {
  const _ViewLabel(this.label);
  final String label;
  @override
  Widget build(BuildContext context) => Container(
    padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
    decoration: BoxDecoration(
      color: const Color(0xCC174033),
      borderRadius: BorderRadius.circular(24),
    ),
    child: Text(
      label,
      style: const TextStyle(
        color: Colors.white,
        fontWeight: FontWeight.w700,
        fontSize: 12,
      ),
    ),
  );
}
