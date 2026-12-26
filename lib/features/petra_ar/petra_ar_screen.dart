import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:provider/provider.dart';
import 'package:url_launcher/url_launcher.dart';

import '../../core/providers/app_provider.dart';

class PetraArScreen extends StatefulWidget {
  const PetraArScreen({super.key});

  @override
  State<PetraArScreen> createState() => _PetraArScreenState();
}

class _PetraArScreenState extends State<PetraArScreen> {
  static const _channel = MethodChannel('tourathi/petra_ar');
  bool _opening = false;
  String? _error;
  bool get _supported =>
      !kIsWeb &&
      (defaultTargetPlatform == TargetPlatform.android ||
          defaultTargetPlatform == TargetPlatform.iOS);
  bool get _ios => !kIsWeb && defaultTargetPlatform == TargetPlatform.iOS;
  String t(String en, String ar) =>
      context.read<AppProvider>().isArabic ? ar : en;

  Future<void> _open() async {
    if (_opening) return;
    setState(() {
      _opening = true;
      _error = null;
    });
    try {
      await _channel.invokeMethod<bool>('open', {
        'arabic': context.read<AppProvider>().isArabic,
      });
    } on PlatformException {
      if (mounted) {
        setState(
          () =>
              _error = t(
                'Could not open the AR camera.',
                'تعذر فتح كاميرا الواقع المعزز.',
              ),
        );
      }
    } on MissingPluginException {
      if (mounted) {
        setState(
          () =>
              _error = t(
                'AR is unavailable in this build.',
                'الواقع المعزز غير متاح في هذا الإصدار.',
              ),
        );
      }
    } finally {
      if (mounted) setState(() => _opening = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    context.watch<AppProvider>();
    return Scaffold(
      appBar: AppBar(title: Text(t('Picture demo', 'عرض الصورة'))),
      body: Center(
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 680),
          child: ListView(
            padding: const EdgeInsets.all(20),
            children: [
              ClipRRect(
                borderRadius: BorderRadius.circular(28),
                child: Stack(
                  children: [
                    Image.asset(
                      'assets/images/time_traveler/petra-past.webp',
                      height: 300,
                      width: double.infinity,
                      fit: BoxFit.cover,
                    ),
                    Positioned.fill(
                      child: DecoratedBox(
                        decoration: BoxDecoration(
                          gradient: LinearGradient(
                            begin: Alignment.topCenter,
                            end: Alignment.bottomCenter,
                            colors: [
                              Colors.transparent,
                              Colors.black.withValues(alpha: .78),
                            ],
                          ),
                        ),
                      ),
                    ),
                    PositionedDirectional(
                      start: 22,
                      end: 22,
                      bottom: 22,
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(
                            t(
                              'AR LAB  ·  PETRA',
                              'مختبر الواقع المعزز · البتراء',
                            ),
                            style: const TextStyle(
                              color: Color(0xFFF2CF8C),
                              fontWeight: FontWeight.w800,
                              letterSpacing: 1.4,
                            ),
                          ),
                          const SizedBox(height: 6),
                          Text(
                            t('The Treasury', 'الخزنة'),
                            style: const TextStyle(
                              color: Colors.white,
                              fontSize: 32,
                              fontWeight: FontWeight.w800,
                            ),
                          ),
                        ],
                      ),
                    ),
                  ],
                ),
              ),
              const SizedBox(height: 22),
              Text(
                t('Petra camera prototype', 'نموذج كاميرا البتراء'),
                style: Theme.of(context).textTheme.headlineSmall?.copyWith(
                  fontWeight: FontWeight.w800,
                ),
              ),
              const SizedBox(height: 8),
              Text(
                t(
                  'Place an illustrative historical image in your live camera view. Move around it and adjust its opacity.',
                  'ضع صورة تاريخية توضيحية في عرض الكاميرا المباشر وتحرك حولها واضبط شفافيتها.',
                ),
              ),
              const SizedBox(height: 18),
              FilledButton.icon(
                onPressed: _supported && !_opening ? _open : null,
                icon: const Icon(Icons.view_in_ar_rounded),
                label: Text(t('Open AR camera', 'افتح كاميرا الواقع المعزز')),
              ),
              if (!_supported || _error != null) ...[
                const SizedBox(height: 8),
                Text(
                  _error ??
                      t(
                        'This prototype requires a supported Android or iOS device.',
                        'يتطلب هذا النموذج جهاز أندرويد أو آيفون مدعوماً.',
                      ),
                ),
              ],
              const SizedBox(height: 20),
              Text(
                t('How to test', 'طريقة الاختبار'),
                style: Theme.of(
                  context,
                ).textTheme.titleLarge?.copyWith(fontWeight: FontWeight.w700),
              ),
              const SizedBox(height: 8),
              Text(
                t(
                  '${_ios ? '1. Allow camera access when iOS asks.' : '1. Allow camera access and install Google Play Services for AR if prompted.'}\n'
                      '2. Move slowly while pointing at a well-lit, textured surface.\n'
                      '3. Tap the surface to place the preview. Use the slider or reset placement.',
                  '${_ios ? '١. اسمح بالوصول إلى الكاميرا عند الطلب.' : '١. اسمح بالكاميرا وثبّت خدمات Google للواقع المعزز عند الطلب.'}\n'
                      '٢. تحرك ببطء ووجه الكاميرا نحو سطح واضح ومضاء.\n'
                      '٣. اضغط على السطح لوضع المعاينة واضبط الشفافية أو أعد التحديد.',
                ),
              ),
              const SizedBox(height: 12),
              Text(
                t(
                  'This is a flat picture you can place on any surface. It is not aligned with the real Treasury. For reconstructions that line up with the monument, use Explore in AR at Petra.',
                  'هذه صورة مسطحة يمكنك وضعها على أي سطح، وليست مطابقة للخزنة الحقيقية. لرؤية إعادة بناء تتطابق مع المعلم، استخدم استكشف بالواقع المعزز في البتراء.',
                ),
                style: Theme.of(context).textTheme.bodySmall,
              ),
              const SizedBox(height: 16),
              if (_ios)
                Text(
                  t(
                    'On iPhone this experience uses Apple ARKit for local camera tracking.',
                    'على آيفون تستخدم هذه التجربة ARKit من Apple للتتبع المحلي بالكاميرا.',
                  ),
                  style: Theme.of(context).textTheme.bodySmall,
                )
              else ...[
                Text(
                  t(
                    'This experience uses Google Play Services for AR. Google provides the service and processes data under its privacy policy.',
                    'تستخدم هذه التجربة خدمات Google Play للواقع المعزز. تقدم Google الخدمة وتعالج البيانات وفق سياسة الخصوصية الخاصة بها.',
                  ),
                  style: Theme.of(context).textTheme.bodySmall,
                ),
                TextButton.icon(
                  onPressed: () async {
                    final opened = await launchUrl(
                      Uri.parse(
                        'https://support.google.com/ar?p=how-google-play-services-for-ar-handles-your-data',
                      ),
                      mode: LaunchMode.externalApplication,
                    );
                    if (!opened && context.mounted) {
                      ScaffoldMessenger.of(context).showSnackBar(
                        SnackBar(
                          content: Text(
                            t(
                              'Could not open privacy information.',
                              'تعذر فتح معلومات الخصوصية.',
                            ),
                          ),
                        ),
                      );
                    }
                  },
                  icon: const Icon(Icons.privacy_tip_outlined),
                  label: Text(
                    t(
                      'Google AR privacy information',
                      'معلومات خصوصية Google AR',
                    ),
                  ),
                ),
              ],
            ],
          ),
        ),
      ),
    );
  }
}
