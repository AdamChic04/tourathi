import 'dart:convert';

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:url_launcher/url_launcher.dart';

import '../../core/i18n/translate.dart';

class CreativeWorkshopDirectory extends StatefulWidget {
  const CreativeWorkshopDirectory({
    super.key,
    required this.arabic,
    this.venueLoader,
  });

  final bool arabic;
  final Future<List<Map<String, dynamic>>> Function()? venueLoader;

  @override
  State<CreativeWorkshopDirectory> createState() =>
      _CreativeWorkshopDirectoryState();
}

class _CreativeWorkshopDirectoryState extends State<CreativeWorkshopDirectory> {
  late Future<List<Map<String, dynamic>>> venues =
      widget.venueLoader?.call() ?? loadVenues();

  Future<List<Map<String, dynamic>>> loadVenues() async {
    final data = await rootBundle.loadString(
      'assets/data/creative_workshops_abdali.json',
    );
    return (jsonDecode(data) as List<dynamic>).cast<Map<String, dynamic>>();
  }

  String t(String en, String ar) => widget.arabic ? ar : tr(en);

  Future<void> openLink(String value) async {
    var opened = false;
    try {
      opened = await launchUrl(
        Uri.parse(value),
        mode: LaunchMode.externalApplication,
      );
    } catch (_) {
      // Show a useful message if no application can handle the link.
    }
    if (!opened && mounted) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text(t('Could not open this link.', 'تعذر فتح الرابط.')),
        ),
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: Text(t('Creative workshops', 'ورش إبداعية'))),
      body: FutureBuilder<List<Map<String, dynamic>>>(
        future: venues,
        builder: (context, snapshot) {
          if (snapshot.connectionState != ConnectionState.done) {
            return const Center(child: CircularProgressIndicator());
          }
          if (snapshot.hasError) {
            return Center(
              child: TextButton(
                onPressed:
                    () => setState(() {
                      venues = loadVenues();
                    }),
                child: Text(t('Retry', 'إعادة المحاولة')),
              ),
            );
          }
          return ListView(
            padding: const EdgeInsets.all(16),
            children: [
              Text(
                t('Abdali · Amman', 'العبدلي · عمّان'),
                style: Theme.of(context).textTheme.headlineSmall,
              ),
              const SizedBox(height: 8),
              Text(
                t(
                  'Contact each venue to confirm sessions and availability.',
                  'تواصل مع كل مكان للتأكد من الجلسات والتوفر.',
                ),
              ),
              const SizedBox(height: 16),
              for (final venue in snapshot.data!)
                Card(
                  child: Padding(
                    padding: const EdgeInsets.all(16),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          venue[widget.arabic ? 'name_ar' : 'name'] as String,
                          style: Theme.of(context).textTheme.titleLarge,
                        ),
                        const SizedBox(height: 6),
                        Text(
                          venue[widget.arabic ? 'address_ar' : 'address']
                              as String,
                        ),
                        const SizedBox(height: 8),
                        Text(
                          venue[widget.arabic
                                  ? 'description_ar'
                                  : 'description']
                              as String,
                        ),
                        const SizedBox(height: 12),
                        Wrap(
                          spacing: 8,
                          children: [
                            FilledButton.icon(
                              onPressed:
                                  () => openLink(venue['maps_url'] as String),
                              icon: const Icon(Icons.map_outlined),
                              label: Text(t('Google Maps', 'خرائط Google')),
                            ),
                            TextButton.icon(
                              onPressed:
                                  () => openLink('tel:${venue['phone']}'),
                              icon: const Icon(Icons.call_outlined),
                              label: Text(t('Call', 'اتصال')),
                            ),
                          ],
                        ),
                      ],
                    ),
                  ),
                ),
            ],
          );
        },
      ),
    );
  }
}
