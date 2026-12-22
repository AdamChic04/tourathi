import ARKit
import AVFoundation
import Flutter
import SceneKit
import UIKit
import simd

/// Local world-tracking prototype. The historical artwork is a flat illustration.
final class PetraArViewController: UIViewController, ARSessionDelegate {
  private let arabic: Bool
  private let sceneView = ARSCNView()
  private let statusLabel = UILabel()
  private let opacitySlider = UISlider()
  private var preview: SCNNode?
  private var artwork: UIImage?
  private var started = false

  init(arabic: Bool) {
    self.arabic = arabic
    super.init(nibName: nil, bundle: nil)
  }

  required init?(coder: NSCoder) { fatalError("init(coder:) has not been implemented") }

  private func t(_ en: String, _ ar: String) -> String { arabic ? ar : en }

  override func viewDidLoad() {
    super.viewDidLoad()
    view.backgroundColor = .black
    sceneView.translatesAutoresizingMaskIntoConstraints = false
    view.addSubview(sceneView)
    NSLayoutConstraint.activate([
      sceneView.topAnchor.constraint(equalTo: view.topAnchor),
      sceneView.bottomAnchor.constraint(equalTo: view.bottomAnchor),
      sceneView.leadingAnchor.constraint(equalTo: view.leadingAnchor),
      sceneView.trailingAnchor.constraint(equalTo: view.trailingAnchor)
    ])
    sceneView.scene = SCNScene()
    sceneView.session.delegate = self
    sceneView.addGestureRecognizer(UITapGestureRecognizer(target: self, action: #selector(placePreview(_:))))
    let key = FlutterDartProject.lookupKey(forAsset: "assets/images/time_traveler/petra-ar.jpg")
    if let path = Bundle.main.path(forResource: key, ofType: nil) {
      artwork = UIImage(contentsOfFile: path)
    }

    let header = panel()
    let title = UILabel()
    title.text = t("PETRA · AR LAB", "البتراء · مختبر الواقع المعزز")
    title.textColor = UIColor(red: 0.95, green: 0.81, blue: 0.53, alpha: 1)
    title.font = .boldSystemFont(ofSize: 19)
    let exit = button(t("Exit", "خروج"), action: #selector(close))
    let heading = UIStackView(arrangedSubviews: [title, exit])
    heading.alignment = .center
    heading.distribution = .equalSpacing
    statusLabel.textColor = .white
    statusLabel.font = .systemFont(ofSize: 14)
    statusLabel.numberOfLines = 0
    statusLabel.text = t("Move slowly, then tap a surface to place the preview.",
                         "تحرك ببطء ثم اضغط على سطح لوضع المعاينة.")
    header.addArrangedSubview(heading)
    header.addArrangedSubview(statusLabel)

    let bottom = panel()
    let label = UILabel()
    label.text = t("Illustration opacity", "شفافية الصورة التوضيحية")
    label.textColor = .white
    label.font = .systemFont(ofSize: 14)
    opacitySlider.minimumValue = 0
    opacitySlider.maximumValue = 1
    opacitySlider.value = 0.85
    opacitySlider.addTarget(self, action: #selector(changeOpacity), for: .valueChanged)
    bottom.addArrangedSubview(label)
    bottom.addArrangedSubview(opacitySlider)
    bottom.addArrangedSubview(button(t("Reset placement", "إعادة تحديد الموضع"), action: #selector(reset)))
    view.addSubview(header)
    view.addSubview(bottom)
    NSLayoutConstraint.activate([
      header.topAnchor.constraint(equalTo: view.safeAreaLayoutGuide.topAnchor, constant: 8),
      header.leadingAnchor.constraint(equalTo: view.leadingAnchor, constant: 12),
      header.trailingAnchor.constraint(equalTo: view.trailingAnchor, constant: -12),
      bottom.bottomAnchor.constraint(equalTo: view.safeAreaLayoutGuide.bottomAnchor, constant: -8),
      bottom.leadingAnchor.constraint(equalTo: view.leadingAnchor, constant: 12),
      bottom.trailingAnchor.constraint(equalTo: view.trailingAnchor, constant: -12)
    ])
  }

  private func panel() -> UIStackView {
    let stack = UIStackView()
    stack.translatesAutoresizingMaskIntoConstraints = false
    stack.axis = .vertical
    stack.spacing = 8
    stack.isLayoutMarginsRelativeArrangement = true
    stack.layoutMargins = UIEdgeInsets(top: 12, left: 16, bottom: 12, right: 16)
    stack.backgroundColor = UIColor(red: 0.08, green: 0.22, blue: 0.17, alpha: 0.9)
    stack.layer.cornerRadius = 18
    stack.clipsToBounds = true
    return stack
  }

  private func button(_ title: String, action: Selector) -> UIButton {
    let b = UIButton(type: .system)
    b.setTitle(title, for: .normal)
    b.tintColor = UIColor(red: 0.95, green: 0.81, blue: 0.53, alpha: 1)
    b.addTarget(self, action: action, for: .touchUpInside)
    return b
  }

  override func viewDidAppear(_ animated: Bool) {
    super.viewDidAppear(animated)
    guard ARWorldTrackingConfiguration.isSupported else {
      statusLabel.text = t("World tracking is unavailable on this device.", "التتبع غير متاح على هذا الجهاز.")
      return
    }
    switch AVCaptureDevice.authorizationStatus(for: .video) {
    case .authorized: startSession()
    case .notDetermined:
      AVCaptureDevice.requestAccess(for: .video) { [weak self] allowed in
        DispatchQueue.main.async {
          guard let self = self, self.view.window != nil else { return }
          if allowed { self.startSession() } else { self.showPermissionMessage() }
        }
      }
    default: showPermissionMessage()
    }
  }

  private func showPermissionMessage() {
    statusLabel.text = t("Enable camera access in iPhone Settings to use AR.",
                         "فعّل إذن الكاميرا من إعدادات iPhone لاستخدام الواقع المعزز.")
  }

  private func startSession() {
    let config = ARWorldTrackingConfiguration()
    config.planeDetection = [.horizontal, .vertical]
    sceneView.session.run(config, options: [.resetTracking, .removeExistingAnchors])
    started = true
  }

  override func viewWillDisappear(_ animated: Bool) {
    super.viewWillDisappear(animated)
    sceneView.session.pause()
    started = false
  }

  @objc private func placePreview(_ gesture: UITapGestureRecognizer) {
    guard started, let frame = sceneView.session.currentFrame,
          case .normal = frame.camera.trackingState else { return }
    guard let image = artwork else {
      statusLabel.text = t("The Petra artwork could not be loaded.", "تعذر تحميل صورة البتراء.")
      return
    }
    let hits = sceneView.hitTest(gesture.location(in: sceneView),
      types: [.existingPlaneUsingGeometry, .estimatedHorizontalPlane, .estimatedVerticalPlane])
    guard let hit = hits.first else {
      statusLabel.text = t("No surface found. Move slowly and tap again.", "لم يُكتشف سطح. تحرك ببطء واضغط مجددًا.")
      return
    }
    preview?.removeFromParentNode()
    let plane = SCNPlane(width: 1.5, height: 1.5 * image.size.height / image.size.width)
    plane.firstMaterial?.diffuse.contents = image
    plane.firstMaterial?.lightingModel = .constant
    plane.firstMaterial?.isDoubleSided = true
    let node = SCNNode(geometry: plane)
    var transform = simd_inverse(frame.camera.viewMatrix(for: .portrait))
    transform.columns.3 = hit.worldTransform.columns.3
    node.simdTransform = transform
    node.opacity = CGFloat(opacitySlider.value)
    sceneView.scene.rootNode.addChildNode(node)
    preview = node
    statusLabel.text = t("Preview placed · adjust opacity or reset.", "تم وضع المعاينة · غيّر الشفافية أو أعد التحديد.")
  }

  @objc private func changeOpacity() { preview?.opacity = CGFloat(opacitySlider.value) }
  @objc private func reset() {
    preview?.removeFromParentNode()
    preview = nil
    statusLabel.text = t("Tap a detected surface to place the preview.", "اضغط على سطح مكتشف لوضع المعاينة.")
  }
  @objc private func close() { dismiss(animated: true) }

  func session(_ session: ARSession, didFailWithError error: Error) {
    DispatchQueue.main.async { [weak self] in
      guard let self = self else { return }
      if (error as NSError).code == ARError.Code.cameraUnauthorized.rawValue {
        self.showPermissionMessage()
      } else {
        self.statusLabel.text = self.t("Tracking failed. Close and reopen AR.", "فشل التتبع. أغلق الواقع المعزز وافتحه مجددًا.")
      }
    }
  }
}
