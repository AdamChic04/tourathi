import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import '../../core/i18n/translate.dart';
import '../../core/providers/app_provider.dart';
import '../../core/widgets/app_back_leading.dart';
import '../../core/widgets/heritage_design.dart';
import '../food/restaurants_tab.dart' show openLink;
import 'place_tips.dart';

class FairPrice {
  const FairPrice(
    this.en,
    this.ar,
    this.price,
    this.noteEn,
    this.noteAr,
    this.source,
  );
  final String en, ar, price, noteEn, noteAr, source;
}

/// Usual prices from published guides, each with its source. They are ranges for
/// orientation, not official tariffs.
class FairPrices {
  FairPrices._();
  static const checkedOn = '2026-12-28';
  static const groups = <(String, String, IconData, List<FairPrice>)>[
    (
      'Getting around',
      'التنقل',
      Icons.local_taxi_outlined,
      [
        FairPrice(
          'Airport to central Amman, taxi',
          'من المطار إلى وسط عمّان، تكسي',
          '22–30 JOD',
          'Fixed by zone. Ask for the price at the taxi desk before you get in. Older guides say less.',
          'السعر ثابت حسب المنطقة. اسأل عنه عند مكتب التكسي قبل الركوب. الأدلة القديمة تذكر أقل.',
          'https://www.airtraveler.club/intel/amman-airport-uber-careem-cost-less-than-taxis/',
        ),
        FairPrice(
          'Airport to central Amman, Careem or Uber',
          'من المطار إلى وسط عمّان، كريم أو أوبر',
          '22–28 JOD',
          'The app shows the price first.',
          'يعرض التطبيق السعر أولًا.',
          'https://www.airtraveler.club/intel/amman-airport-uber-careem-cost-less-than-taxis/',
        ),
        FairPrice(
          'Airport Express bus',
          'باص المطار السريع',
          '3.40 JOD',
          'To 7th Circle and the North Station, about every 30 minutes by day.',
          'إلى الدوار السابع ومحطة الشمال، كل ٣٠ دقيقة تقريبًا نهارًا.',
          'https://www.khankhediwehotelamman.com/blog/queen-alia-airport-to-amman/',
        ),
        FairPrice(
          'Yellow taxi in Amman',
          'التكسي الأصفر في عمّان',
          '0.30 + 0.45 / km',
          'Ask for the meter. It costs more late at night.',
          'اطلب تشغيل العداد. السعر أعلى في آخر الليل.',
          'https://traveltourshop.com/blog/getting-around-amman-transport-guide',
        ),
      ],
    ),
    (
      'Tips',
      'الإكراميات',
      Icons.volunteer_activism_outlined,
      [
        FairPrice(
          'Private driver, a day',
          'سائق خاص، لليوم',
          '5–10 JOD',
          'For the car, not for each person.',
          'للسيارة وليس لكل شخص.',
          'https://www.jordan-spirit.com/guides/tipping-jordan/',
        ),
        FairPrice(
          'Tour guide, half a day',
          'مرشد سياحي، نصف يوم',
          '5–10 JOD',
          'Per person in a small group.',
          'لكل شخص في مجموعة صغيرة.',
          'https://www.jordan-spirit.com/guides/tipping-jordan/',
        ),
        FairPrice(
          'Horse ride at the Petra entrance',
          'ركوب الخيل عند مدخل البتراء',
          '5 JOD',
          'The ride is in your ticket; only a tip is expected. Agree on it before you get on.',
          'الركوب مشمول بالتذكرة والمتوقع إكرامية فقط. اتفق عليها قبل الركوب.',
          'https://stepintojordan.com/currency-in-jordan-money/',
        ),
        FairPrice(
          'Restaurant',
          'المطعم',
          '10%',
          'Only when service is not already on the bill.',
          'فقط إذا لم تكن الخدمة على الفاتورة.',
          'https://www.jordan-spirit.com/guides/jordan-currency-money/',
        ),
      ],
    ),
    (
      'Water',
      'الماء',
      Icons.water_drop_outlined,
      [
        FairPrice(
          'Large bottle in a shop',
          'عبوة كبيرة من البقالة',
          '0.25–0.50 JOD',
          '1.5 litres. Drink bottled water.',
          '١٫٥ لتر. اشرب الماء المعبأ.',
          'https://www.jordan-spirit.com/guides/first-time-jordan/',
        ),
        FairPrice(
          'Bottle inside Petra',
          'عبوة داخل البتراء',
          '1–2 JOD',
          'Everything is carried in. Bring some with you.',
          'كل شيء يُنقل إلى الداخل. أحضر معك.',
          'https://travelcurrencyguide.com/guides/city/petra.html',
        ),
      ],
    ),
  ];
  static const cash = <Tip>[
    (
      Icons.payments_outlined,
      'Bring dinars in cash for taxis, small restaurants, markets, desert camp extras, home cooks and tips.',
      'احمل دنانير نقدًا للتكسي والمطاعم الصغيرة والأسواق وإضافات المخيمات والطهاة المحليين والإكراميات.',
    ),
    (
      Icons.block_rounded,
      'Inside Petra it is cash only, and there is no ATM. Take money out in Wadi Musa.',
      'داخل البتراء الدفع نقدًا فقط ولا يوجد صراف. اسحب المال من وادي موسى.',
    ),
    (
      Icons.atm_rounded,
      'Many ATMs add about 1.5–3 JOD for a foreign card. The screen must show the fee before you agree. Take more at once, and always choose to be charged in JOD.',
      'تضيف صرافات كثيرة نحو 1.5–3 دنانير على البطاقات الأجنبية. تظهر الرسوم على الشاشة قبل موافقتك. اسحب مبلغًا أكبر مرة واحدة واختر الدفع بالدينار دائمًا.',
    ),
  ];
}

class FairPricesScreen extends StatelessWidget {
  const FairPricesScreen({super.key});

  @override
  Widget build(BuildContext context) {
    final ar = context.watch<AppProvider>().isArabic;
    final tone = HeritageTone.of(context);
    return Scaffold(
      appBar: AppBar(
        leading: appBackLeading(context),
        title: Text(ar ? 'أسعار عادلة ونقد' : tr('Fair prices and cash')),
      ),
      body: Center(
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 640),
          child: ListView(
            padding: const EdgeInsets.fromLTRB(18, 8, 18, 34),
            children: [
              Text(
                ar
                    ? 'ما يدفعه المسافرون عادة، حتى تعرف متى يكون السعر مرتفعًا.'
                    : tr(
                      'What travelers usually pay, so you can tell when a price is high.',
                    ),
              ),
              for (final (en, arabic, icon, prices) in FairPrices.groups) ...[
                const SizedBox(height: 22),
                Row(
                  children: [
                    Icon(icon, color: tone.accent),
                    const SizedBox(width: 10),
                    Expanded(
                      child: Text(
                        ar ? arabic : tr(en),
                        style: tone.heading(ar, 21),
                      ),
                    ),
                  ],
                ),
                for (final p in prices)
                  ListTile(
                    contentPadding: EdgeInsets.zero,
                    title: Text(ar ? p.ar : tr(p.en)),
                    subtitle: Text(ar ? p.noteAr : tr(p.noteEn)),
                    trailing: Text(
                      p.price,
                      textDirection: TextDirection.ltr,
                      style: TextStyle(
                        fontWeight: FontWeight.w700,
                        fontSize: 14,
                        color: tone.accent,
                      ),
                    ),
                    onTap: () => openLink(context, Uri.parse(p.source)),
                  ),
              ],
              const SizedBox(height: 22),
              Text(
                ar ? 'النقد والصراف' : tr('Cash and ATMs'),
                style: tone.heading(ar, 21),
              ),
              for (final tip in FairPrices.cash) TipRow(tip, ar: ar),
              const SizedBox(height: 16),
              Text(
                ar
                    ? 'من أدلة سفر منشورة وليست تعرفة رسمية، روجعت في ${FairPrices.checkedOn}. اضغط على السعر لرؤية مصدره.'
                    : tr(
                      'From published travel guides, not an official tariff, checked {0}. Tap a price to see its source.',
                      [FairPrices.checkedOn],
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
