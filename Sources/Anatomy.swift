import Foundation
import CoreML

// Entrada RGB [1,3,192,192], salida de la sigmoide. Sin datos del paciente en disco.
final class NailNetwork: @unchecked Sendable {
  static let size = 192
  static let shared = Result { try NailNetwork() }
  private let model: MLModel
  private let lock = NSLock()
  private init() throws {
    let config = MLModelConfiguration()
    config.computeUnits = .cpuOnly
    // Xcode compila los modelos al construir el bundle de iOS. El empaquetado
    // de escritorio conserva los originales para compilarlos al abrirlos.
    if let compiled = Bundle.main.url(forResource: "Nail", withExtension: "mlmodelc") {
      model = try MLModel(contentsOf: compiled, configuration: config)
      return
    }
    guard let file = Bundle.main.url(forResource: "Nail", withExtension: "mlmodel") else {
      throw Problem("Falta el modelo de uña. Reinstala Capilar.")
    }
    let compiled = try MLModel.compileModel(at: file)
    defer { try? FileManager.default.removeItem(at: compiled) }
    model = try MLModel(contentsOf: compiled, configuration: config)
  }
  func segment(_ frame: PixelFrame) throws -> [Float] {
    try Task.checkCancellation()
    let n = Self.size
    let rgb = try MLMultiArray(shape: [1,3,192,192], dataType: .float32)
    let p = rgb.dataPointer.assumingMemoryBound(to: Float.self)
    let w = frame.width, h = frame.height
    func scale(_ i: Int, _ pixels: Int) -> (Int,Int,Float) {
      let q = max(0, min(Double(pixels-1), (Double(i)+0.5)*Double(pixels)/Double(n)-0.5))
      return (Int(q), min(Int(q)+1,pixels-1), Float(q-Double(Int(q))))
    }
    let columns = (0..<n).map { scale($0,w) }
    let strides = rgb.strides.map { $0.intValue }
    let b = frame.bytes
    for y in 0..<n {
      let (top,bottom,fy) = scale(y,h)
      for x in 0..<n {
        let (left,right,fx) = columns[x]
        for c in 0..<3 {
          let first = Float(b[3*(top*w+left)+c])*(1-fx)+Float(b[3*(top*w+right)+c])*fx
          let last = Float(b[3*(bottom*w+left)+c])*(1-fx)+Float(b[3*(bottom*w+right)+c])*fx
          p[c*strides[1]+y*strides[2]+x*strides[3]] = (first*(1-fy)+last*fy)/255
        }
      }
    }
    let input = try MLDictionaryFeatureProvider(dictionary:["image":rgb])
    let prediction = try lock.withLock { try model.prediction(from: input) }
    guard let out = prediction.featureValue(for:"nail")?.multiArrayValue, out.count == n*n else {
      throw Problem("Salida inesperada de la red de uña.")
    }
    if out.dataType == .float32, out.strides.last?.intValue == 1,
      out.strides.dropLast().last?.intValue == n {
      return Array(UnsafeBufferPointer(start:out.dataPointer.assumingMemoryBound(to:Float.self),count:n*n))
    }
    return (0..<n*n).map { out[$0].floatValue }
  }
}

private struct Plate {
  let members: Set<Int>
  let x,y,radius: Int
  let distance: Double
  static let n = NailNetwork.size
  // Elegir por proximidad únicamente. Las curvas de color no participan.
  static func choose(_ map: [Float], _ frame: PixelFrame, _ hint: CGPoint) throws -> Plate {
    var mask = map.map { $0 > 0.75 }
    var choices = [Plate]()
    let w = Double(frame.width), h = Double(frame.height), side = min(w,h)
    for i in mask.indices where mask[i] {
      mask[i] = false
      var cells = [i], j = 0, sx = 0, sy = 0
      var left = n, right = 0, top = n, bottom = 0
      while j < cells.count {
        let k = cells[j], a = k % n, b = k / n
        sx += a; sy += b; j += 1
        left = min(left,a); right = max(right,a); top = min(top,b); bottom = max(bottom,b)
        for yy in max(0,b-1)...min(n-1,b+1) {
          for xx in max(0,a-1)...min(n-1,a+1) where mask[yy*n+xx] {
            mask[yy*n+xx] = false
            cells.append(yy*n+xx)
          }
        }
      }
      let width = Double(right-left+1)*w/Double(n), height = Double(bottom-top+1)*h/Double(n)
      guard cells.count >= 48, min(width,height) >= 0.033*side, max(width,height) <= 0.46*side,
        min(width,height) > 0.22*max(width,height), left > 0, top > 0, max(right,bottom) < n-1 else { continue }
      let x = (Double(sx)/Double(j)+0.5)*w/Double(n)
      let y = (Double(sy)/Double(j)+0.5)*h/Double(n)
      let gap = hypot(x-hint.x*w,y-hint.y*h)/side
      guard gap <= 0.23 else { continue }
      let radius = Int(min(0.146*side,max(0.078*side,max(width,height)*0.70)).rounded())
      choices.append(Plate(members:Set(cells),x:Int(x),y:Int(y),radius:radius,distance:gap))
    }
    let sorted = choices.sorted { $0.distance < $1.distance }
    guard let a = sorted.first else { throw Problem("No se identificó una uña próxima a la retirada.") }
    if sorted.count > 1 && sorted[1].distance-a.distance < 0.035 {
      throw Problem("Hay dos uñas posibles junto a la retirada.")
    }
    return a
  }

  // Contorno radial para visualización. El muestreo usa los píxeles de la máscara original.
  func contour(_ w: Double, _ h: Double, _ transform: CGAffineTransform) -> [CGPoint] {
    let n = Self.n
    var bins = Array(repeating:CGPoint.zero,count:40)
    let center = CGPoint(x: Double(x)/w, y:Double(y)/h).applying(transform)
    for k in members.sorted() {
      let a = CGPoint(x:(Double(k%n)+0.5)/Double(n),y:(Double(k/n)+0.5)/Double(n)).applying(transform)
      let p = CGPoint(x:a.x-center.x,y:a.y-center.y)
      let i = min(39,Int((atan2(p.y,p.x)+Double.pi)*20/Double.pi))
      if hypot(p.x,p.y) > hypot(bins[i].x,bins[i].y) { bins[i] = p }
    }
    return bins.filter { $0 != .zero }
  }
}

private struct Retro {
  let walk: Walk
  let route: NailRoute

  // Un único anclaje tardío y una comprobación adelantada en el tiempo de reproducción.
  // El fotograma de referencia permanece fijo para no transferir la plantilla al operador.
  static func follow(_ video: Clip, _ url: URL, _ rect: CGRect, _ time: Double,
    _ network: NailNetwork) throws -> Retro {
    let transform = video.sensor?.display ?? .identity
    let hint = CGPoint(x:rect.midX,y:rect.midY).applying(transform.inverted())
    let clip = video.sensor?.clip(video) ?? video
    let t = clip.time
    guard time > 1, let last = t.last, last-time > 1.25, clip.step < 0.085,
      let start = t.firstIndex(where: { $0 >= time-0.52 }) else {
      throw Problem("Faltan cuadros alrededor de la retirada.")
    }
    let film = try Footage.decode(url,clip,from:start,seconds:7.4)
    let frames = film.frames
    func index(_ at: Double) -> Int {
      frames.indices.min { abs(t[start+$0]-at)<abs(t[start+$1]-at) } ?? 0
    }
    let anchor = index(time+1.08)
    let confirm = index(time+0.42)
    guard t[start+anchor] > time+0.88, confirm < anchor else {
      throw Problem("No hay un cuadro tardío nítido para verificar la uña.")
    }
    let w = Double(film.w), h = Double(film.h), side = min(w,h)
    let mask = try Plate.choose(network.segment(frames[anchor]),frames[anchor],hint)
    let radius = mask.radius
    guard frames[anchor].within(mask.x,mask.y,radius+2) else {
      throw Problem("La uña queda junto al borde.")
    }
    let texture = Patch(frames[anchor],mask.x,mask.y,radius)
    guard texture.std > 4.8 else { throw Problem("La uña carece de textura suficiente.") }
    let search = max(4,min(14,Int(side*0.046)))
    var samples = Array(repeating:(mask.x,mask.y,1.0),count:frames.count)
    func extend(_ direction: Int) throws -> Int {
      var x = mask.x, y = mask.y, last = anchor
      var j = anchor+direction
      while frames.indices.contains(j) {
        if j%10 == 0 { try Task.checkCancellation() }
        let frame = frames[j]
        var u = x, v = y, best = -2.0, quality = -2.0
        func score(_ a: Int, _ b: Int) {
          guard frame.within(a,b,radius+2) else { return }
          let q = texture.match(frame,a,b)
          let s = q - 0.057*Double((a-x)*(a-x)+(b-y)*(b-y))/Double(search*search)
          if s > best { best = s; u = a; v = b; quality = q }
        }
        score(x,y)
        let step = max(2,search/3)
        for dy in stride(from:-search,through:search,by:step) {
          for dx in stride(from:-search,through:search,by:step) { score(x+dx,y+dy) }
        }
        let a = u, b = v
        for dy in -step...step { for dx in -step...step { score(a+dx,b+dy) } }
        guard quality >= 0.76, abs(u-x)<search, abs(v-y)<search else { break }
        samples[j] = (u,v,quality)
        x = u; y = v; last = j; j += direction
      }
      return last
    }
    let earliest = try extend(-1)
    // Permitir retroceder hasta el margen temporal admitido para la retirada.
    // La primera coincidencia continua impone un límite independiente del reloj.
    let first = max(earliest,index(time-0.23))
    guard first <= confirm, t[start+first]-time <= 0.26 else {
      throw Problem("La uña se perdió al retroceder hasta la retirada.")
    }
    // Comparar la máscara trasladada y una segunda segmentación sin mirar la curva.
    let n = Plate.n
    let verify = try network.segment(frames[confirm])
    let dx = Int((Double(samples[confirm].0-mask.x)*Double(n)/w).rounded())
    let dy = Int((Double(samples[confirm].1-mask.y)*Double(n)/h).rounded())
    var intersection = 0
    for k in mask.members {
      let x = k%n+dx, y = k/n+dy
      if x>=0 && y>=0 && x<n && y<n && verify[y*n+x]>0.75 { intersection += 1 }
    }
    let support = Double(intersection)/Double(mask.members.count)
    guard support >= 0.55 else { throw Problem("La segunda imagen no confirma la misma uña.") }
    let end = try extend(1)
    let cell = max(1,Int((side*0.011).rounded()))
    let width = 2*cell+1
    var offsets = [(Int,Int)]()
    func contains(_ a: Int, _ b: Int) -> Bool {
      for y in (b-cell)...(b+cell) {
        for x in (a-cell)...(a+cell) {
          let k = Int((Double(mask.y+y)+0.5)*Double(n)/h)*n+Int((Double(mask.x+x)+0.5)*Double(n)/w)
          if !mask.members.contains(k) { return false }
        }
      }
      return true
    }
    for a in -2...2 {
      for b in -2...2 where a*a+b*b <= 5 {
        if max(abs(a),abs(b))*width+cell <= radius && contains(a*width,b*width) {
          offsets.append((a*width,b*width))
        }
      }
    }
    guard offsets.count >= 5 else { throw Problem("El interior de la uña no ofrece cinco zonas completas.") }
    let segment = samples[first...end]
    let points = segment.map { CGPoint(x:Double($0.0)/w,y:Double($0.1)/h) }
    let traces = offsets.map { a,b in
      (first...end).map { j in frames[j].color(samples[j].0+a,samples[j].1+b,cell) }
    }
    let boxes = offsets.map { a,b in
      CGRect(x:Double(a-cell)/w,y:Double(b-cell)/h,width:Double(width)/w,height:Double(width)/h)
    }
    let track = Walk(tracks:traces,rects:boxes,points:points,quality:segment.map{$0.2},
      size:cell,start:start+first,resolution:side)
    let route = NailRoute(times:Array(t[(start+first)...(start+end)]),
      centers:points.map { $0.applying(transform) },perimeter:mask.contour(w,h,transform),
      agreement:support,separation:mask.distance,anchor:t[start+anchor])
    return Retro(walk:track,route:route)
  }
}

extension MotionEngine {
  func anatomical(_ clip: Clip, url: URL) throws -> Measurement {
    let network = try NailNetwork.shared.get()
    let m: Measurement
    do {
      m = try candidate(clip,url:url)
    } catch var h as Withdrawal {
      // Solo fallos de construcción de la curva. Un veto posterior jamás reabre la búsqueda.
      guard h.lightCheck == nil else { throw h }
      do {
        let match = try Retro.follow(clip,url,h.rect,h.time,network)
        h.nail = match.route
        let raw = clip.sensor?.clip(clip) ?? clip
        let g = Geometry(raw)
        try g.check()
        try g.confirm(match.walk.points[0],fixed:false)
        let tracked = try engine.tracking(raw,walk:match.walk)
        guard tracked.zones >= 5, abs(tracked.release-h.time) <= 0.24 else {
          throw Problem("Faltó acuerdo entre zonas o con la retirada.")
        }
        guard !engine.fieldChanged(raw,tracked) else {
          throw Problem("El fondo cambió junto con la uña.")
        }
        try g.verifyOptics(tracked,path:match.walk,clip:raw)
        let mapped = try clip.sensor?.convert({ tracked }) ?? tracked
        var recovered = try finish(mapped,in:clip)
        // Una segunda presión puede interrumpir el rastreo y parecer un buen final.
        // Hasta el final del clip o de la ventana de 6,4 s no se permiten pérdidas.
        guard let first = match.route.times.first, let last = match.route.times.last,
          let limit = raw.time.last, last+1.2*raw.step >= min(limit,first+6.4) else {
          throw Problem("La uña se ocultó o perdió antes del final de la observación. Recorta una sola maniobra.")
        }
        let spectrum = NailSpectrum.measure(tracked,match.walk)
        guard spectrum?.supported == true else {
          throw Withdrawal(time: h.time, rect: h.rect,
            detail: "La uña podría reflejar un destello local. El color de sus zonas no permite excluirlo.",
            lightCheck:"anatomia")
        }
        // La retirada puede ocultar una traslación completa. Comparar también
        // con una máscara ANTERIOR al contacto antes de publicar un rescate.
        do {
          let rest = try Footage.decode(url,raw,from:0,seconds:max(0.85,17*raw.step))
          let i = rest.frames.indices.min {
            abs(raw.time[$0]-0.32) < abs(raw.time[$1]-0.32)
          } ?? 0
          let reference = try Plate.choose(network.segment(rest.frames[i]),rest.frames[i],match.walk.points[0])
          guard reference.distance <= 0.145 else { throw Problem("Desplazamiento.") }
        } catch is CancellationError { throw CancellationError() }
          catch { throw Problem("La posición de la uña no concuerda con el reposo inicial. Revisa el encuadre y los desplazamientos.") }
        recovered.nail = match.route
        recovered.recoveredNail = true
        return recovered
      } catch is CancellationError { throw CancellationError() }
        catch is MultipleEvents { throw MultipleEvents() }
        catch let veto as Withdrawal {
          h.anatomyNote = veto.localizedDescription
          h.lightCheck = veto.lightCheck
          h.insufficientColor = veto.insufficientColor
        } catch { h.anatomyNote = error.localizedDescription }
      throw h
    }
    var accepted: Measurement
    do { accepted = try finish(m,in:clip) }
    catch var veto as Withdrawal {
      // Un trazado visual no implica que la curva haya superado los controles.
      // Se conserva el motivo y se vuelve a lanzar el mismo veto, sin recalcular.
      do { veto.nail = try Retro.follow(clip,url,m.area.rect,m.release,network).route }
      catch is CancellationError { throw CancellationError() } catch {}
      throw veto
    }
    // En las lecturas ya aceptadas por Consenso la anatomía solo aporta un contorno.
    do {
      accepted.nail = try Retro.follow(clip,url,m.area.rect,m.release,network).route
    } catch is CancellationError { throw CancellationError() } catch {}
    return accepted
  }
}

// Veto adicional solo para el rescate anatómico. Se contrastan muchas zonas interiores
// sin seleccionar las que mejor encajan con la curva de tiempo elegida.
struct NailSpectrum {
  let red, blue, redSlope, upperSlope, consistency, green: Double
  static func measure(_ m: Measurement, _ path: Walk) -> NailSpectrum? {
    let t = m.t
    let indices = Array(0..<path.length)
    let end = t[path.start+path.length-1]
    let tail = indices.filter { end-t[$0+path.start] <= 0.43 }
    let window = indices.filter {
      let elapsed = t[$0+path.start]-m.release
      return elapsed >= 0 && elapsed <= max(0.20,m.seconds*0.25)
    }
    let series = indices.filter {
      t[$0+path.start] >= m.release && t[$0+path.start] <= m.end
    }
    guard tail.count >= 4, window.count >= 3, series.count >= 5 else { return nil }
    func average(_ trace:[RGB], _ ids:[Int]) -> RGB {
      ids.reduce(RGB()) { $0+trace[$1] }/Double(ids.count)
    }
    var rs=[Double](), bs=[Double](), slopes=[Double](), green=[Double]()
    for trace in path.tracks {
      let a = average(trace,window), b = average(trace,tail)
      let g = a.g-b.g
      guard g > 3, max(a.r,a.g,a.b,b.r,b.g,b.b)<248 else { continue }
      let mean = average(trace,series)
      var product = 0.0, norm = 0.0
      for j in series {
        let dg = trace[j].g-mean.g
        product += (trace[j].r-mean.r)*dg
        norm += dg*dg
      }
      guard norm > Double(series.count)*2 else { continue }
      rs.append((a.r-b.r)/g); bs.append((a.b-b.b)/g)
      slopes.append(product/norm); green.append(g)
    }
    guard rs.count >= 5, 2*rs.count >= path.tracks.count else { return nil }
    let r = med(rs)
    // Aplicar también el límite de rojo al cuartil superior de las pendientes.
    // La mediana aislada puede ocultar un destello que afecta a parte de la uña.
    let upper = slopes.sorted()[3*slopes.count/4]
    return NailSpectrum(red:r,blue:med(bs),redSlope:med(slopes),upperSlope:upper,
      consistency:med(rs.map{abs($0-r)}),green:med(green))
  }

  var supported: Bool {
    upperSlope < 0.15 && red < 0.15 && red > -0.45 && redSlope < 0.12 && redSlope > -0.45
      && blue > 0.10 && blue < 1 && consistency < 0.14 && green >= 5
  }
}
