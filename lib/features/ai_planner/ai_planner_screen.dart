import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:go_router/go_router.dart';
import 'package:url_launcher/url_launcher.dart';

import '../../core/i18n/translate.dart';
import '../../core/providers/app_provider.dart';
import '../../core/theme/app_colors.dart';
import '../../data/mock/jordan_place_seed.dart';
import '../../data/models/models.dart';
import '../../data/services/place_map_links.dart';
import '../../core/widgets/heritage_design.dart';
import '../../core/widgets/app_back_leading.dart';
import '../../core/theme/app_typography.dart';
import 'jordan_price_catalog.dart';
import 'number_input.dart';
import 'itinerary_place_card.dart';
import 'planner_route_overview.dart';
import 'saved_plans_store.dart';
import 'trip_plan_generator.dart';

class AiPlannerScreen extends StatefulWidget {
  const AiPlannerScreen({super.key, this.initialPlan, this.initialPlaceId});
  final SavedPlanRecord? initialPlan;

  /// The place whose page opened the planner. The trip always includes it.
  final String? initialPlaceId;

  @override
  State<AiPlannerScreen> createState() => _AiPlannerScreenState();
}

enum _TripPace { relaxed, balanced, active }

enum _Discovery { famous, local, mixed }

class _PlannerDay {
  const _PlannerDay(this.region, this.places);
  final String region;
  final List<Place> places;
}

class _TripPlan {
  const _TripPlan({
    required this.days,
    required this.estimatedCost,
    required this.budget,
    required this.travelers,
    required this.suggestedBudget,
    required this.estimatedLow,
    required this.estimatedHigh,
    required this.usedAi,
    required this.statusMessage,
    required this.explanation,
    required this.placeReasons,
    required this.visitorClass,
    required this.otherCostsAllowance,
    required this.destination,
    required this.travelDate,
    required this.startLocation,
    required this.mobilityNeeds,
    required this.accessibilityNeeds,
    required this.dietaryNeeds,
    required this.daysCount,
    required this.additionalRequests,
    required this.alternatives,
    this.mustVisitId = '',
  });

  final List<_PlannerDay> days;
  final double estimatedCost;
  final double budget;
  final int travelers;
  final double suggestedBudget;
  final double estimatedLow;
  final double estimatedHigh;
  final bool usedAi;
  final String statusMessage;
  final String explanation;
  final Map<String, String> placeReasons;
  final VisitorRateClass visitorClass;
  final double otherCostsAllowance;
  final String destination;
  final String travelDate;
  final String startLocation;
  final String mobilityNeeds;
  final String accessibilityNeeds;
  final String dietaryNeeds;
  final int daysCount;
  final String additionalRequests;
  final List<Place> alternatives;
  final String mustVisitId;
}

/// A local itinerary optimizer. The source catalog has no live prices,
/// coordinates, or opening hours, so cost figures are explicitly estimates.
class _AiPlannerScreenState extends State<AiPlannerScreen> {
  final _budgetController = TextEditingController(text: '100');
  final _travelersController = TextEditingController(text: '2');
  final _daysController = TextEditingController(text: '3');
  final _startController = TextEditingController(text: 'Amman');
  final _mobilityController = TextEditingController();
  final _accessibilityController = TextEditingController();
  final _dietaryController = TextEditingController();
  final _otherCostsController = TextEditingController(text: '0');
  final _extraRequestsController = TextEditingController();
  final _generator = TripPlanGenerator();
  DateTime? _travelDate;
  String _destination = 'Jordan';
  final Set<String> _interests = {};
  _TripPace _pace = _TripPace.balanced;
  _Discovery _discovery = _Discovery.mixed;
  VisitorRateClass _visitorClass = VisitorRateClass.international;
  Place? _mustVisit;
  _TripPlan? _plan;
  String? _error;
  bool _isBuilding = false;
  bool _isSaving = false;
  String? _savedPlanId;
  bool _hasUnsavedChanges = false;
  bool _intro = true;
  int _step = 0;

  @override
  void initState() {
    super.initState();
    final saved = widget.initialPlan;
    final chosen = widget.initialPlaceId ?? saved?.mustVisitId ?? '';
    if (chosen.isNotEmpty) _mustVisit = _placesForIds([chosen]).firstOrNull;
    if (saved != null) {
      _visitorClass = VisitorRateClass.values.firstWhere(
        (value) => value.name == saved.visitorClass,
        orElse: () => VisitorRateClass.international,
      );
      _budgetController.text = saved.budget.toStringAsFixed(2);
      _travelersController.text = saved.travelers.toString();
      _daysController.text = saved.daysCount.toString();
      _startController.text =
          saved.startLocation.startsWith('GPS:')
              ? 'Amman'
              : saved.startLocation;
      _mobilityController.text = saved.mobilityNeeds;
      _accessibilityController.text = saved.accessibilityNeeds;
      _dietaryController.text = saved.dietaryNeeds;
      _extraRequestsController.text = saved.additionalRequests;
      _otherCostsController.text = saved.otherCostsAllowance.toStringAsFixed(2);
      _destination = saved.destination;
      _travelDate = DateTime.tryParse(saved.travelDate);
      _interests.addAll(saved.interests);
      _pace = _TripPace.values.firstWhere(
        (value) => value.name == saved.pace,
        orElse: () => _TripPace.balanced,
      );
      _discovery = _Discovery.values.firstWhere(
        (value) => value.name == saved.discovery,
        orElse: () => _Discovery.mixed,
      );
      _savedPlanId = saved.id;
      _plan = _TripPlan(
        days: saved.days
            .map((day) => _PlannerDay(day.region, _placesForIds(day.placeIds)))
            .where((day) => day.places.isNotEmpty)
            .toList(growable: false),
        estimatedCost: (saved.estimatedLow + saved.estimatedHigh) / 2,
        budget: saved.budget,
        travelers: saved.travelers,
        suggestedBudget: saved.estimatedHigh,
        estimatedLow: saved.estimatedLow,
        estimatedHigh: saved.estimatedHigh,
        usedAi: saved.usedAi,
        statusMessage:
            saved.usedAi ? 'AI generated itinerary' : 'Local catalog itinerary',
        explanation: saved.explanation,
        placeReasons: saved.placeReasons,
        visitorClass: _visitorClass,
        otherCostsAllowance: saved.otherCostsAllowance,
        destination: saved.destination,
        travelDate: saved.travelDate,
        startLocation: saved.startLocation,
        mobilityNeeds: saved.mobilityNeeds,
        accessibilityNeeds: saved.accessibilityNeeds,
        dietaryNeeds: saved.dietaryNeeds,
        daysCount: saved.daysCount,
        additionalRequests: saved.additionalRequests,
        alternatives: const [],
        mustVisitId: _mustVisit?.id ?? '',
      );
      _step = 6;
      _intro = false;
    }
    Future<void>.delayed(const Duration(milliseconds: 380), () {
      if (mounted) setState(() => _intro = false);
    });
  }

  List<Place> _placesForIds(List<String> ids) {
    final byId = {for (final place in JordanPlaceSeed.places) place.id: place};
    return ids.map((id) => byId[id]).whereType<Place>().toList(growable: false);
  }

  @override
  void dispose() {
    _budgetController.dispose();
    _travelersController.dispose();
    _daysController.dispose();
    _startController.dispose();
    _mobilityController.dispose();
    _accessibilityController.dispose();
    _dietaryController.dispose();
    _otherCostsController.dispose();
    _extraRequestsController.dispose();
    super.dispose();
  }

  Future<void> _buildPlan() async {
    final budget = parseAmount(_budgetController.text);
    final travelers = parseCount(_travelersController.text);
    final requestedDays = parseCount(_daysController.text);
    final otherCosts = parseAmount(_otherCostsController.text) ?? 0;
    if (budget == null ||
        budget <= 0 ||
        travelers == null ||
        travelers < 1 ||
        travelers > 30 ||
        requestedDays == null ||
        requestedDays < 1 ||
        requestedDays > 30 ||
        otherCosts < 0 ||
        otherCosts > budget) {
      setState(
        () =>
            _error =
                _isArabic
                    ? 'أدخل ميزانية صحيحة، وعدد مسافرين من 1 إلى 30، ومدة من 1 إلى 30 يوماً.'
                    : tr('Enter a valid budget, 1 to 30 travelers and 1 to 30 days.'),
      );
      return;
    }
    final currentPlanIds =
        _plan?.days
            .map((day) => day.places.map((place) => place.id).toList())
            .toList() ??
        const <List<String>>[];
    setState(() {
      _isBuilding = true;
      _error = null;
      _plan = null;
    });

    try {
      final request = PlannerPreferences(
        destination: _destination,
        budget: budget,
        travelers: travelers,
        days: requestedDays,
        interests: Set.unmodifiable(_interests),
        pace: _pace.name,
        discovery: _discovery.name,
        visitorClass: _visitorClass,
        travelDate:
            _travelDate == null
                ? ''
                : '${_travelDate!.year.toString().padLeft(4, '0')}-${_travelDate!.month.toString().padLeft(2, '0')}-${_travelDate!.day.toString().padLeft(2, '0')}',
        startLocation: _startController.text.trim(),
        mobilityNeeds: _mobilityController.text.trim(),
        accessibilityNeeds: _accessibilityController.text.trim(),
        dietaryNeeds: _dietaryController.text.trim(),
        otherCostsAllowance: otherCosts,
        additionalRequests: _extraRequestsController.text.trim(),
        currentPlanIds: currentPlanIds,
        mustVisitId: _mustVisit?.id ?? '',
        language: _isArabic ? 'ar' : 'en',
      );
      final generated = await _generator.generate(request);
      if (!mounted) return;
      final days = generated.days
          .map((day) => _PlannerDay(day.region, day.places))
          .toList(growable: false);
      setState(() {
        _plan = _TripPlan(
          days: List.unmodifiable(days),
          estimatedCost: (generated.estimatedLow + generated.estimatedHigh) / 2,
          budget: budget,
          travelers: travelers,
          suggestedBudget: generated.suggestedBudget,
          estimatedLow: generated.estimatedLow,
          estimatedHigh: generated.estimatedHigh,
          usedAi: generated.usedAi,
          statusMessage: generated.statusMessage,
          explanation: generated.explanation,
          placeReasons: generated.placeReasons,
          visitorClass: request.visitorClass,
          otherCostsAllowance: request.otherCostsAllowance,
          destination: request.destination,
          travelDate: request.travelDate,
          startLocation: request.startLocation,
          mobilityNeeds: request.mobilityNeeds,
          accessibilityNeeds: request.accessibilityNeeds,
          dietaryNeeds: request.dietaryNeeds,
          daysCount: request.days,
          additionalRequests: request.additionalRequests,
          alternatives: generated.alternatives,
          mustVisitId: request.mustVisitId,
        );
        _isBuilding = false;
        _step = 6;
        _hasUnsavedChanges = true;
      });
    } catch (error) {
      if (!mounted) return;
      setState(() {
        _isBuilding = false;
        _error =
            _isArabic
                ? 'تعذر إنشاء الخطة: $error'
                : tr('Could not create the itinerary: {0}', [error]);
      });
    }
  }

  String _money(double amount) => '${amount.toStringAsFixed(2)} JOD';

  int get _travelers => parseCount(_travelersController.text) ?? 2;
  int get _tripDays => parseCount(_daysController.text) ?? 3;

  void _setTravelers(int value) {
    _travelersController.text = value.clamp(1, 30).toString();
    setState(() {});
  }

  void _setDays(int value) {
    _daysController.text = value.clamp(1, 30).toString();
    setState(() {});
  }

  void _restart() {
    setState(() {
      _step = 0;
      _budgetController.text = '100';
      _travelersController.text = '2';
      _daysController.text = '3';
      _interests.clear();
      _pace = _TripPace.balanced;
      _discovery = _Discovery.mixed;
      _visitorClass = VisitorRateClass.international;
      _mustVisit = null;
      _destination = 'Jordan';
      _travelDate = null;
      _startController.text = 'Amman';
      _mobilityController.clear();
      _accessibilityController.clear();
      _dietaryController.clear();
      _otherCostsController.text = '0';
      _extraRequestsController.clear();
      _plan = null;
      _savedPlanId = null;
      _hasUnsavedChanges = false;
      _error = null;
    });
  }

  void _continue() {
    FocusScope.of(context).unfocus();
    if (_step == 0) {
      final budget = parseAmount(_budgetController.text);
      if (budget == null || budget <= 0 || budget > 100000) {
        setState(
          () =>
              _error =
                  _isArabic
                      ? 'أدخل ميزانية أكبر من صفر بالدينار الأردني.'
                      : tr('Enter a budget greater than zero in JOD.'),
        );
        return;
      }
    }
    if (_step < 5) {
      setState(() {
        _error = null;
        _step++;
      });
    } else {
      _buildPlan();
    }
  }

  void _backStep() {
    FocusScope.of(context).unfocus();
    setState(() {
      _error = null;
      if (_step > 0) _step--;
    });
  }

  bool get _onQuestion => !_intro && !_isBuilding && _step > 0 && _step < 6;
  bool get _hasUnsavedPlan =>
      !_intro &&
      _step == 6 &&
      (_plan?.days.isNotEmpty ?? false) &&
      (_savedPlanId == null || _hasUnsavedChanges);

  /// Back steps through the questions and protects an itinerary not yet saved.
  Future<void> _handleBack(bool didPop, Object? result) async {
    if (didPop) return;
    if (_onQuestion) {
      _backStep();
      return;
    }
    final ar = _isArabic;
    final leave = await showDialog<bool>(
      context: context,
      builder:
          (dialog) => AlertDialog(
            title: Text(ar ? 'المغادرة دون حفظ؟' : tr('Leave without saving?')),
            content: Text(
              ar
                  ? 'لم تُحفظ هذه الخطة بعد وستفقدها.'
                  : tr('This itinerary is not saved and will be lost.'),
            ),
            actions: [
              TextButton(
                onPressed: () => Navigator.pop(dialog, false),
                child: Text(ar ? 'البقاء' : tr('Stay')),
              ),
              FilledButton(
                onPressed: () => Navigator.pop(dialog, true),
                child: Text(ar ? 'مغادرة' : tr('Leave')),
              ),
            ],
          ),
    );
    if (leave == true && mounted) Navigator.of(context).pop();
  }

  bool get _isArabic =>
      Provider.of<AppProvider>(context, listen: false).isArabic;

  @override
  Widget build(BuildContext context) {
    final isArabic = context.watch<AppProvider>().isArabic;
    final page = Scaffold(
      appBar: AppBar(
        leading: appBackLeading(context),
        title: Text(isArabic ? 'خطط ليومي' : tr('Plan My Day')),
        actions: [
          IconButton(
            tooltip: isArabic ? 'خططي' : tr('My Plans'),
            onPressed: () => context.push('/my-plans'),
            icon: const Icon(Icons.folder_open_rounded),
          ),
          if (_step == 6)
            IconButton(
              tooltip: isArabic ? 'خطة جديدة' : tr('New plan'),
              onPressed: _restart,
              icon: const Icon(Icons.refresh_rounded),
            ),
        ],
      ),
      body:
          _intro
              ? _introView(isArabic)
              : _isBuilding
              ? _loadingView(isArabic)
              : _wizardView(isArabic),
    );
    return PopScope<Object?>(
      canPop: !_onQuestion && !_hasUnsavedPlan,
      onPopInvokedWithResult: _handleBack,
      child: page,
    );
  }

  Widget _introView(bool isArabic) => Center(
    child: Padding(
      padding: const EdgeInsets.all(28),
      child: TweenAnimationBuilder<double>(
        tween: Tween(begin: .82, end: 1),
        duration: const Duration(milliseconds: 420),
        curve: Curves.easeOutBack,
        builder:
            (context, value, child) => Opacity(
              opacity: value.clamp(0, 1),
              child: Transform.scale(scale: value, child: child),
            ),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Container(
              width: 92,
              height: 92,
              decoration: const BoxDecoration(
                shape: BoxShape.circle,
                gradient: AppColors.desertGradient,
              ),
              child: const Icon(
                Icons.auto_awesome_rounded,
                color: Colors.white,
                size: 44,
              ),
            ),
            const SizedBox(height: 22),
            Text(
              isArabic ? 'مغامرتك، على ذوقك' : tr('Your day, your way'),
              style: Theme.of(context).textTheme.headlineMedium,
              textAlign: TextAlign.center,
            ),
            const SizedBox(height: 8),
            Text(
              isArabic
                  ? 'أجب عن بعض الأسئلة السريعة لنرتب لك برنامجًا من أماكن الأردن.'
                  : tr('A few quick choices and we’ll shape a Jordan day around you.'),
              textAlign: TextAlign.center,
              style: Theme.of(context).textTheme.bodyMedium,
            ),
            const SizedBox(height: 20),
            const SizedBox.square(
              dimension: 20,
              child: CircularProgressIndicator.adaptive(strokeWidth: 2),
            ),
          ],
        ),
      ),
    ),
  );

  Widget _loadingView(bool isArabic) => Center(
    child: Padding(
      padding: const EdgeInsets.all(28),
      child: Column(
        mainAxisSize: MainAxisSize.min,
        children: [
          const SizedBox.square(
            dimension: 76,
            child: CircularProgressIndicator(
              strokeWidth: 3,
              color: AppColors.desertGold,
            ),
          ),
          const SizedBox(height: 20),
          Text(
            isArabic
                ? 'نرتب لك أيام الأردن…'
                : tr('Putting your Jordan days together…'),
            style: Theme.of(context).textTheme.titleLarge,
          ),
          const SizedBox(height: 7),
          Text(
            isArabic
                ? 'نطابق اهتماماتك وميزانيتك مع دليل الأماكن.'
                : tr('Matching your interests and budget with the place catalog.'),
            textAlign: TextAlign.center,
            style: Theme.of(context).textTheme.bodyMedium,
          ),
        ],
      ),
    ),
  );

  Widget _wizardView(bool isArabic) {
    final result = _step == 6;
    return Column(
      children: [
        if (!result) _progressHeader(isArabic),
        Expanded(
          child: AnimatedSwitcher(
            duration: const Duration(milliseconds: 280),
            reverseDuration: const Duration(milliseconds: 200),
            switchInCurve: Curves.easeOutCubic,
            switchOutCurve: Curves.easeInCubic,
            transitionBuilder:
                (child, animation) => FadeTransition(
                  opacity: animation,
                  child: SlideTransition(
                    position: Tween<Offset>(
                      begin: const Offset(.035, 0),
                      end: Offset.zero,
                    ).animate(animation),
                    child: child,
                  ),
                ),
            child:
                result
                    ? _resultView(isArabic, key: const ValueKey('result'))
                    : _questionView(isArabic, key: ValueKey(_step)),
          ),
        ),
        if (!result) _stepActions(isArabic),
        if (result) _resultActions(isArabic),
      ],
    );
  }

  Widget _progressHeader(bool isArabic) => Padding(
    padding: const EdgeInsets.fromLTRB(20, 4, 20, 0),
    child: Column(
      children: [
        Row(
          mainAxisAlignment: MainAxisAlignment.spaceBetween,
          children: [
            Text(
              isArabic ? 'الخطوة ${_step + 1} من 6' : tr('STEP {0} OF 6', [_step + 1]),
              style: Theme.of(context).textTheme.labelSmall?.copyWith(
                color: HeritageTone.of(context).accent,
                fontWeight: FontWeight.w700,
                letterSpacing: 1,
              ),
            ),
            Text(
              '${((_step + 1) / 6 * 100).round()}%',
              style: Theme.of(context).textTheme.labelSmall,
            ),
          ],
        ),
        const SizedBox(height: 8),
        ClipRRect(
          borderRadius: BorderRadius.circular(5),
          child: LinearProgressIndicator(
            value: (_step + 1) / 6,
            minHeight: 5,
            color: AppColors.desertGold,
            backgroundColor: AppColors.sandBeige.withValues(alpha: .45),
          ),
        ),
      ],
    ),
  );

  String _questionTitle(bool ar) => switch (_step) {
    0 =>
      ar
          ? 'ما ميزانيتك الإجمالية لهذه الرحلة؟'
          : tr('What’s your total budget for this trip?'),
    1 =>
      ar ? 'كم شخصًا سيسافر معك؟' : tr('How many people are traveling with you?'),
    2 => ar ? 'كم يومًا ستستغرق رحلتك؟' : tr('How many days is your trip?'),
    3 => ar ? 'ما الذي يهمك اكتشافه؟' : tr('What are you interested in?'),
    4 =>
      ar
          ? 'ما الوتيرة المناسبة لرحلتك؟'
          : tr('What pace would you like for your trip?'),
    _ =>
      ar
          ? 'ما نوع الأماكن التي تحب اكتشافها؟'
          : tr('What kind of places would you like to discover?'),
  };

  String _questionSubtitle(bool ar) => switch (_step) {
    0 =>
      ar
          ? 'سنستخدم هذا المبلغ لترتيب الأنشطة المقترحة.'
          : tr('We’ll use this amount to shape the activities we suggest.'),
    1 =>
      ar
          ? 'سنحسب تقدير الأنشطة لمجموعتك.'
          : tr('We’ll tailor the activity estimate for your group.'),
    2 =>
      ar
          ? 'اختر عدد الأيام التي تريد التخطيط لها.'
          : tr('Choose how many days you want us to plan.'),
    3 =>
      ar
          ? 'اختر كل ما يناسبك؛ يمكنك تحديد أكثر من خيار.'
          : tr('Pick as many as you like. You can select more than one.'),
    4 =>
      ar
          ? 'اختر الإيقاع الذي يناسب يومك.'
          : tr('Set the tempo that feels right for you.'),
    _ =>
      ar
          ? 'اختر مزيجًا متوازنًا أو نمطًا محددًا.'
          : tr('Choose a balanced mix or a discovery style.'),
  };

  IconData _questionIcon() => switch (_step) {
    0 => Icons.account_balance_wallet_outlined,
    1 => Icons.groups_2_outlined,
    2 => Icons.calendar_month_outlined,
    3 => Icons.interests_outlined,
    4 => Icons.speed_rounded,
    _ => Icons.explore_outlined,
  };

  Widget _questionView(bool isArabic, {required Key key}) =>
      SingleChildScrollView(
        key: key,
        padding: const EdgeInsets.fromLTRB(22, 24, 22, 18),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Container(
              width: 44,
              height: 44,
              decoration: BoxDecoration(
                color: AppColors.desertGold.withValues(alpha: .13),
                borderRadius: BorderRadius.circular(14),
              ),
              child: Icon(_questionIcon(), color: HeritageTone.of(context).accent),
            ),
            const SizedBox(height: 18),
            Text(
              _questionTitle(isArabic),
              style: Theme.of(
                context,
              ).textTheme.headlineMedium?.copyWith(height: 1.18),
            ),
            const SizedBox(height: 8),
            Text(
              _questionSubtitle(isArabic),
              style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                color: HeritageTone.of(context).accent,
                height: 1.35,
              ),
            ),
            const SizedBox(height: 23),
            if (_mustVisit != null) _chosenPlaceChip(isArabic, _mustVisit!),
            _stepContent(isArabic),
            if (_error != null) ...[
              const SizedBox(height: 12),
              Text(
                _error!,
                style: TextStyle(color: Theme.of(context).colorScheme.error),
              ),
            ],
          ],
        ),
      );

  Widget _stepContent(bool isArabic) => switch (_step) {
    0 => TextField(
      controller: _budgetController,
      autofocus: true,
      keyboardType: const TextInputType.numberWithOptions(decimal: true),
      textInputAction: TextInputAction.done,
      onSubmitted: (_) => _continue(),
      style: Theme.of(context).textTheme.headlineSmall,
      decoration: InputDecoration(
        labelText: isArabic ? 'الميزانية الإجمالية' : tr('Total budget'),
        hintText: isArabic ? 'مثال: 100' : 'e.g. 100',
        suffixText: 'JOD',
        prefixIcon: const Icon(
          Icons.account_balance_wallet_outlined,
          color: AppColors.desertGold,
        ),
      ),
    ),
    1 => Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        _counterCard(
          isArabic ? 'مسافرون' : tr('Travelers'),
          _travelers,
          1,
          30,
          _setTravelers,
          Icons.people_alt_outlined,
        ),
        const SizedBox(height: 22),
        Text(
          isArabic ? 'ما أسعار الدخول التي تناسبكم؟' : tr('Which entry prices apply?'),
          style: Theme.of(context).textTheme.titleMedium,
        ),
        const SizedBox(height: 4),
        Text(
          isArabic
              ? 'نستخدم سعرًا واحدًا للمجموعة كلها. إن كانت المجموعة مختلطة فاختر الفئة الأعلى سعرًا.'
              : tr('One price type is used for the whole group. For a mixed group, choose the most expensive one.'),
          style: Theme.of(context).textTheme.bodySmall,
        ),
        const SizedBox(height: 12),
        _choiceCards(
          isArabic,
          [
            for (final (type, icon) in const [
              (VisitorRateClass.international, Icons.flight_land_rounded),
              (
                VisitorRateClass.internationalDayVisitor,
                Icons.directions_bus_outlined,
              ),
              (VisitorRateClass.jordanian, Icons.home_outlined),
              (VisitorRateClass.resident, Icons.badge_outlined),
            ])
              (
                type.name,
                _visitorLabel(type, isArabic),
                _visitorHint(type, isArabic),
                icon,
              ),
          ],
          _visitorClass.name,
          (value) => setState(
            () => _visitorClass = VisitorRateClass.values.byName(value),
          ),
        ),
      ],
    ),
    2 => _counterCard(
      isArabic ? 'أيام' : tr('Days'),
      _tripDays,
      1,
      30,
      _setDays,
      Icons.wb_sunny_outlined,
    ),
    3 => _interestOptions(isArabic),
    4 => _choiceCards(
      isArabic,
      [
        (
          'relaxed',
          isArabic ? 'هادئة' : tr('Relaxed'),
          isArabic ? 'وقت أوسع بين الزيارات' : tr('More room to take it in'),
          Icons.spa_outlined,
        ),
        (
          'balanced',
          isArabic ? 'متوازنة' : tr('Balanced'),
          isArabic ? 'مزيج من النشاط والراحة' : tr('A little of everything'),
          Icons.balance_outlined,
        ),
        (
          'active',
          isArabic ? 'مكثفة' : tr('Active'),
          isArabic ? 'محطات أكثر يوميًا' : tr('More stops each day'),
          Icons.bolt_outlined,
        ),
      ],
      _pace.name,
      (value) => setState(() => _pace = _TripPace.values.byName(value)),
    ),
    _ => Column(
      children: [
        _choiceCards(
          isArabic,
          [
            (
              'mixed',
              isArabic ? 'مزيج من الأماكن' : tr('A mix of places'),
              isArabic ? 'معالم مع لمسات محلية' : tr('Landmarks and local finds'),
              Icons.auto_awesome_outlined,
            ),
            (
              'famous',
              isArabic ? 'معالم مشهورة' : tr('Famous attractions'),
              isArabic ? 'أماكن بارزة في الأردن' : tr('Well-known Jordan sites'),
              Icons.star_outline_rounded,
            ),
            (
              'local',
              isArabic ? 'جواهر محلية' : tr('Local gems'),
              isArabic
                  ? 'اكتشافات محلية مميزة'
                  : tr('Distinctive local discoveries'),
              Icons.diamond_outlined,
            ),
          ],
          _discovery.name,
          (value) =>
              setState(() => _discovery = _Discovery.values.byName(value)),
        ),
      ],
    ),
  };

  Widget _chosenPlaceChip(bool isArabic, Place place) => Padding(
    padding: const EdgeInsets.only(bottom: 18),
    child: InputChip(
      key: const Key('planner_chosen_place'),
      avatar: const Icon(Icons.place_outlined, size: 18),
      label: Text(
        isArabic
            ? 'رحلتك تشمل ${place.nameAr}'
            : tr('Your trip includes {0}', [place.name]),
        overflow: TextOverflow.ellipsis,
      ),
      deleteButtonTooltipMessage:
          isArabic ? 'إزالة من الرحلة' : tr('Remove from the trip'),
      onDeleted: () => setState(() => _mustVisit = null),
    ),
  );

  Widget _counterCard(
    String label,
    int value,
    int min,
    int max,
    ValueChanged<int> onChanged,
    IconData icon,
  ) => Container(
    padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 12),
    decoration: BoxDecoration(
      color: Theme.of(context).cardTheme.color,
      borderRadius: BorderRadius.circular(20),
      border: Border.all(color: AppColors.sandBeige.withValues(alpha: .65)),
    ),
    child: Row(
      children: [
        CircleAvatar(
          backgroundColor: AppColors.desertGold.withValues(alpha: .13),
          child: Icon(icon, color: HeritageTone.of(context).accent),
        ),
        const SizedBox(width: 12),
        Expanded(
          child: Text(label, style: Theme.of(context).textTheme.titleMedium),
        ),
        IconButton.filledTonal(
          tooltip: _isArabic ? 'تقليل' : tr('Decrease'),
          onPressed: value > min ? () => onChanged(value - 1) : null,
          icon: const Icon(Icons.remove_rounded),
        ),
        SizedBox(
          width: 42,
          child: Semantics(
            label: '$label: $value',
            liveRegion: true,
            child: Text(
              '$value',
              textAlign: TextAlign.center,
              style: Theme.of(context).textTheme.titleLarge,
            ),
          ),
        ),
        IconButton.filledTonal(
          tooltip: _isArabic ? 'زيادة' : tr('Increase'),
          onPressed: value < max ? () => onChanged(value + 1) : null,
          icon: const Icon(Icons.add_rounded),
        ),
      ],
    ),
  );

  Widget _interestOptions(bool isArabic) {
    const options = <(String, String, String, IconData)>[
      (
        'culture',
        'Culture & Heritage',
        'الثقافة والتراث',
        Icons.account_balance_outlined,
      ),
      ('nature', 'Nature', 'الطبيعة', Icons.park_outlined),
      ('adventure', 'Adventure', 'المغامرة', Icons.hiking_rounded),
      ('food', 'Local Food', 'الطعام المحلي', Icons.restaurant_outlined),
      ('history', 'History', 'التاريخ', Icons.history_edu_outlined),
      (
        'religious',
        'Faith & Traditions',
        'الدين والتقاليد',
        Icons.mosque_outlined,
      ),
      ('shopping', 'Markets', 'الأسواق', Icons.storefront_outlined),
    ];
    return LayoutBuilder(
      builder: (context, constraints) {
        final width = (constraints.maxWidth - 10) / 2;
        return Wrap(
          spacing: 10,
          runSpacing: 10,
          children: [
            for (final item in options)
              SizedBox(
                width: width,
                child: _WizardOption(
                  selected: _interests.contains(item.$1),
                  icon: item.$4,
                  title: isArabic ? item.$3 : tr(item.$2),
                  onTap:
                      () => setState(() {
                        if (!_interests.add(item.$1)) {
                          _interests.remove(item.$1);
                        }
                      }),
                ),
              ),
          ],
        );
      },
    );
  }

  Widget _choiceCards(
    bool isArabic,
    List<(String, String, String, IconData)> items,
    String selected,
    ValueChanged<String> onSelect,
  ) => Column(
    children: [
      for (final item in items) ...[
        _WizardOption(
          selected: selected == item.$1,
          icon: item.$4,
          title: item.$2,
          subtitle: item.$3,
          onTap: () => onSelect(item.$1),
          horizontal: true,
        ),
        const SizedBox(height: 10),
      ],
    ],
  );

  Widget _stepActions(bool isArabic) => SafeArea(
    top: false,
    child: Padding(
      padding: const EdgeInsets.fromLTRB(20, 8, 20, 16),
      child: Row(
        children: [
          if (_step > 0) ...[
            OutlinedButton.icon(
              onPressed: _backStep,
              icon: const Icon(Icons.arrow_back_rounded),
              label: Text(isArabic ? 'رجوع' : tr('Back')),
            ),
            const SizedBox(width: 10),
          ],
          Expanded(
            child: FilledButton.icon(
              onPressed: _continue,
              icon: Icon(
                _step == 5
                    ? Icons.auto_awesome_rounded
                    : Icons.arrow_forward_rounded,
              ),
              label: Text(
                _step == 5
                    ? (isArabic ? 'أنشئ برنامجي' : tr('Create my itinerary'))
                    : (isArabic ? 'متابعة' : tr('Continue')),
              ),
              style: FilledButton.styleFrom(
                backgroundColor: AppColors.desertGold,
                foregroundColor: AppColors.darkCharcoal,
                padding: const EdgeInsets.symmetric(vertical: 15),
                shape: RoundedRectangleBorder(
                  borderRadius: BorderRadius.circular(16),
                ),
              ),
            ),
          ),
        ],
      ),
    ),
  );

  void _openItineraryMap() {
    final plan = _plan;
    if (plan == null) return;
    final preview = SavedPlanRecord(
      id: 'preview',
      createdAt: DateTime.now(),
      destination: plan.destination,
      budget: plan.budget,
      travelers: plan.travelers,
      daysCount: plan.daysCount,
      interests: _interests.toList(),
      pace: _pace.name,
      discovery: _discovery.name,
      visitorClass: plan.visitorClass.name,
      estimatedLow: plan.estimatedLow,
      estimatedHigh: plan.estimatedHigh,
      usedAi: plan.usedAi,
      days: [
        for (final day in plan.days)
          SavedPlanDay(
            region: day.region,
            placeIds: day.places.map((p) => p.id).toList(),
          ),
      ],
      priceSnapshots: const {},
    );
    context.push('/map', extra: preview);
  }

  Widget _resultView(bool isArabic, {required Key key}) => ListView(
    key: key,
    padding: const EdgeInsets.fromLTRB(18, 14, 18, 20),
    children: [
      if (_plan != null)
        _TripSummaryHero(
          plan: _plan!,
          isArabic: isArabic,
          budgetLabel: _money(_plan!.budget),
          paceLabel: _paceLabel(isArabic),
          discoveryLabel: _discoveryLabel(isArabic),
          interestsLabel: _interestLabel(isArabic),
        ),
      const SizedBox(height: 16),
      if (_plan != null && _plan!.days.isNotEmpty) ...[
        PlannerRouteOverview(
          days: [for (final day in _plan!.days) day.places],
          arabic: isArabic,
          onOpenMap: _openItineraryMap,
        ),
        const SizedBox(height: 16),
      ],
      if (_plan != null)
        _PlanResults(
          plan: _plan!,
          isArabic: isArabic,
          money: _money,
          onUseSuggested: _useSuggestedBudget,
          onBroadenDestination: _broadenDestination,
        ),
    ],
  );

  Widget _resultActions(bool isArabic) => SafeArea(
    top: false,
    child: Padding(
      padding: const EdgeInsets.fromLTRB(20, 8, 20, 16),
      child: Row(
        children: [
          OutlinedButton.icon(
            onPressed:
                () => setState(() {
                  _step = 5;
                  _hasUnsavedChanges = true;
                }),
            icon: const Icon(Icons.arrow_back_rounded),
            label: Text(isArabic ? 'تعديل الإجابات' : tr('Edit answers')),
          ),
          const SizedBox(width: 10),
          Expanded(
            child: FilledButton.icon(
              onPressed:
                  _isSaving || _plan == null || _plan!.days.isEmpty
                      ? null
                      : _savedPlanId != null && !_hasUnsavedChanges
                      ? () => context.push('/my-plans')
                      : _savePlan,
              icon: Icon(
                _savedPlanId != null && !_hasUnsavedChanges
                    ? Icons.check_rounded
                    : Icons.bookmark_add_rounded,
              ),
              label: Text(
                _isSaving
                    ? (isArabic ? 'جارٍ الحفظ…' : tr('Saving…'))
                    : _savedPlanId != null && !_hasUnsavedChanges
                    ? (isArabic ? 'تم الحفظ — خططي' : tr('Saved — My Plans'))
                    : _savedPlanId != null
                    ? (isArabic ? 'احفظ التعديلات' : tr('Save Changes'))
                    : (isArabic ? 'احفظ الخطة' : tr('Save Plan')),
              ),
              style: FilledButton.styleFrom(
                backgroundColor: AppColors.desertGold,
                foregroundColor: AppColors.darkCharcoal,
              ),
            ),
          ),
        ],
      ),
    ),
  );

  Future<void> _savePlan() async {
    final plan = _plan;
    if (plan == null || _isSaving) return;
    setState(() => _isSaving = true);
    final id = _savedPlanId ?? DateTime.now().microsecondsSinceEpoch.toString();
    final visitorClass = plan.visitorClass.name;
    final record = SavedPlanRecord(
      id: id,
      createdAt: DateTime.now(),
      destination: plan.destination,
      budget: plan.budget,
      travelers: plan.travelers,
      daysCount: _tripDays,
      interests: _interests.toList(growable: false),
      pace: _pace.name,
      discovery: _discovery.name,
      visitorClass: visitorClass,
      estimatedLow: plan.estimatedLow,
      estimatedHigh: plan.estimatedHigh,
      usedAi: plan.usedAi,
      days: plan.days
          .map(
            (day) => SavedPlanDay(
              region: day.region,
              placeIds: day.places
                  .map((place) => place.id)
                  .toList(growable: false),
            ),
          )
          .toList(growable: false),
      priceSnapshots: {
        for (final place in plan.days.expand((day) => day.places))
          place.id: JordanPriceCatalog.forPlace(place).toJson(),
      },
      otherCostsAllowance: plan.otherCostsAllowance,
      additionalRequests: plan.additionalRequests,
      travelDate: plan.travelDate,
      startLocation: plan.startLocation,
      mobilityNeeds: plan.mobilityNeeds,
      accessibilityNeeds: plan.accessibilityNeeds,
      dietaryNeeds: plan.dietaryNeeds,
      explanation: plan.explanation,
      placeReasons: plan.placeReasons,
      mustVisitId: plan.mustVisitId,
      chatHistory: widget.initialPlan?.chatHistory ?? const [],
    );
    try {
      await SavedPlansStore.instance.save(record);
      if (!mounted) return;
      setState(() {
        _savedPlanId = id;
        _hasUnsavedChanges = false;
      });
      // The snackbar can outlive this screen, so do not use its context later.
      final router = GoRouter.maybeOf(context);
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          persist: false,
          content: Text(
            _isArabic
                ? 'تم حفظ الخطة على هذا الجهاز. ستجدها في «خططي».'
                : tr('Plan saved on this device. Find it in My Plans.'),
          ),
          action: SnackBarAction(
            label: _isArabic ? 'افتح' : tr('Open'),
            onPressed: () => router?.push('/my-plans'),
          ),
        ),
      );
    } catch (error) {
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text(
            _isArabic
                ? 'تعذر حفظ الخطة: $error'
                : tr('Could not save plan: {0}', [error]),
          ),
        ),
      );
    } finally {
      if (mounted) setState(() => _isSaving = false);
    }
  }

  String _paceLabel(bool ar) => switch (_pace) {
    _TripPace.relaxed => ar ? 'هادئة' : tr('Relaxed'),
    _TripPace.active => ar ? 'مكثفة' : tr('Active'),
    _ => ar ? 'متوازنة' : tr('Balanced'),
  };

  String _discoveryLabel(bool ar) => switch (_discovery) {
    _Discovery.famous => ar ? 'معالم مشهورة' : tr('Famous attractions'),
    _Discovery.local => ar ? 'جواهر محلية' : tr('Local gems'),
    _ => ar ? 'مزيج' : tr('A mix of places'),
  };

  String _interestLabel(bool ar) {
    const labels = <String, (String, String)>{
      'culture': ('Culture & Heritage', 'الثقافة والتراث'),
      'nature': ('Nature', 'الطبيعة'),
      'adventure': ('Adventure', 'المغامرة'),
      'food': ('Local Food', 'الطعام المحلي'),
      'history': ('History', 'التاريخ'),
      'religious': ('Faith & Traditions', 'الدين والتقاليد'),
      'shopping': ('Markets', 'الأسواق'),
    };
    if (_interests.isEmpty) return ar ? 'متنوعة' : tr('A broad mix');
    return _interests
        .map((value) => ar ? labels[value]!.$2 : tr(labels[value]!.$1))
        .join(' · ');
  }

  void _useSuggestedBudget(double amount) {
    _budgetController.text = amount.toStringAsFixed(2);
    _buildPlan();
  }

  void _broadenDestination() {
    setState(() => _destination = 'Jordan');
    _buildPlan();
  }
}

String _visitorLabel(VisitorRateClass type, bool ar) => switch (type) {
  VisitorRateClass.jordanian => ar ? 'أردنيون' : tr('Jordanians'),
  VisitorRateClass.resident => ar ? 'مقيمون في الأردن' : tr('Residents of Jordan'),
  VisitorRateClass.international =>
    ar ? 'زوار من خارج الأردن' : tr('Visitors from abroad'),
  VisitorRateClass.internationalDayVisitor =>
    ar ? 'زوار ليوم واحد من الخارج' : tr('Day visitors from abroad'),
};

String _visitorHint(VisitorRateClass type, bool ar) => switch (type) {
  VisitorRateClass.jordanian =>
    ar ? 'أسعار الدخول للأردنيين' : tr('Entry prices for Jordanian citizens'),
  VisitorRateClass.resident =>
    ar ? 'غير أردنيين يحملون إقامة' : tr('Non-Jordanians with a residence permit'),
  VisitorRateClass.international =>
    ar
        ? 'تقضون ليلة واحدة على الأقل في الأردن'
        : tr('Staying at least one night in Jordan'),
  VisitorRateClass.internationalDayVisitor =>
    ar
        ? 'دون مبيت؛ بعض المواقع مثل البتراء أغلى'
        : tr('No overnight stay; some sites, such as Petra, cost more'),
};

class _WizardOption extends StatelessWidget {
  const _WizardOption({
    required this.selected,
    required this.icon,
    required this.title,
    required this.onTap,
    this.subtitle,
    this.horizontal = false,
  });
  final bool selected;
  final IconData icon;
  final String title;
  final String? subtitle;
  final VoidCallback onTap;
  final bool horizontal;

  @override
  Widget build(BuildContext context) {
    final border =
        selected
            ? AppColors.desertGold
            : AppColors.sandBeige.withValues(alpha: .75);
    return Semantics(
      button: true,
      selected: selected,
      label: title,
      child: Material(
        color:
            selected
                ? AppColors.desertGold.withValues(alpha: .12)
                : Theme.of(context).cardTheme.color,
        borderRadius: BorderRadius.circular(17),
        child: InkWell(
          onTap: onTap,
          borderRadius: BorderRadius.circular(17),
          child: AnimatedContainer(
            duration: const Duration(milliseconds: 180),
            constraints: BoxConstraints(minHeight: horizontal ? 76 : 70),
            padding: const EdgeInsets.symmetric(horizontal: 11, vertical: 11),
            decoration: BoxDecoration(
              borderRadius: BorderRadius.circular(17),
              border: Border.all(color: border, width: selected ? 1.5 : 1),
            ),
            child: Row(
              children: [
                Container(
                  width: 36,
                  height: 36,
                  decoration: BoxDecoration(
                    color:
                        selected
                            ? AppColors.desertGold
                            : AppColors.sandBeige.withValues(alpha: .3),
                    borderRadius: BorderRadius.circular(11),
                  ),
                  child: Icon(
                    icon,
                    size: 19,
                    color: selected ? AppColors.darkCharcoal : HeritageTone.of(context).accent,
                  ),
                ),
                const SizedBox(width: 9),
                Expanded(
                  child: Column(
                    mainAxisSize: MainAxisSize.min,
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        title,
                        style: Theme.of(context).textTheme.labelLarge,
                        maxLines: 2,
                        overflow: TextOverflow.ellipsis,
                      ),
                      if (subtitle != null) ...[
                        const SizedBox(height: 2),
                        Text(
                          subtitle!,
                          style: Theme.of(context).textTheme.bodySmall,
                          maxLines: 2,
                          overflow: TextOverflow.ellipsis,
                        ),
                      ],
                    ],
                  ),
                ),
                if (selected) ...[
                  const SizedBox(width: 4),
                  const Icon(
                    Icons.check_circle_rounded,
                    color: AppColors.desertGold,
                    size: 19,
                  ),
                ],
              ],
            ),
          ),
        ),
      ),
    );
  }
}

class _TripSummaryHero extends StatelessWidget {
  const _TripSummaryHero({
    required this.plan,
    required this.isArabic,
    required this.budgetLabel,
    required this.paceLabel,
    required this.discoveryLabel,
    required this.interestsLabel,
  });

  final _TripPlan plan;
  final bool isArabic;
  final String budgetLabel;
  final String paceLabel;
  final String discoveryLabel;
  final String interestsLabel;

  @override
  Widget build(BuildContext context) {
    final date = DateTime.tryParse(plan.travelDate);
    final dateLabel =
        date == null
            ? null
            : '${date.day.toString().padLeft(2, '0')}/${date.month.toString().padLeft(2, '0')}/${date.year}';
    const translucentWhite = Color(0x25FFFFFF);

    return ClipRRect(
      borderRadius: BorderRadius.circular(26),
      child: Container(
        decoration: const BoxDecoration(
          gradient: LinearGradient(
            begin: Alignment.topLeft,
            end: Alignment.bottomRight,
            colors: [Color(0xFF173E32), Color(0xFF285A45)],
          ),
        ),
        child: Stack(
          children: [
            Positioned(
              top: -66,
              right: -34,
              child: Container(
                width: 190,
                height: 190,
                decoration: BoxDecoration(
                  shape: BoxShape.circle,
                  border: Border.all(
                    color: const Color(0x1FFFFFFF),
                    width: 1.5,
                  ),
                ),
              ),
            ),
            Positioned(
              top: -25,
              right: 10,
              child: Container(
                width: 125,
                height: 125,
                decoration: BoxDecoration(
                  shape: BoxShape.circle,
                  border: Border.all(color: const Color(0x14FFFFFF)),
                ),
              ),
            ),
            Padding(
              padding: const EdgeInsets.all(19),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Row(
                    children: [
                      Container(
                        width: 40,
                        height: 40,
                        decoration: BoxDecoration(
                          color: AppColors.desertGold.withValues(alpha: .16),
                          borderRadius: BorderRadius.circular(14),
                          border: Border.all(
                            color: AppColors.desertGold.withValues(alpha: .34),
                          ),
                        ),
                        child: const Icon(
                          Icons.explore_rounded,
                          color: AppColors.desertGold,
                          size: 21,
                        ),
                      ),
                      const SizedBox(width: 10),
                      Expanded(
                        child: Text(
                          isArabic ? 'ملخص رحلتك' : tr('YOUR JOURNEY BLUEPRINT'),
                          maxLines: 1,
                          overflow: TextOverflow.ellipsis,
                          style: const TextStyle(
                            color: AppColors.ivoryWhite,
                            fontSize: 12,
                            fontWeight: FontWeight.w800,
                            letterSpacing: 1.1,
                          ),
                        ),
                      ),
                      Container(
                        padding: const EdgeInsets.symmetric(
                          horizontal: 9,
                          vertical: 6,
                        ),
                        decoration: BoxDecoration(
                          color: translucentWhite,
                          borderRadius: BorderRadius.circular(99),
                        ),
                        child: Row(
                          mainAxisSize: MainAxisSize.min,
                          children: [
                            const Icon(
                              Icons.check_circle_rounded,
                              color: AppColors.desertGold,
                              size: 13,
                            ),
                            const SizedBox(width: 5),
                            Text(
                              isArabic ? 'جاهزة' : tr('READY'),
                              style: const TextStyle(
                                color: AppColors.ivoryWhite,
                                fontSize: 11,
                                fontWeight: FontWeight.w800,
                                letterSpacing: .7,
                              ),
                            ),
                          ],
                        ),
                      ),
                    ],
                  ),
                  const SizedBox(height: 21),
                  Text(
                    isArabic ? 'رحلتك إلى' : tr('YOUR JORDAN JOURNEY'),
                    style: const TextStyle(
                      color: AppColors.desertGold,
                      fontSize: 12,
                      fontWeight: FontWeight.w800,
                      letterSpacing: 1.15,
                    ),
                  ),
                  const SizedBox(height: 4),
                  Text(
                    Place.regionLabel(plan.destination, isArabic),
                    maxLines: 1,
                    overflow: TextOverflow.ellipsis,
                    style: const TextStyle(
                      color: AppColors.ivoryWhite,
                      fontFamily: AppTypography.displayFont, fontFamilyFallback: AppTypography.displayFallback, fontSize: 29,
                      height: 1.1,
                      letterSpacing: -.8,
                      fontWeight: FontWeight.w800,
                    ),
                  ),
                  const SizedBox(height: 14),
                  Container(
                    padding: const EdgeInsets.symmetric(
                      horizontal: 13,
                      vertical: 11,
                    ),
                    decoration: BoxDecoration(
                      color: translucentWhite,
                      borderRadius: BorderRadius.circular(16),
                      border: Border.all(color: const Color(0x1FFFFFFF)),
                    ),
                    child: Row(
                      children: [
                        Expanded(
                          child: _RouteEndpoint(
                            label: isArabic ? 'نقطة البداية' : tr('STARTING FROM'),
                            value:
                                plan.startLocation.startsWith('GPS:')
                                    ? (isArabic
                                        ? 'الموقع المحفوظ'
                                        : tr('Saved GPS location'))
                                    : plan.startLocation,
                          ),
                        ),
                        Padding(
                          padding: const EdgeInsets.symmetric(horizontal: 10),
                          child: Icon(
                            // Mirrors itself in right-to-left layouts.
                            Icons.arrow_forward_rounded,
                            color: AppColors.desertGold,
                            size: 19,
                          ),
                        ),
                        Expanded(
                          child: _RouteEndpoint(
                            label: isArabic ? 'الوجهة' : tr('DESTINATION'),
                            value: Place.regionLabel(plan.destination, isArabic),
                          ),
                        ),
                      ],
                    ),
                  ),
                  if (dateLabel != null) ...[
                    const SizedBox(height: 10),
                    Row(
                      children: [
                        const Icon(
                          Icons.calendar_month_outlined,
                          color: AppColors.desertGold,
                          size: 15,
                        ),
                        const SizedBox(width: 6),
                        Text(
                          dateLabel,
                          style: const TextStyle(
                            color: AppColors.ivoryWhite,
                            fontSize: 12,
                            fontWeight: FontWeight.w600,
                          ),
                        ),
                      ],
                    ),
                  ],
                  const SizedBox(height: 17),
                  const Divider(color: Color(0x30FFFFFF), height: 1),
                  const SizedBox(height: 13),
                  Row(
                    children: [
                      Expanded(
                        child: _SummaryMetric(
                          label: isArabic ? 'المدة' : tr('DURATION'),
                          value:
                              '${plan.daysCount} ${isArabic ? 'أيام' : tr('days')}',
                        ),
                      ),
                      Container(
                        width: 1,
                        height: 34,
                        color: const Color(0x30FFFFFF),
                      ),
                      Expanded(
                        child: _SummaryMetric(
                          label: isArabic ? 'المسافرون' : tr('TRAVELERS'),
                          value: '${plan.travelers}',
                        ),
                      ),
                      Container(
                        width: 1,
                        height: 34,
                        color: const Color(0x30FFFFFF),
                      ),
                      Expanded(
                        child: _SummaryMetric(
                          label: isArabic ? 'الميزانية' : tr('BUDGET'),
                          value: budgetLabel,
                        ),
                      ),
                    ],
                  ),
                  const SizedBox(height: 14),
                  Wrap(
                    spacing: 7,
                    runSpacing: 7,
                    children: [
                      _TripPreferenceChip(
                        icon: Icons.speed_rounded,
                        label: '$paceLabel · $discoveryLabel',
                      ),
                      _TripPreferenceChip(
                        icon: Icons.confirmation_number_outlined,
                        label: _visitorLabel(plan.visitorClass, isArabic),
                      ),
                      _TripPreferenceChip(
                        icon: Icons.favorite_outline_rounded,
                        label: interestsLabel,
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

class _RouteEndpoint extends StatelessWidget {
  const _RouteEndpoint({required this.label, required this.value});

  final String label;
  final String value;

  @override
  Widget build(BuildContext context) => Column(
    crossAxisAlignment: CrossAxisAlignment.start,
    children: [
      Text(
        label,
        maxLines: 1,
        overflow: TextOverflow.ellipsis,
        style: const TextStyle(
          color: Color(0xBFFFFFFF),
          fontSize: 11,
          fontWeight: FontWeight.w700,
          letterSpacing: .55,
        ),
      ),
      const SizedBox(height: 3),
      Text(
        value,
        maxLines: 1,
        overflow: TextOverflow.ellipsis,
        style: const TextStyle(
          color: AppColors.ivoryWhite,
          fontSize: 13,
          fontWeight: FontWeight.w700,
        ),
      ),
    ],
  );
}

class _SummaryMetric extends StatelessWidget {
  const _SummaryMetric({required this.label, required this.value});

  final String label;
  final String value;

  @override
  Widget build(BuildContext context) => Padding(
    padding: const EdgeInsets.symmetric(horizontal: 8),
    child: Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          label,
          maxLines: 1,
          overflow: TextOverflow.ellipsis,
          style: const TextStyle(
            color: Color(0xBFFFFFFF),
            fontSize: 11,
            fontWeight: FontWeight.w700,
            letterSpacing: .5,
          ),
        ),
        const SizedBox(height: 4),
        FittedBox(
          fit: BoxFit.scaleDown,
          alignment: AlignmentDirectional.centerStart,
          child: Text(
            value,
            maxLines: 1,
            style: const TextStyle(
              color: AppColors.ivoryWhite,
              fontSize: 15,
              fontWeight: FontWeight.w800,
            ),
          ),
        ),
      ],
    ),
  );
}

class _TripPreferenceChip extends StatelessWidget {
  const _TripPreferenceChip({required this.icon, required this.label});

  final IconData icon;
  final String label;

  @override
  Widget build(BuildContext context) => Container(
    constraints: const BoxConstraints(maxWidth: 260),
    padding: const EdgeInsetsDirectional.fromSTEB(9, 7, 10, 7),
    decoration: BoxDecoration(
      color: const Color(0x25FFFFFF),
      borderRadius: BorderRadius.circular(99),
      border: Border.all(color: const Color(0x20FFFFFF)),
    ),
    child: Row(
      mainAxisSize: MainAxisSize.min,
      children: [
        Icon(icon, color: AppColors.desertGold, size: 14),
        const SizedBox(width: 5),
        Flexible(
          child: Text(
            label,
            maxLines: 1,
            overflow: TextOverflow.ellipsis,
            style: const TextStyle(
              color: AppColors.ivoryWhite,
              fontSize: 12,
              fontWeight: FontWeight.w600,
            ),
          ),
        ),
      ],
    ),
  );
}

class _PlanResults extends StatelessWidget {
  const _PlanResults({
    required this.plan,
    required this.isArabic,
    required this.money,
    required this.onUseSuggested,
    required this.onBroadenDestination,
  });
  final _TripPlan plan;
  final bool isArabic;
  final String Function(double) money;
  final ValueChanged<double> onUseSuggested;
  final VoidCallback onBroadenDestination;

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final meal = JordanPriceCatalog.inexpensiveAmmanMeal;
    final includesAmmanMeals = plan.destination == 'Amman';
    final mealLow =
        includesAmmanMeals
            ? (meal.low ?? 0) * 3 * plan.daysCount * plan.travelers
            : 0.0;
    final mealHigh =
        includesAmmanMeals
            ? (meal.high ?? 0) * 3 * plan.daysCount * plan.travelers
            : 0.0;
    final modeledLow = plan.estimatedLow + plan.otherCostsAllowance + mealLow;
    final modeledHigh =
        plan.estimatedHigh + plan.otherCostsAllowance + mealHigh;
    if (plan.days.isEmpty) {
      return Card(
        color: theme.colorScheme.errorContainer.withValues(alpha: .45),
        child: Padding(
          padding: const EdgeInsets.all(16),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                isArabic
                    ? 'لا توجد أماكن تناسب هذه الميزانية'
                    : tr('No places fit this budget'),
                style: theme.textTheme.titleMedium,
              ),
              const SizedBox(height: 6),
              Text(
                // Only its price can keep a chosen place out of the plan.
                plan.mustVisitId.isNotEmpty
                    ? plan.statusMessage
                    : isArabic
                    ? 'لم أجد أماكن ذات أسعار موثقة ضمن المبلغ المتاح بعد المخصصات. وسّع المنطقة أو الاهتمامات، أو ارفع الميزانية.'
                    : tr('No places with verified prices fit the remaining activity budget. Widen the area or interests, or increase the budget.'),
              ),
              if (plan.mustVisitId.isEmpty) ...[
                const SizedBox(height: 6),
                Text(plan.statusMessage, style: theme.textTheme.bodySmall),
              ],
              if (plan.alternatives.isNotEmpty) ...[
                const SizedBox(height: 10),
                Text(
                  isArabic
                      ? 'أماكن بديلة لها سعر منشور في مناطق أخرى:'
                      : tr('Priced alternatives in other areas:'),
                  style: theme.textTheme.titleSmall,
                ),
                for (final place in plan.alternatives.take(3))
                  Text(
                    '• ${isArabic ? place.nameAr : place.name} · ${place.location.split(',').first}',
                  ),
                const SizedBox(height: 8),
                OutlinedButton.icon(
                  onPressed: onBroadenDestination,
                  icon: const Icon(Icons.public_rounded),
                  label: Text(
                    isArabic
                        ? 'وسّع البحث لكل الأردن'
                        : tr('Broaden search to all Jordan'),
                  ),
                ),
              ],
              if (plan.suggestedBudget > 0) ...[
                const SizedBox(height: 10),
                OutlinedButton(
                  onPressed: () => onUseSuggested(plan.suggestedBudget),
                  child: Text(
                    isArabic
                        ? 'جرّب الميزانية المقترحة ${money(plan.suggestedBudget)}'
                        : tr('Try suggested budget: {0}', [money(plan.suggestedBudget)]),
                  ),
                ),
              ],
            ],
          ),
        ),
      );
    }

    final withinBudget = modeledHigh <= plan.budget;
    final unpriced = plan.days
        .expand((day) => day.places)
        .where((place) => !JordanPriceCatalog.forPlace(place).isVerified)
        .map((place) => isArabic ? place.nameAr : place.name)
        .join(isArabic ? '، ' : ', ');
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Row(
          children: [
            Expanded(
              child: Text(
                isArabic ? 'برنامج الأيام' : tr('DAY-BY-DAY ITINERARY'),
                style: theme.textTheme.labelLarge?.copyWith(
                  color: HeritageTone.of(context).accent,
                  fontWeight: FontWeight.w800,
                  letterSpacing: 1.0,
                ),
              ),
            ),
            Text(
              '${plan.days.length} ${isArabic ? 'أيام' : tr('DAYS')}',
              style: theme.textTheme.labelMedium?.copyWith(
                color: HeritageTone.of(context).accent,
                fontWeight: FontWeight.w800,
              ),
            ),
          ],
        ),
        const SizedBox(height: 11),
        ...plan.days.asMap().entries.map(
          (entry) => _DayCard(
            index: entry.key + 1,
            day: entry.value,
            isArabic: isArabic,
            travelDate: plan.travelDate,
          ),
        ),
        const SizedBox(height: 12),
        Padding(
          padding: const EdgeInsets.fromLTRB(2, 2, 2, 10),
          child: Row(
            children: [
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      isArabic ? 'ملخص الميزانية' : tr('BUDGET SNAPSHOT'),
                      style: theme.textTheme.labelSmall?.copyWith(
                        color: theme.colorScheme.onSurfaceVariant,
                        fontWeight: FontWeight.w800,
                        letterSpacing: 1.1,
                      ),
                    ),
                    const SizedBox(height: 3),
                    Text(
                      isArabic ? 'التكاليف المعروفة' : tr('Estimated trip costs'),
                      style: theme.textTheme.titleMedium?.copyWith(
                        fontWeight: FontWeight.w800,
                      ),
                    ),
                  ],
                ),
              ),
              Container(
                padding: const EdgeInsets.symmetric(
                  horizontal: 10,
                  vertical: 7,
                ),
                decoration: BoxDecoration(
                  color: (withinBudget
                          ? theme.colorScheme.primary
                          : AppColors.terracotta)
                      .withValues(alpha: .12),
                  borderRadius: BorderRadius.circular(99),
                ),
                child: Text(
                  withinBudget
                      ? (isArabic
                          ? 'التكاليف المعروفة مناسبة'
                          : tr('Known costs fit'))
                      : (isArabic ? 'راجع الميزانية' : tr('Review budget')),
                  style: theme.textTheme.labelSmall?.copyWith(
                    color:
                        withinBudget
                            ? theme.colorScheme.primary
                            : AppColors.terracotta,
                    fontWeight: FontWeight.w800,
                  ),
                ),
              ),
            ],
          ),
        ),
        Container(
          padding: const EdgeInsets.all(18),
          decoration: BoxDecoration(
            color: theme.colorScheme.surface,
            borderRadius: BorderRadius.circular(22),
            border: Border.all(
              color: theme.colorScheme.outlineVariant.withValues(alpha: .55),
            ),
          ),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Row(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Container(
                    width: 42,
                    height: 42,
                    decoration: BoxDecoration(
                      color: HeritageTone.of(context).accent.withValues(alpha: .12),
                      borderRadius: BorderRadius.circular(14),
                    ),
                    child: Icon(
                      Icons.account_balance_wallet_outlined,
                      color: HeritageTone.of(context).accent,
                      size: 21,
                    ),
                  ),
                  const SizedBox(width: 11),
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          isArabic
                              ? 'التكلفة التقديرية للمكونات المعروفة'
                              : tr('Estimated known costs'),
                          style: theme.textTheme.bodySmall?.copyWith(
                            color: theme.colorScheme.onSurfaceVariant,
                          ),
                        ),
                        const SizedBox(height: 3),
                        FittedBox(
                          fit: BoxFit.scaleDown,
                          alignment: AlignmentDirectional.centerStart,
                          child: Text(
                            '${money(modeledLow)} – ${money(modeledHigh)}',
                            style: theme.textTheme.titleLarge?.copyWith(
                              color: theme.colorScheme.primary,
                              fontWeight: FontWeight.w800,
                              letterSpacing: -.5,
                            ),
                          ),
                        ),
                      ],
                    ),
                  ),
                ],
              ),
              const SizedBox(height: 15),
              Row(
                children: [
                  Text(
                    isArabic ? 'ميزانيتك' : tr('Your budget'),
                    style: theme.textTheme.bodySmall,
                  ),
                  const Spacer(),
                  Text(
                    money(plan.budget),
                    style: theme.textTheme.titleSmall?.copyWith(
                      fontWeight: FontWeight.w800,
                    ),
                  ),
                ],
              ),
              const SizedBox(height: 8),
              ClipRRect(
                borderRadius: BorderRadius.circular(99),
                child: LinearProgressIndicator(
                  minHeight: 8,
                  value:
                      plan.budget <= 0
                          ? 0
                          : (modeledHigh / plan.budget).clamp(0, 1).toDouble(),
                  backgroundColor: AppColors.sandBeige.withValues(alpha: .55),
                  color:
                      withinBudget
                          ? theme.colorScheme.primary
                          : AppColors.terracotta,
                ),
              ),
              const SizedBox(height: 12),
              Text(
                isArabic
                    ? 'أسعار الأنشطة المعروفة: ${formatRange(money(plan.estimatedLow), money(plan.estimatedHigh))}'
                    : tr('Activity prices: {0}', [formatRange(money(plan.estimatedLow), money(plan.estimatedHigh))]),
                style: theme.textTheme.bodySmall?.copyWith(
                  fontWeight: FontWeight.w600,
                ),
              ),
              if (unpriced.isNotEmpty) ...[
                const SizedBox(height: 4),
                Text(
                  isArabic
                      ? 'سعر الدخول غير معروف لدينا، وهو غير محسوب هنا: $unpriced'
                      : tr('Entry price not known, so not counted here: {0}', [unpriced]),
                  style: theme.textTheme.bodySmall?.copyWith(
                    color: theme.colorScheme.error,
                  ),
                ),
              ],
              if (plan.otherCostsAllowance > 0) ...[
                const SizedBox(height: 4),
                Text(
                  isArabic
                      ? 'مخصص النقل والإقامة الذي أدخلته: ${money(plan.otherCostsAllowance)}.'
                      : tr('Your transport and lodging allowance: {0}.', [money(plan.otherCostsAllowance)]),
                  style: theme.textTheme.bodySmall,
                ),
              ],
              if (includesAmmanMeals) ...[
                const SizedBox(height: 4),
                Text(
                  isArabic
                      ? 'تقدير وجبات عمّان: ${formatRange(money(mealLow), money(mealHigh))}.'
                      : tr('Estimated Amman meals: {0}.', [formatRange(money(mealLow), money(mealHigh))]),
                  style: theme.textTheme.bodySmall,
                ),
              ],
              const SizedBox(height: 11),
              Container(
                padding: const EdgeInsets.all(11),
                decoration: BoxDecoration(
                  color: theme.colorScheme.surfaceContainerHighest.withValues(
                    alpha: .55,
                  ),
                  borderRadius: BorderRadius.circular(14),
                ),
                child: Row(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Icon(
                      Icons.info_outline_rounded,
                      color: theme.colorScheme.onSurfaceVariant,
                      size: 16,
                    ),
                    const SizedBox(width: 7),
                    Expanded(
                      child: Text(
                        isArabic
                            ? 'الإقامة والنقل خارج عمّان غير مسعّرين تلقائيًا. تحقّق من التكاليف قبل اعتبار الرحلة ضمن الميزانية.'
                            : tr('Lodging and transport outside Amman are not priced automatically. Confirm these costs before treating the trip as within budget.'),
                        style: theme.textTheme.bodySmall,
                      ),
                    ),
                  ],
                ),
              ),
            ],
          ),
        ),
      ],
    );
  }
}

class _DayCard extends StatelessWidget {
  const _DayCard({
    required this.index,
    required this.day,
    required this.isArabic,
    required this.travelDate,
  });

  final int index;
  final _PlannerDay day;
  final bool isArabic;
  final String travelDate;

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final colors = theme.colorScheme;
    final firstDate = DateTime.tryParse(travelDate);
    final date = firstDate?.add(Duration(days: index - 1));
    final dateLabel =
        date == null
            ? null
            : MaterialLocalizations.of(context).formatMediumDate(date);
    return Padding(
      padding: const EdgeInsets.only(bottom: 14),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Container(
            padding: const EdgeInsets.symmetric(horizontal: 13, vertical: 12),
            decoration: BoxDecoration(
              color: colors.primaryContainer,
              borderRadius: BorderRadius.circular(17),
            ),
            child: Row(
              children: [
                Container(
                  width: 43,
                  height: 43,
                  alignment: Alignment.center,
                  decoration: BoxDecoration(
                    color: colors.primary,
                    borderRadius: BorderRadius.circular(13),
                  ),
                  child: Text(
                    index.toString().padLeft(2, '0'),
                    style: TextStyle(
                      color: colors.onPrimary,
                      fontSize: 19,
                      fontWeight: FontWeight.w800,
                    ),
                  ),
                ),
                const SizedBox(width: 11),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        "${isArabic ? 'اليوم' : tr('Day')} $index · ${Place.regionLabel(day.region, isArabic)}",
                        style: theme.textTheme.titleMedium?.copyWith(
                          color: colors.onPrimaryContainer,
                          fontWeight: FontWeight.w800,
                        ),
                      ),
                      Text(
                        "${dateLabel == null ? '' : '$dateLabel · '}${day.places.length}${isArabic ? ' محطات' : tr(' stops')}",
                        style: theme.textTheme.bodySmall?.copyWith(
                          color: colors.onPrimaryContainer,
                        ),
                      ),
                    ],
                  ),
                ),
              ],
            ),
          ),
          const SizedBox(height: 12),
          for (final place in day.places)
            ItineraryPlaceCard(
              key: ValueKey(place.id),
              place: place,
              isArabic: isArabic,
            ),
          if (day.places.length > 1)
            OutlinedButton.icon(
              onPressed: () async {
                final uri = PlaceMapLinks.dayRoute(day.places);
                if (uri == null) return;
                await launchUrl(uri, mode: LaunchMode.externalApplication);
              },
              icon: const Icon(Icons.route_rounded, size: 18),
              label: Text(isArabic ? 'افتح مسار اليوم' : tr('Open day route')),
            ),
        ],
      ),
    );
  }
}
