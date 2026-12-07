import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:go_router/go_router.dart';
import 'package:url_launcher/url_launcher.dart';

import '../../core/providers/app_provider.dart';
import '../../core/theme/app_colors.dart';
import '../../data/mock/jordan_place_seed.dart';
import '../../data/models/models.dart';
import '../../data/services/place_map_links.dart';
import 'jordan_price_catalog.dart';
import 'jordan_visit_info.dart';
import 'saved_plans_store.dart';
import 'trip_plan_generator.dart';

class AiPlannerScreen extends StatefulWidget {
  const AiPlannerScreen({super.key, this.initialPlan});
  final SavedPlanRecord? initialPlan;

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
  final _chatController = TextEditingController();
  final _generator = TripPlanGenerator();
  final List<({bool fromUser, String text})> _chatMessages = [];
  DateTime? _travelDate;
  String _destination = 'Jordan';
  bool _isSendingMessage = false;
  final Set<String> _interests = {};
  _TripPace _pace = _TripPace.balanced;
  _Discovery _discovery = _Discovery.mixed;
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
    if (saved != null) {
      _budgetController.text = saved.budget.toStringAsFixed(2);
      _travelersController.text = saved.travelers.toString();
      _daysController.text = saved.daysCount.toString();
      _startController.text = saved.startLocation;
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
        visitorClass: VisitorRateClass.values.firstWhere(
          (value) => value.name == saved.visitorClass,
          orElse: () => VisitorRateClass.international,
        ),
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
      );
      _step = 6;
      _intro = false;
      _chatMessages.add((
        fromUser: false,
        text:
            'Plan reopened. Ask me to change the stops, pace, cost, or interests.',
      ));
      _chatMessages.insertAll(
        0,
        saved.chatHistory.take(20).map((entry) {
          final isTraveler = entry.startsWith('Traveler: ');
          final splitAt = entry.indexOf(': ');
          return (
            fromUser: isTraveler,
            text: splitAt < 0 ? entry : entry.substring(splitAt + 2),
          );
        }),
      );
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
    _chatController.dispose();
    super.dispose();
  }

  Future<void> _buildPlan({String? requestText}) async {
    final budget = double.tryParse(
      _budgetController.text.trim().replaceAll(',', '.'),
    );
    final travelers = int.tryParse(_travelersController.text.trim());
    final requestedDays = int.tryParse(_daysController.text.trim());
    final otherCosts =
        double.tryParse(
          _otherCostsController.text.trim().replaceAll(',', '.'),
        ) ??
        0;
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
                'أدخل ميزانية صحيحة، وعدد مسافرين من 1 إلى 30، ومدة من 1 إلى 30 يوماً.',
      );
      return;
    }
    setState(() {
      _isBuilding = true;
      _error = null;
      if (requestText == null) _plan = null;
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
        visitorClass: VisitorRateClass.international,
        travelDate:
            _travelDate == null
                ? ''
                : '${_travelDate!.year.toString().padLeft(4, '0')}-${_travelDate!.month.toString().padLeft(2, '0')}-${_travelDate!.day.toString().padLeft(2, '0')}',
        startLocation: _startController.text.trim(),
        mobilityNeeds: _mobilityController.text.trim(),
        accessibilityNeeds: _accessibilityController.text.trim(),
        dietaryNeeds: _dietaryController.text.trim(),
        otherCostsAllowance: otherCosts,
        additionalRequests:
            requestText?.trim() ?? _extraRequestsController.text.trim(),
        currentPlanIds:
            _plan?.days
                .map((day) => day.places.map((place) => place.id).toList())
                .toList() ??
            const [],
        conversationHistory: _chatMessages
            .take(20)
            .map(
              (message) => {
                'role': message.fromUser ? 'traveler' : 'planner',
                'content':
                    message.text.length > 1200
                        ? message.text.substring(0, 1200)
                        : message.text,
              },
            )
            .toList(growable: false),
        language: _isArabic ? 'ar' : 'en',
      );
      final generated = await _generator.generate(request);
      if (!mounted) return;
      if (requestText != null && !generated.usedAi) {
        setState(() {
          _isBuilding = false;
          _chatMessages.add((
            fromUser: false,
            text:
                'I could not apply that change because live AI is unavailable. Your current plan is unchanged. ${generated.statusMessage}',
          ));
        });
        return;
      }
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
        );
        _isBuilding = false;
        _step = 6;
        _hasUnsavedChanges = true;
        if (requestText != null) {
          _chatMessages.add((
            fromUser: false,
            text:
                generated.usedAi
                    ? generated.explanation
                    : 'This request needs the configured AI service. I rebuilt the plan from the available catalogue. ${generated.statusMessage}',
          ));
        }
      });
    } catch (error) {
      if (!mounted) return;
      setState(() {
        _isBuilding = false;
        _error =
            _isArabic
                ? 'تعذر إنشاء الخطة: $error'
                : 'Could not create the itinerary: $error';
        if (requestText != null) {
          _chatMessages.add((fromUser: false, text: _error!));
        }
      });
    }
  }

  Future<void> _sendChatMessage() async {
    final text = _chatController.text.trim();
    if (text.isEmpty || _isSendingMessage || _plan == null) return;
    setState(() {
      _chatController.clear();
      _chatMessages.add((fromUser: true, text: text));
      _hasUnsavedChanges = true;
      _isSendingMessage = true;
    });
    await _buildPlan(requestText: text);
    if (mounted) setState(() => _isSendingMessage = false);
  }

  String _money(double amount) => '${amount.toStringAsFixed(2)} JOD';

  int get _travelers => int.tryParse(_travelersController.text) ?? 2;
  int get _tripDays => int.tryParse(_daysController.text) ?? 3;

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
      _chatMessages.clear();
      _error = null;
    });
  }

  void _continue() {
    FocusScope.of(context).unfocus();
    if (_step == 0) {
      final budget = double.tryParse(
        _budgetController.text.trim().replaceAll(',', '.'),
      );
      if (budget == null || budget <= 0 || budget > 100000) {
        setState(
          () =>
              _error =
                  _isArabic
                      ? 'أدخل ميزانية أكبر من صفر بالدينار الأردني.'
                      : 'Enter a budget greater than zero in JOD.',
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

  bool get _isArabic =>
      Provider.of<AppProvider>(context, listen: false).isArabic;

  @override
  Widget build(BuildContext context) {
    final isArabic = context.watch<AppProvider>().isArabic;
    return Scaffold(
      appBar: AppBar(
        title: Text(isArabic ? 'خطط ليومي' : 'Plan My Day'),
        actions: [
          IconButton(
            tooltip: isArabic ? 'خططي' : 'My Plans',
            onPressed: () => context.push('/my-plans'),
            icon: const Icon(Icons.folder_open_rounded),
          ),
          if (_step == 6)
            IconButton(
              tooltip: isArabic ? 'خطة جديدة' : 'New plan',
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
              isArabic ? 'مغامرتك، على ذوقك' : 'Your day, your way',
              style: Theme.of(context).textTheme.headlineMedium,
              textAlign: TextAlign.center,
            ),
            const SizedBox(height: 8),
            Text(
              isArabic
                  ? 'أجب عن بعض الأسئلة السريعة لنرتب لك برنامجًا من أماكن الأردن.'
                  : 'A few quick choices and we’ll shape a Jordan day around you.',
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
                : 'Putting your Jordan days together…',
            style: Theme.of(context).textTheme.titleLarge,
          ),
          const SizedBox(height: 7),
          Text(
            isArabic
                ? 'نطابق اهتماماتك وميزانيتك مع دليل الأماكن.'
                : 'Matching your interests and budget with the place catalog.',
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
              isArabic ? 'الخطوة ${_step + 1} من 6' : 'STEP ${_step + 1} OF 6',
              style: Theme.of(context).textTheme.labelSmall?.copyWith(
                color: AppColors.warmBrown,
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
          : 'What’s your total budget for this trip?',
    1 =>
      ar ? 'كم شخصًا سيسافر معك؟' : 'How many people are traveling with you?',
    2 => ar ? 'كم يومًا ستستغرق رحلتك؟' : 'How many days is your trip?',
    3 => ar ? 'ما الذي يهمك اكتشافه؟' : 'What are you interested in?',
    4 =>
      ar
          ? 'ما الوتيرة المناسبة لرحلتك؟'
          : 'What pace would you like for your trip?',
    _ =>
      ar
          ? 'ما نوع الأماكن التي تحب اكتشافها؟'
          : 'What kind of places would you like to discover?',
  };

  String _questionSubtitle(bool ar) => switch (_step) {
    0 =>
      ar
          ? 'سنستخدم هذا المبلغ لترتيب الأنشطة المقترحة.'
          : 'We’ll use this amount to shape the activities we suggest.',
    1 =>
      ar
          ? 'سنحسب تقدير الأنشطة لمجموعتك.'
          : 'We’ll tailor the activity estimate for your group.',
    2 =>
      ar
          ? 'اختر عدد الأيام التي تريد التخطيط لها.'
          : 'Choose how many days you want us to plan.',
    3 =>
      ar
          ? 'اختر كل ما يناسبك؛ يمكنك تحديد أكثر من خيار.'
          : 'Pick as many as you like. You can select more than one.',
    4 =>
      ar
          ? 'اختر الإيقاع الذي يناسب يومك.'
          : 'Set the tempo that feels right for you.',
    _ =>
      ar
          ? 'اختر مزيجًا متوازنًا أو نمطًا محددًا.'
          : 'Choose a balanced mix or a discovery style.',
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
              child: Icon(_questionIcon(), color: AppColors.warmBrown),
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
                color: AppColors.warmBrown,
                height: 1.35,
              ),
            ),
            const SizedBox(height: 23),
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
        labelText: isArabic ? 'الميزانية الإجمالية' : 'Total budget',
        hintText: isArabic ? 'مثال: 100' : 'e.g. 100',
        suffixText: 'JOD',
        prefixIcon: const Icon(
          Icons.account_balance_wallet_outlined,
          color: AppColors.desertGold,
        ),
      ),
    ),
    1 => _counterCard(
      isArabic ? 'مسافرون' : 'Travelers',
      _travelers,
      1,
      30,
      _setTravelers,
      Icons.people_alt_outlined,
    ),
    2 => _counterCard(
      isArabic ? 'أيام' : 'Days',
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
          isArabic ? 'هادئة' : 'Relaxed',
          isArabic ? 'وقت أوسع بين الزيارات' : 'More room to take it in',
          Icons.spa_outlined,
        ),
        (
          'balanced',
          isArabic ? 'متوازنة' : 'Balanced',
          isArabic ? 'مزيج من النشاط والراحة' : 'A little of everything',
          Icons.balance_outlined,
        ),
        (
          'active',
          isArabic ? 'مكثفة' : 'Active',
          isArabic ? 'محطات أكثر يوميًا' : 'More stops each day',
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
              isArabic ? 'مزيج من الأماكن' : 'A mix of places',
              isArabic ? 'معالم مع لمسات محلية' : 'Landmarks and local finds',
              Icons.auto_awesome_outlined,
            ),
            (
              'famous',
              isArabic ? 'معالم مشهورة' : 'Famous attractions',
              isArabic ? 'أماكن بارزة في الأردن' : 'Well-known Jordan sites',
              Icons.star_outline_rounded,
            ),
            (
              'local',
              isArabic ? 'جواهر محلية' : 'Local gems',
              isArabic
                  ? 'اكتشافات محلية مميزة'
                  : 'Distinctive local discoveries',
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
          child: Icon(icon, color: AppColors.warmBrown),
        ),
        const SizedBox(width: 12),
        Expanded(
          child: Text(label, style: Theme.of(context).textTheme.titleMedium),
        ),
        IconButton.filledTonal(
          tooltip: _isArabic ? 'تقليل' : 'Decrease',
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
          tooltip: _isArabic ? 'زيادة' : 'Increase',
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
                  title: isArabic ? item.$3 : item.$2,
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
              label: Text(isArabic ? 'رجوع' : 'Back'),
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
                    ? (isArabic ? 'أنشئ برنامجي' : 'Create my itinerary')
                    : (isArabic ? 'متابعة' : 'Continue'),
              ),
              style: FilledButton.styleFrom(
                backgroundColor: AppColors.desertGold,
                foregroundColor: Colors.white,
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
      if (_plan != null)
        _PlanResults(
          plan: _plan!,
          isArabic: isArabic,
          money: _money,
          onUseSuggested: _useSuggestedBudget,
          onBroadenDestination: _broadenDestination,
        ),
      if (_plan != null) ...[
        const SizedBox(height: 8),
        Card(
          child: Padding(
            padding: const EdgeInsets.all(14),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Row(
                  children: [
                    Icon(
                      _plan!.usedAi
                          ? Icons.auto_awesome_rounded
                          : Icons.offline_bolt_rounded,
                      color: AppColors.desertGold,
                    ),
                    const SizedBox(width: 8),
                    Expanded(
                      child: Text(
                        _plan!.usedAi
                            ? (isArabic
                                ? 'خطة من الذكاء الاصطناعي'
                                : 'AI-generated plan')
                            : (isArabic
                                ? 'خطة محلية احتياطية'
                                : 'Local fallback plan'),
                        style: Theme.of(context).textTheme.titleSmall,
                      ),
                    ),
                  ],
                ),
                const SizedBox(height: 6),
                Text(
                  _plan!.explanation,
                  style: Theme.of(context).textTheme.bodySmall,
                ),
                const SizedBox(height: 6),
                Text(
                  _plan!.statusMessage,
                  style: Theme.of(
                    context,
                  ).textTheme.bodySmall?.copyWith(color: AppColors.warmBrown),
                ),
              ],
            ),
          ),
        ),
        const SizedBox(height: 8),
        _plannerChat(isArabic),
      ],
    ],
  );

  Widget _plannerChat(bool isArabic) => Card(
    child: Padding(
      padding: const EdgeInsets.all(14),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            isArabic ? 'عدّل خطتك بالمحادثة' : 'Adjust your plan by chat',
            style: Theme.of(context).textTheme.titleMedium,
          ),
          const SizedBox(height: 8),
          Text(
            isArabic
                ? 'اطلب تغييرًا مثل: اجعل اليوم الثاني أقل تكلفة، استبدل محطة، أو أضف المزيد من الطبيعة.'
                : 'Try: make day two cheaper, replace a stop, or add more nature.',
            style: Theme.of(context).textTheme.bodySmall,
          ),
          for (final message in _chatMessages) ...[
            const SizedBox(height: 8),
            Align(
              alignment:
                  message.fromUser
                      ? AlignmentDirectional.centerEnd
                      : AlignmentDirectional.centerStart,
              child: Container(
                constraints: const BoxConstraints(maxWidth: 560),
                padding: const EdgeInsets.symmetric(
                  horizontal: 12,
                  vertical: 9,
                ),
                decoration: BoxDecoration(
                  color:
                      message.fromUser
                          ? AppColors.desertGold.withValues(alpha: .16)
                          : AppColors.sandBeige.withValues(alpha: .35),
                  borderRadius: BorderRadius.circular(14),
                ),
                child: Text(message.text),
              ),
            ),
          ],
          const SizedBox(height: 10),
          Row(
            children: [
              Expanded(
                child: TextField(
                  controller: _chatController,
                  minLines: 1,
                  maxLines: 3,
                  textInputAction: TextInputAction.send,
                  onSubmitted: (_) => _sendChatMessage(),
                  decoration: InputDecoration(
                    hintText:
                        isArabic
                            ? 'اكتب التعديل الذي تريده…'
                            : 'Describe the change you want…',
                    border: const OutlineInputBorder(),
                    isDense: true,
                  ),
                ),
              ),
              const SizedBox(width: 8),
              IconButton.filled(
                tooltip: isArabic ? 'إرسال' : 'Send',
                onPressed: _isSendingMessage ? null : _sendChatMessage,
                icon:
                    _isSendingMessage
                        ? const SizedBox.square(
                          dimension: 18,
                          child: CircularProgressIndicator(strokeWidth: 2),
                        )
                        : const Icon(Icons.send_rounded),
              ),
            ],
          ),
        ],
      ),
    ),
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
            label: Text(isArabic ? 'تعديل الإجابات' : 'Edit answers'),
          ),
          const SizedBox(width: 10),
          Expanded(
            child: FilledButton.icon(
              onPressed:
                  _isSaving || _plan == null || _plan!.days.isEmpty
                      ? null
                      : _savePlan,
              icon: Icon(
                _savedPlanId != null && !_hasUnsavedChanges
                    ? Icons.check_rounded
                    : Icons.bookmark_add_rounded,
              ),
              label: Text(
                _isSaving
                    ? (isArabic ? 'جارٍ الحفظ…' : 'Saving…')
                    : _savedPlanId != null && !_hasUnsavedChanges
                    ? (isArabic ? 'تم الحفظ — خططي' : 'Saved — My Plans')
                    : _savedPlanId != null
                    ? (isArabic ? 'احفظ التعديلات' : 'Save Changes')
                    : (isArabic ? 'احفظ الخطة' : 'Save Plan'),
              ),
              style: FilledButton.styleFrom(
                backgroundColor: AppColors.desertGold,
                foregroundColor: Colors.white,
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
      chatHistory: _chatMessages
          .map(
            (message) =>
                '${message.fromUser ? 'Traveler' : 'Planner'}: ${message.text}',
          )
          .toList(growable: false),
    );
    try {
      await SavedPlansStore.instance.save(record);
      if (!mounted) return;
      setState(() {
        _savedPlanId = id;
        _hasUnsavedChanges = false;
      });
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text(
            _isArabic
                ? 'تم حفظ الخطة على هذا الجهاز. ستجدها في «خططي».'
                : 'Plan saved on this device. Find it in My Plans.',
          ),
          action: SnackBarAction(
            label: _isArabic ? 'افتح' : 'Open',
            onPressed: () => context.push('/my-plans'),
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
                : 'Could not save plan: $error',
          ),
        ),
      );
    } finally {
      if (mounted) setState(() => _isSaving = false);
    }
  }

  String _paceLabel(bool ar) => switch (_pace) {
    _TripPace.relaxed => ar ? 'هادئة' : 'Relaxed',
    _TripPace.active => ar ? 'مكثفة' : 'Active',
    _ => ar ? 'متوازنة' : 'Balanced',
  };

  String _discoveryLabel(bool ar) => switch (_discovery) {
    _Discovery.famous => ar ? 'معالم مشهورة' : 'Famous attractions',
    _Discovery.local => ar ? 'جواهر محلية' : 'Local gems',
    _ => ar ? 'مزيج' : 'A mix of places',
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
    if (_interests.isEmpty) return ar ? 'متنوعة' : 'A broad mix';
    return _interests
        .map((value) => ar ? labels[value]!.$2 : labels[value]!.$1)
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
                    color: selected ? Colors.white : AppColors.warmBrown,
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
                          isArabic ? 'ملخص رحلتك' : 'YOUR JOURNEY BLUEPRINT',
                          maxLines: 1,
                          overflow: TextOverflow.ellipsis,
                          style: const TextStyle(
                            color: AppColors.ivoryWhite,
                            fontSize: 10,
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
                              isArabic ? 'جاهزة' : 'READY',
                              style: const TextStyle(
                                color: AppColors.ivoryWhite,
                                fontSize: 9,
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
                    isArabic ? 'رحلتك إلى' : 'YOUR JORDAN JOURNEY',
                    style: const TextStyle(
                      color: AppColors.desertGold,
                      fontSize: 10,
                      fontWeight: FontWeight.w800,
                      letterSpacing: 1.15,
                    ),
                  ),
                  const SizedBox(height: 4),
                  Text(
                    plan.destination,
                    maxLines: 1,
                    overflow: TextOverflow.ellipsis,
                    style: const TextStyle(
                      color: AppColors.ivoryWhite,
                      fontSize: 29,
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
                            label: isArabic ? 'نقطة البداية' : 'STARTING FROM',
                            value: plan.startLocation,
                          ),
                        ),
                        Padding(
                          padding: const EdgeInsets.symmetric(horizontal: 10),
                          child: Icon(
                            isArabic
                                ? Icons.arrow_back_rounded
                                : Icons.arrow_forward_rounded,
                            color: AppColors.desertGold,
                            size: 19,
                          ),
                        ),
                        Expanded(
                          child: _RouteEndpoint(
                            label: isArabic ? 'الوجهة' : 'DESTINATION',
                            value: plan.destination,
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
                          label: isArabic ? 'المدة' : 'DURATION',
                          value:
                              '${plan.daysCount} ${isArabic ? 'أيام' : 'days'}',
                        ),
                      ),
                      Container(
                        width: 1,
                        height: 34,
                        color: const Color(0x30FFFFFF),
                      ),
                      Expanded(
                        child: _SummaryMetric(
                          label: isArabic ? 'المسافرون' : 'TRAVELERS',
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
                          label: isArabic ? 'الميزانية' : 'BUDGET',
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
          fontSize: 8,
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
            fontSize: 8,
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
              fontSize: 10,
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
                    : 'No places fit this budget',
                style: theme.textTheme.titleMedium,
              ),
              const SizedBox(height: 6),
              Text(
                isArabic
                    ? 'لم أجد أماكن ذات أسعار موثقة ضمن المبلغ المتاح بعد المخصصات. وسّع المنطقة أو الاهتمامات، أو ارفع الميزانية.'
                    : 'No places with verified prices fit the remaining activity budget. Widen the area or interests, or increase the budget.',
              ),
              const SizedBox(height: 6),
              Text(plan.statusMessage, style: theme.textTheme.bodySmall),
              if (plan.alternatives.isNotEmpty) ...[
                const SizedBox(height: 10),
                Text(
                  isArabic
                      ? 'أماكن بديلة لها سعر منشور في مناطق أخرى:'
                      : 'Priced alternatives in other areas:',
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
                        : 'Broaden search to all Jordan',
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
                        : 'Try suggested budget: ${money(plan.suggestedBudget)}',
                  ),
                ),
              ],
            ],
          ),
        ),
      );
    }

    final withinBudget = modeledHigh <= plan.budget;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Padding(
          padding: const EdgeInsets.fromLTRB(2, 2, 2, 10),
          child: Row(
            children: [
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      isArabic ? 'ملخص الميزانية' : 'BUDGET SNAPSHOT',
                      style: theme.textTheme.labelSmall?.copyWith(
                        color: theme.colorScheme.onSurfaceVariant,
                        fontWeight: FontWeight.w800,
                        letterSpacing: 1.1,
                      ),
                    ),
                    const SizedBox(height: 3),
                    Text(
                      isArabic ? 'التكاليف المعروفة' : 'Estimated trip costs',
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
                          : 'Known costs fit')
                      : (isArabic ? 'راجع الميزانية' : 'Review budget'),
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
                      color: AppColors.forest.withValues(alpha: .09),
                      borderRadius: BorderRadius.circular(14),
                    ),
                    child: const Icon(
                      Icons.account_balance_wallet_outlined,
                      color: AppColors.forest,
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
                              : 'Estimated known costs',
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
                    isArabic ? 'ميزانيتك' : 'Your budget',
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
                    ? 'أسعار الأنشطة المعروفة: ${money(plan.estimatedLow)}–${money(plan.estimatedHigh)}'
                    : 'Activity prices: ${money(plan.estimatedLow)}–${money(plan.estimatedHigh)}',
                style: theme.textTheme.bodySmall?.copyWith(
                  fontWeight: FontWeight.w600,
                ),
              ),
              if (plan.otherCostsAllowance > 0) ...[
                const SizedBox(height: 4),
                Text(
                  isArabic
                      ? 'مخصص النقل والإقامة الذي أدخلته: ${money(plan.otherCostsAllowance)}.'
                      : 'Your transport and lodging allowance: ${money(plan.otherCostsAllowance)}.',
                  style: theme.textTheme.bodySmall,
                ),
              ],
              if (includesAmmanMeals) ...[
                const SizedBox(height: 4),
                Text(
                  isArabic
                      ? 'تقدير وجبات عمّان: ${money(mealLow)}–${money(mealHigh)}.'
                      : 'Estimated Amman meals: ${money(mealLow)}–${money(mealHigh)}.',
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
                            : 'Lodging and transport outside Amman are not priced automatically. Confirm these costs before treating the trip as within budget.',
                        style: theme.textTheme.bodySmall,
                      ),
                    ),
                  ],
                ),
              ),
            ],
          ),
        ),
        const SizedBox(height: 22),
        Row(
          children: [
            Expanded(
              child: Text(
                isArabic ? 'برنامج الأيام' : 'DAY-BY-DAY ITINERARY',
                style: theme.textTheme.labelLarge?.copyWith(
                  color: AppColors.warmBrown,
                  fontWeight: FontWeight.w800,
                  letterSpacing: 1.0,
                ),
              ),
            ),
            Text(
              '${plan.days.length} ${isArabic ? 'أيام' : 'DAYS'}',
              style: theme.textTheme.labelMedium?.copyWith(
                color: AppColors.forest,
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
            money: money,
            travelers: plan.travelers,
            reasons: plan.placeReasons,
            visitorClass: plan.visitorClass,
            travelDate: plan.travelDate,
            startLocation: plan.startLocation,
          ),
        ),
        Container(
          padding: const EdgeInsets.all(14),
          decoration: BoxDecoration(
            color: theme.colorScheme.surfaceContainerHighest.withValues(
              alpha: .55,
            ),
            borderRadius: BorderRadius.circular(18),
            border: Border.all(
              color: theme.colorScheme.outlineVariant.withValues(alpha: .45),
            ),
          ),
          child: Row(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Icon(
                Icons.route_outlined,
                color: theme.colorScheme.onSurfaceVariant,
                size: 17,
              ),
              const SizedBox(width: 8),
              Expanded(
                child: Text(
                  isArabic
                      ? 'الترتيب حسب المحافظة تقريبي ولا يضمن أقصر مسار. لا تتوفر أزمنة تنقل مباشرة لمعظم المواقع. تحقّق من ساعات العمل والإغلاقات وإمكانية الوصول الموسمية قبل الزيارة.'
                      : 'Governorate grouping is approximate and does not guarantee the shortest route. Live travel times are unavailable for most places. Confirm opening hours, closures, and seasonal access before visiting.',
                  style: theme.textTheme.bodySmall,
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
    required this.money,
    required this.travelers,
    required this.reasons,
    required this.visitorClass,
    required this.travelDate,
    required this.startLocation,
  });
  final int index;
  final _PlannerDay day;
  final bool isArabic;
  final String Function(double) money;
  final int travelers;
  final Map<String, String> reasons;
  final VisitorRateClass visitorClass;
  final String travelDate;
  final String startLocation;

  @override
  Widget build(BuildContext context) {
    final date = DateTime.tryParse(travelDate);
    final theme = Theme.of(context);
    return Card(
      margin: const EdgeInsets.only(bottom: 13),
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(22),
        side: BorderSide(
          color: theme.colorScheme.outlineVariant.withValues(alpha: .5),
        ),
      ),
      child: Padding(
        padding: const EdgeInsets.fromLTRB(16, 16, 16, 12),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                Container(
                  width: 48,
                  height: 48,
                  decoration: BoxDecoration(
                    color: theme.colorScheme.primary.withValues(alpha: .11),
                    borderRadius: BorderRadius.circular(16),
                  ),
                  child: Column(
                    mainAxisAlignment: MainAxisAlignment.center,
                    children: [
                      Text(
                        isArabic ? 'يوم' : 'DAY',
                        style: TextStyle(
                          color: theme.colorScheme.primary,
                          fontSize: 8,
                          fontWeight: FontWeight.w800,
                          letterSpacing: .5,
                        ),
                      ),
                      Text(
                        index.toString().padLeft(2, '0'),
                        style: TextStyle(
                          color: theme.colorScheme.primary,
                          fontSize: 17,
                          height: 1.15,
                          fontWeight: FontWeight.w900,
                        ),
                      ),
                    ],
                  ),
                ),
                const SizedBox(width: 12),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        isArabic ? 'المحافظة' : 'REGION',
                        style: theme.textTheme.labelSmall?.copyWith(
                          color: theme.colorScheme.onSurfaceVariant,
                          fontWeight: FontWeight.w700,
                          letterSpacing: .8,
                        ),
                      ),
                      const SizedBox(height: 3),
                      Text(
                        day.region,
                        maxLines: 1,
                        overflow: TextOverflow.ellipsis,
                        style: theme.textTheme.titleMedium?.copyWith(
                          fontWeight: FontWeight.w800,
                        ),
                      ),
                    ],
                  ),
                ),
                Container(
                  padding: const EdgeInsets.symmetric(
                    horizontal: 9,
                    vertical: 7,
                  ),
                  decoration: BoxDecoration(
                    color: theme.colorScheme.surfaceContainerHighest.withValues(
                      alpha: .6,
                    ),
                    borderRadius: BorderRadius.circular(99),
                  ),
                  child: Row(
                    mainAxisSize: MainAxisSize.min,
                    children: [
                      Icon(
                        Icons.place_outlined,
                        color: theme.colorScheme.primary,
                        size: 14,
                      ),
                      const SizedBox(width: 4),
                      Text(
                        '${day.places.length} ${isArabic ? 'محطات' : 'stops'}',
                        style: theme.textTheme.labelSmall?.copyWith(
                          fontWeight: FontWeight.w700,
                        ),
                      ),
                    ],
                  ),
                ),
              ],
            ),
            const Divider(height: 22),
            ...day.places.map((place) {
              final price = JordanPriceCatalog.forPlace(place);
              final low = price.forVisitor(visitorClass) ?? price.low;
              final high = price.high ?? low;
              final visitInfo = JordanVisitInfoCatalog.forPlace(
                place.id,
                visitDate: date,
              );
              return ExpansionTile(
                tilePadding: EdgeInsets.zero,
                leading: const Icon(Icons.place, color: AppColors.emerald),
                title: Text(isArabic ? place.nameAr : place.name),
                subtitle: Text(
                  low == null || high == null
                      ? (isArabic ? 'السعر غير متحقق' : 'Price not verified')
                      : '${money(low * travelers)}–${money(high * travelers)} · ${price.confidence == PriceConfidence.officialFixed ? (isArabic ? 'سعر رسمي منشور' : 'Published official price') : (isArabic ? 'تقدير سوق منشور' : 'Published market estimate')}',
                ),
                childrenPadding: const EdgeInsetsDirectional.only(
                  start: 40,
                  end: 8,
                  bottom: 12,
                ),
                children: [
                  Align(
                    alignment: AlignmentDirectional.centerStart,
                    child: Text(
                      reasons[place.id] ??
                          (isArabic
                              ? 'اختيرت من بيانات الأماكن المتاحة.'
                              : 'Selected from the available place catalog.'),
                    ),
                  ),
                  const SizedBox(height: 6),
                  Align(
                    alignment: AlignmentDirectional.centerStart,
                    child: Text(
                      '${price.label} · ${price.unit} · ${price.checkedAt}',
                    ),
                  ),
                  const SizedBox(height: 4),
                  Align(
                    alignment: AlignmentDirectional.centerStart,
                    child: Text(
                      price.conditions,
                      style: Theme.of(context).textTheme.bodySmall,
                    ),
                  ),
                  if (price.sourceUrl.isNotEmpty)
                    Align(
                      alignment: AlignmentDirectional.centerStart,
                      child: TextButton.icon(
                        onPressed:
                            () => launchUrl(
                              Uri.parse(price.sourceUrl),
                              mode: LaunchMode.externalApplication,
                            ),
                        icon: const Icon(Icons.open_in_new_rounded, size: 16),
                        label: Text(
                          isArabic
                              ? 'المصدر: ${price.sourceName}'
                              : 'Source: ${price.sourceName}',
                        ),
                      ),
                    ),
                  if (visitInfo != null) ...[
                    Align(
                      alignment: AlignmentDirectional.centerStart,
                      child: Text(
                        '${isArabic ? 'ساعات الزيارة المنشورة' : 'Published visiting hours'} (${visitInfo.season}): ${visitInfo.hours}',
                      ),
                    ),
                    Align(
                      alignment: AlignmentDirectional.centerStart,
                      child: Text(
                        '${visitInfo.conditions} · ${visitInfo.checkedAt}',
                        style: Theme.of(context).textTheme.bodySmall,
                      ),
                    ),
                    TextButton.icon(
                      onPressed:
                          () => launchUrl(
                            Uri.parse(visitInfo.sourceUrl),
                            mode: LaunchMode.externalApplication,
                          ),
                      icon: const Icon(Icons.open_in_new_rounded, size: 16),
                      label: Text(
                        isArabic ? 'مصدر ساعات العمل' : 'Opening-hours source',
                      ),
                    ),
                  ] else
                    Align(
                      alignment: AlignmentDirectional.centerStart,
                      child: Text(
                        isArabic
                            ? 'ساعات العمل والإغلاقات وإمكانية الوصول الموسمية: غير متحققة.'
                            : 'Opening hours, closures, and seasonal accessibility: not verified.',
                        style: Theme.of(context).textTheme.bodySmall,
                      ),
                    ),
                  Align(
                    alignment: AlignmentDirectional.centerStart,
                    child: Text(
                      isArabic
                          ? 'زمن الطريق من $startLocation غير متحقق.'
                          : 'Route time from $startLocation is not verified.',
                      style: Theme.of(context).textTheme.bodySmall,
                    ),
                  ),
                ],
              );
            }),
            if (day.places.length > 1)
              Align(
                alignment: AlignmentDirectional.centerStart,
                child: TextButton.icon(
                  onPressed: () async {
                    final uri = PlaceMapLinks.dayRoute(day.places);
                    await launchUrl(uri, mode: LaunchMode.externalApplication);
                  },
                  icon: const Icon(Icons.directions_rounded, size: 18),
                  label: Text(
                    isArabic
                        ? 'افتح مسار التوقفات في خرائط Google'
                        : 'Open stop route in Google Maps',
                  ),
                ),
              ),
            const SizedBox(height: 8),
            Container(
              padding: const EdgeInsets.all(10),
              decoration: BoxDecoration(
                color: AppColors.sandBeige.withValues(alpha: .25),
                borderRadius: BorderRadius.circular(12),
              ),
              child: Text(
                isArabic
                    ? 'إيقاع مقترح: زيارات صباحية · استراحة/وجبة منتصف اليوم · زيارات بعد الظهر. المواعيد الفعلية غير متحققة.'
                    : 'Suggested rhythm: morning visits · midday meal/rest break · afternoon visits. Exact opening and travel times are not verified.',
              ),
            ),
            Text(
              isArabic
                  ? 'اقتراح اليوم يجمع ${day.places.length} توقفات في المحافظة نفسها. افتح المسار للتحقق من وقت الطريق والمسافة مباشرة.'
                  : 'Stops are grouped within the same governorate. Open the route to check live road distance and travel time.',
              style: Theme.of(context).textTheme.bodySmall,
            ),
          ],
        ),
      ),
    );
  }
}
