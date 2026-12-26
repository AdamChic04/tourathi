import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';

import '../../core/providers/app_provider.dart';
import '../../core/widgets/heritage_design.dart';
import 'ruins_ar_screen.dart';

/// The app's AR page: every ruined site that can be rebuilt in AR.
class ArHubScreen extends StatelessWidget {
  const ArHubScreen({super.key});

  @override
  Widget build(BuildContext context) {
    final ar = context.watch<AppProvider>().isArabic;
    String t(String en, String a) => ar ? a : en;
    return Scaffold(
      backgroundColor: Heritage.deep,
      appBar: AppBar(
        backgroundColor: Heritage.deep,
        foregroundColor: Heritage.cream,
        title: Text(t('Rebuild in AR', 'أعد البناء بالواقع المعزز')),
      ),
      body: HeritageBackdrop(
        child: ListView(
          padding: const EdgeInsets.fromLTRB(18, 8, 18, 32),
          children: [
            Text(t('AUGMENTED REALITY', 'الواقع المعزز'), style: Heritage.label),
            const SizedBox(height: 6),
            Text(
              t('See ruined sites as they once stood', 'شاهد المواقع الأثرية كما كانت'),
              style: Heritage.heading(ar, 28),
            ),
            const SizedBox(height: 8),
            Text(
              t('Point your phone at the ruins to rebuild them at full size, or place a scale model on any table.',
                  'وجّه هاتفك نحو الآثار لتعيد بناءها بحجمها الكامل، أو ضع نموذجًا مصغرًا على أي طاولة.'),
              style: Heritage.body,
            ),
            const SizedBox(height: 16),
            Row(children: [
              Expanded(
                child: _HowItWorks(
                  icon: Icons.place_rounded,
                  title: t('At the site', 'في الموقع'),
                  body: t('Line it up on the real ruins', 'طابقه مع الآثار الحقيقية'),
                ),
              ),
              const SizedBox(width: 10),
              Expanded(
                child: _HowItWorks(
                  icon: Icons.table_restaurant_rounded,
                  title: t('Anywhere', 'في أي مكان'),
                  body: t('A scale model to walk around', 'نموذج مصغر تتجول حوله'),
                ),
              ),
            ]),
            const SizedBox(height: 22),
            Text(t('SITES', 'المواقع'), style: Heritage.label),
            const SizedBox(height: 10),
            for (final site in RuinsArSite.all) ...[
              HeritagePhotoCard(
                key: ValueKey('ar-hub-site-${site.id}'),
                photo: site.rebuiltRender,
                height: 240,
                arabic: ar,
                eyebrow: ar ? site.placeAr : site.place,
                title: ar ? site.nameAr : site.name,
                subtitle: t('Rebuilt from published measurements and site photos',
                    'محاكاة من قياسات منشورة وصور للموقع'),
                cta: t('Open', 'افتح'),
                icon: Icons.view_in_ar_rounded,
                onTap: () => context.push(site.route),
              ),
              const SizedBox(height: 12),
            ],
            const SizedBox(height: 6),
            Row(children: [
              const Icon(Icons.more_horiz_rounded, color: Heritage.gold),
              const SizedBox(width: 8),
              Expanded(
                child: Text(
                  t('More sites will be added.', 'ستُضاف مواقع أخرى.'),
                  style: Heritage.body,
                ),
              ),
            ]),
          ],
        ),
      ),
    );
  }
}

class _HowItWorks extends StatelessWidget {
  const _HowItWorks({required this.icon, required this.title, required this.body});
  final IconData icon;
  final String title, body;

  @override
  Widget build(BuildContext context) => Container(
        padding: const EdgeInsets.all(12),
        decoration: Heritage.panelDecoration(radius: 18),
        child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
          Icon(icon, color: Heritage.gold, size: 22),
          const SizedBox(height: 6),
          Text(title, style: const TextStyle(color: Heritage.cream, fontWeight: FontWeight.w700)),
          const SizedBox(height: 2),
          Text(body, style: Heritage.body),
        ]),
      );
}
