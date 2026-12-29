import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';

import '../../core/i18n/translate.dart';
import '../../core/providers/app_provider.dart';
import '../../core/theme/app_colors.dart';
import '../../core/widgets/ai_picture_label.dart';
import '../../data/mock/jordan_place_seed.dart';
import '../../data/models/models.dart';
import '../../core/widgets/app_back_leading.dart';
import '../../core/theme/app_typography.dart';
import '../../core/services/share_text.dart';
import '../offline_trip/offline_trip_screen.dart';
import '../travel_tools/place_tips.dart';
import 'number_input.dart';
import 'saved_plans_store.dart';

class MyPlansScreen extends StatefulWidget {
  const MyPlansScreen({super.key});

  @override
  State<MyPlansScreen> createState() => _MyPlansScreenState();
}

class _MyPlansScreenState extends State<MyPlansScreen> {
  late Future<List<SavedPlanRecord>> _plans;

  @override
  void initState() {
    super.initState();
    _reload();
  }

  // A block body keeps this from returning the Future, which setState rejects.
  void _reload() {
    _plans = SavedPlansStore.instance.load();
  }

  Future<void> _delete(SavedPlanRecord plan, bool ar) async {
    final confirmed = await showDialog<bool>(
      context: context,
      builder:
          (context) => AlertDialog(
            title: Text(ar ? 'حذف الخطة؟' : tr('Delete this plan?')),
            content: Text(
              ar
                  ? 'سيتم حذف «${plan.displayTitle(ar)}» من هذا الجهاز.'
                  : tr('“{0}” will be removed from this device.', [
                    plan.displayTitle(ar),
                  ]),
            ),
            actions: [
              TextButton(
                onPressed: () => Navigator.pop(context, false),
                child: Text(ar ? 'إلغاء' : tr('Cancel')),
              ),
              FilledButton(
                onPressed: () => Navigator.pop(context, true),
                child: Text(ar ? 'حذف' : tr('Delete')),
              ),
            ],
          ),
    );
    if (confirmed != true) return;
    try {
      await SavedPlansStore.instance.delete(plan.id);
      if (!mounted) return;
      setState(_reload);
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text(ar ? 'تم حذف الخطة.' : tr('Plan deleted.'))),
      );
    } catch (error) {
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text(
            ar
                ? 'تعذر حذف الخطة: $error'
                : tr('Could not delete plan: {0}', [error]),
          ),
        ),
      );
    }
  }

  Future<void> _open(SavedPlanRecord plan, bool ar) async {
    await Navigator.of(context).push<void>(
      MaterialPageRoute(builder: (_) => _PlanDetailsScreen(plan: plan, ar: ar)),
    );
    if (mounted) setState(_reload);
  }

  Future<void> _planTrip() async {
    await context.push('/ai-planner');
    if (mounted) setState(_reload);
  }

  @override
  Widget build(BuildContext context) {
    final ar = context.watch<AppProvider>().isArabic;
    return Scaffold(
      appBar: AppBar(
        leading: appBackLeading(context),
        title: Text(ar ? 'خططي' : tr('My Plans')),
      ),
      body: FutureBuilder<List<SavedPlanRecord>>(
        future: _plans,
        builder: (context, snapshot) {
          if (snapshot.connectionState == ConnectionState.waiting) {
            return const Center(child: CircularProgressIndicator());
          }
          if (snapshot.hasError) {
            return _MessageState(
              icon: Icons.error_outline_rounded,
              title: ar ? 'تعذر تحميل الخطط' : tr('Could not load plans'),
              detail: '${snapshot.error}',
              action: TextButton.icon(
                onPressed: () => setState(_reload),
                icon: const Icon(Icons.refresh_rounded),
                label: Text(ar ? 'إعادة المحاولة' : tr('Try again')),
              ),
            );
          }
          final plans = snapshot.data ?? const <SavedPlanRecord>[];
          if (plans.isEmpty) {
            return _MessageState(
              icon: Icons.bookmark_add_outlined,
              title: ar ? 'لا توجد خطط محفوظة بعد' : tr('No saved plans yet'),
              detail:
                  ar
                      ? 'أنشئ برنامجًا في مخطط الرحلات ثم احفظه ليظهر هنا.'
                      : tr(
                        'Create an itinerary in the planner and save it to see it here.',
                      ),
              action: FilledButton.icon(
                onPressed: _planTrip,
                icon: const Icon(Icons.auto_awesome_rounded),
                label: Text(
                  ar ? 'ابدأ تخطيط رحلتك' : tr('Plan your first trip'),
                ),
              ),
            );
          }
          return RefreshIndicator(
            onRefresh: () async => setState(_reload),
            child: ListView(
              padding: const EdgeInsets.fromLTRB(16, 12, 16, 28),
              children: [
                Center(
                  child: ConstrainedBox(
                    constraints: const BoxConstraints(maxWidth: 680),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.stretch,
                      children: [
                        Text(
                          ar ? 'مجموعة رحلاتك' : tr('Your trip collection'),
                          style: Theme.of(
                            context,
                          ).textTheme.headlineMedium?.copyWith(
                            fontWeight: FontWeight.w800,
                            letterSpacing: -.8,
                          ),
                        ),
                        const SizedBox(height: 4),
                        Text(
                          ar
                              ? 'خططك المحفوظة جاهزة للاستكشاف'
                              : tr('Your saved itineraries, ready to explore.'),
                          style: Theme.of(context).textTheme.bodyMedium,
                        ),
                        const SizedBox(height: 20),
                        for (final plan in plans) ...[
                          _PlanCard(
                            plan: plan,
                            ar: ar,
                            onOpen: () => _open(plan, ar),
                            onMap: () => context.push('/map', extra: plan),
                            onDelete: () => _delete(plan, ar),
                          ),
                          const SizedBox(height: 18),
                        ],
                      ],
                    ),
                  ),
                ),
              ],
            ),
          );
        },
      ),
    );
  }
}

Map<String, Place> _placeIndex() => {
  for (final place in JordanPlaceSeed.places) place.id: place,
};

Place? _coverPlace(SavedPlanRecord plan, Map<String, Place> places) {
  for (final day in plan.days) {
    for (final id in day.placeIds) {
      final place = places[id];
      if (place != null && place.imageUrl.startsWith('assets/')) return place;
    }
  }
  return null;
}

int _stopCount(SavedPlanRecord plan) =>
    plan.days.fold(0, (sum, day) => sum + day.placeIds.length);

String _dateLabel(String value) {
  final date = DateTime.tryParse(value);
  if (date == null) return value;
  return '${date.year}-${date.month.toString().padLeft(2, '0')}-${date.day.toString().padLeft(2, '0')}';
}

class _PlanCard extends StatelessWidget {
  const _PlanCard({
    required this.plan,
    required this.ar,
    required this.onOpen,
    required this.onMap,
    required this.onDelete,
  });

  final SavedPlanRecord plan;
  final bool ar;
  final VoidCallback onOpen;
  final VoidCallback onMap;
  final VoidCallback onDelete;

  @override
  Widget build(BuildContext context) {
    final colors = Theme.of(context).colorScheme;
    final cover = _coverPlace(plan, _placeIndex());
    return Material(
      color: colors.surface,
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(24),
        side: BorderSide(color: colors.outlineVariant),
      ),
      clipBehavior: Clip.antiAlias,
      child: InkWell(
        onTap: onOpen,
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            _PlanCover(plan: plan, place: cover, ar: ar, height: 178),
            Padding(
              padding: const EdgeInsets.fromLTRB(16, 15, 12, 8),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Wrap(
                    spacing: 8,
                    runSpacing: 8,
                    children: [
                      _FactChip(
                        icon: Icons.calendar_today_outlined,
                        label:
                            ar
                                ? '${plan.daysCount} أيام'
                                : tr('{0} days', [plan.daysCount]),
                      ),
                      _FactChip(
                        icon: Icons.people_outline_rounded,
                        label:
                            ar
                                ? '${plan.travelers} مسافرين'
                                : tr('{0} travelers', [plan.travelers]),
                      ),
                      _FactChip(
                        icon: Icons.place_outlined,
                        label:
                            ar
                                ? '${_stopCount(plan)} أماكن'
                                : tr('{0} stops', [_stopCount(plan)]),
                      ),
                    ],
                  ),
                  const SizedBox(height: 12),
                  Row(
                    children: [
                      Expanded(
                        child: TextButton.icon(
                          onPressed: onOpen,
                          icon: const Icon(Icons.arrow_forward_rounded),
                          label: Text(
                            ar ? 'عرض البرنامج' : tr('View itinerary'),
                          ),
                        ),
                      ),
                      IconButton(
                        tooltip: ar ? 'خريطة الرحلة' : tr('Itinerary map'),
                        onPressed: onMap,
                        icon: const Icon(Icons.map_outlined),
                      ),
                      PopupMenuButton<String>(
                        tooltip: ar ? 'المزيد' : tr('More options'),
                        onSelected:
                            (value) => switch (value) {
                              'share' => ShareText.send(
                                context,
                                ShareText.plan(plan, ar),
                              ),
                              'offline' => Navigator.of(context).push(
                                MaterialPageRoute<void>(
                                  builder: (_) => OfflineTripScreen(plan: plan),
                                ),
                              ),
                              _ => onDelete(),
                            },
                        itemBuilder:
                            (_) => [
                              PopupMenuItem(
                                value: 'share',
                                child: Text(
                                  ar ? 'مشاركة الخطة' : tr('Share plan'),
                                ),
                              ),
                              PopupMenuItem(
                                value: 'offline',
                                child: Text(
                                  ar ? 'رحلة دون اتصال' : tr('Offline trip'),
                                ),
                              ),
                              PopupMenuItem(
                                value: 'delete',
                                child: Text(
                                  ar ? 'حذف الخطة' : tr('Delete plan'),
                                ),
                              ),
                            ],
                      ),
                    ],
                  ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _PlanCover extends StatelessWidget {
  const _PlanCover({
    required this.plan,
    required this.place,
    required this.ar,
    required this.height,
  });

  final SavedPlanRecord plan;
  final Place? place;
  final bool ar;
  final double height;

  @override
  Widget build(BuildContext context) {
    return SizedBox(
      height: height,
      child: Stack(
        fit: StackFit.expand,
        children: [
          const _CoverFallback(),
          if (place != null)
            Image.asset(
              place!.imageUrl,
              fit: BoxFit.cover,
              errorBuilder: (_, __, ___) => const _CoverFallback(),
            ),
          const DecoratedBox(
            decoration: BoxDecoration(
              gradient: LinearGradient(
                begin: Alignment.topCenter,
                end: Alignment.bottomCenter,
                colors: [
                  Color(0x55000000),
                  Color(0x16000000),
                  Color(0xE6000000),
                ],
                stops: [0, .42, 1],
              ),
            ),
          ),
          if (place?.photoLabel(ar) case final label?)
            PositionedDirectional(
              end: 14,
              top: 17,
              child: AiPictureLabel(isArabic: ar, label: label),
            ),
          PositionedDirectional(
            start: 14,
            top: 14,
            child: Container(
              padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 6),
              decoration: BoxDecoration(
                color: const Color(0xCC174033),
                borderRadius: BorderRadius.circular(30),
                border: Border.all(color: const Color(0x668DAD91)),
              ),
              child: Row(
                mainAxisSize: MainAxisSize.min,
                children: [
                  const Icon(
                    Icons.bookmark_rounded,
                    size: 15,
                    color: AppColors.desertGold,
                  ),
                  const SizedBox(width: 5),
                  Text(
                    ar ? 'رحلة محفوظة' : tr('Saved trip'),
                    style: const TextStyle(
                      color: Colors.white,
                      fontSize: 12,
                      fontWeight: FontWeight.w700,
                    ),
                  ),
                ],
              ),
            ),
          ),
          PositionedDirectional(
            start: 18,
            end: 18,
            bottom: 16,
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  plan.displayTitle(ar),
                  maxLines: 2,
                  overflow: TextOverflow.ellipsis,
                  style: const TextStyle(
                    color: Colors.white,
                    fontFamily: AppTypography.displayFont,
                    fontFamilyFallback: AppTypography.displayFallback,
                    fontSize: 27,
                    height: 1.1,
                    fontWeight: FontWeight.w800,
                    letterSpacing: -.6,
                  ),
                ),
                if (plan.travelDate.isNotEmpty) ...[
                  const SizedBox(height: 6),
                  Text(
                    _dateLabel(plan.travelDate),
                    style: const TextStyle(
                      color: Colors.white70,
                      fontSize: 13,
                      fontWeight: FontWeight.w600,
                    ),
                  ),
                ],
              ],
            ),
          ),
        ],
      ),
    );
  }
}

class _CoverFallback extends StatelessWidget {
  const _CoverFallback();

  @override
  Widget build(BuildContext context) => const DecoratedBox(
    decoration: BoxDecoration(gradient: AppColors.desertGradient),
    child: CustomPaint(painter: _ContourPainter()),
  );
}

class _ContourPainter extends CustomPainter {
  const _ContourPainter();

  @override
  void paint(Canvas canvas, Size size) {
    final paint =
        Paint()
          ..color = const Color(0x33FFFFFF)
          ..style = PaintingStyle.stroke
          ..strokeWidth = 1;
    for (var i = 0; i < 12; i++) {
      final radius = 30.0 + i * 17;
      canvas.drawOval(
        Rect.fromCenter(
          center: Offset(size.width * .85, size.height * .15),
          width: radius * 2.2,
          height: radius,
        ),
        paint,
      );
    }
  }

  @override
  bool shouldRepaint(covariant _ContourPainter oldDelegate) => false;
}

class _FactChip extends StatelessWidget {
  const _FactChip({required this.icon, required this.label});
  final IconData icon;
  final String label;

  @override
  Widget build(BuildContext context) {
    final colors = Theme.of(context).colorScheme;
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 7),
      decoration: BoxDecoration(
        color: colors.primaryContainer.withValues(alpha: .55),
        borderRadius: BorderRadius.circular(12),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Icon(icon, size: 16, color: colors.onPrimaryContainer),
          const SizedBox(width: 6),
          Text(
            label,
            style: TextStyle(
              color: colors.onPrimaryContainer,
              fontSize: 12,
              fontWeight: FontWeight.w700,
            ),
          ),
        ],
      ),
    );
  }
}

class _PlanDetailsScreen extends StatefulWidget {
  const _PlanDetailsScreen({required this.plan, required this.ar});
  final SavedPlanRecord plan;
  final bool ar;

  @override
  State<_PlanDetailsScreen> createState() => _PlanDetailsScreenState();
}

class _PlanDetailsScreenState extends State<_PlanDetailsScreen> {
  late SavedPlanRecord plan = widget.plan;
  bool get ar => widget.ar;

  /// Shows the saved version after editing, so a second edit starts from it.
  Future<void> _edit() async {
    await context.push('/ai-planner', extra: plan);
    final latest =
        (await SavedPlansStore.instance.load())
            .where((saved) => saved.id == plan.id)
            .firstOrNull;
    if (latest != null && mounted) setState(() => plan = latest);
  }

  @override
  Widget build(BuildContext context) {
    final places = _placeIndex();
    final colors = Theme.of(context).colorScheme;
    return Scaffold(
      appBar: AppBar(
        title: Text(ar ? 'تفاصيل الرحلة' : tr('Trip itinerary')),
        actions: [
          ShareIconButton(
            key: const Key('share_plan'),
            text: () => ShareText.plan(plan, ar),
          ),
          IconButton(
            key: const Key('offline_trip'),
            tooltip: ar ? 'رحلة دون اتصال' : tr('Offline trip'),
            onPressed:
                () => Navigator.of(context).push(
                  MaterialPageRoute(
                    builder: (_) => OfflineTripScreen(plan: plan),
                  ),
                ),
            icon: const Icon(Icons.download_for_offline_outlined),
          ),
          IconButton(
            tooltip: ar ? 'خريطة الرحلة' : tr('Itinerary map'),
            onPressed: () => context.push('/map', extra: plan),
            icon: const Icon(Icons.map_outlined),
          ),
        ],
      ),
      body: Center(
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 760),
          child: ListView(
            padding: const EdgeInsets.fromLTRB(16, 8, 16, 28),
            children: [
              ClipRRect(
                borderRadius: BorderRadius.circular(24),
                child: _PlanCover(
                  plan: plan,
                  place: _coverPlace(plan, places),
                  ar: ar,
                  height: 216,
                ),
              ),
              const SizedBox(height: 16),
              Wrap(
                spacing: 8,
                runSpacing: 8,
                children: [
                  _FactChip(
                    icon: Icons.calendar_today_outlined,
                    label:
                        ar
                            ? '${plan.daysCount} أيام'
                            : tr('{0} days', [plan.daysCount]),
                  ),
                  _FactChip(
                    icon: Icons.people_outline_rounded,
                    label:
                        ar
                            ? '${plan.travelers} مسافرين'
                            : tr('{0} travelers', [plan.travelers]),
                  ),
                  _FactChip(
                    icon: Icons.place_outlined,
                    label:
                        ar
                            ? '${_stopCount(plan)} أماكن'
                            : tr('{0} stops', [_stopCount(plan)]),
                  ),
                ],
              ),
              const SizedBox(height: 16),
              Container(
                padding: const EdgeInsets.all(16),
                decoration: BoxDecoration(
                  color: colors.surfaceContainerLow,
                  borderRadius: BorderRadius.circular(20),
                  border: Border.all(color: colors.outlineVariant),
                ),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      ar ? 'نظرة على الرحلة' : tr('Trip overview'),
                      style: Theme.of(context).textTheme.titleLarge?.copyWith(
                        fontWeight: FontWeight.w800,
                      ),
                    ),
                    const SizedBox(height: 12),
                    _OverviewLine(
                      icon: Icons.trip_origin_rounded,
                      label: ar ? 'نقطة البداية' : tr('Starting point'),
                      value:
                          plan.startLocation.startsWith('GPS:')
                              ? (ar
                                  ? 'الموقع المحفوظ'
                                  : tr('Saved GPS location'))
                              : plan.startLocation,
                    ),
                    _OverviewLine(
                      icon: Icons.account_balance_wallet_outlined,
                      label: ar ? 'الميزانية' : tr('Budget'),
                      value: '${plan.budget.toStringAsFixed(0)} JOD',
                    ),
                    _OverviewLine(
                      icon: Icons.local_activity_outlined,
                      label: ar ? 'تقدير الأنشطة' : tr('Activity estimate'),
                      value:
                          '${formatRange(plan.estimatedLow.toStringAsFixed(0), plan.estimatedHigh.toStringAsFixed(0))} JOD',
                    ),
                  ],
                ),
              ),
              const SizedBox(height: 14),
              FilledButton.icon(
                onPressed: _edit,
                icon: const Icon(Icons.edit_outlined),
                label: Text(ar ? 'تعديل الخطة' : tr('Edit itinerary')),
              ),
              if (packingTips([
                    for (final day in plan.days)
                      for (final id in day.placeIds)
                        if (places[id] case final place?) place,
                  ], month: DateTime.tryParse(plan.travelDate)?.month)
                  case final tips when tips.isNotEmpty) ...[
                const SizedBox(height: 24),
                Text(
                  ar ? 'احزم لهذه الرحلة' : tr('Pack for this trip'),
                  key: const Key('plan_packing'),
                  style: Theme.of(context).textTheme.headlineSmall?.copyWith(
                    fontWeight: FontWeight.w800,
                  ),
                ),
                for (final tip in tips) TipRow(tip, ar: ar),
              ],
              const SizedBox(height: 24),
              Text(
                ar ? 'البرنامج اليومي' : tr('Day by day'),
                style: Theme.of(context).textTheme.headlineSmall?.copyWith(
                  fontWeight: FontWeight.w800,
                ),
              ),
              const SizedBox(height: 12),
              for (var index = 0; index < plan.days.length; index++) ...[
                _DaySection(
                  day: plan.days[index],
                  index: index,
                  places: places,
                  ar: ar,
                ),
                const SizedBox(height: 16),
              ],
              Text(
                ar
                    ? 'تقديرات الأنشطة إرشادية. تحقق من الأسعار قبل الحجز.'
                    : tr(
                      'Activity estimates are indicative. Confirm prices before booking.',
                    ),
                style: Theme.of(context).textTheme.bodySmall,
              ),
            ],
          ),
        ),
      ),
    );
  }
}

class _OverviewLine extends StatelessWidget {
  const _OverviewLine({
    required this.icon,
    required this.label,
    required this.value,
  });
  final IconData icon;
  final String label;
  final String value;

  @override
  Widget build(BuildContext context) => Padding(
    padding: const EdgeInsets.only(bottom: 9),
    child: Row(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Icon(icon, size: 19, color: Theme.of(context).colorScheme.primary),
        const SizedBox(width: 10),
        Expanded(child: Text(label)),
        Flexible(
          child: Text(
            value,
            textAlign: TextAlign.end,
            style: const TextStyle(fontWeight: FontWeight.w700),
          ),
        ),
      ],
    ),
  );
}

class _DaySection extends StatelessWidget {
  const _DaySection({
    required this.day,
    required this.index,
    required this.places,
    required this.ar,
  });
  final SavedPlanDay day;
  final int index;
  final Map<String, Place> places;
  final bool ar;

  @override
  Widget build(BuildContext context) {
    final colors = Theme.of(context).colorScheme;
    return Container(
      padding: const EdgeInsets.all(14),
      decoration: BoxDecoration(
        color: colors.surface,
        borderRadius: BorderRadius.circular(20),
        border: Border.all(color: colors.outlineVariant),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Container(
                width: 42,
                height: 42,
                alignment: Alignment.center,
                decoration: BoxDecoration(
                  color: colors.primary,
                  borderRadius: BorderRadius.circular(14),
                ),
                child: Text(
                  '${index + 1}'.padLeft(2, '0'),
                  style: TextStyle(
                    color: colors.onPrimary,
                    fontWeight: FontWeight.w800,
                  ),
                ),
              ),
              const SizedBox(width: 12),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      ar ? 'اليوم ${index + 1}' : tr('Day {0}', [index + 1]),
                      style: Theme.of(context).textTheme.titleMedium?.copyWith(
                        fontWeight: FontWeight.w800,
                      ),
                    ),
                    Text(
                      Place.regionLabel(day.region, ar),
                      style: Theme.of(context).textTheme.bodySmall,
                    ),
                  ],
                ),
              ),
            ],
          ),
          const SizedBox(height: 12),
          for (var stop = 0; stop < day.placeIds.length; stop++)
            _StopTile(
              id: day.placeIds[stop],
              place: places[day.placeIds[stop]],
              number: stop + 1,
              ar: ar,
            ),
          if (day.placeIds.isEmpty)
            Text(
              ar ? 'لا توجد محطات لهذا اليوم' : tr('No stops for this day'),
              style: Theme.of(context).textTheme.bodySmall,
            ),
        ],
      ),
    );
  }
}

class _StopTile extends StatelessWidget {
  const _StopTile({
    required this.id,
    required this.place,
    required this.number,
    required this.ar,
  });
  final String id;
  final Place? place;
  final int number;
  final bool ar;

  @override
  Widget build(BuildContext context) {
    final p = place;
    final colors = Theme.of(context).colorScheme;
    return Padding(
      padding: const EdgeInsets.only(bottom: 8),
      child: Material(
        color: colors.surfaceContainerLow,
        borderRadius: BorderRadius.circular(14),
        clipBehavior: Clip.antiAlias,
        child: InkWell(
          onTap:
              p == null
                  ? null
                  : () => context.push('/place/${Uri.encodeComponent(id)}'),
          child: Padding(
            padding: const EdgeInsets.all(8),
            child: Row(
              children: [
                ClipRRect(
                  borderRadius: BorderRadius.circular(10),
                  child: SizedBox(
                    width: 66,
                    height: 60,
                    child:
                        p != null && p.imageUrl.startsWith('assets/')
                            ? AiPictureFrame(
                              show: p.hasIllustrativeImage,
                              isArabic: ar,
                              compact: true,
                              child: Image.asset(
                                p.imageUrl,
                                fit: BoxFit.cover,
                                errorBuilder:
                                    (_, __, ___) => const _StopFallback(),
                              ),
                            )
                            : const _StopFallback(),
                  ),
                ),
                const SizedBox(width: 12),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        ar
                            ? 'محطة $number'
                            : tr('STOP {0}', [
                              number.toString().padLeft(2, '0'),
                            ]),
                        style: TextStyle(
                          color: colors.primary,
                          fontSize: 12,
                          letterSpacing: 1,
                          fontWeight: FontWeight.w800,
                        ),
                      ),
                      const SizedBox(height: 3),
                      Text(
                        p == null
                            ? (ar ? 'مكان غير متاح' : tr('Place unavailable'))
                            : (ar ? p.nameAr : p.name),
                        maxLines: 2,
                        overflow: TextOverflow.ellipsis,
                        style: const TextStyle(fontWeight: FontWeight.w700),
                      ),
                      if (p != null)
                        Text(
                          ar ? p.locationAr : tr(p.location),
                          maxLines: 1,
                          overflow: TextOverflow.ellipsis,
                          style: Theme.of(context).textTheme.bodySmall,
                        ),
                    ],
                  ),
                ),
                if (p != null)
                  Icon(Icons.chevron_right_rounded, color: colors.primary),
              ],
            ),
          ),
        ),
      ),
    );
  }
}

class _StopFallback extends StatelessWidget {
  const _StopFallback();

  @override
  Widget build(BuildContext context) => const ColoredBox(
    color: AppColors.forest,
    child: Center(
      child: Icon(Icons.place_outlined, color: AppColors.desertGold),
    ),
  );
}

class _MessageState extends StatelessWidget {
  const _MessageState({
    required this.icon,
    required this.title,
    required this.detail,
    this.action,
  });
  final IconData icon;
  final String title;
  final String detail;
  final Widget? action;

  @override
  Widget build(BuildContext context) => Center(
    child: Padding(
      padding: const EdgeInsets.all(32),
      child: Column(
        mainAxisSize: MainAxisSize.min,
        children: [
          Icon(icon, size: 56, color: AppColors.desertGold),
          const SizedBox(height: 16),
          Text(
            title,
            textAlign: TextAlign.center,
            style: Theme.of(context).textTheme.titleLarge,
          ),
          const SizedBox(height: 8),
          Text(detail, textAlign: TextAlign.center),
          if (action != null) ...[const SizedBox(height: 12), action!],
        ],
      ),
    ),
  );
}
