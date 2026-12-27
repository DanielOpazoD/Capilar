#if os(iOS)
import AVFoundation
import SwiftUI
import UIKit
import CoreMotion

// El reloj de la sesión incluye la marca del cuadro. La llegada del callback no es su captura.
final class Gyro570: @unchecked Sendable {
  private let manager = CMMotionManager()
  private let lock = NSLock()
  private let delivery = OperationQueue()
  private var entries = [(Double, CMRotationRate)]()

  func start() {
    guard manager.isGyroAvailable, !manager.isGyroActive else { return }
    delivery.maxConcurrentOperationCount = 1
    manager.gyroUpdateInterval = 0.01
    manager.startGyroUpdates(to: delivery) { [weak self] item, _ in
      guard let self, let item else { return }
      self.lock.lock()
      defer { self.lock.unlock() }
      self.entries.append((item.timestamp, item.rotationRate))
      if self.entries.count > 170 { self.entries.removeFirst(60) }
    }
  }

  func sample(_ pts: CMTime, clock: CMClock?) -> DirectSignal564.Spin570? {
    guard let clock, pts.isNumeric else { return nil }
    let host = CMClockGetHostTimeClock()
    let stamp = CMSyncConvertTime(pts, from:clock, to:host).seconds
    let now = CMClockGetTime(host).seconds
    let uptime = ProcessInfo.processInfo.systemUptime
    guard stamp.isFinite, now >= stamp - 0.02, now - stamp < 1,
          CMClockGetTime(host).seconds - now < 0.002 else { return nil }
    let t = uptime - (now - stamp)
    lock.lock()
    defer { lock.unlock() }
    guard let v = entries.min(by: { abs($0.0-t) < abs($1.0-t) }) else { return nil }
    return DirectSignal564.Spin570([v.1.x,v.1.y,v.1.z], offset:v.0-t)
  }

  func stop() { manager.stopGyroUpdates() }
  deinit { stop() }
}


/// La sesión, el dispositivo, el archivo y la finalización pertenecen a una
/// única cola. Solo publicamos valores de interfaz en la cola principal.
final class Recorder: NSObject, ObservableObject, AVCaptureFileOutputRecordingDelegate,
                      AVCaptureVideoDataOutputSampleBufferDelegate, @unchecked Sendable {
  enum LabMode: Hashable, Sendable { case signal564, direct, fixed, temporal, paired, regional }
  struct Export: Sendable {
    let url: URL
    // Conserva el directorio temporal mientras el informe esté visible.
    let owner: PhoneMovie
  }

  enum State {
    case waiting, ready, locking, recording(Date), saving, failed(String), complete(PhoneMovie)
    case regional(RegionalCapture.Report)
    case directOnly(RegionalCapture.Unpaired)
    case comparison328(DirectCapture.Summary, DirectSignal564?)
    case signal564(DirectSignal564)
    case report(CaptureLab.Report, OpticalTarget.Comparison?, Export?)
  }

  @Published private(set) var state: State = .waiting
  @Published private(set) var guidance: PreviewLight.Advice = .waiting
  let session = AVCaptureSession()
  private let queue = DispatchQueue(label: "Capilar.Captura", qos: .userInitiated)
  private let output = AVCaptureMovieFileOutput()
  private var lightOutput: AVCaptureVideoDataOutput?
  private var monitor = PreviewLight()
  private var generation = 0
  private var device: AVCaptureDevice?
  private var take: PhoneMovie?
  private var finished = false
  private var recordingRequested = false
  let research: Bool
  private var lab: CaptureLab.Take?
  private var target: OpticalTarget?
  private var useRegions = false
  private var useBeacon = false
  private var regions: RegionalCapture.Take?
  private var paired = false
  private var pair: PairedCapture?
  private var directProbe: DirectCapture?
  private var sensorTake: DirectSignal564.Take?
  private var gyro570: Gyro570?
  private var beforeTorch = false
  private var ownsTorch = false
  private var waitForLight: Double?
  private var sensorStart: Double?

  private func releaseSensors() {
    gyro570?.stop()
    gyro570 = nil
    if ownsTorch, let device {
      do {
        try device.lockForConfiguration()
        defer { device.unlockForConfiguration() }
        device.torchMode = .off
      } catch { /* stopRunning también finaliza la sesión de captura. */ }
    }
    ownsTorch = false
    waitForLight = nil
  }

  private func lightOnce(_ device: AVCaptureDevice, at seconds: Double) throws {
    guard !ownsTorch, device.hasTorch, device.isTorchAvailable,
          device.isTorchModeSupported(.on), device.torchMode == .off else {
      throw Problem("Luz continua no disponible. Repite sin esta opción.")
    }
    try device.lockForConfiguration()
    defer { device.unlockForConfiguration() }
    try device.setTorchModeOn(level:0.08)
    ownsTorch = true
    beforeTorch = false
    waitForLight = seconds + 0.6
  }
  private var portrait = false
  private var armed = false
  private var earlyDrops = 0
  private var waitingForBias = false
  @Published private(set) var protectedRed = false

  init(research: Bool = false) {
    self.research = research
    super.init()
  }

  private func publish(_ value: State) {
    DispatchQueue.main.async { [weak self] in self?.state = value }
  }

  private func advise(_ value: PreviewLight.Advice) {
    DispatchQueue.main.async { [weak self] in
      guard let self, self.guidance != value else { return }
      self.guidance = value
    }
  }

  private func expireAdviceIfSilent() {
    generation += 1
    let current = generation
    queue.asyncAfter(deadline:.now() + PreviewLight.timeout) { [weak self] in
      guard let self, !self.finished, !self.recordingRequested,
            self.generation == current else { return }
      self.monitor = PreviewLight()
      self.advise(.unavailable)
    }
  }

  func captureOutput(_ output: AVCaptureOutput, didOutput sampleBuffer: CMSampleBuffer,
                     from connection: AVCaptureConnection) {
    guard output === lightOutput, !finished else { return }
    if recordingRequested {
      if armed { appendLab(sampleBuffer) }
      return
    }
    let time = CMSampleBufferGetPresentationTimeStamp(sampleBuffer).seconds
    guard let advice = monitor.observe(at:time, sample: {
      guard let image = CMSampleBufferGetImageBuffer(sampleBuffer) else { return nil }
      return PreviewLight.Sample.read(image)
    }) else { return }
    advise(advice)
    expireAdviceIfSilent()
  }

  func captureOutput(_ output: AVCaptureOutput, didDrop sampleBuffer: CMSampleBuffer,
                     from connection: AVCaptureConnection) {
    guard output === lightOutput && armed else { return }
    if let sensorTake { sensorTake.noteDrop(); return }
    if let regions { regions.noteDrop(); return }
    if let lab { lab.noteDrop() } else { earlyDrops += 1 }
  }

  private func appendLab(_ buffer: CMSampleBuffer) {
    do {
      if sensorTake != nil || directProbe != nil {
        guard let camera = device else { throw CaptureLab.Failure.dimensions }
        let gains = camera.deviceWhiteBalanceGains
        let settings = DirectCapture.Camera(
          seconds:camera.exposureDuration.seconds, iso:Double(camera.iso),
          red:Double(gains.redGain), green:Double(gains.greenGain),
          blue:Double(gains.blueGain), lens:Double(camera.lensPosition),
          locked:camera.exposureMode == .locked && camera.focusMode == .locked &&
                 camera.whiteBalanceMode == .locked)
        if let sensorTake {
          let pts = CMSampleBufferGetPresentationTimeStamp(buffer)
          guard pts.isNumeric else { throw CaptureLab.Failure.timing }
          if sensorStart == nil {
            sensorStart = pts.seconds
            queue.asyncAfter(deadline:.now()+40) { [weak self] in self?.finishLab() }
          }
          if let sensorStart, pts.seconds - sensorStart >= 40 { finishLab(); return }
          if let deadline = waitForLight {
            guard pts.seconds >= deadline else { return }
            waitForLight = nil
          }
          if ownsTorch && (!camera.isTorchActive || !camera.isTorchAvailable || !settings.locked) {
            fail("Se perdió la luz continua o el bloqueo de cámara. Repite sin esta opción.")
            return
          }
          let level = camera.isTorchActive ? Double(camera.torchLevel) : 0
          guard try sensorTake.push(buffer, camera:settings,
            spin:gyro570?.sample(pts,clock:session.synchronizationClock),
            meteringEV:Double(camera.exposureTargetOffset), torch:level)
          else { finishLab(); return }
          if beforeTorch {
            if sensorTake.elapsedUS >= 1_000_000 {
              try sensorTake.separateLight()
              try lightOnce(camera,at:pts.seconds)
            }
            return
          }
          if sensorTake.count == 1 { publish(.recording(Date())) }
          return
        }
        directProbe?.camera = settings
      }
      if let regions {
        guard let camera = device else { throw RegionalCapture.Failure.image }
        let gains = camera.deviceWhiteBalanceGains
        let state = RegionalCapture.Settings(
          exposureSeconds:camera.exposureDuration.seconds, iso:Double(camera.iso),
          redGain:Double(gains.redGain), greenGain:Double(gains.greenGain),
          blueGain:Double(gains.blueGain), lens:Double(camera.lensPosition),
          exposureLocked:camera.exposureMode == .locked, focusLocked:camera.focusMode == .locked,
          whiteBalanceLocked:camera.whiteBalanceMode == .locked)
        guard try regions.push(buffer,settings:state) else { finishLab(); return }
        if regions.count == 1 {
          publish(.recording(Date()))
          queue.asyncAfter(deadline:.now()+40) { [weak self] in self?.finishLab() }
        }
        return
      }
      if lab == nil {
        guard let image = CMSampleBufferGetImageBuffer(buffer), let clip = take else {
          throw CaptureLab.Failure.dimensions
        }
        let w = CVPixelBufferGetWidth(image), h = CVPixelBufferGetHeight(image)
        guard min(w,h) == 1080, max(w,h) == 1920 else { throw CaptureLab.Failure.dimensions }
        var probe: CaptureLab.Probe? = target
        if let directProbe { probe = directProbe }
        if paired {
          guard w == 1080, h == 1920, let pair else { throw CaptureLab.Failure.dimensions }
          probe = pair
        }
        lab = try CaptureLab.Take(url:clip.url, width:w, height:h, probe:probe)
        for _ in 0..<earlyDrops { lab?.noteDrop() }
      }
      guard let lab else { throw CaptureLab.Failure.encoding }
      switch try lab.push(buffer) {
      case .recorded:
        if lab.count == 1 {
          publish(.recording(Date()))
          queue.asyncAfter(deadline:.now()+40) { [weak self] in self?.finishLab() }
        }
      case .waiting: break
      case .limit: finishLab()
      }
    } catch {
      if sensorTake != nil {
        fail(beforeTorch || ownsTorch ? "Falló la referencia de luz. Repite con la yema descubierta o sin luz continua." : "No se pudo leer la señal. Repite con el iPhone en vertical.")
        return
      }
      fail(paired ? "No se pudo guardar la pareja vertical completa. Revisa el espacio disponible antes de reintentar." :
           "No se pudo comparar la misma imagen a 1080p antes y después de comprimir.")
    }
  }

  private func finishLab() {
    guard !finished, armed else { return }
    if let sensorTake {
      armed = false
      publish(.saving)
      stopGuidance()
      releaseSensors()
      session.stopRunning()
      self.sensorTake = nil
      do {
        let signal = try sensorTake.finish()
        finished = true
        publish(.signal564(signal))
      } catch {
        fail("No se completó la serie de cámara. Repite la toma sin interrumpirla.")
      }
      return
    }
    if let regions {
      armed = false
      publish(.saving)
      stopGuidance()
      session.stopRunning()
      self.regions = nil
      do {
        let result = try regions.finishForStudy()
        finished = true
        switch result {
        case .paired(let report): publish(.regional(report))
        case .directOnly(let direct): publish(.directOnly(direct))
        }
      } catch {
        fail("Faltan cuadros emparejados o el códec no respondió. Se descartó la prueba.")
      }
      return
    }
    guard let lab, let clip = take else { return }
    armed = false
    publish(.saving)
    stopGuidance()
    session.stopRunning()
    self.lab = nil
    take = nil
    let probe = target
    target = nil
    let archive = pair
    let direct = directProbe
    directProbe = nil
    lab.finish { [weak self, clip, probe, archive, direct] reading in
      let result = reading.flatMap { report in
        Result { () -> (CaptureLab.Report, DirectCapture.Summary?, DirectSignal564?) in
          try archive?.finalize(report)
          let comparison = try direct?.finish(report)
          // El análisis complementario de reposo no condiciona el informe de 450.
          let signal = direct.flatMap {
            try? DirectSignal564.make($0.source, movie:$0.replay,
                                      dropped:report.dropped, skipped:report.skipped)
          }
          return (report,comparison,signal)
        }
      }
      let export = archive.map { Export(url:$0.url,owner:clip) }
      self?.queue.async { [weak self] in
        guard let self, !self.finished else { return }
        self.pair = nil
        switch result {
        case .success(let (report,comparison,signal)):
          self.finished = true
          if let comparison {
            self.publish(.comparison328(comparison,signal))
          } else {
            self.publish(.report(report,probe?.result(),export))
          }
        case .failure:
          self.fail(self.paired ? "El par está incompleto o no pudo guardarse. Se ha descartado la toma." :
                    "No hay suficientes cuadros emparejados o sus tiempos no coinciden. Repite la prueba.")
        }
      }
    }
  }

  private func stopGuidance() {
    lightOutput?.setSampleBufferDelegate(nil, queue:nil)
    lightOutput?.connection(with:.video)?.isEnabled = false
    lightOutput = nil
    monitor = PreviewLight()
  }

  func prepare() async {
    let granted = await AVCaptureDevice.requestAccess(for: .video)
    guard !Task.isCancelled else { return }
    queue.async {
      guard !self.finished else { return }
      guard granted else {
        self.fail("El acceso a la cámara está desactivado. Puedes habilitarlo en Ajustes o importar un video.")
        return
      }
      do { try self.configure() }
      catch { self.fail((error as? Problem)?.message ?? "No se pudo preparar la cámara trasera.") }
    }
  }

  private func configure() throws {
    guard let camera = AVCaptureDevice.default(.builtInWideAngleCamera, for:.video, position:.back) else {
      throw Problem("La cámara trasera no está disponible. Puedes abrir un video desde Fotos o Archivos.")
    }
    let input = try AVCaptureDeviceInput(device: camera)
    session.beginConfiguration()
    guard session.canAddInput(input), session.canSetSessionPreset(.hd1920x1080) else {
      session.commitConfiguration()
      throw Problem("Esta cámara no admite la configuración de video de Capilar.")
    }
    session.sessionPreset = .hd1920x1080
    session.addInput(input)
    if !research {
      guard session.canAddOutput(output) else {
        session.commitConfiguration()
        throw Problem("No se puede grabar en este momento.")
      }
      session.addOutput(output)
    }
    // La guía es opcional. La salida de grabación siempre tiene prioridad.
    let preview = AVCaptureVideoDataOutput()
    if session.canAddOutput(preview) {
      preview.alwaysDiscardsLateVideoFrames = true
      preview.automaticallyConfiguresOutputBufferDimensions = false
      preview.deliversPreviewSizedOutputBuffers = !research
      session.addOutput(preview)
      lightOutput = preview
    }
    session.commitConfiguration()
    if let lightOutput {
      let bgra = kCVPixelFormatType_32BGRA
      if session.hardwareCost <= 1, lightOutput.availableVideoPixelFormatTypes.contains(bgra),
         let connection = lightOutput.connection(with:.video) {
        if connection.isVideoStabilizationSupported { connection.preferredVideoStabilizationMode = .off }
        if research && connection.isVideoRotationAngleSupported(90) {
          connection.videoRotationAngle = 90
          portrait = true
        }
        lightOutput.videoSettings = [kCVPixelBufferPixelFormatTypeKey as String: bgra]
        lightOutput.setSampleBufferDelegate(self, queue:queue)
      } else {
        session.removeOutput(lightOutput)
        self.lightOutput = nil
      }
    }
    if research {
      guard lightOutput != nil else { throw Problem("Esta cámara no permite comparar cuadros directos.") }
    } else {
      guard let video = output.connection(with:.video), video.isVideoRotationAngleSupported(90) else {
        throw Problem("No se pudo fijar la orientación vertical de la cámara.")
      }
      video.videoRotationAngle = 90
      if video.isVideoStabilizationSupported { video.preferredVideoStabilizationMode = .off }
      if output.availableVideoCodecTypes.contains(.h264) {
        output.setOutputSettings([AVVideoCodecKey:AVVideoCodecType.h264], for:video)
      }
      output.maxRecordedDuration = CMTime(value: 40,timescale: 1)
    }
    try camera.lockForConfiguration()
    do {
      defer { camera.unlockForConfiguration() }
      guard camera.activeFormat.videoSupportedFrameRateRanges.contains(where: {
        $0.minFrameRate <= 30 && $0.maxFrameRate >= 30
      }) else { throw Problem("No se pudo fijar la captura a 30 cuadros por segundo.") }
      if camera.activeFormat.isVideoHDRSupported {
        camera.automaticallyAdjustsVideoHDREnabled = false
        camera.isVideoHDREnabled = false
      }
      camera.activeVideoMinFrameDuration = CMTime(value:1,timescale:30)
      camera.activeVideoMaxFrameDuration = CMTime(value:1,timescale:30)
      if camera.isFocusModeSupported(.continuousAutoFocus) { camera.focusMode = .continuousAutoFocus }
      if camera.isExposureModeSupported(.continuousAutoExposure) { camera.exposureMode = .continuousAutoExposure }
      if camera.isWhiteBalanceModeSupported(.continuousAutoWhiteBalance) {
        camera.whiteBalanceMode = .continuousAutoWhiteBalance
      }
    }
    device = camera
    session.startRunning()
    guard session.isRunning else { throw Problem("La cámara no pudo iniciar la vista previa.") }
    if lightOutput == nil { advise(.unavailable) }
    else { expireAdviceIfSilent() }
    publish(.ready)
  }

  func start(mode: LabMode = .fixed, protectRed: Bool = false, beacon: Bool = false, steady: Bool = false, gyro: Bool = false) {
    queue.async {
      guard !self.finished, !self.recordingRequested, self.session.isRunning else { return }
      self.recordingRequested = true
      if self.research && mode == .temporal { self.target = OpticalTarget() }
      if self.research && mode == .signal564 {
        self.sensorTake = DirectSignal564.Take(sensors:true)
        self.beforeTorch = steady
        if gyro { self.gyro570 = Gyro570(); self.gyro570?.start() }
      }
      if self.research && mode == .direct { self.directProbe = DirectCapture() }
      self.paired = self.research && mode == .paired
      self.useRegions = self.research && mode == .regional
      self.useBeacon = self.useRegions && beacon
      if (self.paired || self.useRegions || self.directProbe != nil || self.sensorTake != nil) && !self.portrait {
        self.fail("Esta cámara no permite obtener cuadros verticales para esta prueba.")
        return
      }
      self.publish(.locking)
      if protectRed, mode != .temporal, let camera = self.device,
         camera.exposureMode == .continuousAutoExposure, !camera.isAdjustingExposure,
         let bias = self.monitor.proposedBias(current:camera.exposureTargetBias,
                                              minimum:camera.minExposureTargetBias,
                                              maximum:camera.maxExposureTargetBias) {
        self.applyBias(bias, camera:camera)
      } else {
        self.beginLock()
      }
    }
  }

  private func beginLock() {
    if !research { stopGuidance() }
    settle(tries:30)
  }

  private func applyBias(_ bias: Float, camera: AVCaptureDevice) {
    do {
      try camera.lockForConfiguration()
      defer { camera.unlockForConfiguration() }
      waitingForBias = true
      camera.setExposureTargetBias(bias) { [weak self] time in
        self?.queue.async { [weak self] in
          guard let self, !self.finished, self.waitingForBias else { return }
          self.waitingForBias = false
          guard time.isValid, let camera = self.device, abs(camera.exposureTargetBias - bias) < 0.05 else {
            self.fail("No se confirmó la exposición. Repite sin la protección del rojo.")
            return
          }
          DispatchQueue.main.async { [weak self] in self?.protectedRed = true }
          self.beginLock()
        }
      }
      queue.asyncAfter(deadline:.now()+2) { [weak self] in
        guard let self, !self.finished, self.waitingForBias else { return }
        self.waitingForBias = false
        self.fail("La cámara tardó en ajustar la luz. Repite sin la protección del rojo.")
      }
    } catch {
      fail("No se pudo ajustar la exposición antes de grabar.")
    }
  }

  private func settle(tries: Int) {
    guard !finished, let camera = device else { return }
    if camera.isAdjustingExposure || camera.isAdjustingWhiteBalance || camera.isAdjustingFocus {
      guard tries > 0 else {
        fail("El enfoque o la luz siguen cambiando. Apoya el teléfono y vuelve a encuadrar.")
        return
      }
      queue.asyncAfter(deadline:.now()+0.1) { self.settle(tries:tries-1) }
      return
    }
    do {
      try camera.lockForConfiguration()
      do {
        defer { camera.unlockForConfiguration() }
        guard camera.isExposureModeSupported(.locked), camera.isWhiteBalanceModeSupported(.locked),
              camera.isFocusModeSupported(.locked) else {
          throw Problem("No se pudieron fijar la luz, el balance de blancos y el enfoque. Usa un video original.")
        }
        camera.exposureMode = .locked
        camera.whiteBalanceMode = .locked
        camera.focusMode = .locked
      }
      if useRegions {
        regions = try RegionalCapture.Take(sync:useBeacon,compareCore:useBeacon)
      } else if sensorTake == nil {
        take = try PhoneMovie.fresh(.camera)
      }
      if research {
        if paired || directProbe != nil, let clip = take {
          try FileManager.default.setAttributes([.protectionKey: FileProtectionType.complete],
                                                ofItemAtPath:clip.url.deletingLastPathComponent().path)
          if paired { pair = try PairedCapture(movie:clip.url) }
        }
        armed = true
        queue.asyncAfter(deadline:.now()+3) { [weak self] in
          guard let self, self.armed, (self.sensorTake?.count ?? self.regions?.count ?? self.lab?.count ?? 0) == 0 else { return }
          self.fail("La cámara no entregó cuadros a tiempo. Repite la prueba.")
        }
      } else {
        guard let take else { throw CaptureLab.Failure.encoding }
        output.startRecording(to:take.url, recordingDelegate:self)
      }
    } catch { fail((error as? Problem)?.message ?? "No se pudo iniciar la grabación.") }
  }

  func fileOutput(_ output: AVCaptureFileOutput, didStartRecordingTo url: URL,
                  from connections: [AVCaptureConnection]) {
    queue.async {
      guard !self.finished else { if output.isRecording { output.stopRecording() }; return }
      self.publish(.recording(Date()))
    }
  }

  func stop() {
    queue.async {
      if self.research { self.finishLab(); return }
      guard !self.finished, self.output.isRecording else { return }
      self.publish(.saving)
      self.output.stopRecording()
    }
  }

  func fileOutput(_ output: AVCaptureFileOutput, didFinishRecordingTo url: URL,
                  from connections: [AVCaptureConnection], error: Error?) {
    queue.async {
      defer { self.take = nil }
      guard !self.finished else { return }
      if let failure = error as NSError? {
        let limit = failure.domain == AVFoundationErrorDomain &&
          failure.code == AVError.maximumDurationReached.rawValue &&
          (failure.userInfo[AVErrorRecordingSuccessfullyFinishedKey] as? Bool == true)
        guard limit else { self.fail("La grabación se interrumpió. Descarta la toma y vuelve a intentarlo."); return }
      }
      guard let clip = self.take, clip.url == url else { self.fail("No se encontró la toma."); return }
      self.finished = true
      self.session.stopRunning()
      self.publish(.complete(clip))
    }
  }

  private func fail(_ reason: String?) {
    guard !finished else { return }
    finished = true
    armed = false
    target = nil
    regions?.cancel()
    regions = nil
    pair?.cancel()
    pair = nil
    directProbe = nil
    releaseSensors()
    sensorTake = nil
    lab?.cancel()
    lab = nil
    if research { take = nil }
    stopGuidance()
    if output.isRecording { output.stopRecording() }
    if session.isRunning { session.stopRunning() }
    if let reason { publish(.failed(reason)) }
  }

  func interrupt(showReason: Bool) {
    queue.async {
      self.fail(showReason ? "Se interrumpió la cámara. Vuelve al inicio para hacer otra toma." : nil)
    }
  }
}
#endif

#if os(iOS)
private final class CameraLayer: UIView {
  override class var layerClass: AnyClass { AVCaptureVideoPreviewLayer.self }
  var preview: AVCaptureVideoPreviewLayer { layer as! AVCaptureVideoPreviewLayer }
}

private struct LivePreview: UIViewRepresentable {
  let session: AVCaptureSession
  func makeUIView(context: Context) -> CameraLayer {
    let view = CameraLayer()
    view.preview.videoGravity = .resizeAspect
    view.preview.session = session
    if let connection = view.preview.connection, connection.isVideoRotationAngleSupported(90) {
      connection.videoRotationAngle = 90
    }
    return view
  }
  func updateUIView(_ view: CameraLayer, context: Context) {}
  static func dismantleUIView(_ view: CameraLayer, coordinator: ()) { view.preview.session = nil }
}

private struct ExportPair: UIViewControllerRepresentable {
  let item: Recorder.Export
  func makeUIViewController(context: Context) -> UIDocumentPickerViewController {
    UIDocumentPickerViewController(forExporting:[item.url],asCopy:true)
  }
  func updateUIViewController(_ picker: UIDocumentPickerViewController, context: Context) {}
}

struct RecordingView: View {
  let finish: (PhoneMovie?) -> Void
  @StateObject private var camera: Recorder
  init(research: Bool = false, finish: @escaping (PhoneMovie?) -> Void) {
    self.finish = finish
    _mode = State(initialValue:research ? .signal564 : .fixed)
    _camera = StateObject(wrappedValue: Recorder(research:research))
  }
  @Environment(\.scenePhase) private var scene
  @State private var previousIdle = false
  @State private var closed = false
  @State private var mode: Recorder.LabMode
  @State private var protectRed = false
  @State private var beacon = false
  @State private var steady = false
  @State private var gyro = true
  @State private var exportWarning = false
  @State private var exportPicker = false
  private var completeReport: Bool {
    switch camera.state {
    case .report, .regional, .directOnly, .comparison328, .signal564: return true
    default: return false
    }
  }
  var body: some View {
    VStack(spacing:12) {
      HStack {
        Button {
          end(nil)
        } label: {
          if completeReport { Text("Cerrar") } else { Text("Cancelar") }
        }.frame(minHeight:44)
        Spacer()
        Text(camera.research ? "Prueba de cámara" : "Pulpejo").font(.headline)
        Spacer()
        if completeReport {
          Image(systemName:"checkmark.circle")
        } else {
          Label("40 s",systemImage:"timer").font(.subheadline)
        }
      }
      if case .failed(let reason) = camera.state {
        Spacer()
        Image(systemName:"video.slash").font(.largeTitle)
        Text(reason).multilineTextAlignment(.center)
        Button("Volver al inicio") { end(nil) }.buttonStyle(WideAction(light:true))
        Spacer()
      } else if case .signal564(let signal) = camera.state {
        ScrollView {
          DirectSignalPanel(signal:signal)
          Button("Volver al inicio") { end(nil) }.buttonStyle(WideAction(light:true))
        }
      } else if case .comparison328(let summary,let signal) = camera.state {
        DirectPanel(summary:summary, signal:signal) { end(nil) }
      } else if case .directOnly(let data) = camera.state {
        DirectOnlyPanel(data:data)
      } else if case .regional(let report) = camera.state {
        RegionalReport(report:report) { end(nil) }
      } else if case .report(let report,let timing,let item) = camera.state {
        comparison(report,timing,item)
      } else {
        GeometryReader { geo in
          let height = min(geo.size.height,geo.size.width*16/9)
          let width = height*9/16
          ZStack {
            if case .waiting = camera.state {
              ProgressView().tint(.white)
            } else {
              LivePreview(session:camera.session).frame(width:width,height:height)
              FocusCorners().stroke(Palette.jade,style:StrokeStyle(lineWidth:3,lineCap:.round))
                .frame(width:width*0.65,height:height*0.52).shadow(radius:3)
              if mode == .direct || mode == .signal564, case .ready = camera.state {
                DirectReticle564(width: width, includeRing: mode == .signal564)
              }
              if camera.research && mode == .regional {
                if beacon {
                  let side = width * (2 * RegionalCapture.halfSide)
                  Rectangle().stroke(Color.cyan,lineWidth:2)
                    .frame(width:side,height:side)
                    .offset(x:width*RegionalCapture.beacon.dx)
                    .accessibilityHidden(true)
                }
                ForEach(RegionalCapture.regions.indices, id:\.self) { i in
                  let region = RegionalCapture.regions[i]
                  let side = width * (2 * RegionalCapture.halfSide)
                  Rectangle().stroke(i < 5 ? Color.white : Color.yellow, lineWidth:1.5)
                    .frame(width:side,height:side)
                    .offset(x:width*region.dx,y:width*region.dy)
                    .accessibilityHidden(true)
                }
              }
              if case .ready = camera.state {
                let diameter = width * PreviewLight.diameterFraction
                Circle().stroke(camera.guidance.warning ? Color.yellow : Color.white,
                                style:StrokeStyle(lineWidth:2,dash:[5,4]))
                  .frame(width:diameter,height:diameter).shadow(radius:2)
                  .accessibilityHidden(true)
              }
            }
          }.frame(maxWidth:.infinity,maxHeight:.infinity)
        }.background(.black,in:RoundedRectangle(cornerRadius:20)).clipped()
        controls
      }
    }.padding(.horizontal,18).padding(.bottom,12)
      .background(Palette.ink.ignoresSafeArea()).foregroundStyle(.white)
      .overlay {
        if (mode == .paired || mode == .regional || mode == .direct || mode == .signal564) && scene != .active {
          Palette.ink.ignoresSafeArea().overlay(Image(systemName:"lock.fill"))
        }
      }
      .task { await camera.prepare() }
      .onAppear {
        previousIdle = UIApplication.shared.isIdleTimerDisabled
        UIApplication.shared.isIdleTimerDisabled = true
      }
      .onDisappear {
        UIApplication.shared.isIdleTimerDisabled = previousIdle
        camera.interrupt(showReason:false)
      }
      .onChange(of: scene) { _, phase in
        if phase == .background { camera.interrupt(showReason:true) }
      }
      .onReceive(NotificationCenter.default.publisher(for:AVCaptureSession.wasInterruptedNotification,
                                                     object:camera.session)) { _ in
        camera.interrupt(showReason:true)
      }
      .onReceive(NotificationCenter.default.publisher(for:AVCaptureSession.runtimeErrorNotification,
                                                     object:camera.session)) { _ in
        camera.interrupt(showReason:true)
      }
      .onReceive(camera.$state) { value in
        if case .complete(let movie) = value { end(movie) }
      }
  }

  private func end(_ movie: PhoneMovie?) {
    guard !closed else { return }
    closed = true
    camera.interrupt(showReason:false)
    finish(movie)
  }

  @ViewBuilder private func timingResult(_ title: String, _ outcome: OpticalTarget.Outcome) -> some View {
    VStack(alignment:.leading,spacing:5) {
      Text(title).font(.headline)
      switch outcome {
      case .failure(let reason):
        Text("Sin tiempo · " + reason.rawValue).foregroundStyle(Color.yellow)
      case .success(let reading):
        Text(reading.t90.formatted(.number.precision(.fractionLength(2))) + " s")
          .font(.title.bold().monospacedDigit()).foregroundStyle(Palette.jade)
        Text("\(reading.zones) de 12 zonas · Dispersión de cruces \(reading.spread.formatted(.number.precision(.fractionLength(2)))) s")
        Text("Inicio a los \(reading.start.formatted(.number.precision(.fractionLength(2)))) s · Desplazamiento de hasta \(Int(reading.excursion.rounded())) px")
        Text("Amplitud de rojo menos verde · \(reading.amplitude.formatted(.number.precision(.fractionLength(1)))) niveles")
      }
    }.font(.footnote)
  }

  private func comparison(_ report: CaptureLab.Report, _ timing: OpticalTarget.Comparison?,
                          _ item: Recorder.Export?) -> some View {
    func number(_ n: Double) -> String { n.formatted(.number.precision(.fractionLength(3))) }
    return ScrollView {
      VStack(alignment:.leading,spacing:16) {
        if let item {
          Text("Par de investigación 162").font(.title2.bold())
          Text("Incluye todo el encuadre del MOV y dos secuencias de color a 144 × 256. El tiempo de relleno no se calcula aquí. Si cierras sin exportar, se descarta la toma.")
          if report.gaps + report.skipped + report.dropped > 0 {
            Text("Hay interrupciones en la captura. Consulta los descartes y saltos antes de usarla.").foregroundStyle(.yellow)
          }
          Button("Guardar copia del par…") { exportWarning = true }
            .buttonStyle(WideAction(light:true))
            .confirmationDialog("La copia incluye el video completo sin cifrado propio. Archivos puede sincronizar con la nube. Para conservarlo solo en el dispositivo elige En mi iPhone.",
                                isPresented:$exportWarning,titleVisibility:.visible) {
              Button("Elegir destino en Archivos") { exportPicker = true }
              Button("Cancelar",role:.cancel) {}
            }
            .sheet(isPresented:$exportPicker) { ExportPair(item:item) }
          Divider().overlay(.white)
        }
        if let timing {
          Text("T90 del patrón 156").font(.title2.bold())
          Text("Solo para el disco de prueba. El punto central marca el inicio. No mide el relleno capilar.").font(.callout)
          timingResult("Antes de comprimir",timing.direct)
          timingResult("Después de leer el MOV",timing.movie)
          if case .success(let mov) = timing.movie, mov.t90 != mov.rawT90 {
            LabeledContent("Cruce MOV sin ajuste",value:number(mov.rawT90)+" s")
            Text("El tiempo ajustado usa la curva exponencial del disco.").font(.footnote)
            if case .success(let direct) = timing.direct, timing.difference != nil {
              LabeledContent("Diferencia sin ajuste",value:number(mov.rawT90-direct.t90)+" s")
              if abs(mov.rawT90-direct.t90) >= 0.5 {
                Text("El MOV desplazó el cruce al menos 0,5 s.").foregroundStyle(.yellow)
              }
            }
          }
          if let delta = timing.difference {
            LabeledContent("MOV menos directo",value:number(delta) + " s").bold()
          } else {
            Text("No se puede comparar el T90 de ambas señales.").font(.footnote)
          }
          Group {
            LabeledContent("Cuadros con disco en ambas lecturas",value:"\(timing.paired) de \(timing.total)")
            if let shift = timing.centerShift {
              LabeledContent("Diferencia máxima de centro",value:number(shift)+" px")
            }
            if let error = timing.temporalError {
              LabeledContent("Error medio de contraste en el disco",value:number(error))
            }
          }.font(.footnote)
          Divider().overlay(.white)
        }
        Text("¿Cuánto cambia el color?").font(.title2.bold())
        Text("Comparamos \(report.matched) cuadros en 13 zonas fijas del centro. El color de cada canal se mide de 0 a 255.")
        Group {
          LabeledContent("Diferencia media",value:number(report.meanError))
          LabeledContent("Máxima en una zona",value:number(report.peakError))
          LabeledContent("Rojo",value:number(report.channelError.x))
          LabeledContent("Verde",value:number(report.channelError.y))
          LabeledContent("Azul",value:number(report.channelError.z))
        }.monospacedDigit().foregroundStyle(Palette.jade)
        Text("Rojo menos verde").font(.headline)
        Text("El sesgo indica cuánto aumenta o disminuye el contraste en el video guardado. La variación muestra si ese error cambia durante la toma.").font(.footnote)
        Group {
          LabeledContent("Sesgo medio",value:number(report.chromaBias))
          LabeledContent("Variación en la peor zona",value:number(report.worstChromaSpread))
          LabeledContent("Error del cambio entre cuadros",value:number(report.chromaChangeError))
          Divider().overlay(.white)
          LabeledContent("Desfase máximo",value:number(report.maxOffsetMS) + " ms")
          LabeledContent("Descartes de la cámara",value:String(report.dropped))
          LabeledContent("Omisiones del codificador",value:String(report.skipped))
          LabeledContent("Saltos de más de 50 ms",value:String(report.gaps))
        }.monospacedDigit().foregroundStyle(Palette.jade)
        Text("Esta comparación incluye las conversiones de color y la compresión H.264. Las zonas pueden contener cualquier objeto. No estima el relleno capilar.").font(.footnote)
        Button("Volver al inicio") { end(nil) }.buttonStyle(WideAction(light:true))
      }
    }
  }

  private var startTitle: String {
    guard camera.research else { return "Fijar luz y grabar" }
    switch mode {
    case .signal564: return "Capturar señal sin video"
    case .direct: return "Comparar captura directa"
    case .regional: return "Fijar luz y medir señales"
    case .paired: return "Fijar luz y grabar par"
    case .fixed, .temporal: return "Fijar luz y comparar"
    }
  }

  @ViewBuilder private var controls: some View {
    switch camera.state {
    case .ready:
      VStack(spacing:6) {
        if camera.research {
          Picker("Prueba de cámara",selection:$mode) {
            Text("Directa 570 · sin video").tag(Recorder.LabMode.signal564)
            Text("Directa 450").tag(Recorder.LabMode.direct)
            Text("Color fijo").tag(Recorder.LabMode.fixed)
            Text("Patrón 156").tag(Recorder.LabMode.temporal)
            Text("Pulpejo 162").tag(Recorder.LabMode.paired)
            Text("Señales 256").tag(Recorder.LabMode.regional)
          }.pickerStyle(.menu).tint(.white).environment(\.colorScheme,.dark)
        }
        if mode == .direct || mode == .signal564 {
          if mode == .signal564 {
            Toggle("Giro del teléfono", isOn:$gyro).font(.footnote).tint(Palette.jade)
            Toggle("Luz continua de prueba", isOn:$steady).font(.footnote).tint(Palette.jade)
          }
          Text(mode == .signal564
               ? (steady ? "Se encenderá una vez antes de medir. " : "") + "Centra la yema en los círculos. Espera 2 s desde «Midiendo color» antes de presionar. Tras soltar, deja 10 s sin moverte. Sin video ni T90. Solo con autorización."
               : "Centra la yema descubierta en los 13 puntos. Deja 1–2 s antes de presionar y al menos 10 s tras soltar. Se compara el color con el MOV temporal, que se borra al terminar. Solo con autorización.").font(.footnote)
          Label(camera.guidance.message,systemImage:camera.guidance.warning ? "exclamationmark.triangle" : "sun.max")
            .font(.footnote).foregroundStyle(camera.guidance.warning ? Color.yellow : Palette.jade)
        } else if mode == .temporal {
          Text("Centra el disco del patrón 156 en otra pantalla. Inicia la grabación antes de activar el patrón. No uses un dedo.").font(.callout)
        } else if mode == .regional {
          Toggle("Baliza de referencia · 268",isOn:$beacon)
            .font(.footnote).tint(Palette.jade)
          Text(beacon
               ? "Solo para banco óptico. Alinea las siete zonas del patrón y la baliza con el cuadro celeste. Inicia los pulsos al ver Grabando."
               : "Centra la yema en los cinco cuadrados blancos y orienta la falange hacia los dos amarillos. Solo se conservan señales numéricas.").font(.callout)
        } else if mode == .paired {
          Text("Solo con autorización y sin identificadores. Centra la yema en vertical. Se conserva todo el encuadre para exportación opcional, hasta 666 MB.").font(.callout)
        } else {
          Text(camera.research ? "Centra un objeto de color. Compararemos 13 zonas fijas antes y después de comprimir. La toma se descarta." :
                "Centra la yema en el círculo y deja visible el primer pliegue.")
            .font(.callout)
          Label(camera.guidance.message,
                systemImage:camera.guidance.warning ? "exclamationmark.triangle" : "sun.max")
            .font(.subheadline.weight(.medium)).lineLimit(2...)
            .foregroundStyle(camera.guidance.warning ? Color.yellow : Palette.jade)
        }
        if mode != .temporal {
          Toggle("Proteger el rojo al grabar · experimental", isOn:$protectRed)
            .font(.footnote).tint(Palette.jade)
            .accessibilityHint("Baja la exposición hasta medio paso si el rojo está al límite y hay suficiente luz.")
        }
      }.multilineTextAlignment(.center)
      Button { camera.start(mode:mode, protectRed:protectRed, beacon:beacon, steady:steady, gyro:gyro) } label: {
        Label(startTitle,systemImage:"record.circle")
      }.buttonStyle(WideAction(light:true))
    case .recording(let start):
      TimelineView(.periodic(from:start,by:0.2)) { clock in
        let elapsed = max(0,clock.date.timeIntervalSince(start))
        VStack(spacing:8) {
          Label(mode == .signal564 ? "Midiendo color · \(Int(elapsed)) s" : "Grabando · \(Int(elapsed)) s",systemImage:"record.circle.fill")
            .font(.headline.monospacedDigit()).foregroundStyle(Palette.jade)
          if camera.protectedRed {
            Text("Exposición reducida antes de grabar").font(.footnote)
          }
          Text(mode == .regional && beacon ? "Inicia la baliza. Mantén el patrón encuadrado y detén la prueba cuando terminen los pulsos." :
                mode == .temporal ? "Activa el patrón una vez. Espera a que diga «Fin» y detén la grabación." : camera.research && mode == .fixed ? "Mantén la cámara fija. Mueve el objeto lentamente dentro del encuadre." : elapsed < 2 ? "Mantén el pulpejo descubierto." :
                "Aplica la presión. Tras soltar, espera 10 s o 15 s si el color sigue cambiando.")
            .font(.subheadline).multilineTextAlignment(.center)
        }
      }
      Button { camera.stop() } label: {
        Label(mode == .signal564 ? "Detener y revisar señal" : camera.research ? "Detener y comparar" : "Detener y analizar",systemImage:"stop.fill")
      }.buttonStyle(WideAction(light:true))
    case .locking: Text(mode == .signal564 && steady ? "Calibrando la luz. Mantén la yema libre…" : "Fijando luz y enfoque…")
    case .saving, .complete: Text(mode == .signal564 ? "Revisando señal…" : camera.research ? "Comparando cuadros…" : "Preparando la lectura…")
    default: Text("Preparando la cámara…")
    }
  }
}
#endif

#if os(iOS)
import UniformTypeIdentifiers

private struct DirectOnlyDocument: FileDocument {
  static var readableContentTypes: [UTType] { [.json] }
  let series: RegionalCapture.Unpaired
  init(_ series:RegionalCapture.Unpaired) { self.series = series }
  init(configuration:ReadConfiguration) throws { throw CocoaError(.fileReadUnsupportedScheme) }
  func fileWrapper(configuration:WriteConfiguration) throws -> FileWrapper {
    FileWrapper(regularFileWithContents:try JSONEncoder().encode(series))
  }
}

private struct DirectOnlyPanel: View {
  let data: RegionalCapture.Unpaired
  @State private var warning = false
  @State private var exporting = false
  @State private var message = ""

  var body: some View {
    ScrollView {
      VStack(alignment:.leading,spacing:14) {
        Text("Solo señal directa").font(.title2.bold())
        Text("No se pudo obtener un par H.264 completo. La comparación quedó descartada. Para comparar las dos vías, repite la toma.").foregroundStyle(.yellow)
        LabeledContent("Cuadros directos",value:String(data.direct.count))
        LabeledContent("Descartes de cámara",value:String(data.cameraDrops))
        Text("Se conservan temporalmente las medias de color y los ajustes de cámara. No se verificó la sincronización externa. Cierra para descartar los datos.")
        Button("Guardar solo señal directa…") { warning = true }.buttonStyle(WideAction(light:true))
          .confirmationDialog("Son señales sensibles. Guarda únicamente con autorización y elige En mi iPhone para mantenerlas en el dispositivo.",
                              isPresented:$warning,titleVisibility:.visible) {
            Button("Elegir destino") { exporting = true }
            Button("Cancelar",role:.cancel) {}
          }
          .fileExporter(isPresented:$exporting,document:DirectOnlyDocument(data),contentType:.json,
                        defaultFilename:"Solo-directa-271") { result in
            switch result {
            case .success: message = "Se guardó la señal directa."
            case .failure: message = "No se guardó el archivo."
            }
          }
        if !message.isEmpty { Text(message) }
      }
    }
  }
}

private struct RegionalDocument: FileDocument {
  static var readableContentTypes: [UTType] { [.json] }
  let report: RegionalCapture.Report
  init(_ report: RegionalCapture.Report) { self.report = report }
  init(configuration: ReadConfiguration) throws { throw CocoaError(.fileReadUnsupportedScheme) }
  func fileWrapper(configuration: WriteConfiguration) throws -> FileWrapper {
    let encoder = JSONEncoder()
    encoder.outputFormatting = [.sortedKeys]
    return FileWrapper(regularFileWithContents:try encoder.encode(report))
  }
}

private struct RegionalReport: View {
  let report: RegionalCapture.Report
  let close: () -> Void
  @State private var warning = false
  @State private var exporting = false
  @State private var message = ""

  @State private var study: RegionalStudy.Summary?
  private let pairSummary: RegionalStudy.PairSummary
  private let centerRing, nearFar: RegionalCapture.Statistics

  init(report: RegionalCapture.Report, close: @escaping () -> Void) {
    self.report = report
    self.close = close
    pairSummary = RegionalStudy.PairSummary(report)
    centerRing = RegionalCapture.Spatial.centerRing.analyze(report)
    nearFar = RegionalCapture.Spatial.nearFar.analyze(report)
  }

  private func number(_ x: Double, digits: Int = 4) -> String {
    x.formatted(.number.precision(.fractionLength(digits)))
  }

  @ViewBuilder private func block(_ title:String, _ stats:RegionalCapture.Statistics) -> some View {
    VStack(alignment:.leading,spacing:7) {
      Text(title).font(.headline)
      LabeledContent("Pares con verde utilizable",value:"\(stats.valid) de \(report.direct.count)")
      if let mae = stats.meanAbsoluteError {
        LabeledContent("Error medio absoluto",value:number(mae))
      }
      LabeledContent("Cambios evaluables",value:"\(stats.informative) de \(stats.windows)")
      if stats.informative > 0 {
        LabeledContent("Atenuación de 25 % o más",value:String(stats.weakened))
        LabeledContent("Inversiones de signo",value:String(stats.reversed))
        if let loss = stats.worst {
          let a = number(Double(loss.fromUS)/1e6,digits:3)
          let b = number(Double(loss.toUS)/1e6,digits:3)
          Text("Mayor pérdida entre \(a) y \(b) s desde el inicio de la toma.").foregroundStyle(Palette.jade)
          LabeledContent("Cambio directo",value:number(loss.direct))
          LabeledContent("Cambio tras H.264",value:number(loss.decoded))
        }
      } else {
        Text("Sin cambios suficientes para estimar la pérdida de contraste.").foregroundStyle(.yellow)
      }
    }.font(.footnote).monospacedDigit()
  }

  var body: some View {
    ScrollView {
      VStack(alignment:.leading,spacing:15) {
        Text("Señales regionales 256").font(.title2.bold())
        Text("Contraste del verde en cinco zonas centrales respecto de cada testigo amarillo. Las zonas son fijas. La presión, el movimiento y el brillo también cambian la señal. No mide el tiempo de relleno.").font(.callout)
        Text("Se compara el mismo cuadro antes de comprimir y tras decodificar H.264 en memoria. Los ajustes corresponden a la cámara al recibir cada cuadro.").font(.footnote)
        Group {
          LabeledContent("Cuadros emparejados",value:String(report.direct.count))
          LabeledContent("Desfase máximo",value:"\(report.maximumOffsetUS) µs")
          LabeledContent("Cuadros descartados",value:String(report.cameraDrops))
          LabeledContent("Saltos mayores de 50 ms",value:String(report.gaps))
          LabeledContent("Bloqueo sin confirmar",value:String(report.unlocked))
          LabeledContent("Rojo cerca del máximo",value:String(report.redWarnings))
        }.font(.footnote).monospacedDigit()
        if report.unlocked + report.gaps + report.cameraDrops > 0 {
          Text("Revisa la continuidad y el bloqueo antes de usar estas señales.").foregroundStyle(.yellow)
        }
        Divider().overlay(.white)
        if report.direct.first?.beaconGreen != nil {
          InstrumentPanel(report:report,study:$study)
          Divider().overlay(.white)
        }
        Text("Contrastes locales · 262").font(.headline)
        Text("El anillo reúne los cuatro cuadros blancos alrededor del centro. Los testigos amarillos se comparan también entre sí. Un cambio puede deberse al desplazamiento del dedo o de la luz.").font(.footnote)
        block("Centro frente al anillo",centerRing)
        block("Testigo cercano frente al lejano",nearFar)
        Divider().overlay(.white)
        block("Testigo cercano",report.near)
        block("Testigo lejano",report.far)
        Text("Cada cambio cubre unos 250 ms. Se incluye si el cambio directo alcanza 0,010 en contraste logarítmico. Las inversiones también cuentan como atenuación. Los intervalos se superponen.").font(.footnote)
        Divider().overlay(.white)
        StudyExportButton(pair:pairSummary,study:study)
        Divider().overlay(.white)
        Text("El archivo completo conserva promedios de color, recuentos de saturación, tiempos relativos y ajustes. Al cerrar se descarta la toma.").font(.footnote)
        Button("Guardar señales en JSON…") { warning = true }.buttonStyle(WideAction(light:true))
          .confirmationDialog("El archivo incluye datos de la toma. Archivos puede sincronizar con la nube. Para conservarlo local elige En mi iPhone.",isPresented:$warning,titleVisibility:.visible) {
            Button("Elegir destino") { exporting = true }
            Button("Cancelar",role:.cancel) {}
          }
          .fileExporter(isPresented:$exporting,document:RegionalDocument(report),contentType:.json,
                        defaultFilename:"Capilar-256") { result in
            switch result {
            case .success: message = "Se guardaron las señales."
            case .failure: message = "No se guardó el archivo. Puedes volver a intentarlo."
            }
          }
        if !message.isEmpty { Text(message).font(.footnote) }
        Button("Volver al inicio",action:close).buttonStyle(WideAction(light:true))
      }
    }
  }
}

private struct InstrumentPanel: View {
  let report: RegionalCapture.Report
  @Binding var study: RegionalStudy.Summary?
  private struct Header: Decodable { let schema:String }
  private enum Readout: Sendable {
    case color(RegionalReference.Result,RegionalStudy.Summary?)
    case time(RegionalPhotometer.Summary,RegionalPhotometer.Source)
  }
  @State private var photometer:(RegionalPhotometer.Summary,RegionalPhotometer.Source)?
  @State private var choosing = false
  @State private var busy = false
  @State private var output: RegionalReference.Result?
  @State private var error = ""

  private func number(_ x:Double, _ digits:Int = 5) -> String {
    x.formatted(.number.precision(.fractionLength(digits)))
  }

  private func load(_ url:URL) {
    output = nil
    photometer = nil
    study = nil
    error = ""
    busy = true
    Task {
      defer { busy = false }
      do {
        let result = try await Task.detached(priority:.utility) { [report] () throws -> Readout in
          let access = url.startAccessingSecurityScopedResource()
          defer { if access { url.stopAccessingSecurityScopedResource() } }
          let bytes = try RegionalReference.read(url)
          let decoder = JSONDecoder()
          if try decoder.decode(Header.self,from:bytes).schema=="capilar-photodiode-280" {
            let sensor=try decoder.decode(RegionalPhotometer.Source.self,from:bytes)
            return .time(try RegionalPhotometer.compare(report,sensor),sensor)
          }
          let source = try decoder.decode(RegionalReference.Source.self,from:bytes)
          let analysis = try RegionalStudy.inspect(report,source)
          return .color(analysis.0,analysis.1)
        }.value
        switch result {
        case .time(let x,let y): photometer=(x,y)
        case .color(let x,let y): output=x; study=y
        }
      } catch let failure as RegionalPhotometer.Failure {
        self.error = failure.localizedDescription
      } catch let failure as RegionalReference.Failure {
        self.error = failure.localizedDescription
      } catch {
        self.error = "No se pudo leer el patrón. Comprueba el formato 268 o 280 y el acceso al archivo."
      }
    }
  }

  private func block(_ metric:RegionalReference.Metric) -> some View {
    let titles = ["center":"Centro", "ring":"Anillo", "centerRing":"Centro frente al anillo",
                  "nearFar":"Testigo cercano frente al lejano"]
    return VStack(alignment:.leading,spacing:5) {
      Text(titles[metric.region] ?? metric.region).font(.subheadline.bold())
      LabeledContent("Directa frente a externa",value:number(metric.directError))
      LabeledContent("H.264 frente a externa",value:number(metric.decodedError))
      LabeledContent("Directa frente a H.264",value:number(metric.codecError))
      LabeledContent("Sensibilidad al reloj",value:number(metric.clockSensitivity))
    }
  }

  var body: some View {
    VStack(alignment:.leading,spacing:10) {
      Text("Banco óptico · 268 y 280").font(.headline)
      Text("Elige el JSON del instrumento calibrado que registró las siete zonas y los pulsos, o el del patrón de pantalla para revisar solo el reloj. Se añade el verde de la baliza y del núcleo de cada zona.")
      Text("Para medir el desfase de cámara con un patrón de luz, elige el JSON 280 del fotodiodo con baliza y disparo eléctrico.")
      Button("Comparar con referencia externa…") { choosing = true }
        .buttonStyle(WideAction(light:true)).disabled(busy)
        .fileImporter(isPresented:$choosing,allowedContentTypes:[.json]) { selection in
          switch selection {
          case .success(let url): load(url)
          case .failure: error = "No se seleccionó una referencia."; output = nil; study = nil; photometer = nil
          }
        }
      if busy { ProgressView().tint(.white) }
      if !error.isEmpty { Text(error).foregroundStyle(.yellow) }
      if let photometer {
        PhotometerPanel(result:photometer.0)
        Divider().overlay(.white)
        CalibrationPanel(report:report,source:photometer.1)
      }
      if let output {
        Text(output.origin == "display" ? "Pantalla · solo sincronización" :
               output.origin == "synthetic" ? "Referencia sintética" : "Instrumento declarado por el archivo")
          .font(.subheadline.bold()).foregroundStyle(.yellow)
        LabeledContent("Pulsos emparejados",value:String(output.clock.directUS.count))
        LabeledContent("Desajuste interior máximo",value:number(output.clock.residualUS/1000,1)+" ms")
        if output.origin == "display" {
          Text("Los pulsos son marcas del navegador. No miden el color ni el instante físico de emisión de la pantalla.")
        } else {
          if let study { StudyPanel(study:study) }
          Divider().overlay(.white)
          Text("Comparación 268").font(.subheadline.bold())
          LabeledContent("Ventanas comunes",value:String(output.windows))
          Text("Error medio absoluto del cambio logarítmico en unos 250 ms. Se prueba también desplazar el reloj ±" +
               number(output.clock.sensitivityUS/1000,1) + " ms. Los errores no se suman.")
          ForEach(output.metrics,id:\.region) { metric in block(metric) }
        }
        Text("La aplicación no verifica el origen, la calibración ni la independencia de la referencia. El archivo de la referencia no se adjunta a las exportaciones.")
      }
    }.font(.footnote).monospacedDigit()
  }
}

private struct CalibrationSummaryDocument:FileDocument {
  static var readableContentTypes:[UTType] { [.json] }
  let summary:RegionalCalibration.Summary
  init(_ summary:RegionalCalibration.Summary) { self.summary=summary }
  init(configuration:ReadConfiguration) throws { throw CocoaError(.fileReadUnsupportedScheme) }
  func fileWrapper(configuration:WriteConfiguration) throws -> FileWrapper {
    FileWrapper(regularFileWithContents:try JSONEncoder().encode(summary))
  }
}

private struct CalibrationPanel:View {
  typealias C=RegionalCalibration
  let report:RegionalCapture.Report
  let source:RegionalPhotometer.Source
  @State private var choosing=false
  @State private var busy=false
  @State private var message=""
  @State private var summary:C.Summary?
  @State private var warning=false
  @State private var saving=false

  private func load(_ urls:[URL]) {
    message=""
    summary=nil
    busy=true
    Task {
      defer { busy=false }
      do {
        summary=try await Task.detached(priority:.utility) { [report,source] in
          guard urls.count==2 else { throw C.Failure.files }
          var train:RegionalCapture.Report?
          var light:RegionalPhotometer.Source?
          let decoder=JSONDecoder()
          for url in urls {
            let access=url.startAccessingSecurityScopedResource()
            defer { if access { url.stopAccessingSecurityScopedResource() } }
            let data=try RegionalReference.read(url)
            if let pair=try? decoder.decode(RegionalCapture.Report.self,from:data) {
              train=pair
            } else {
              light=try decoder.decode(RegionalPhotometer.Source.self,from:data)
            }
          }
          guard let train,let light else { throw C.Failure.files }
          let model=try C.fit(train,light)
          return try C.verify(model,report,source)
        }.value
      } catch let error as C.Failure { message=error.localizedDescription }
      catch let error as RegionalReference.Failure { message=error.localizedDescription }
      catch let error as RegionalPhotometer.Failure { message=error.localizedDescription }
      catch { message=C.Failure.files.localizedDescription }
    }
  }

  private func format(_ x:Double) -> String {
    x.formatted(.number.precision(.fractionLength(2)))
  }
  private func stage(_ name:String,_ row:C.Stage) -> some View {
    VStack(alignment:.leading,spacing:3) {
      Text(name).font(.subheadline.bold())
      if let d=row.delay {
        LabeledContent("Desfase",value:format(d.nominalMS)+" ms")
        Text("Sensibilidad de "+format(d.minimumMS)+" a "+format(d.maximumMS)+" ms.")
      } else {
        Text(row.crossing.state=="sustained" ? "Cruce sin respaldo externo" :
             row.crossing.state=="below" ? "Sin cruce sostenido" : "Indeterminado o con retroceso")
          .foregroundStyle(.yellow)
      }
      if let mae=row.edgeMAE {
        LabeledContent("Error de avance cerca del 90 %",value:format(mae)+" pp")
      }
      LabeledContent("Ventanas debilitadas",value:String(row.losses))
    }
  }

  var body:some View {
    VStack(alignment:.leading,spacing:10) {
      Text("Calibración independiente · 286").font(.headline)
      Text("Solo para banco óptico. Esta toma verifica el modelo. Elige juntos los dos JSON de otra toma con 20 escalones, sus seis parches fijos y una baliza diferente. Selecciona el par de cámara 256 y la referencia del fotodiodo.")
      Button("Elegir los dos archivos de calibración…") { choosing=true }
        .buttonStyle(WideAction(light:true)).disabled(busy)
        .fileImporter(isPresented:$choosing,allowedContentTypes:[.json],allowsMultipleSelection:true) { result in
          switch result {
          case .success(let urls): load(urls)
          case .failure: summary=nil; message="No se eligieron los archivos."
          }
        }
      if busy { ProgressView().tint(.white) }
      if let summary {
        Text(summary.origin=="synthetic" ? "Banco sintético" : "Instrumento declarado")
          .foregroundStyle(.yellow)
        Text("Se examinan "+String(summary.frames)+" cuadros entre el 85 y el 95 % del patrón y "+String(summary.windows)+" ventanas con avance suficiente. El error se expresa en puntos porcentuales.")
        stage("Directa original",summary.direct)
        if let fixed=summary.witnesses, let lut=summary.calibrated {
          stage("Con los testigos",fixed)
          stage("Con testigos y respuesta tonal",lut)
          Text("Una deriva exclusiva del centro o un cambio de cámara pueden invalidar la calibración. No se aplica a la lectura normal.")
        } else {
          Text(summary.state=="witness" ? C.Failure.witness.localizedDescription :
               summary.state=="range" ? C.Failure.range.localizedDescription :
               "No se pudo verificar la escala calibrada.").foregroundStyle(.yellow)
        }
        Button("Guardar resumen 286…") { warning=true }.buttonStyle(WideAction(light:true))
          .confirmationDialog("Contiene métricas y tiempos relativos sensibles. Guarda solo con autorización en En mi iPhone.",
                              isPresented:$warning,titleVisibility:.visible) {
            Button("Elegir destino") { saving=true }
            Button("Cancelar",role:.cancel) {}
          }
          .fileExporter(isPresented:$saving,document:CalibrationSummaryDocument(summary),
                        contentType:.json,defaultFilename:"Resumen-Capilar-286") { result in
            switch result {
            case .success: message="Se guardó el resumen."
            case .failure: message="No se guardó el resumen."
            }
          }
      }
      if !message.isEmpty { Text(message) }
    }
  }
}

private struct PhotometerDocument: FileDocument {
  static var readableContentTypes:[UTType] { [.json] }
  let summary:RegionalPhotometer.Summary
  init(_ summary:RegionalPhotometer.Summary) { self.summary=summary }
  init(configuration:ReadConfiguration) throws { throw CocoaError(.fileReadUnsupportedScheme) }
  func fileWrapper(configuration:WriteConfiguration) throws -> FileWrapper {
    FileWrapper(regularFileWithContents:try JSONEncoder().encode(summary))
  }
}

private struct PhotometerPanel: View {
  typealias P=RegionalPhotometer
  let result:P.Summary
  @State private var warning=false
  @State private var saving=false
  @State private var message=""
  private func number(_ x:Double) -> String {
    x.formatted(.number.precision(.fractionLength(1)))
  }
  private func label(_ x:P.Crossing) -> String {
    switch x.state {
    case "sustained":
      if let t=x.nominalMS { return number(t)+" ms" }
    case "recross": return "Volvió a bajar"
    case "below": return "Sin cruce sostenido"
    default: break
    }
    return "Indeterminado"
  }
  private func channel(_ name:String, _ x:P.Crossing, _ delta:P.Delay?,
                       _ ratio:Double, _ lost:Int) -> some View {
    VStack(alignment:.leading,spacing:5) {
      Text(name).font(.subheadline.bold())
      LabeledContent("Cruce observado",value:x.state=="sustained" && delta == nil
                     ? "Sin respaldo externo" : label(x))
      if let delta {
        LabeledContent("Desfase respecto al sensor",value:number(delta.nominalMS)+" ms")
        Text("Sensibilidad del desfase de "+number(delta.minimumMS)+" a "+number(delta.maximumMS)+" ms.")
      } else {
        Text("No se pueden comparar los tiempos sin dos cruces sostenidos.").foregroundStyle(.yellow)
      }
      LabeledContent("Contraste frente al sensor",value:number(100*ratio)+" %")
      LabeledContent("Ventanas debilitadas",value:String(lost)+" de "+String(result.edge.windows))
    }
  }
  var body:some View {
    VStack(alignment:.leading,spacing:10) {
      Text("Fotodiodo · 280").font(.headline)
      Text(result.origin=="synthetic" ? "Ensayo sintético" : "Instrumento declarado en el archivo")
        .font(.subheadline.bold()).foregroundStyle(.yellow)
      Text("Estímulo de banco. Desde el disparo eléctrico se buscan 200 ms seguidos al 90 % o más del cambio de luz. Se informa el inicio de ese tramo. Se observan 10 s. No mide el relleno de una persona.")
      LabeledContent("Pulsos sincronizados",value:String(result.pulses))
      LabeledContent("Mayor residuo del reloj",value:number(result.maxResidualMS)+" ms")
      LabeledContent("Referencia óptica",value:label(result.reference))
      if result.reference.state != "sustained" {
        Text("La referencia no confirma el cruce. Un cruce de cámara aislado puede ser espurio.")
          .foregroundStyle(.yellow)
      }
      channel("Cámara directa",result.direct,result.directDelay,result.directContrast,result.edge.lostDirect)
      channel("Tras H.264",result.decoded,result.decodedDelay,result.decodedContrast,result.edge.lostDecoded)
      if let error=result.edge.codecMAE {
        Text("Entre el 85 y el 95 % del patrón, la diferencia media entre vías fue de "+number(error)+" puntos porcentuales.")
      }
      if result.edge.windows>0 {
        LabeledContent("Nuevas pérdidas tras H.264",value:String(result.edge.lostAfterEncoding))
        Text("Cada ventana cubre unos 250 ms. Se marca si retiene menos del 75 % del avance del sensor.")
      } else { Text("No hubo ventanas con avance suficiente cerca del 90 %.") }
      Text("Los rangos son de sensibilidad. La app no certifica la calibración ni la independencia física del sensor. El resumen 271 solo compara el par de cámara.")
      Button("Guardar resumen de banco 280…") { warning=true }.buttonStyle(WideAction(light:true))
        .confirmationDialog("El resumen incluye tiempos relativos y métricas sensibles. Guarda solo con autorización en En mi iPhone.",
                            isPresented:$warning,titleVisibility:.visible) {
          Button("Elegir destino") { saving=true }
          Button("Cancelar",role:.cancel) {}
        }
        .fileExporter(isPresented:$saving,document:PhotometerDocument(result),
                      contentType:.json,defaultFilename:"Resumen-Capilar-280") { status in
          switch status {
          case .success: message="Se guardó el resumen de banco."
          case .failure: message="No se guardó el resumen."
          }
        }
      if !message.isEmpty { Text(message) }
    }
  }
}

private struct StudyPanel: View {
  let study: RegionalStudy.Summary

  private var identification:String {
    switch study.consistency {
    case "aligned": return "Los códigos conservan su orden. Una zona aún puede incluir parte del fondo."
    case "permuted": return "Otra distribución encaja mejor en ambas mitades. Revisa la posición de las zonas."
    case "changed": return "La correspondencia cambió entre mitades. Comprueba si se movió el patrón."
    default: return "El ensayo no permite distinguir con seguridad el orden de las zonas."
    }
  }

  private func number(_ x:Double) -> String {
    x.formatted(.number.precision(.fractionLength(5)))
  }

  private func detail(_ label:String, _ metrics:RegionalStudy.ErrorSummary) -> some View {
    VStack(alignment:.leading,spacing:4) {
      Text(label).font(.subheadline.bold())
      LabeledContent("Error directo",value:number(metrics.direct))
      LabeledContent("Error tras H.264",value:number(metrics.decoded))
      LabeledContent("Error compartido",value:number(metrics.shared))
      LabeledContent("Rango del compartido",
                     value:number(metrics.sharedMin)+" – "+number(metrics.sharedMax))
      LabeledContent("Añadido por H.264",value:number(metrics.created))
      LabeledContent("Retirado por H.264",value:number(metrics.removed))
    }
  }

  var body: some View {
    VStack(alignment:.leading,spacing:10) {
      Text("Error compartido · 271").font(.headline)
      Text(identification)
        .foregroundStyle(study.consistency == "aligned" ? Palette.jade : Color.yellow)
      Text("Se contrastan los órdenes posibles de siete zonas. No se cambia la asignación ni se verifica la anatomía.")
      Text("El error compartido es la parte que persiste en la misma dirección antes y después de comprimir. Los valores son diferencias absolutas medias en escala logarítmica.")
      if study.uncertainty == "clockOnly" {
        Text("El rango solo contempla el reloj. Falta la incertidumbre del instrumento.").foregroundStyle(.yellow)
      } else {
        Text("El rango contempla el reloj y las cotas declaradas por el instrumento. No es un intervalo de confianza.")
      }
      if let s = study.support {
        Text("Núcleo y borde de los siete parches").font(.subheadline.bold())
        LabeledContent("Diferencia directa",value:number(s.direct))
        LabeledContent("Diferencia tras H.264",value:number(s.decoded))
        LabeledContent("Zonas comparables",value:"\(s.observations) de \(study.frames*7)")
        Text("Un cambio dentro de un parche puede deberse a movimiento, brillo o textura. Se conserva el verde de la zona completa.")
      }
      detail("Nivel de verde · siete zonas",study.levels)
      detail("Cambio en 250 ms · siete zonas",study.changes)
      DisclosureGroup("Ver contrastes espaciales") {
        detail("Centro frente al anillo",study.centerRing)
        detail("Testigo cercano frente al lejano",study.nearFar)
      }.tint(.white)
      Text("Una reducción del error puede ser accidental. Estas cifras no son tiempos de relleno.")
    }.font(.footnote).monospacedDigit()
  }
}

private struct StudyDocument: FileDocument {
  static var readableContentTypes: [UTType] { [.json] }
  let item: RegionalStudy.Observation
  init(_ item:RegionalStudy.Observation) { self.item = item }
  init(configuration:ReadConfiguration) throws { throw CocoaError(.fileReadUnsupportedScheme) }
  func fileWrapper(configuration:WriteConfiguration) throws -> FileWrapper {
    FileWrapper(regularFileWithContents:try item.data())
  }
}

private struct StudyExportButton: View {
  let pair: RegionalStudy.PairSummary
  let study: RegionalStudy.Summary?
  @State private var warning = false
  @State private var exporting = false
  @State private var message = ""

  var body: some View {
    VStack(alignment:.leading,spacing:7) {
      Text("Resumen para investigación").font(.headline)
      Text(study == nil
           ? "Solo la comparación con H.264. No hay una referencia de color emparejada."
           : "Incluye los errores agregados frente a la referencia y la correspondencia entre zonas.")
      Text("Sin imágenes, series individuales, fechas, ajustes de cámara ni identificadores directos. El resumen aún puede ser sensible.")
      Button("Guardar resumen 271…") { warning = true }.buttonStyle(WideAction(light:true))
        .confirmationDialog("Guarda el resumen solo con autorización. Para mantenerlo local elige En mi iPhone.",
                            isPresented:$warning,titleVisibility:.visible) {
          Button("Elegir destino") { exporting = true }
          Button("Cancelar",role:.cancel) {}
        }
        .fileExporter(isPresented:$exporting,
                      document:StudyDocument(study.map(RegionalStudy.Observation.reference) ?? .pair(pair)),
                      contentType:.json,defaultFilename:"Resumen-Capilar-271") { result in
          switch result {
          case .success: message = "Se guardó el resumen."
          case .failure: message = "No se guardó el resumen. Puedes volver a intentarlo."
          }
        }
      if !message.isEmpty { Text(message) }
    }.font(.footnote)
  }
}
#endif
