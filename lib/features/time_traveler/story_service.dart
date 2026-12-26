import 'dart:convert';

import 'package:http/http.dart' as http;

class GeneratedStory {
  const GeneratedStory(this.title, this.paragraphs);
  final String title;
  final List<String> paragraphs;
  String get narration => paragraphs.join(' ');
}

/// The Worker accepts catalog IDs only and supplies the historical notes.
class StoryService {
  StoryService({
    http.Client? client,
    this.plannerUrl = const String.fromEnvironment('AI_PLANNER_API_URL'),
  }) : _client = client ?? http.Client();
  final http.Client _client;
  final String plannerUrl;

  bool get configured {
    final uri = Uri.tryParse(plannerUrl.trim());
    return uri != null &&
        uri.scheme == 'https' &&
        uri.host.isNotEmpty &&
        uri.userInfo.isEmpty &&
        !uri.hasQuery &&
        !uri.hasFragment;
  }

  Future<GeneratedStory> generate(String siteId, bool arabic) async {
    if (!configured) throw StateError('Story service is not configured');
    final base = Uri.parse(plannerUrl.trim());
    final url = Uri(
      scheme: base.scheme,
      host: base.host,
      port: base.hasPort ? base.port : null,
      path: '/api/story',
    );
    final response = await _client
        .post(
          url,
          headers: {'Content-Type': 'application/json'},
          body: jsonEncode({
            'siteId': siteId,
            'language': arabic ? 'ar' : 'en',
          }),
        )
        .timeout(const Duration(seconds: 60));
    if (response.statusCode != 200 || response.bodyBytes.length > 32768) {
      throw StateError('Story service unavailable');
    }
    final data = jsonDecode(utf8.decode(response.bodyBytes));
    if (data is! Map ||
        data['title'] is! String ||
        data['paragraphs'] is! List) {
      throw const FormatException('Invalid story');
    }
    final title = (data['title'] as String).trim();
    final paragraphs = data['paragraphs'] as List;
    if (title.isEmpty ||
        title.length > 120 ||
        paragraphs.isEmpty ||
        paragraphs.length > 7 ||
        paragraphs.any(
          (p) => p is! String || p.trim().isEmpty || p.length > 1800,
        )) {
      throw const FormatException('Invalid story');
    }
    return GeneratedStory(
      title,
      List<String>.unmodifiable(paragraphs.cast<String>()),
    );
  }

  void close() => _client.close();
}
