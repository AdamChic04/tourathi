import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import '../../core/providers/app_provider.dart';
import '../../core/widgets/app_back_leading.dart';
import '../../core/widgets/heritage_design.dart';

/// What the app stores and who sees it. Keep this in step with the app: it is a
/// promise to the people who use it, and the app stores check it.
class PrivacyPolicyScreen extends StatelessWidget {
  const PrivacyPolicyScreen({super.key});

  /// Where people can write about their data. Required before the app goes on a
  /// store; the section is left out while this is empty.
  static const contactEmail = String.fromEnvironment('PRIVACY_CONTACT_EMAIL');

  static const sections = <(String, String, String, String)>[
    (
      'Using the app without an account',
      'You can look at places, the map, restaurants, trips and prices without signing in. Saved places and trip plans then stay on your phone.',
      'استخدام التطبيق دون حساب',
      'يمكنك تصفح الأماكن والخريطة والمطاعم والرحلات والأسعار دون تسجيل الدخول. تبقى الأماكن والخطط المحفوظة عندها على هاتفك.',
    ),
    (
      'What we store when you have an account',
      'Your email address, name, username, picture and bio; your phone number if you give one; what you post, your stories, comments, likes and the people you follow; your messages; your journal; and your bookings, orders and listings. Your password is stored only in a scrambled form that we cannot read.',
      'ما نحفظه عند إنشاء حساب',
      'بريدك الإلكتروني واسمك واسم المستخدم وصورتك ونبذتك؛ ورقم هاتفك إن أدخلته؛ ومنشوراتك وقصصك وتعليقاتك وإعجاباتك ومن تتابعهم؛ ورسائلك؛ ومذكراتك؛ وحجوزاتك وطلباتك وعروضك. تُحفظ كلمة المرور بصيغة مشفرة لا يمكننا قراءتها.',
    ),
    (
      'Who can see it',
      'Everyone with an account can see your name, username, picture, bio, posts, comments, likes, the people you follow, and your stories for 24 hours. The author of a story sees who watched it. Private journal entries are seen only by you. Private messages are seen by the two people in the chat. Your phone number is seen by you and the TouRathi team. If you cook for guests and choose to show your number, signed-in guests see it too. When you book, the host or organizer sees the name and details you enter.',
      'من يمكنه رؤيته',
      'يرى كل من لديه حساب اسمك واسم المستخدم وصورتك ونبذتك ومنشوراتك وتعليقاتك وإعجاباتك ومن تتابعهم، وقصصك لمدة ٢٤ ساعة. ويرى صاحب القصة من شاهدها. المذكرات الخاصة لا يراها غيرك. الرسائل الخاصة يراها طرفا المحادثة. رقم هاتفك تراه أنت وفريق تراثي. وإن كنت تطبخ للضيوف واخترت إظهار رقمك فسيراه الضيوف المسجلون أيضًا. عند الحجز يرى المضيف أو المنظم الاسم والتفاصيل التي أدخلتها.',
    ),
    (
      'Your location',
      'The app asks for your location only when you use the map, “Near me now” or an offline trip. It is used on your phone and is not saved to your account. If you turn on alerts for rebuilt sites on Android, your phone also notices in the background when you are near one; that stays on the phone too. When you ask for a route, its start and stops are sent to a routing service to draw the road.',
      'موقعك',
      'يطلب التطبيق موقعك فقط عند استخدام الخريطة أو «قريب مني الآن» أو رحلة دون اتصال. يُستخدم الموقع على هاتفك ولا يُحفظ في حسابك. وإن فعّلت تنبيهات المواقع المعاد بناؤها على أندرويد فسيلاحظ هاتفك في الخلفية اقترابك من أحدها، ويبقى ذلك على الهاتف أيضًا. عند طلب مسار، تُرسل نقطة البداية والمحطات إلى خدمة مسارات لرسم الطريق.',
    ),
    (
      'Services we use',
      'Supabase stores accounts, content and photos. Esri provides map pictures. OSRM or Mapbox provides routes. If online AI trip planning is switched on, the trip choices you enter are sent to our AI service on Cloudflare. These services receive technical information such as your internet address. We do not sell your information and the app shows no advertising.',
      'الخدمات التي نستخدمها',
      'تحفظ Supabase الحسابات والمحتوى والصور. وتوفر Esri صور الخريطة. وتوفر OSRM أو Mapbox المسارات. وعند تفعيل التخطيط الذكي عبر الإنترنت تُرسل اختيارات رحلتك إلى خدمة الذكاء الاصطناعي لدينا على Cloudflare. تصل إلى هذه الخدمات معلومات تقنية مثل عنوان الإنترنت. لا نبيع معلوماتك ولا يعرض التطبيق إعلانات.',
    ),
    (
      'Reports and safety',
      'You can report posts, stories, comments, messages and people, and block anyone. The TouRathi team reviews reports and may remove content.',
      'البلاغات والأمان',
      'يمكنك الإبلاغ عن المنشورات والقصص والتعليقات والرسائل والأشخاص، وحظر أي شخص. يراجع فريق تراثي البلاغات وقد يزيل المحتوى.',
    ),
    (
      'Changing or deleting your information',
      'Change your details in Profile → Edit profile. Delete everything in Profile → Settings → Delete my account. This removes your account, photos, posts, messages and bookings from our database straight away. Copies in security backups disappear when those backups expire. A record of administrator decisions may stay, without your account.',
      'تعديل معلوماتك أو حذفها',
      'عدّل بياناتك من الملف الشخصي ← تعديل الملف. واحذف كل شيء من الملف الشخصي ← الإعدادات ← حذف حسابي. يزيل ذلك حسابك وصورك ومنشوراتك ورسائلك وحجوزاتك من قاعدة بياناتنا مباشرة. وتختفي النسخ الاحتياطية عند انتهاء مدتها. وقد يبقى سجل بقرارات الإدارة دون حسابك.',
    ),
    (
      'Children',
      'The community, chats and bookings are for people aged 13 and over. Children should use the app with a parent.',
      'الأطفال',
      'المجتمع والمحادثات والحجوزات لمن هم في سن ١٣ فأكثر. ينبغي أن يستخدم الأطفال التطبيق مع أحد الوالدين.',
    ),
  ];

  @override
  Widget build(BuildContext context) {
    final ar = context.watch<AppProvider>().isArabic;
    final tone = HeritageTone.of(context);
    return Scaffold(
      appBar: AppBar(
        leading: appBackLeading(context),
        title: Text(ar ? 'سياسة الخصوصية' : 'Privacy policy'),
      ),
      body: Center(
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 720),
          child: SelectionArea(
            child: ListView(
              padding: const EdgeInsets.fromLTRB(20, 8, 20, 36),
              children: [
                Text(
                  ar
                      ? 'آخر تحديث: 28 كانون الأول 2026'
                      : 'Last updated: 28 December 2026',
                  style: Theme.of(context).textTheme.bodySmall,
                ),
                for (final s in sections) ...[
                  const SizedBox(height: 20),
                  Text(ar ? s.$3 : s.$1, style: tone.heading(ar, 19)),
                  const SizedBox(height: 6),
                  Text(ar ? s.$4 : s.$2, style: const TextStyle(height: 1.5)),
                ],
                if (contactEmail.isNotEmpty) ...[
                  const SizedBox(height: 20),
                  Text(
                    ar ? 'تواصل معنا' : 'Contact us',
                    style: tone.heading(ar, 19),
                  ),
                  const SizedBox(height: 6),
                  const Text(contactEmail),
                ],
              ],
            ),
          ),
        ),
      ),
    );
  }
}
