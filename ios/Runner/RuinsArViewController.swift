import ARKit
import AVFoundation
import Flutter
import SceneKit
import UIKit

/// Reconstruction data written by scripts/ar/build_artemis_model.py.
struct RuinsSite: Decodable {
  struct Text: Decodable { let en: String; let ar: String }
  struct Part: Decodable {
    let layer: String
    let vertexOffset: Int
    let vertexCount: Int
    let indexOffset: Int
    let indexCount: Int
  }
  struct Label: Decodable {
    let id: String
    let position: [Float]
    let layer: String
    let title: Text
    let detail: Text
  }
  struct Script: Decodable { let en: [String]; let ar: [String] }
  struct Guide: Decodable { let position: [Float]; let height: Float; let script: Script }
  struct Bounds: Decodable { let min: [Float]; let max: [Float] }

  let id: String
  let vertexStride: Int
  let name: Text
  let place: Text
  let origin: Text
  let viewpoint: Text
  let templeBounds: Bounds
  let tabletopScale: Float
  let parts: [Part]
  let labels: [Label]
  let guide: Guide
  let assumptions: [Text]

  static func load(siteId: String) throws -> (RuinsSite, Data) {
    func path(_ file: String) throws -> String {
      let key = FlutterDartProject.lookupKey(forAsset: "assets/ar/\(siteId)/\(file)")
      guard let p = Bundle.main.path(forResource: key, ofType: nil) else {
        throw NSError(domain: "RuinsAR", code: 1, userInfo: [NSLocalizedDescriptionKey: "Missing \(file)"])
      }
      return p
    }
    let json = try Data(contentsOf: URL(fileURLWithPath: try path("model.json")))
    let blob = try Data(contentsOf: URL(fileURLWithPath: try path("model.bin")), options: .mappedIfSafe)
    let site = try JSONDecoder().decode(RuinsSite.self, from: json)
    for part in site.parts {
      guard part.vertexOffset + part.vertexCount * site.vertexStride <= blob.count,
            part.indexOffset + part.indexCount * 2 <= blob.count else {
        throw NSError(domain: "RuinsAR", code: 2, userInfo: [NSLocalizedDescriptionKey: "Model data is damaged"])
      }
    }
    return (site, blob)
  }
}

/// Rebuilds a ruined site in AR. "onsite" overlays it at full size on the real
/// ruins, aligned by the visitor; "tabletop" places a scale model anywhere.
final class RuinsArViewController: UIViewController, ARSCNViewDelegate, ARSessionDelegate,
  AVSpeechSynthesizerDelegate, UIGestureRecognizerDelegate
{
  private enum Phase { case placing, aligning, exploring }

  private let siteId: String
  private let onsite: Bool
  private let arabic: Bool
  private var site: RuinsSite?

  private let sceneView = ARSCNView()
  private let statusLabel = UILabel()
  private let subtitleLabel = UILabel()
  private let slider = UISlider()
  private let labelLayer = PassthroughView()
  private let detailCard = UIStackView()
  private let detailTitle = UILabel()
  private let detailBody = UILabel()
  private let alignRow = UIStackView()
  private let toggleRow = UIStackView()
  private var realignButton: UIButton!
  private var toggles: [String: UIButton] = [:]

  private let anchorNode = SCNNode()   // world position and yaw
  private let contentNode = SCNNode()  // scale
  private var layerNodes: [String: SCNNode] = [:]
  private var labelNodes: [(RuinsSite.Label, SCNNode, UIButton)] = []
  private var guideNode: SCNNode?

  private var phase = Phase.placing
  private var started = false
  private var showLabels = true
  private var showPlanned = true
  private var showCourt: Bool
  private var showTodayGhost = false
  private var userScale: Float = 1
  private var panStart: (SIMD3<Float>, SIMD3<Float>)?
  private var rotateStart: Float = 0
  private var pinchStart: Float = 1
  private var displayLink: CADisplayLink?

  private let speech = AVSpeechSynthesizer()
  private var narration: [String] = []
  private var narrationIndex = 0
  private var narrating = false

  init(siteId: String, mode: String, arabic: Bool) {
    self.siteId = siteId
    self.onsite = mode == "onsite"
    self.arabic = arabic
    self.showCourt = mode == "onsite"
    super.init(nibName: nil, bundle: nil)
  }

  required init?(coder: NSCoder) { fatalError("init(coder:) has not been implemented") }

  private func t(_ en: String, _ ar: String) -> String { arabic ? ar : en }
  private func t(_ text: RuinsSite.Text) -> String { arabic ? text.ar : text.en }

  // MARK: - Layout

  override func viewDidLoad() {
    super.viewDidLoad()
    view.backgroundColor = .black
    view.semanticContentAttribute = arabic ? .forceRightToLeft : .forceLeftToRight
    sceneView.translatesAutoresizingMaskIntoConstraints = false
    sceneView.delegate = self
    sceneView.session.delegate = self
    sceneView.automaticallyUpdatesLighting = true
    sceneView.scene = SCNScene()
    view.addSubview(sceneView)
    labelLayer.translatesAutoresizingMaskIntoConstraints = false
    labelLayer.isUserInteractionEnabled = true
    view.addSubview(labelLayer)
    pin(sceneView)
    pin(labelLayer)
    speech.delegate = self

    let tap = UITapGestureRecognizer(target: self, action: #selector(handleTap(_:)))
    let pan = UIPanGestureRecognizer(target: self, action: #selector(handlePan(_:)))
    pan.maximumNumberOfTouches = 1
    let rotate = UIRotationGestureRecognizer(target: self, action: #selector(handleRotate(_:)))
    let pinch = UIPinchGestureRecognizer(target: self, action: #selector(handlePinch(_:)))
    for g in [tap, pan, rotate, pinch] as [UIGestureRecognizer] {
      g.delegate = self
      sceneView.addGestureRecognizer(g)
    }

    var loaded: (RuinsSite, Data)?
    do { loaded = try RuinsSite.load(siteId: siteId) } catch { loaded = nil }
    site = loaded?.0
    buildPanels()
    if let loaded = loaded {
      buildScene(loaded.0, loaded.1)
      statusLabel.text = placementHint()
    } else {
      statusLabel.text = t("The reconstruction could not be loaded.", "تعذر تحميل المحاكاة.")
    }
    updateControls()
  }

  private func pin(_ v: UIView) {
    NSLayoutConstraint.activate([
      v.topAnchor.constraint(equalTo: view.topAnchor),
      v.bottomAnchor.constraint(equalTo: view.bottomAnchor),
      v.leadingAnchor.constraint(equalTo: view.leadingAnchor),
      v.trailingAnchor.constraint(equalTo: view.trailingAnchor),
    ])
  }

  private func placementHint() -> String {
    guard let site = site else { return "" }
    return onsite
      ? t(site.origin)
      : t("Point at a table or the floor, move slowly, then tap to place the model.",
          "وجّه الكاميرا نحو طاولة أو الأرض وتحرك ببطء، ثم اضغط لوضع النموذج.")
  }

  private func buildPanels() {
    let top = panel()
    let title = UILabel()
    title.text = site.map { "\(t($0.name)) · \(t($0.place))" } ?? t("Temple of Artemis · Jerash", "معبد أرتميس · جرش")
    title.textColor = UIColor(red: 0.95, green: 0.81, blue: 0.53, alpha: 1)
    title.font = .boldSystemFont(ofSize: 18)
    title.adjustsFontSizeToFitWidth = true
    let info = button(t("Info", "معلومات"), #selector(showInfo))
    let exit = button(t("Exit", "خروج"), #selector(close))
    let heading = UIStackView(arrangedSubviews: [title, info, exit])
    heading.spacing = 12
    heading.alignment = .center
    title.setContentHuggingPriority(.defaultLow, for: .horizontal)
    statusLabel.textColor = .white
    statusLabel.font = .systemFont(ofSize: 14)
    statusLabel.numberOfLines = 0
    top.addArrangedSubview(heading)
    top.addArrangedSubview(statusLabel)

    let bottom = panel()
    subtitleLabel.textColor = .white
    subtitleLabel.font = .systemFont(ofSize: 15)
    subtitleLabel.numberOfLines = 0
    subtitleLabel.isHidden = true
    detailCard.axis = .vertical
    detailCard.spacing = 4
    detailTitle.textColor = UIColor(red: 0.95, green: 0.81, blue: 0.53, alpha: 1)
    detailTitle.font = .boldSystemFont(ofSize: 16)
    detailBody.textColor = .white
    detailBody.font = .systemFont(ofSize: 14)
    detailBody.numberOfLines = 0
    let detailButtons = UIStackView(arrangedSubviews: [
      button(t("Listen", "استمع"), #selector(speakDetail)),
      button(t("Close", "إغلاق"), #selector(hideDetail)),
    ])
    detailButtons.spacing = 16
    detailCard.addArrangedSubview(detailTitle)
    detailCard.addArrangedSubview(detailBody)
    detailCard.addArrangedSubview(detailButtons)
    detailCard.isHidden = true

    let now = UILabel()
    now.text = t("Today", "اليوم")
    let then = UILabel()
    then.text = t("Rebuilt", "المحاكاة")
    for l in [now, then] { l.textColor = .white; l.font = .systemFont(ofSize: 13) }
    slider.minimumValue = 0
    slider.maximumValue = 1
    slider.value = 1
    slider.minimumTrackTintColor = UIColor(red: 0.95, green: 0.81, blue: 0.53, alpha: 1)
    slider.addTarget(self, action: #selector(updateOpacity), for: .valueChanged)
    let sliderRow = UIStackView(arrangedSubviews: [now, slider, then])
    sliderRow.spacing = 10
    sliderRow.alignment = .center

    toggleRow.spacing = 8
    toggleRow.distribution = .fillEqually
    var items: [(String, String, String)] = [
      ("labels", "Labels", "التسميات"),
      ("planned", "Planned", "المخطط"),
      ("court", "Courtyard", "الساحة"),
      ("guide", "Guide", "المرشد"),
    ]
    if onsite { items.insert(("ghost", "Today", "اليوم"), at: 2) }
    for (id, en, ar) in items {
      let b = toggle(t(en, ar))
      b.accessibilityIdentifier = id
      b.addTarget(self, action: #selector(toggleTapped(_:)), for: .touchUpInside)
      toggles[id] = b
      toggleRow.addArrangedSubview(b)
    }

    alignRow.spacing = 10
    alignRow.distribution = .fillProportionally
    alignRow.addArrangedSubview(button(t("Lower", "أخفض"), #selector(lower)))
    alignRow.addArrangedSubview(button(t("Raise", "ارفع"), #selector(raise)))
    alignRow.addArrangedSubview(button(t("Done aligning", "انتهت المحاذاة"), #selector(finishAlignment)))
    realignButton = button(onsite ? t("Realign", "أعد المحاذاة") : t("Move model", "انقل النموذج"), #selector(realign))

    bottom.addArrangedSubview(subtitleLabel)
    bottom.addArrangedSubview(detailCard)
    bottom.addArrangedSubview(sliderRow)
    bottom.addArrangedSubview(toggleRow)
    bottom.addArrangedSubview(alignRow)
    bottom.addArrangedSubview(realignButton)

    view.addSubview(top)
    view.addSubview(bottom)
    NSLayoutConstraint.activate([
      top.topAnchor.constraint(equalTo: view.safeAreaLayoutGuide.topAnchor, constant: 8),
      top.leadingAnchor.constraint(equalTo: view.leadingAnchor, constant: 12),
      top.trailingAnchor.constraint(equalTo: view.trailingAnchor, constant: -12),
      bottom.bottomAnchor.constraint(equalTo: view.safeAreaLayoutGuide.bottomAnchor, constant: -8),
      bottom.leadingAnchor.constraint(equalTo: view.leadingAnchor, constant: 12),
      bottom.trailingAnchor.constraint(equalTo: view.trailingAnchor, constant: -12),
    ])
  }

  private func panel() -> UIStackView {
    let stack = UIStackView()
    stack.translatesAutoresizingMaskIntoConstraints = false
    stack.axis = .vertical
    stack.spacing = 10
    stack.isLayoutMarginsRelativeArrangement = true
    stack.layoutMargins = UIEdgeInsets(top: 12, left: 14, bottom: 12, right: 14)
    stack.backgroundColor = UIColor(red: 0.08, green: 0.22, blue: 0.17, alpha: 0.88)
    stack.layer.cornerRadius = 18
    stack.clipsToBounds = true
    return stack
  }

  private func button(_ title: String, _ action: Selector) -> UIButton {
    let b = UIButton(type: .system)
    b.setTitle(title, for: .normal)
    b.titleLabel?.font = .boldSystemFont(ofSize: 15)
    b.tintColor = UIColor(red: 0.95, green: 0.81, blue: 0.53, alpha: 1)
    b.addTarget(self, action: action, for: .touchUpInside)
    return b
  }

  private func toggle(_ title: String) -> UIButton {
    let b = UIButton(type: .system)
    b.setTitle(title, for: .normal)
    b.titleLabel?.font = .systemFont(ofSize: 13, weight: .semibold)
    b.titleLabel?.adjustsFontSizeToFitWidth = true
    b.layer.cornerRadius = 14
    b.contentEdgeInsets = UIEdgeInsets(top: 7, left: 6, bottom: 7, right: 6)
    return b
  }

  private func setToggle(_ id: String, _ on: Bool) {
    guard let b = toggles[id] else { return }
    b.backgroundColor = on ? UIColor(red: 0.95, green: 0.81, blue: 0.53, alpha: 1) : UIColor(white: 1, alpha: 0.14)
    b.setTitleColor(on ? UIColor(red: 0.08, green: 0.22, blue: 0.17, alpha: 1) : .white, for: .normal)
    b.accessibilityTraits = on ? [.button, .selected] : .button
  }

  // MARK: - Scene

  private func buildScene(_ site: RuinsSite, _ blob: Data) {
    let root = sceneView.scene.rootNode
    let sun = SCNNode()
    sun.light = SCNLight()
    sun.light?.type = .directional
    sun.light?.intensity = 900
    sun.eulerAngles = SCNVector3(-0.9, 0.6, 0)
    root.addChildNode(sun)
    let ambient = SCNNode()
    ambient.light = SCNLight()
    ambient.light?.type = .ambient
    ambient.light?.intensity = 450
    root.addChildNode(ambient)

    anchorNode.isHidden = true
    root.addChildNode(anchorNode)
    anchorNode.addChildNode(contentNode)
    for part in site.parts {
      let node: SCNNode
      if let existing = layerNodes[part.layer] {
        node = existing
      } else {
        node = SCNNode()
        node.name = part.layer
        contentNode.addChildNode(node)
        layerNodes[part.layer] = node
      }
      node.addChildNode(SCNNode(geometry: geometry(blob, part, site.vertexStride)))
    }
    // The guide scales around its own feet so it stays visible in a tabletop model.
    if let guide = layerNodes["guide"] {
      let p = site.guide.position
      guide.pivot = SCNMatrix4MakeTranslation(p[0], p[1], p[2])
      guide.position = SCNVector3(p[0], p[1], p[2])
      guide.scale = onsite ? SCNVector3(1, 1, 1) : SCNVector3(6, 6, 6)
      let bob = SCNAction.sequence([
        SCNAction.moveBy(x: 0, y: 0.04, z: 0, duration: 1.2),
        SCNAction.moveBy(x: 0, y: -0.04, z: 0, duration: 1.2),
      ])
      bob.timingMode = .easeInEaseOut
      guide.runAction(SCNAction.repeatForever(bob))
      guideNode = guide
    }
    for label in site.labels {
      let n = SCNNode()
      n.position = SCNVector3(label.position[0], label.position[1], label.position[2])
      contentNode.addChildNode(n)
      let b = UIButton(type: .system)
      b.setTitle(t(label.title), for: .normal)
      b.titleLabel?.font = .systemFont(ofSize: 13, weight: .bold)
      b.setTitleColor(UIColor(red: 0.08, green: 0.22, blue: 0.17, alpha: 1), for: .normal)
      b.backgroundColor = UIColor(red: 0.98, green: 0.92, blue: 0.78, alpha: 0.94)
      b.layer.cornerRadius = 12
      b.contentEdgeInsets = UIEdgeInsets(top: 5, left: 10, bottom: 5, right: 10)
      b.isHidden = true
      b.tag = labelNodes.count
      b.addTarget(self, action: #selector(labelTapped(_:)), for: .touchUpInside)
      labelLayer.addSubview(b)
      labelNodes.append((label, n, b))
    }
    applyScale()
    applyLayers()
  }

  private func geometry(_ blob: Data, _ part: RuinsSite.Part, _ stride: Int) -> SCNGeometry {
    let vertices = blob.subdata(in: part.vertexOffset..<(part.vertexOffset + part.vertexCount * stride))
    func source(_ semantic: SCNGeometrySource.Semantic, _ offset: Int) -> SCNGeometrySource {
      SCNGeometrySource(
        data: vertices, semantic: semantic, vectorCount: part.vertexCount,
        usesFloatComponents: true, componentsPerVector: 3, bytesPerComponent: 4,
        dataOffset: offset, dataStride: stride)
    }
    let indices = blob.subdata(in: part.indexOffset..<(part.indexOffset + part.indexCount * 2))
    let element = SCNGeometryElement(
      data: indices, primitiveType: .triangles, primitiveCount: part.indexCount / 3, bytesPerIndex: 2)
    let g = SCNGeometry(sources: [source(.vertex, 0), source(.normal, 12), source(.color, 24)], elements: [element])
    let m = SCNMaterial()
    m.lightingModel = .lambert
    m.diffuse.contents = UIColor.white
    m.emission.contents = UIColor.black
    g.materials = [m]
    return g
  }

  private func applyScale() {
    guard let site = site else { return }
    let s = onsite ? 1 : site.tabletopScale * userScale
    contentNode.scale = SCNVector3(s, s, s)
  }

  private func applyLayers() {
    let v = CGFloat(slider.value)
    let aligning = phase == .aligning
    // On site the real ruins are the "today" layer, so the model shows only what
    // is missing, unless the visitor is aligning or asks for the outline.
    let today = layerNodes["today"]
    today?.isHidden = onsite && !(aligning || showTodayGhost)
    today?.opacity = onsite ? 0.55 : 1
    setGhost(today, onsite)
    layerNodes["restored"]?.isHidden = aligning
    layerNodes["restored"]?.opacity = v
    layerNodes["planned"]?.isHidden = aligning || !showPlanned
    layerNodes["planned"]?.opacity = v * 0.75
    layerNodes["sanctuary"]?.isHidden = aligning || !showCourt
    layerNodes["sanctuary"]?.opacity = v * 0.85
    layerNodes["guide"]?.isHidden = aligning
  }

  private func setGhost(_ node: SCNNode?, _ ghost: Bool) {
    node?.enumerateChildNodes { child, _ in
      child.geometry?.firstMaterial?.emission.contents =
        ghost ? UIColor(red: 0.2, green: 0.75, blue: 0.85, alpha: 1) : UIColor.black
    }
  }

  private func updateControls() {
    setToggle("labels", showLabels)
    setToggle("planned", showPlanned)
    setToggle("court", showCourt)
    setToggle("ghost", showTodayGhost)
    setToggle("guide", narrating)
    let placed = phase != .placing
    alignRow.isHidden = phase != .aligning
    realignButton.isHidden = phase != .exploring
    toggleRow.isHidden = !placed || phase == .aligning
    slider.superview?.isHidden = !placed || phase == .aligning
  }

  // MARK: - Session

  override func viewDidAppear(_ animated: Bool) {
    super.viewDidAppear(animated)
    UIApplication.shared.isIdleTimerDisabled = true
    guard ARWorldTrackingConfiguration.isSupported else {
      statusLabel.text = t("AR is not supported on this device.", "الواقع المعزز غير مدعوم على هذا الجهاز.")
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
    let link = CADisplayLink(target: self, selector: #selector(updateLabels))
    if #available(iOS 15.0, *) {
      link.preferredFrameRateRange = CAFrameRateRange(minimum: 15, maximum: 30, preferred: 30)
    } else {
      link.preferredFramesPerSecond = 30
    }
    link.add(to: .main, forMode: .common)
    displayLink = link
  }

  override func viewWillDisappear(_ animated: Bool) {
    super.viewWillDisappear(animated)
    UIApplication.shared.isIdleTimerDisabled = false
    displayLink?.invalidate()
    displayLink = nil
    speech.stopSpeaking(at: .immediate)
    sceneView.session.pause()
    started = false
  }

  private func showPermissionMessage() {
    statusLabel.text = t("Enable camera access in iPhone Settings to use AR.",
                         "فعّل إذن الكاميرا من إعدادات iPhone لاستخدام الواقع المعزز.")
  }

  private func startSession() {
    guard site != nil else { return }
    let config = ARWorldTrackingConfiguration()
    config.planeDetection = [.horizontal]
    config.environmentTexturing = .automatic
    sceneView.session.run(config, options: [.resetTracking, .removeExistingAnchors])
    sceneView.pointOfView?.camera?.zNear = 0.02
    sceneView.pointOfView?.camera?.zFar = 400
    started = true
  }

  func renderer(_ renderer: SCNSceneRenderer, updateAtTime time: TimeInterval) {
    // ARSCNView resets the camera each frame; keep a far plane for the courtyard.
    if let camera = renderer.pointOfView?.camera, camera.zFar < 400 { camera.zFar = 400 }
  }

  func session(_ session: ARSession, cameraDidChangeTrackingState camera: ARCamera) {
    DispatchQueue.main.async { [weak self] in
      guard let self = self else { return }
      switch camera.trackingState {
      case .limited(.insufficientFeatures):
        self.statusLabel.text = self.t("Point at textured ground or stone and move slowly.",
                                       "وجّه الكاميرا نحو أرض أو حجارة واضحة وتحرك ببطء.")
      case .limited(.excessiveMotion):
        self.statusLabel.text = self.t("Move more slowly.", "تحرك ببطء أكثر.")
      case .normal:
        self.statusLabel.text = self.phaseHint()
      default: break
      }
    }
  }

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

  private func phaseHint() -> String {
    switch phase {
    case .placing: return placementHint()
    case .aligning:
      return t("Walk back until you see the whole temple. Drag to slide the outline and twist with two fingers until its columns sit on the real ones.",
               "عد إلى الخلف حتى ترى المعبد كاملًا. اسحب لتحريك المخطط، وأدر بإصبعين حتى تنطبق أعمدته على الأعمدة الحقيقية.")
    case .exploring:
      guard let site = site else { return "" }
      return onsite
        ? t(site.viewpoint)
        : t("Pinch to resize, twist to turn. Use the slider to compare today with the reconstruction.",
            "قرّب أو بعّد بإصبعين لتغيير الحجم وأدر لتدويره. استخدم المؤشر للمقارنة بين اليوم والمحاكاة.")
    }
  }

  // MARK: - Gestures

  private func groundPoint(_ point: CGPoint) -> SIMD3<Float>? {
    let transform: simd_float4x4?
    if #available(iOS 13.0, *) {
      transform = sceneView.raycastQuery(from: point, allowing: .estimatedPlane, alignment: .horizontal)
        .flatMap { sceneView.session.raycast($0).first?.worldTransform }
    } else {
      transform = sceneView.hitTest(point, types: [.existingPlaneUsingExtent, .estimatedHorizontalPlane]).first?.worldTransform
    }
    guard let c = transform?.columns.3 else { return nil }
    return SIMD3(c.x, c.y, c.z)
  }

  func gestureRecognizer(_ g: UIGestureRecognizer, shouldRecognizeSimultaneouslyWith other: UIGestureRecognizer) -> Bool {
    (g is UIRotationGestureRecognizer || g is UIPinchGestureRecognizer)
      && (other is UIRotationGestureRecognizer || other is UIPinchGestureRecognizer)
  }

  private var canMove: Bool { phase == .aligning || (!onsite && phase == .exploring) }

  @objc private func handleTap(_ g: UITapGestureRecognizer) {
    guard started, site != nil, let frame = sceneView.session.currentFrame,
          case .normal = frame.camera.trackingState else { return }
    let point = g.location(in: sceneView)
    if phase == .placing {
      guard let hit = groundPoint(point) else {
        statusLabel.text = t("No ground found here. Move slowly and tap again.", "لم يُعثر على أرض هنا. تحرك ببطء واضغط مجددًا.")
        return
      }
      // Face the model's front (+z) toward the visitor.
      let c = frame.camera.transform.columns.2
      anchorNode.simdPosition = hit
      anchorNode.eulerAngles = SCNVector3(0, atan2(c.x, c.z), 0)
      anchorNode.isHidden = false
      phase = onsite ? .aligning : .exploring
      applyLayers()
      updateControls()
      statusLabel.text = phaseHint()
      return
    }
    if let guide = guideNode, !guide.isHidden,
       sceneView.hitTest(point, options: [.searchMode: SCNHitTestSearchMode.all.rawValue])
         .contains(where: { $0.node.parent == guide }) {
      toggleNarration()
    }
  }

  @objc private func handlePan(_ g: UIPanGestureRecognizer) {
    guard canMove else { return }
    let point = g.location(in: sceneView)
    switch g.state {
    case .began:
      if let hit = groundPoint(point) { panStart = (hit, anchorNode.simdPosition) }
    case .changed:
      guard let start = panStart, let hit = groundPoint(point) else { return }
      let d = hit - start.0
      anchorNode.simdPosition = SIMD3(start.1.x + d.x, start.1.y, start.1.z + d.z)
    default: panStart = nil
    }
  }

  @objc private func handleRotate(_ g: UIRotationGestureRecognizer) {
    guard canMove else { return }
    if g.state == .began { rotateStart = anchorNode.eulerAngles.y }
    // A slower turn on site, where small angles move columns 40 m away.
    let k: Float = onsite ? 0.35 : 1
    anchorNode.eulerAngles.y = rotateStart - Float(g.rotation) * k
  }

  @objc private func handlePinch(_ g: UIPinchGestureRecognizer) {
    guard !onsite, phase == .exploring else { return }
    if g.state == .began { pinchStart = userScale }
    userScale = min(5, max(0.3, pinchStart * Float(g.scale)))
    applyScale()
  }

  // MARK: - Controls

  @objc private func lower() { anchorNode.simdPosition.y -= 0.1 }
  @objc private func raise() { anchorNode.simdPosition.y += 0.1 }

  @objc private func finishAlignment() {
    phase = .exploring
    applyLayers()
    updateControls()
    statusLabel.text = phaseHint()
  }

  @objc private func realign() {
    phase = onsite ? .aligning : .exploring
    if !onsite {
      anchorNode.isHidden = true
      phase = .placing
    }
    applyLayers()
    updateControls()
    statusLabel.text = phaseHint()
  }

  @objc private func updateOpacity() { applyLayers() }

  @objc private func toggleTapped(_ b: UIButton) {
    switch b.accessibilityIdentifier {
    case "labels": showLabels.toggle()
    case "planned": showPlanned.toggle()
    case "court": showCourt.toggle()
    case "ghost": showTodayGhost.toggle()
    case "guide": toggleNarration()
    default: break
    }
    applyLayers()
    updateControls()
  }

  @objc private func updateLabels() {
    let visible = showLabels && phase == .exploring
    for (label, node, b) in labelNodes {
      let layer = layerNodes[label.layer]
      let layerShown = layer.map { !$0.isHidden && $0.opacity > 0.15 } ?? false
      // Today's labels describe the real ruins, so they show on site too.
      let shown = visible && (layerShown || label.layer == "today")
      guard shown else { b.isHidden = true; continue }
      let p = sceneView.projectPoint(node.worldPosition)
      guard p.z > 0, p.z < 1 else { b.isHidden = true; continue }
      b.isHidden = false
      b.sizeToFit()
      b.center = CGPoint(x: CGFloat(p.x), y: CGFloat(p.y))
    }
  }

  private var detailIndex = 0

  @objc private func labelTapped(_ b: UIButton) {
    let label = labelNodes[b.tag].0
    detailIndex = b.tag
    detailTitle.text = t(label.title)
    detailBody.text = t(label.detail)
    detailCard.isHidden = false
  }

  @objc private func speakDetail() {
    stopNarration()
    speak(t(labelNodes[detailIndex].0.detail))
  }

  @objc private func hideDetail() {
    detailCard.isHidden = true
    if !narrating { speech.stopSpeaking(at: .immediate) }
  }

  @objc private func showInfo() {
    guard let site = site else { return }
    let lines = site.assumptions.map { "• " + t($0) }.joined(separator: "\n")
    let message = t(
      "This is a simplified reconstruction from published measurements and site photographs. Standing parts are shown as they are today; lost and never-built parts are interpretations.",
      "هذه محاكاة مبسطة مبنية على قياسات منشورة وصور للموقع. تظهر الأجزاء القائمة كما هي اليوم، أما الأجزاء المفقودة وغير المبنية فهي تفسيرات."
    ) + "\n\n" + lines
    let alert = UIAlertController(title: t("About this reconstruction", "عن هذه المحاكاة"), message: message, preferredStyle: .alert)
    alert.addAction(UIAlertAction(title: t("OK", "حسنًا"), style: .default))
    present(alert, animated: true)
  }

  @objc private func close() { dismiss(animated: true) }

  // MARK: - Narration

  private func toggleNarration() {
    if narrating { stopNarration(); return }
    guard let site = site else { return }
    narration = arabic ? site.guide.script.ar : site.guide.script.en
    narrationIndex = 0
    narrating = true
    detailCard.isHidden = true
    speakNext()
    updateControls()
  }

  private func stopNarration() {
    narrating = false
    speech.stopSpeaking(at: .immediate)
    subtitleLabel.isHidden = true
    updateControls()
  }

  private func speakNext() {
    guard narrating, narrationIndex < narration.count else { stopNarration(); return }
    subtitleLabel.text = narration[narrationIndex]
    subtitleLabel.isHidden = false
    speak(narration[narrationIndex])
  }

  private func speak(_ text: String) {
    try? AVAudioSession.sharedInstance().setCategory(.playback, mode: .spokenAudio, options: [.duckOthers])
    let u = AVSpeechUtterance(string: text)
    u.voice = AVSpeechSynthesisVoice(language: arabic ? "ar-SA" : "en-US")
    u.rate = AVSpeechUtteranceDefaultSpeechRate * 0.95
    speech.speak(u)
  }

  func speechSynthesizer(_ s: AVSpeechSynthesizer, didFinish utterance: AVSpeechUtterance) {
    DispatchQueue.main.async { [weak self] in
      guard let self = self, self.narrating else { return }
      self.narrationIndex += 1
      self.speakNext()
    }
  }
}

/// Lets touches through to the AR view except where a label button sits.
final class PassthroughView: UIView {
  override func hitTest(_ point: CGPoint, with event: UIEvent?) -> UIView? {
    let hit = super.hitTest(point, with: event)
    return hit === self ? nil : hit
  }
}
