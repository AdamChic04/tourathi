import ARKit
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
      let ruinsChannel = FlutterMethodChannel(
        name: "tourathi/ruins_ar", binaryMessenger: controller.binaryMessenger)
      ruinsChannel.setMethodCallHandler { [weak controller] call, result in
        switch call.method {
        case "isSupported":
          result(ARWorldTrackingConfiguration.isSupported)
        case "open":
          guard let controller = controller, controller.presentedViewController == nil else {
            result(FlutterError(code: "unavailable", message: "AR cannot be opened now", details: nil))
            return
          }
          let args = call.arguments as? [String: Any]
          guard let siteId = args?["siteId"] as? String,
                siteId.range(of: "^[a-z0-9-]{1,60}$", options: .regularExpression) != nil else {
            result(FlutterError(code: "bad_site", message: "Unknown site", details: nil))
            return
          }
          let ar = RuinsArViewController(
            siteId: siteId,
            mode: args?["mode"] as? String == "onsite" ? "onsite" : "tabletop",
            arabic: args?["arabic"] as? Bool ?? false)
          ar.modalPresentationStyle = .fullScreen
          controller.present(ar, animated: true)
          result(true)
        default:
          result(FlutterMethodNotImplemented)
        }
      }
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
