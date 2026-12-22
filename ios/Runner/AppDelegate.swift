import Flutter
import UIKit

@main
@objc class AppDelegate: FlutterAppDelegate {
  override func application(
    _ application: UIApplication,
    didFinishLaunchingWithOptions launchOptions: [UIApplication.LaunchOptionsKey: Any]?
  ) -> Bool {
    GeneratedPluginRegistrant.register(with: self)
    if let controller = window?.rootViewController as? FlutterViewController {
      let channel = FlutterMethodChannel(
        name: "tourathi/petra_ar", binaryMessenger: controller.binaryMessenger)
      channel.setMethodCallHandler { [weak controller] call, result in
        guard call.method == "open" else {
          result(FlutterMethodNotImplemented)
          return
        }
        guard let controller = controller, controller.presentedViewController == nil else {
          result(FlutterError(code: "unavailable", message: "AR cannot be opened now", details: nil))
          return
        }
        let args = call.arguments as? [String: Any]
        let ar = PetraArViewController(arabic: args?["arabic"] as? Bool ?? false)
        ar.modalPresentationStyle = .fullScreen
        controller.present(ar, animated: true)
        result(true)
      }
    }
    return super.application(application, didFinishLaunchingWithOptions: launchOptions)
  }
}
