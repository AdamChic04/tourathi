#if TOURATHI_AUTOMATIC_AR
import ARKit
import AVFoundation
import Flutter
import SceneKit
import UIKit
import simd

/// Nymphaeum pilot. Model metres are never rescaled or manually placed.
final class AutomaticMonumentAR: UIViewController, ARSessionDelegate, ARSCNViewDelegate {
  private let cameraView = ARSCNView(frame: .zero)
  private let status = UILabel()
  private let localizer: TRVisualLocalizer
  private let monument: SCNNode
  private let worker = DispatchQueue(label: "tourathi.arkit.recognition")
  private var active = false, busy = false, generation = 0
  private var lastFrame: TimeInterval = 0
  private var candidate: simd_float4x4?
  private var anchor: ARAnchor?
  private var confirmedPosition: SIMD3<Float>?
  private let arabic: Bool
  private let testOnly: Bool

  init?(model: Data, map: Data, arabic: Bool, testOnly: Bool) {
    guard let recognizer = TRVisualLocalizer(mapData: map),
          let geometry = Self.modelGeometry(model) else { return nil }
    localizer = recognizer
    monument = SCNNode(geometry: geometry)
    self.arabic = arabic
    self.testOnly = testOnly
    super.init(nibName: nil, bundle: nil)
  }
  required init?(coder: NSCoder) { fatalError("No storyboard") }
  private func say(_ en: String, _ ar: String) { status.text = arabic ? ar : en }
  override func viewDidLoad() {
    super.viewDidLoad()
    view.backgroundColor = .black
    cameraView.frame = view.bounds
    cameraView.autoresizingMask = [.flexibleWidth, .flexibleHeight]
    view.addSubview(cameraView)
    cameraView.delegate = self
    cameraView.session.delegate = self
    cameraView.session.delegateQueue = .main
    cameraView.autoenablesDefaultLighting = true
    cameraView.automaticallyUpdatesLighting = true
    status.translatesAutoresizingMaskIntoConstraints = false
    status.textColor = .white; status.backgroundColor = UIColor.black.withAlphaComponent(0.75)
    status.textAlignment = .center; status.numberOfLines = 0
    let exit = UIButton(type: .system)
    exit.translatesAutoresizingMaskIntoConstraints = false
    exit.setTitle(arabic ? "إغلاق" : "Exit", for: .normal)
    exit.setTitleColor(.white, for: .normal); exit.backgroundColor = UIColor.black.withAlphaComponent(0.75)
    exit.addTarget(self, action: #selector(close), for: .touchUpInside)
    view.addSubview(status); view.addSubview(exit)
    NSLayoutConstraint.activate([
      status.leadingAnchor.constraint(equalTo: view.safeAreaLayoutGuide.leadingAnchor, constant: 12),
      status.trailingAnchor.constraint(equalTo: view.safeAreaLayoutGuide.trailingAnchor, constant: -12),
      status.bottomAnchor.constraint(equalTo: view.safeAreaLayoutGuide.bottomAnchor, constant: -16),
      status.heightAnchor.constraint(greaterThanOrEqualToConstant: 64),
      exit.leadingAnchor.constraint(equalTo: view.safeAreaLayoutGuide.leadingAnchor, constant: 12),
      exit.topAnchor.constraint(equalTo: view.safeAreaLayoutGuide.topAnchor, constant: 8),
      exit.widthAnchor.constraint(equalToConstant: 76), exit.heightAnchor.constraint(equalToConstant: 44)
    ])
    say("Point at the real fountain. Stay on the public path.", "وجّه الكاميرا نحو السبيل الحقيقي وابق على المسار العام.")
  }
  override func viewDidAppear(_ animated: Bool) {
    super.viewDidAppear(animated)
    AVCaptureDevice.requestAccess(for: .video) { [weak self] allowed in
      DispatchQueue.main.async {
        guard let self = self, self.view.window != nil else { return }
        if allowed { self.start() } else { self.say("Camera permission is required.", "يلزم إذن الكاميرا.") }
      }
    }
  }
  private func start() {
    guard ARWorldTrackingConfiguration.isSupported else { return }
    let config = ARWorldTrackingConfiguration()
    config.worldAlignment = .gravity
    active = true; reset()
    cameraView.session.run(config, options: [.resetTracking, .removeExistingAnchors])
  }
  @objc private func close() { dismiss(animated: true) }
  override func viewWillDisappear(_ animated: Bool) {
    active = false; reset(); cameraView.session.pause()
    super.viewWillDisappear(animated)
  }
  private func reset() {
    generation += 1; candidate = nil; confirmedPosition = nil
    if let old = anchor { cameraView.session.remove(anchor: old) }
    anchor = nil
    monument.removeFromParentNode()
  }
  func sessionWasInterrupted(_ session: ARSession) {
    active = false; reset()
    say("Tracking interrupted.", "توقف التتبع مؤقتًا.")
  }
  func sessionInterruptionEnded(_ session: ARSession) {
    if view.window != nil { start() }
  }
  func session(_ session: ARSession, didFailWithError error: Error) {
    active = false; reset()
    say("AR tracking failed. Reopen to retry.", "تعذر التتبع. أعد فتح التجربة.")
  }
  private func position(_ m: simd_float4x4) -> SIMD3<Float> {
    SIMD3(m.columns.3.x, m.columns.3.y, m.columns.3.z)
  }
  func session(_ session: ARSession, didUpdate frame: ARFrame) {
    guard active else { return }
    guard case .normal = frame.camera.trackingState else {
      if anchor != nil || candidate != nil { reset() }
      say("Finding stable tracking…", "جارٍ تثبيت التتبع…"); return
    }
    if testOnly {
      say("Camera tracking is working. Visit the monument to see the reconstruction.", "الكاميرا تعمل. زر المعلم لرؤية إعادة البناء.")
      return
    }
    let cameraPose = frame.camera.transform
    if let p = confirmedPosition, simd_distance(position(cameraPose),p) > 10 {
      reset(); say("Rechecking the monument. Stay on the path.", "جارٍ إعادة التحقق من المعلم.")
    }
    guard anchor == nil, !busy, frame.timestamp-lastFrame > 0.65 else { return }
    busy = true; lastFrame = frame.timestamp
    let token = generation, pixel = frame.capturedImage, k = frame.camera.intrinsics
    worker.async { [weak self] in
      guard let self = self else { return }
      let answer = self.localizer.locate(pixelBuffer: pixel, fx: Double(k.columns.0.x),
        fy: Double(k.columns.1.y), cx: Double(k.columns.2.x), cy: Double(k.columns.2.y))
      DispatchQueue.main.async {
        self.busy = false
        guard self.active, self.generation == token, self.anchor == nil,
          let latest = self.cameraView.session.currentFrame,
          case .normal = latest.camera.trackingState else { return }
        guard let a = answer, a.count == 14 else {
          self.candidate = nil
          self.say("Looking for the fountain automatically…", "جارٍ التعرف على السبيل تلقائيًا…"); return
        }
        let q = a.map { $0.floatValue }
        let pose = simd_float4x4(columns: (
          SIMD4(q[0],q[3],q[6],0), SIMD4(q[1],q[4],q[7],0),
          SIMD4(q[2],q[5],q[8],0), SIMD4(q[9],q[10],q[11],1)))
        let cvToAR = simd_float4x4(diagonal: SIMD4<Float>(1,-1,-1,1))
        var world = cameraPose * cvToAR * pose
        let up = SIMD3(world.columns.1.x,world.columns.1.y,world.columns.1.z)
        guard simd_dot(up,SIMD3<Float>(0,1,0)) > 0.98 else { self.candidate = nil; return }
        let x = simd_normalize(SIMD3<Float>(world.columns.0.x,0,world.columns.0.z))
        let z = simd_cross(x,SIMD3<Float>(0,1,0))
        world.columns.0 = SIMD4(x,0); world.columns.1 = SIMD4(0,1,0,0); world.columns.2 = SIMD4(z,0)
        guard let previous = self.candidate,
          simd_distance(self.position(previous),self.position(world)) < 0.5,
          simd_dot(previous.columns.0,world.columns.0) > 0.9986 else {
          self.candidate = world
          self.say("Confirming the historic alignment…", "جارٍ تأكيد التطابق التاريخي…"); return
        }
        let anchor = ARAnchor(name: "Nymphaeum", transform: world)
        self.anchor = anchor
        self.confirmedPosition = self.position(cameraPose)
        self.cameraView.session.add(anchor: anchor)
        self.say("Reconstruction aligned. Walk on permitted paths only.", "تمت محاذاة النموذج. سر في المسارات المسموح بها فقط.")
      }
    }
  }
  func renderer(_ renderer: SCNSceneRenderer, didAdd node: SCNNode, for anchor: ARAnchor) {
    DispatchQueue.main.async { [weak self] in
      guard let self = self, self.anchor?.identifier == anchor.identifier else { return }
      node.addChildNode(self.monument)
    }
  }

  /// Strict subset of the app's bundled GLB: packed normals, color evidence,
  /// uint32 triangle indices. Exclude the viewer-only ground.
  private static func modelGeometry(_ data: Data) -> SCNGeometry? {
    func u32(_ offset: Int) -> Int? {
      guard offset >= 0, offset <= data.count-4 else { return nil }
      return Int(data[offset]) | Int(data[offset+1]) << 8 | Int(data[offset+2]) << 16 | Int(data[offset+3]) << 24
    }
    guard u32(0) == 0x46546c67, u32(4) == 2, u32(8) == data.count,
      let jsonSize = u32(12), jsonSize <= data.count-28,
      let root = (try? JSONSerialization.jsonObject(with: data.subdata(in: 20..<(20+jsonSize)))) as? [String: Any],
      let meshes = root["meshes"] as? [[String: Any]], let mesh = meshes.first,
      let primitives = mesh["primitives"] as? [[String: Any]], let primitive = primitives.first,
      let attrs = primitive["attributes"] as? [String:Int],
      let accessors = root["accessors"] as? [[String: Any]],
      let views = root["bufferViews"] as? [[String: Any]] else { return nil }
    let base = 28+jsonSize
    func layout(_ id: Int?, _ component: Int, _ width: Int) -> (Int,Int,Int)? {
      guard let id = id, accessors.indices.contains(id) else { return nil }
      let a = accessors[id]
      guard a["componentType"] as? Int == component, let n = a["count"] as? Int, n > 0, n < 2_000_000,
        let vi = a["bufferView"] as? Int, views.indices.contains(vi) else { return nil }
      let v = views[vi], stride = v["byteStride"] as? Int ?? width
      let start = base+(v["byteOffset"] as? Int ?? 0)+(a["byteOffset"] as? Int ?? 0)
      guard start >= base, stride >= width, stride <= 64, start <= data.count-width,
        n-1 <= (data.count-width-start)/stride else { return nil }
      return (start,stride,n)
    }
    guard let p = layout(attrs["POSITION"],5126,12), let n = layout(attrs["NORMAL"],5120,3),
      let c = layout(attrs["COLOR_0"],5121,4), let f = layout(primitive["indices"] as? Int,5125,4),
      p.2 == n.2, p.2 == c.2, f.2 % 3 == 0 else { return nil }
    var vertices = [SCNVector3](), normals = [SCNVector3](), colors = [Float](), evidence = [UInt8]()
    for i in 0..<p.2 {
      let j=p.0+i*p.1, k=n.0+i*n.1, l=c.0+i*c.1
      guard let a=u32(j),let b=u32(j+4),let d=u32(j+8) else { return nil }
      let x=Float(bitPattern: UInt32(a)), y=Float(bitPattern: UInt32(b)), z=Float(bitPattern: UInt32(d))
      guard x.isFinite,y.isFinite,z.isFinite else { return nil }
      vertices.append(SCNVector3(x,y,z))
      normals.append(SCNVector3(Float(Int8(bitPattern:data[k]))/127, Float(Int8(bitPattern:data[k+1]))/127, Float(Int8(bitPattern:data[k+2]))/127))
      colors.append(contentsOf: [pow(Float(data[l])/255,2.2),pow(Float(data[l+1])/255,2.2),pow(Float(data[l+2])/255,2.2),1])
      evidence.append(data[l+3])
    }
    var indices = [UInt32]()
    for i in stride(from: 0,to: f.2,by: 3) {
      guard let a=u32(f.0+i*f.1),let b=u32(f.0+(i+1)*f.1),let d=u32(f.0+(i+2)*f.1),
        a<p.2,b<p.2,d<p.2 else { return nil }
      if min(evidence[a],min(evidence[b],evidence[d])) >= 85 { indices.append(contentsOf:[UInt32(a),UInt32(b),UInt32(d)]) }
    }
    guard !indices.isEmpty else { return nil }
    let colorData=colors.withUnsafeBufferPointer { Data(buffer:$0) }
    let color=SCNGeometrySource(data:colorData,semantic:.color,vectorCount:p.2,usesFloatComponents:true,componentsPerVector:4,bytesPerComponent:4,dataOffset:0,dataStride:16)
    let indexData=indices.withUnsafeBufferPointer { Data(buffer:$0) }
    let element=SCNGeometryElement(data:indexData,primitiveType:.triangles,primitiveCount:indices.count/3,bytesPerIndex:4)
    let geo=SCNGeometry(sources:[SCNGeometrySource(vertices:vertices),SCNGeometrySource(normals:normals),color],elements:[element])
    let material=SCNMaterial(); material.lightingModel = .physicallyBased
    material.diffuse.contents=UIColor.white; material.roughness.contents=0.85; material.metalness.contents=0.0
    geo.materials=[material]
    return geo
  }
}
#endif
