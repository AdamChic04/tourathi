import 'package:flutter/material.dart';
import 'package:url_launcher/url_launcher.dart';

import '../../core/i18n/translate.dart';
import '../../data/models/models.dart';
import '../../data/models/place_contact.dart';

/// WhatsApp, call, email and website buttons for a place.
class PlaceContactActions extends StatelessWidget {
  const PlaceContactActions({
    super.key,
    required this.place,
    required this.contact,
    required this.ar,
  });
  final Place place;
  final PlaceContact contact;
  final bool ar;

  Future<void> _open(BuildContext context, Uri uri) async {
    final messenger = ScaffoldMessenger.of(context);
    var opened = false;
    try {
      opened = await launchUrl(uri, mode: LaunchMode.externalApplication);
    } catch (_) {}
    if (!opened) {
      messenger.showSnackBar(
        SnackBar(
          content: Text(
            contact.phone == null
                ? (ar ? 'تعذر فتح الرابط.' : tr('Could not open the link.'))
                : (ar
                    ? 'تعذر الفتح. الرقم: ${contact.phone}'
                    : tr('Could not open it. The number is {0}', [
                      contact.phone,
                    ])),
          ),
        ),
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    final small = Theme.of(context).textTheme.bodySmall;
    final whatsApp = contact.whatsAppUri(
      ar
          ? 'مرحبًا، وجدت ${place.nameAr} في تطبيق TouRathi. أود الحجز أو الزيارة بتاريخ: '
          : tr(
            'Hello, I found {0} on TouRathi. I would like to book or visit on: ',
            [place.name],
          ),
    );
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        if (contact.phone case final phone?)
          Padding(
            padding: const EdgeInsets.only(bottom: 10),
            child: SelectableText(
              phone,
              textDirection: TextDirection.ltr,
              style: const TextStyle(fontWeight: FontWeight.w700),
            ),
          ),
        Wrap(
          spacing: 8,
          runSpacing: 8,
          children: [
            if (whatsApp != null)
              FilledButton.icon(
                key: const Key('contact_whatsapp'),
                onPressed: () => _open(context, whatsApp),
                icon: const Icon(Icons.chat_outlined, size: 18),
                label: Text(ar ? 'واتساب' : tr('WhatsApp')),
              ),
            if (contact.callUri case final call?)
              OutlinedButton.icon(
                key: const Key('contact_call'),
                onPressed: () => _open(context, call),
                icon: const Icon(Icons.call_outlined, size: 18),
                label: Text(ar ? 'اتصال' : tr('Call')),
              ),
            if (contact.emailUri case final email?)
              OutlinedButton.icon(
                onPressed: () => _open(context, email),
                icon: const Icon(Icons.mail_outline_rounded, size: 18),
                label: Text(ar ? 'بريد' : tr('Email')),
              ),
            if (contact.websiteUri case final site?)
              OutlinedButton.icon(
                onPressed: () => _open(context, site),
                icon: const Icon(Icons.language_rounded, size: 18),
                label: Text(ar ? 'الموقع الإلكتروني' : tr('Website')),
              ),
          ],
        ),
        const SizedBox(height: 8),
        if (whatsApp != null && !contact.whatsAppConfirmed)
          Text(
            ar
                ? 'لم نتأكد من أن هذا الرقم يستخدم واتساب. إن لم يفتح، فاتصل.'
                : tr(
                  'We have not confirmed that this number uses WhatsApp. If it does not open, call instead.',
                ),
            style: small,
          ),
        if (contact.sourceUrl case final source?)
          TextButton(
            style: TextButton.styleFrom(padding: EdgeInsets.zero),
            onPressed: () => _open(context, Uri.parse(source)),
            child: Text(ar ? 'مصدر بيانات التواصل' : tr('Contact source')),
          ),
        if (contact.checkedOn case final date?)
          Text(
            ar ? 'تاريخ التحقق: $date' : tr('Checked: {0}', [date]),
            style: small,
          ),
      ],
    );
  }
}
