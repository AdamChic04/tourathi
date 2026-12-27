import 'models.dart';

/// Published contact details of a place. Nothing here is guessed.
class PlaceContact {
  const PlaceContact._({
    this.phone,
    this.whatsAppConfirmed = false,
    this.email,
    this.website,
    this.sourceUrl,
    this.checkedOn,
  });

  static PlaceContact? of(Place place) =>
      fromRecord(place.sourceData['contact']);

  static PlaceContact? fromRecord(Object? row) {
    if (row is! Map) return null;
    String? text(String key) {
      final value = row[key];
      return value is String && value.trim().isNotEmpty ? value.trim() : null;
    }

    final contact = PlaceContact._(
      phone: text('phone'),
      whatsAppConfirmed: row['whatsapp'] == true,
      email: text('email'),
      website: text('website'),
      sourceUrl: text('source_url'),
      checkedOn: text('checked_on'),
    );
    return contact.phone == null &&
            contact.email == null &&
            contact.website == null
        ? null
        : contact;
  }

  final String? phone;

  /// True when the source itself offers WhatsApp on this number.
  final bool whatsAppConfirmed;
  final String? email;
  final String? website;
  final String? sourceUrl;
  final String? checkedOn;

  String get _digits => (phone ?? '').replaceAll(RegExp(r'\D'), '');

  /// Jordanian mobile numbers are +962 7x xxx xxxx. Landlines have no WhatsApp.
  bool get isMobile => RegExp(r'^9627\d{8}$').hasMatch(_digits);

  Uri? get callUri =>
      phone == null ? null : Uri(scheme: 'tel', path: '+$_digits');
  Uri? get emailUri =>
      email == null ? null : Uri(scheme: 'mailto', path: email);
  Uri? get websiteUri => website == null ? null : Uri.tryParse(website!);

  Uri? whatsAppUri(String message) =>
      isMobile || whatsAppConfirmed
          ? Uri.https('wa.me', '/$_digits', {'text': message})
          : null;
}
