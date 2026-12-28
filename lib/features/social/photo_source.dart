import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';
import 'package:image_picker/image_picker.dart';

import '../../core/words.dart';
import 'social_repository.dart';
import 'social_widgets.dart';

/// Camera or gallery, then the photo. Null when the person changes their mind;
/// a problem is explained on the screen.
Future<PickedPhoto?> choosePhoto(
  BuildContext context, {
  double maxSide = 1600,
}) async {
  var source = ImageSource.gallery;
  final phone =
      !kIsWeb &&
      (defaultTargetPlatform == TargetPlatform.iOS ||
          defaultTargetPlatform == TargetPlatform.android);
  if (phone) {
    final choice = await showModalBottomSheet<ImageSource>(
      context: context,
      showDragHandle: true,
      useSafeArea: true,
      builder:
          (s) => Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              ListTile(
                leading: const Icon(Icons.photo_library_outlined),
                title: Text(
                  context.say('Choose from photos', 'اختيار من الصور'),
                ),
                onTap: () => Navigator.pop(s, ImageSource.gallery),
              ),
              ListTile(
                leading: const Icon(Icons.photo_camera_outlined),
                title: Text(context.say('Take a photo', 'التقاط صورة')),
                onTap: () => Navigator.pop(s, ImageSource.camera),
              ),
              const SizedBox(height: 12),
            ],
          ),
    );
    if (choice == null) return null;
    source = choice;
  }
  try {
    return await SocialRepository.pick(source, maxSide: maxSide);
  } on FormatException catch (e) {
    if (context.mounted) socialFailure(context, e);
  } catch (_) {
    if (context.mounted) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text(
            context.say(
              'Could not open the camera or photos. Check the permission in your phone settings.',
              'تعذر فتح الكاميرا أو الصور. تحقق من الإذن في إعدادات الهاتف.',
            ),
          ),
        ),
      );
    }
  }
  return null;
}
