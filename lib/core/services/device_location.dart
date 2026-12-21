import 'package:geolocator/geolocator.dart';
import 'package:latlong2/latlong.dart';

enum DeviceLocationError { servicesOff, permissionDenied, permissionBlocked }

/// Requests the platform permission only when the user explicitly locates.
/// The OS controls its permission prompt and accuracy setting.
class DeviceLocation {
  const DeviceLocation._();

  static Future<LatLng> locate() async {
    if (!await Geolocator.isLocationServiceEnabled()) {
      throw DeviceLocationError.servicesOff;
    }
    var permission = await Geolocator.checkPermission();
    if (permission == LocationPermission.denied) {
      permission = await Geolocator.requestPermission();
    }
    if (permission == LocationPermission.deniedForever) {
      throw DeviceLocationError.permissionBlocked;
    }
    if (permission == LocationPermission.denied) {
      throw DeviceLocationError.permissionDenied;
    }
    final position = await Geolocator.getCurrentPosition(
      locationSettings: const LocationSettings(
        accuracy: LocationAccuracy.best,
        timeLimit: Duration(seconds: 20),
      ),
    );
    return LatLng(position.latitude, position.longitude);
  }
}
