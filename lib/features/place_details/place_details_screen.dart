import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';
import 'package:url_launcher/url_launcher.dart';

import '../../core/i18n/translate.dart';
import '../../core/providers/app_provider.dart';
import '../../core/theme/app_colors.dart';
import '../../core/widgets/ai_picture_label.dart';
import '../../data/content/destination_guides.dart';
import '../../data/media/place_photo_credits.dart';
import '../../data/mock/jordan_place_seed.dart';
import '../../data/services/place_map_links.dart';
import '../../data/models/models.dart';
import '../../data/repositories/place_visit_facts_repository.dart';
import '../../data/repositories/location_audit_repository.dart';
import '../../data/repositories/place_feedback_repository.dart';
import '../ai_planner/jordan_price_catalog.dart';
import '../ai_planner/jordan_visit_info.dart';
import '../ar/ar_experience.dart';
import '../ar/ar_widgets.dart';
import '../market/heritage_shops.dart';
import '../../core/widgets/app_back_leading.dart';
import '../../core/theme/app_typography.dart';
import '../../core/services/share_text.dart';
import '../../data/models/place_contact.dart';
import '../travel_tools/place_tips.dart';
import 'place_contact_panel.dart';
import '../ar/immersive_catalog_screen.dart';
import '../ar/immersive_visit.dart';

/// A source-conscious place guide. The main photo, names and category are
/// available offline. Ticket prices and seasonal hours are *references*, not
/// claims of live availability.
class PlaceDetailsScreen extends StatelessWidget {
  const PlaceDetailsScreen({super.key, required this.placeId});

  final String placeId;

  @override
  Widget build(BuildContext context) {
    final app = context.watch<AppProvider>();
    Place? place;
    for (final item in JordanPlaceSeed.places) {
      if (item.id == placeId) {
        place = item;
        break;
      }
    }
    if (place == null) {
      return Scaffold(
        appBar: AppBar(
          leading: appBackLeading(context),
          title: const Text('TouRathi'),
        ),
        body: Center(
          child: Text(
            app.isArabic ? 'المكان غير موجود' : tr('Destination not found'),
          ),
        ),
      );
    }

    final p = place;
    final ar = app.isArabic;
    final scheme = Theme.of(context).colorScheme;
    final accent = scheme.primary;
    final credit = PlacePhotoCredits.forId(p.id);
    final guide = DestinationGuides.forId(p.id);
    final visits = JordanVisitInfoCatalog.forPlace(p.id);
    final price = JordanPriceCatalog.forPlace(p);
    final facts = PlaceVisitFactsRepository.forId(p.id);
    final locationAudit = LocationAuditRepository.forId(p.id);
    final name = ar ? p.nameAr : p.name;
    final location = ar ? p.locationAr : tr(p.location);
    final text =
        ar
            ? (p.descriptionAr.startsWith('سجل استكشاف')
                ? guide?.ar ?? p.descriptionAr
                : p.descriptionAr)
            : (p.description.contains('discovery record')
                ? tr(guide?.en ?? p.description)
                : tr(p.description));
    final sameGovernorate = JordanPlaceSeed.places
        .where((other) => other.id != p.id && other.location == p.location)
        .take(4)
        .toList(growable: false);

    return Scaffold(
      backgroundColor: scheme.surface,
      body: CustomScrollView(
        slivers: [
          SliverAppBar(
            pinned: true,
            leading: appBackLeading(context),
            expandedHeight: 325,
            backgroundColor: AppColors.forest,
            foregroundColor: Colors.white,
            surfaceTintColor: AppColors.forest,
            // The theme's title colour would override foregroundColor.
            title: const Text(
              'TouRathi',
              style: TextStyle(color: Colors.white),
            ),
            actions: [
              ShareIconButton(
                key: const Key('detail_share'),
                text: () => ShareText.place(p, ar),
                color: Colors.white,
              ),
              IconButton(
                tooltip:
                    ar
                        ? 'الإبلاغ عن معلومة قديمة'
                        : tr('Report outdated information'),
                onPressed: () => _reportPlaceIssue(context, p, ar),
                icon: const Icon(Icons.flag_outlined),
              ),
              IconButton(
                key: const Key('detail_favorite'),
                tooltip: ar ? 'المفضلة' : tr('Save destination'),
                onPressed:
                    () => context.read<AppProvider>().toggleFavorite(p.id),
                icon: Icon(
                  app.isFavorite(p.id)
                      ? Icons.favorite_rounded
                      : Icons.favorite_border_rounded,
                ),
                color:
                    app.isFavorite(p.id)
                        ? const Color(0xFFFFC6C6)
                        : Colors.white,
              ),
              const SizedBox(width: 8),
            ],
            flexibleSpace: FlexibleSpaceBar(
              background: GestureDetector(
                key: const Key('detail_photo_open'),
                onTap: () => _showFullScreenImage(context, p, credit, ar),
                child: Stack(
                  fit: StackFit.expand,
                  children: [
                    Hero(
                      tag: 'place-photo:${p.id}',
                      child: _PlacePhoto(asset: p.imageUrl),
                    ),
                    const DecoratedBox(
                      decoration: BoxDecoration(
                        gradient: LinearGradient(
                          begin: Alignment.topCenter,
                          end: Alignment.bottomCenter,
                          colors: [
                            Color(0x770C0905),
                            Colors.transparent,
                            Color(0xBF14100D),
                          ],
                        ),
                      ),
                    ),
                    Positioned(
                      left: 22,
                      right: 22,
                      bottom: 22,
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          if (p.hasIllustrativeImage)
                            AiPictureLabel(isArabic: ar)
                          else
                            Container(
                              padding: const EdgeInsets.symmetric(
                                horizontal: 12,
                                vertical: 6,
                              ),
                              decoration: BoxDecoration(
                                color: const Color(0xE6211A15),
                                borderRadius: BorderRadius.circular(30),
                              ),
                              child: Text(
                                credit?.label(ar) ??
                                    (ar
                                        ? 'صورة واحدة متاحة'
                                        : tr('1 photo · tap to zoom')),
                                style: const TextStyle(
                                  color: Colors.white,
                                  fontSize: 12,
                                ),
                              ),
                            ),
                          const SizedBox(height: 10),
                          Text(
                            name,
                            maxLines: 2,
                            overflow: TextOverflow.ellipsis,
                            style: const TextStyle(
                              fontFamily: AppTypography.displayFont,
                              fontFamilyFallback: AppTypography.displayFallback,
                              fontSize: 30,
                              height: 1.1,
                              color: Colors.white,
                              fontWeight: FontWeight.w800,
                            ),
                          ),
                        ],
                      ),
                    ),
                  ],
                ),
              ),
            ),
          ),
          SliverToBoxAdapter(
            child: Center(
              child: ConstrainedBox(
                constraints: const BoxConstraints(maxWidth: 780),
                child: Padding(
                  padding: const EdgeInsets.fromLTRB(20, 22, 20, 100),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.stretch,
                    children: [
                      Wrap(
                        spacing: 9,
                        runSpacing: 9,
                        children: [
                          _InfoChip(
                            icon: Icons.location_on_outlined,
                            label: location,
                            accent: accent,
                          ),
                          _InfoChip(
                            icon: Icons.local_offer_outlined,
                            label: _categoryLabel(p.category, ar),
                            accent: accent,
                          ),
                        ],
                      ),
                      if (ar && !p.hasVerifiedArabicName) ...[
                        const SizedBox(height: 10),
                        _UnverifiedNameNotice(
                          hasProvisionalArabicName: p.hasArabicDisplayName,
                        ),
                      ],
                      const SizedBox(height: 24),
                      _SectionHeading(
                        title: ar ? 'عن الوجهة' : tr('About this place'),
                        subtitle: ar ? 'لمحة تعريفية' : tr('Destination overview'),
                      ),
                      const SizedBox(height: 10),
                      Text(
                        text,
                        style: TextStyle(
                          fontSize: 16,
                          height: 1.65,
                          color: scheme.onSurface.withValues(alpha: 0.86),
                        ),
                      ),
                      const SizedBox(height: 10),
                      Text(
                        ar
                            ? 'قد تتغير ساعات العمل والأسعار وحالة المكان وإمكانية الوصول. إذا لم تُعرض معلومة موثقة أدناه، فتحقق منها مباشرة قبل الزيارة.'
                            : tr('Hours, prices, operating status, and access can change. If a detail is not sourced below, confirm it with the venue before visiting.'),
                        style: TextStyle(
                          fontSize: 12,
                          color: scheme.onSurface.withValues(alpha: 0.80),
                        ),
                      ),
                      ArCatalogBuilder(
                        builder: (context, _) {
                          final items = ArCatalog.forPlace(p.id)
                              .where(ImmersiveVisit.supports).toList();
                          if (items.isEmpty) return const SizedBox.shrink();
                          return Column(
                            crossAxisAlignment: CrossAxisAlignment.stretch,
                            children: [
                              const SizedBox(height: 28),
                              _SectionHeading(
                                title:
                                    ar
                                        ? 'شاهد كيف كان يبدو'
                                        : tr('See how it once looked'),
                                subtitle:
                                    ar
                                        ? 'إعادة بناء بالواقع المعزز'
                                        : tr('Reconstructions in AR'),
                              ),
                              for (final e in items) ...[
                                const SizedBox(height: 12),
                                ImmersiveMonumentCard(
                                  experience: e,
                                  buttonKey: Key('ar_simulation_${e.id}'),
                                ),
                              ],
                            ],
                          );
                        },
                      ),
                      const SizedBox(height: 28),
                      _SectionHeading(
                        title: ar ? 'خطط زيارتك' : tr('Plan your visit'),
                        subtitle:
                            ar
                                ? 'المعلومات الموثقة فقط'
                                : tr('Source-based information only'),
                      ),
                      const SizedBox(height: 12),
                      if (PlaceContact.of(p) case final contact?) ...[
                        _DetailPanel(
                          icon: Icons.call_outlined,
                          title: ar ? 'تواصل مع المكان' : tr('Contact'),
                          child: PlaceContactActions(
                            place: p,
                            contact: contact,
                            ar: ar,
                          ),
                        ),
                        const SizedBox(height: 12),
                      ],
                      _DetailPanel(
                        icon: Icons.lightbulb_outline_rounded,
                        title: ar ? 'من المفيد أن تعرف' : tr('Good to know'),
                        child: GoodToKnow(place: p, ar: ar),
                      ),
                      const SizedBox(height: 12),
                      _DetailPanel(
                        icon: Icons.schedule_outlined,
                        title: ar ? 'ساعات الزيارة' : tr('Visiting hours'),
                        child:
                            facts?.hoursTextEn != null
                                ? Column(
                                  crossAxisAlignment: CrossAxisAlignment.start,
                                  children: [
                                    Text(
                                      ar
                                          ? (facts!.hoursTextAr ??
                                              facts.hoursTextEn!)
                                          : tr(facts!.hoursTextEn!),
                                      style: const TextStyle(
                                        fontSize: 15,
                                        fontWeight: FontWeight.w600,
                                        height: 1.5,
                                      ),
                                    ),
                                    if (facts.hoursSourceUrl != null)
                                      _ReferenceLink(
                                        label:
                                            ar
                                                ? 'المصدر الرسمي للساعات'
                                                : tr('Published hours source'),
                                        url: facts.hoursSourceUrl!,
                                      ),
                                    if (facts.hoursCheckedOn != null)
                                      Text(
                                        ar
                                            ? 'تاريخ التحقق: ${facts.hoursCheckedOn}'
                                            : tr('Checked: {0}', [facts.hoursCheckedOn]),
                                        style:
                                            Theme.of(
                                              context,
                                            ).textTheme.bodySmall,
                                      ),
                                  ],
                                )
                                : visits == null
                                ? Text(
                                  ar
                                      ? 'لم تُتحقق ساعات الزيارة بعد. تواصل مع الجهة المسؤولة قبل الذهاب.'
                                      : tr('Hours have not been verified for this place. Check with the venue before visiting.'),
                                )
                                : Column(
                                  crossAxisAlignment: CrossAxisAlignment.start,
                                  children: [
                                    Text(
                                      visits.hours,
                                      style: const TextStyle(
                                        fontFamily: AppTypography.displayFont,
                                        fontFamilyFallback:
                                            AppTypography.displayFallback,
                                        fontSize: 22,
                                        fontWeight: FontWeight.w800,
                                      ),
                                    ),
                                    const SizedBox(height: 4),
                                    Text(visits.season),
                                    const SizedBox(height: 6),
                                    Text(
                                      visits.conditions,
                                      style:
                                          Theme.of(context).textTheme.bodySmall,
                                    ),
                                    _ReferenceLink(
                                      label:
                                          ar
                                              ? 'المصدر الرسمي للساعات'
                                              : tr('Official hours reference'),
                                      url: visits.sourceUrl,
                                    ),
                                    Text(
                                      'Checked ${visits.checkedAt}',
                                      style:
                                          Theme.of(context).textTheme.bodySmall,
                                    ),
                                  ],
                                ),
                      ),
                      const SizedBox(height: 12),
                      _DetailPanel(
                        icon: Icons.confirmation_number_outlined,
                        title: ar ? 'الرسوم والتذاكر' : tr('Tickets and prices'),
                        child:
                            facts?.admissionKind != null
                                ? Column(
                                  crossAxisAlignment: CrossAxisAlignment.start,
                                  children: [
                                    Text(
                                      ar
                                          ? (facts!.admissionNameAr ??
                                              'رسوم الدخول')
                                          : tr(facts!.admissionNameEn ?? 'Admission'),
                                      style: const TextStyle(
                                        fontWeight: FontWeight.w700,
                                      ),
                                    ),
                                    if (facts.admissionJordanian != null)
                                      _PriceLine(
                                        label: ar ? 'أردني' : tr('Jordanian'),
                                        amount: facts.admissionJordanian!,
                                      ),
                                    if (facts.admissionResident != null)
                                      _PriceLine(
                                        label: ar ? 'مقيم' : tr('Resident'),
                                        amount: facts.admissionResident!,
                                      ),
                                    if (facts.admissionInternational != null)
                                      _PriceLine(
                                        label:
                                            ar ? 'زائر دولي' : tr('International'),
                                        amount: facts.admissionInternational!,
                                      ),
                                    if (facts.admissionDayVisitor != null)
                                      _PriceLine(
                                        label:
                                            ar
                                                ? 'زيارة ليوم واحد'
                                                : tr('Same-day visitor'),
                                        amount: facts.admissionDayVisitor!,
                                      ),
                                    const SizedBox(height: 6),
                                    if (facts.admissionConditionsEn != null)
                                      Text(
                                        ar
                                            ? (facts.admissionConditionsAr ??
                                                facts.admissionConditionsEn!)
                                            : tr(facts.admissionConditionsEn!),
                                        style:
                                            Theme.of(
                                              context,
                                            ).textTheme.bodySmall,
                                      ),
                                    if (facts.admissionSourceUrl != null)
                                      _ReferenceLink(
                                        label:
                                            ar
                                                ? 'راجع مصدر السعر'
                                                : tr('Official rate reference'),
                                        url: facts.admissionSourceUrl!,
                                      ),
                                    if (facts.admissionCheckedOn != null)
                                      Text(
                                        ar
                                            ? 'تاريخ التحقق: ${facts.admissionCheckedOn}'
                                            : tr('Checked: {0}', [facts.admissionCheckedOn]),
                                        style:
                                            Theme.of(
                                              context,
                                            ).textTheme.bodySmall,
                                      ),
                                  ],
                                )
                                : price.confidence ==
                                    PriceConfidence.notVerified
                                ? Text(
                                  ar
                                      ? 'لا تتوفر أسعار دخول موثقة لهذا الموقع. تحقق من الجهة الرسمية.'
                                      : tr('No verified admission price is available for this destination.'),
                                )
                                : Column(
                                  crossAxisAlignment: CrossAxisAlignment.start,
                                  children: [
                                    Text(
                                      price.label,
                                      style: const TextStyle(
                                        fontWeight: FontWeight.w700,
                                      ),
                                    ),
                                    const SizedBox(height: 6),
                                    Text(
                                      price.confidence ==
                                              PriceConfidence.officialFixed
                                          ? (ar
                                              ? 'مرجع رسوم منشور'
                                              : tr('Published official fee reference'))
                                          : (ar
                                              ? 'سعر مشغل أو تقدير منشور'
                                              : tr('Provider rate or published estimate')),
                                      style: TextStyle(
                                        color: accent,
                                        fontSize: 12,
                                      ),
                                    ),
                                    const SizedBox(height: 8),
                                    if (price.jordanian != null)
                                      _PriceLine(
                                        label: ar ? 'أردني' : tr('Jordanian'),
                                        amount: price.jordanian!,
                                      ),
                                    if (price.resident != null)
                                      _PriceLine(
                                        label: ar ? 'مقيم' : tr('Resident'),
                                        amount: price.resident!,
                                      ),
                                    if (price.international != null)
                                      _PriceLine(
                                        label:
                                            ar ? 'زائر دولي' : tr('International'),
                                        amount: price.international!,
                                      ),
                                    if (price.dayVisitor != null)
                                      _PriceLine(
                                        label:
                                            ar
                                                ? 'زائر ليوم واحد'
                                                : tr('Same-day visitor'),
                                        amount: price.dayVisitor!,
                                      ),
                                    if (price.low != null || price.high != null)
                                      Text(
                                        'JOD ${_money(price.low ?? price.high!)}'
                                        '${price.low != null && price.high != null && price.low != price.high ? '–${_money(price.high!)}' : ''}'
                                        ' · ${price.unit}',
                                        style: const TextStyle(
                                          fontWeight: FontWeight.w700,
                                        ),
                                      ),
                                    const SizedBox(height: 7),
                                    Text(
                                      price.conditions,
                                      style:
                                          Theme.of(context).textTheme.bodySmall,
                                    ),
                                    if (price.sourceUrl.isNotEmpty)
                                      _ReferenceLink(
                                        label:
                                            ar
                                                ? 'تحقق من مصدر السعر'
                                                : tr('Check price source'),
                                        url: price.sourceUrl,
                                      ),
                                    Text(
                                      'Checked ${price.checkedAt}',
                                      style:
                                          Theme.of(context).textTheme.bodySmall,
                                    ),
                                  ],
                                ),
                      ),
                      const SizedBox(height: 12),
                      _DetailPanel(
                        icon: Icons.map_outlined,
                        title: ar ? 'الموقع والخريطة' : tr('Location and maps'),
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text(location),
                            if (locationAudit?.pointKind == 'visitor_center')
                              const SizedBox(height: 8),
                            if (locationAudit?.pointKind == 'visitor_center')
                              Text(
                                ar
                                    ? 'الدبوس يشير إلى مركز الزوار.'
                                    : tr('The pin points to the visitor centre.'),
                                style: Theme.of(context).textTheme.bodySmall,
                              ),
                            const SizedBox(height: 10),
                            TextButton.icon(
                              key: const Key('detail_map_search'),
                              icon: const Icon(Icons.open_in_new_rounded),
                              label: Text(
                                ar ? 'اعرض على الخريطة' : tr('Find on Google Maps'),
                              ),
                              onPressed:
                                  () =>
                                      _openMaps(context, p, directions: false),
                            ),
                          ],
                        ),
                      ),
                      PlaceShops(
                        placeId: p.id,
                        frame:
                            (title, child) => _DetailPanel(
                              icon: Icons.redeem_outlined,
                              title: title,
                              child: child,
                            ),
                      ),
                      if (sameGovernorate.isNotEmpty) ...[
                        const SizedBox(height: 28),
                        _SectionHeading(
                          title:
                              ar
                                  ? 'أماكن أخرى في نفس المحافظة'
                                  : tr('More in this governorate'),
                          subtitle: ar ? 'اكتشف وجهات أخرى' : tr('Keep exploring'),
                        ),
                        const SizedBox(height: 12),
                        SizedBox(
                          height: 173,
                          child: ListView.separated(
                            scrollDirection: Axis.horizontal,
                            itemCount: sameGovernorate.length,
                            separatorBuilder:
                                (_, __) => const SizedBox(width: 12),
                            itemBuilder: (context, index) {
                              final other = sameGovernorate[index];
                              return SizedBox(
                                width: 164,
                                child: InkWell(
                                  borderRadius: BorderRadius.circular(15),
                                  onTap:
                                      () => context.push('/place/${other.id}'),
                                  child: Column(
                                    crossAxisAlignment:
                                        CrossAxisAlignment.start,
                                    children: [
                                      ClipRRect(
                                        borderRadius: BorderRadius.circular(14),
                                        child: SizedBox(
                                          height: 112,
                                          width: 164,
                                          child: _PlacePhoto(
                                            asset: other.imageUrl,
                                            isIllustrative:
                                                other.hasIllustrativeImage,
                                            isArabic: ar,
                                          ),
                                        ),
                                      ),
                                      const SizedBox(height: 8),
                                      Text(
                                        ar ? other.nameAr : other.name,
                                        maxLines: 2,
                                        overflow: TextOverflow.ellipsis,
                                        style: const TextStyle(
                                          fontSize: 13,
                                          fontWeight: FontWeight.w600,
                                        ),
                                      ),
                                    ],
                                  ),
                                ),
                              );
                            },
                          ),
                        ),
                      ],
                    ],
                  ),
                ),
              ),
            ),
          ),
        ],
      ),
      bottomNavigationBar: SafeArea(
        top: false,
        child: Container(
          padding: const EdgeInsets.fromLTRB(18, 12, 18, 12),
          decoration: BoxDecoration(
            color: scheme.surface,
            border: Border(
              top: BorderSide(
                color: scheme.outlineVariant.withValues(alpha: 0.6),
              ),
            ),
          ),
          child: Row(
            children: [
              Expanded(
                child: OutlinedButton.icon(
                  key: const Key('detail_directions'),
                  onPressed: () => _openMaps(context, p, directions: true),
                  icon: const Icon(Icons.directions_outlined),
                  label: Text(ar ? 'الاتجاهات' : tr('Directions')),
                ),
              ),
              const SizedBox(width: 12),
              Expanded(
                child: FilledButton.icon(
                  key: const Key('detail_plan_trip'),
                  onPressed:
                      () => context.push(
                        '/ai-planner?place=${Uri.encodeComponent(p.id)}',
                      ),
                  icon: const Icon(Icons.auto_awesome_outlined),
                  label: Text(ar ? 'خطط للرحلة' : tr('Plan a trip')),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}

Future<void> _reportPlaceIssue(
  BuildContext context,
  Place place,
  bool isArabic,
) async {
  final details = TextEditingController();
  var issue = 'name_or_description';
  var saving = false;
  String? errorText;
  final result = await showDialog<PlaceFeedbackSaveStatus>(
    context: context,
    builder:
        (dialogContext) => StatefulBuilder(
          builder:
              (dialogContext, setDialogState) => AlertDialog(
                title: Text(
                  isArabic ? 'الإبلاغ عن معلومة' : tr('Report a place detail'),
                ),
                content: SingleChildScrollView(
                  child: Column(
                    mainAxisSize: MainAxisSize.min,
                    crossAxisAlignment: CrossAxisAlignment.stretch,
                    children: [
                      DropdownButtonFormField<String>(
                        value: issue,
                        isExpanded: true,
                        decoration: InputDecoration(
                          labelText:
                              isArabic
                                  ? 'نوع المعلومة'
                                  : tr('What needs correction?'),
                        ),
                        items: [
                          DropdownMenuItem(
                            value: 'name_or_description',
                            child: Text(
                              isArabic
                                  ? 'الاسم أو الوصف'
                                  : tr('Name or description'),
                            ),
                          ),
                          DropdownMenuItem(
                            value: 'hours_or_status',
                            child: Text(
                              isArabic
                                  ? 'ساعات العمل أو حالة المكان'
                                  : tr('Hours or current status'),
                            ),
                          ),
                          DropdownMenuItem(
                            value: 'price',
                            child: Text(isArabic ? 'السعر' : tr('Price')),
                          ),
                          DropdownMenuItem(
                            value: 'location',
                            child: Text(isArabic ? 'الموقع' : tr('Location')),
                          ),
                          DropdownMenuItem(
                            value: 'image',
                            child: Text(isArabic ? 'الصورة' : tr('Image')),
                          ),
                          DropdownMenuItem(
                            value: 'other',
                            child: Text(isArabic ? 'أخرى' : tr('Other')),
                          ),
                        ],
                        onChanged:
                            saving
                                ? null
                                : (value) => setDialogState(
                                  () => issue = value ?? issue,
                                ),
                      ),
                      const SizedBox(height: 12),
                      TextField(
                        controller: details,
                        minLines: 2,
                        maxLines: 4,
                        maxLength: 1000,
                        decoration: InputDecoration(
                          labelText:
                              isArabic
                                  ? 'التفاصيل (اختياري)'
                                  : tr('Details (optional)'),
                          border: const OutlineInputBorder(),
                        ),
                      ),
                      Text(
                        isArabic
                            ? 'لا تضف معلومات شخصية. قد تُحفظ الملاحظة على الجهاز إذا تعذر إرسالها.'
                            : tr('Do not include personal information. If sending fails, the note is saved on this device.'),
                        style: Theme.of(dialogContext).textTheme.bodySmall,
                      ),
                      if (errorText != null) ...[
                        const SizedBox(height: 8),
                        Text(
                          errorText!,
                          style: TextStyle(
                            color: Theme.of(dialogContext).colorScheme.error,
                          ),
                        ),
                      ],
                    ],
                  ),
                ),
                actions: [
                  TextButton(
                    onPressed:
                        saving ? null : () => Navigator.pop(dialogContext),
                    child: Text(isArabic ? 'إلغاء' : tr('Cancel')),
                  ),
                  FilledButton.icon(
                    onPressed:
                        saving
                            ? null
                            : () async {
                              setDialogState(() {
                                saving = true;
                                errorText = null;
                              });
                              try {
                                final status = await PlaceFeedbackRepository
                                    .instance
                                    .submit(
                                      place: place,
                                      issue: issue,
                                      details: details.text,
                                    );
                                if (dialogContext.mounted) {
                                  Navigator.pop(dialogContext, status);
                                }
                              } catch (_) {
                                if (dialogContext.mounted) {
                                  setDialogState(() {
                                    saving = false;
                                    errorText =
                                        isArabic
                                            ? 'تعذر حفظ الملاحظة. حاول مرة أخرى.'
                                            : tr('Could not save the note. Please try again.');
                                  });
                                }
                              }
                            },
                    icon:
                        saving
                            ? const SizedBox(
                              width: 16,
                              height: 16,
                              child: CircularProgressIndicator(strokeWidth: 2),
                            )
                            : const Icon(Icons.send_outlined),
                    label: Text(isArabic ? 'إرسال' : tr('Submit')),
                  ),
                ],
              ),
        ),
  );
  details.dispose();
  if (!context.mounted || result == null) return;
  final message =
      result == PlaceFeedbackSaveStatus.sent
          ? (isArabic
              ? 'شكراً، تم إرسال الملاحظة.'
              : tr('Thanks, your correction was sent.'))
          : (isArabic
              ? 'حُفظت الملاحظة على هذا الجهاز ولم تُرسل بعد.'
              : tr('Your note was saved on this device and has not been sent yet.'));
  ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(message)));
}

class _UnverifiedNameNotice extends StatelessWidget {
  const _UnverifiedNameNotice({required this.hasProvisionalArabicName});

  final bool hasProvisionalArabicName;

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    final message =
        hasProvisionalArabicName
            ? 'الاسم العربي المعروض صياغة مبدئية مرتبطة بالمكان، ويحتاج إلى تأكيد من مصدر عربي أو من الجهة المشغّلة.'
            : 'لم يتوفر اسم عربي موثق لهذا المكان؛ يظهر الاسم كما ورد في المصدر.';
    return Container(
      padding: const EdgeInsets.all(11),
      decoration: BoxDecoration(
        color: scheme.secondaryContainer.withValues(alpha: .45),
        borderRadius: BorderRadius.circular(12),
      ),
      child: Row(
        children: [
          const Icon(Icons.translate_rounded, size: 18),
          const SizedBox(width: 8),
          Expanded(
            child: Text(
              message,
              style: const TextStyle(fontSize: 12, height: 1.4),
            ),
          ),
        ],
      ),
    );
  }
}

String _money(double value) =>
    value == value.roundToDouble()
        ? value.toStringAsFixed(0)
        : value.toStringAsFixed(2);

String _categoryLabel(String category, bool ar) => switch (category) {
  'heritage' => ar ? 'تراث وآثار' : tr('Heritage'),
  'museums' => ar ? 'متاحف' : tr('Museums'),
  'food' => ar ? 'طعام وحرف' : tr('Food & Crafts'),
  'hiking' => ar ? 'طبيعة ومشي' : tr('Nature & Hiking'),
  'religious' => ar ? 'مواقع دينية' : tr('Religious Heritage'),
  'adventure' => ar ? 'مغامرات' : tr('Adventure'),
  _ => category,
};

/// Some destinations cover a large area, so their map point can be kilometres
/// from the monument. Without this, the directions lead to the wrong spot.

Future<void> _openMaps(
  BuildContext context,
  Place place, {
  required bool directions,
}) async {
  final url =
      directions
          ? PlaceMapLinks.directions(place)
          : PlaceMapLinks.search(place);
  if (url == null) {
    if (context.mounted) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text(
            context.read<AppProvider>().isArabic
                ? 'هذا الموقع بانتظار التحقق.'
                : tr('This location is awaiting verification.'),
          ),
        ),
      );
    }
    return;
  }
  await _openExternal(context, url);
}

Future<void> _openExternal(BuildContext context, Uri uri) async {
  try {
    if (uri.scheme != 'https' ||
        !await launchUrl(uri, mode: LaunchMode.externalApplication)) {
      if (context.mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text(
              context.read<AppProvider>().isArabic
                  ? 'تعذر فتح الرابط.'
                  : tr('Could not open the link.'),
            ),
          ),
        );
      }
    }
  } catch (_) {
    if (context.mounted) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text(
            context.read<AppProvider>().isArabic
                ? 'تعذر فتح الرابط.'
                : tr('Could not open the link.'),
          ),
        ),
      );
    }
  }
}

void _showFullScreenImage(
  BuildContext context,
  Place place,
  PlacePhotoCredit? credit,
  bool ar,
) {
  Navigator.of(context).push(
    MaterialPageRoute<void>(
      builder:
          (context) => Scaffold(
            backgroundColor: Colors.black,
            appBar: AppBar(
              title: Text(
                ar ? place.nameAr : place.name,
                style: const TextStyle(color: Colors.white),
              ),
              backgroundColor: Colors.black,
              foregroundColor: Colors.white,
            ),
            body: SafeArea(
              child: Column(
                children: [
                  Expanded(
                    child: InteractiveViewer(
                      minScale: 1,
                      maxScale: 5,
                      child: Center(
                        child: Hero(
                          tag: 'place-photo:${place.id}',
                          child: _PlacePhoto(
                            asset: place.imageUrl,
                            fit: BoxFit.contain,
                            isIllustrative: place.hasIllustrativeImage,
                            isArabic: ar,
                          ),
                        ),
                      ),
                    ),
                  ),
                  if (place.hasIllustrativeImage)
                    Padding(
                      padding: const EdgeInsets.fromLTRB(18, 4, 18, 20),
                      child: Text(
                        ar
                            ? 'صُنعت هذه الصورة بالذكاء الاصطناعي، وليست صورة حقيقية للمكان.'
                            : tr('This picture was made with AI. It is not a photo of the real place.'),
                        textAlign: TextAlign.center,
                        style: const TextStyle(color: Colors.white70),
                      ),
                    )
                  else if (credit != null)
                    Padding(
                      padding: const EdgeInsets.fromLTRB(18, 4, 18, 20),
                      child: Column(
                        children: [
                          Text(
                            credit.label(ar) ??
                                (ar ? 'صورة مرخصة' : tr('Licensed photograph')),
                            style: const TextStyle(color: Colors.white70),
                          ),
                          const SizedBox(height: 5),
                          Text(
                            '${credit.creator} · ${credit.license}',
                            textAlign: TextAlign.center,
                            style: const TextStyle(
                              color: Colors.white70,
                              fontSize: 12,
                            ),
                          ),
                          if (credit.sourceUrl.isNotEmpty)
                            TextButton(
                              onPressed:
                                  () => _openExternal(
                                    context,
                                    Uri.parse(credit.sourceUrl),
                                  ),
                              child: Text(ar ? 'المصدر' : tr('Image source')),
                            ),
                        ],
                      ),
                    ),
                ],
              ),
            ),
          ),
    ),
  );
}

class _PlacePhoto extends StatelessWidget {
  const _PlacePhoto({
    required this.asset,
    this.fit = BoxFit.cover,
    this.isIllustrative = false,
    this.isArabic = false,
  });
  final String asset;
  final BoxFit fit;
  final bool isIllustrative;
  final bool isArabic;

  @override
  Widget build(BuildContext context) {
    if (asset.isEmpty) {
      return const ColoredBox(
        color: Color(0xFF795D47),
        child: Center(
          child: Icon(
            Icons.landscape_outlined,
            size: 46,
            color: Colors.white70,
          ),
        ),
      );
    }
    return Stack(
      fit: StackFit.expand,
      children: [
        Image.asset(
          asset,
          fit: fit,
          errorBuilder:
              (context, error, stack) => const ColoredBox(
                color: Color(0xFF795D47),
                child: Center(
                  child: Icon(
                    Icons.landscape_outlined,
                    size: 46,
                    color: Colors.white70,
                  ),
                ),
              ),
        ),
        if (isIllustrative)
          PositionedDirectional(
            end: 8,
            bottom: 8,
            child: AiPictureLabel(isArabic: isArabic),
          ),
      ],
    );
  }
}

class _SectionHeading extends StatelessWidget {
  const _SectionHeading({required this.title, required this.subtitle});
  final String title;
  final String subtitle;

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          title,
          style: TextStyle(
            color: scheme.onSurface,
            fontFamily: AppTypography.displayFont,
            fontFamilyFallback: AppTypography.displayFallback,
            fontSize: 21,
            fontWeight: FontWeight.w800,
          ),
        ),
        const SizedBox(height: 2),
        Text(
          subtitle,
          style: TextStyle(
            color: scheme.onSurface.withValues(alpha: .80),
            fontSize: 12,
          ),
        ),
      ],
    );
  }
}

class _InfoChip extends StatelessWidget {
  const _InfoChip({
    required this.icon,
    required this.label,
    required this.accent,
  });
  final IconData icon;
  final String label;
  final Color accent;

  @override
  Widget build(BuildContext context) => Container(
    padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 9),
    decoration: BoxDecoration(
      color: accent.withValues(alpha: 0.08),
      border: Border.all(color: accent.withValues(alpha: 0.18)),
      borderRadius: BorderRadius.circular(18),
    ),
    child: Row(
      mainAxisSize: MainAxisSize.min,
      children: [
        Icon(icon, color: accent, size: 17),
        const SizedBox(width: 6),
        Flexible(
          child: Text(
            label,
            maxLines: 2,
            overflow: TextOverflow.ellipsis,
            style: const TextStyle(fontSize: 12, fontWeight: FontWeight.w600),
          ),
        ),
      ],
    ),
  );
}

class _DetailPanel extends StatelessWidget {
  const _DetailPanel({
    required this.icon,
    required this.title,
    required this.child,
  });
  final IconData icon;
  final String title;
  final Widget child;

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    return Card(
      margin: EdgeInsets.zero,
      elevation: 0,
      color: scheme.surfaceContainerLow,
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(20),
        side: BorderSide(color: scheme.outlineVariant.withValues(alpha: .5)),
      ),
      child: Padding(
        padding: const EdgeInsets.all(18),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                Icon(icon, size: 21, color: scheme.primary),
                const SizedBox(width: 9),
                Expanded(
                  child: Text(
                    title,
                    style: const TextStyle(
                      fontSize: 16,
                      fontWeight: FontWeight.w700,
                    ),
                  ),
                ),
              ],
            ),
            const SizedBox(height: 11),
            child,
          ],
        ),
      ),
    );
  }
}

class _PriceLine extends StatelessWidget {
  const _PriceLine({required this.label, required this.amount});
  final String label;
  final double amount;

  @override
  Widget build(BuildContext context) => Padding(
    padding: const EdgeInsets.only(bottom: 5),
    child: Row(
      children: [
        Expanded(child: Text(label)),
        Text(
          'JOD ${_money(amount)}',
          style: const TextStyle(fontWeight: FontWeight.w700),
        ),
      ],
    ),
  );
}

class _ReferenceLink extends StatelessWidget {
  const _ReferenceLink({required this.label, required this.url});
  final String label;
  final String url;

  @override
  Widget build(BuildContext context) => Padding(
    padding: const EdgeInsets.only(top: 8),
    child: TextButton.icon(
      onPressed: () => _openExternal(context, Uri.parse(url)),
      icon: const Icon(Icons.open_in_new_rounded, size: 16),
      label: Text(label),
      style: TextButton.styleFrom(
        padding: const EdgeInsets.symmetric(horizontal: 0, vertical: 3),
      ),
    ),
  );
}
