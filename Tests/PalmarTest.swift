import AVKit
import SwiftUI
@main struct PalmarTest {
  @MainActor static func main() throws {
    let s=Study()
    precondition(s.pad)
    let path=URL(fileURLWithPath:"Resources/Pulpejo.mp4")
    let clip=try Reader.read(path)
    let engine=try Decision.engine()
    precondition(PadNet.shared != nil)
    // Comparación de píxeles y PTS, no solo del tiempo resultante.
    for name in ["Resources/Pulpejo.mp4", "build/Pulpejo-90.mp4", "build/Pulpejo-180.mp4",
                 "build/Pulpejo-270.mp4","build/Pulpejo-negro.mp4"] {
      let url = URL(fileURLWithPath: name)
      let legacy = try Reader.read(url)
      let video = try Reader.read(url, preparingPulp: true)
      precondition(legacy.time == video.time && legacy.step == video.step && legacy.offset == video.offset)
      precondition(video.traces.isEmpty && video.fine.isEmpty && video.sensor == nil)
      let old = try Footage.decode(url,legacy,from:0,seconds:legacy.time.last!+0.02,palmar:true)
      guard let cached = video.palm else { throw Problem("No se prepararon los fotogramas.") }
      precondition(cached.frames.count == legacy.time.count && old.frames.count == cached.frames.count)
      for (a,b) in zip(old.frames,cached.frames) {
        precondition(a.width == b.width && a.height == b.height && a.bytes == b.bytes)
      }
      if name.hasSuffix("negro.mp4") { precondition(video.offset > 0.1) }
    }
    let large = URL(fileURLWithPath:"build/Pulpejo-largo.mp4")
    let scaled = try Reader.read(large, preparingPulp: true)
    precondition(scaled.palm == nil && scaled.time.count > 420)
    let fallback = try Footage.decode(large,scaled,from:0,seconds:scaled.time.last!+0.02,palmar:true)
    precondition(fallback.frames.count == scaled.time.count && fallback.w < 320)
    for (fixture,flag,expected) in [("centro","apertura_segmentada",1.10695),("piel","apertura_segmentada",1.71021),("pares","mitades_segmentadas",0.94566),("luz","mitades_segmentadas",1.22324)] {
      let file=URL(fileURLWithPath:"Tests/Fixtures/segmenta-"+fixture+".mp4")
      let input=try Reader.read(file)
      let a=try Decision.run(input,url:file,engine:engine,level:.pulp)
      precondition(a.pulp?.flags.contains(flag)==true && a.export14().contains(flag))
      precondition(abs(a.clockDuration-expected)<0.002)
      precondition(a.clockStart<=a.t[a.shot!.lowerBound] && a.box(at:a.clockStart-0.1)==nil)
    }
    let desync=URL(fileURLWithPath:"Tests/Fixtures/segmenta-desfase.mp4")
    do {
      _=try Decision.run(Reader.read(desync),url:desync,engine:engine,level:.pulp)
      preconditionFailure("Admitió una falsa recuperación asincrónica.")
    } catch let p as Problem {precondition(p.message.contains("mitad"))}
    let m=try Decision.run(clip,url:path,engine:engine,level:.pulp)
    guard let span=m.shot,let details=m.pulp,let path2=m.path else {throw Problem("Falta detalle de Pulpejo.")}
    precondition(m.zones>=4 && details.control.count==span.count && path2.boxes.count==span.count)
    precondition(m.clockStart<=m.t[span.lowerBound] && m.t[span.lowerBound]<=m.release)
    precondition(m.seconds<=m.clockDuration && m.end>m.release)
    precondition(m.box(at:0)==nil && m.box(at:m.end) != nil && m.nail==nil)
    let lines=m.export14().split(separator:"\n").map{$0.split(separator:",",omittingEmptySubsequences:false)}
    precondition(lines.count==clip.time.count+1 && lines.allSatisfy{$0.count==136})
    guard let quality=m.quality else {throw Problem("Falta el control de meseta.")}
    precondition(Array(lines[0].dropFirst(36)).map(String.init)==RecoveryQuality.csvNames+MotorReview.csvNames+ColorRisk.csvNames+PointSupport.csvNames)
    precondition(abs(quality.crossing.value-m.clockDuration)<1e-6)
    for j in clip.time.indices {
      let row=lines[j+1]
      precondition(row[0]=="2.1.16")
      precondition(abs(Double(row[8])!-(m.end-m.clockStart))<0.00001)
      precondition(row.dropLast(2).suffix(4).map(String.init)==ColorRisk.fields(m.colorEstimate))
      precondition(row.suffix(2).map(String.init)==PointSupport.fields(m.pointSupport,point:quality.reportPoint))
      precondition(row[67]==m.motorReview!.context.rawValue && row[68]==m.motorReview!.engine.rawValue)
      precondition(row[69].isEmpty == (m.motorReview?.value == nil))
      precondition(row[90]==quality.limitations.map(\.rawValue).joined(separator:"|"))
      precondition(quality.reportPoint == quality.limitations.isEmpty)
      precondition(row[91]==String(quality.identity!.neighbors))
      precondition(row[104]==(quality.glareVotes.map{String($0)} ?? ""))
      precondition(row[97]==(quality.identity!.reliable ? "1":"0"))
      precondition(row[89]=="investigacion_sin_validacion_clinica")
      precondition(row[81]==details.spatial.state.rawValue && row[85]==m.motorReview!.follow.state.rawValue)
      precondition(row[74].isEmpty == (m.motorReview?.anchor == nil))
      precondition(row[36]==quality.state.rawValue && row[37].isEmpty==(quality.stableFrom==nil))
      precondition(Double(row[40])!<=m.clockDuration && Double(row[41])!>=m.clockDuration)
      precondition(Double(row[58])!<Double(row[61])! && Double(row[61])!<Double(row[64])!)
      precondition(Double(row[64])!<=m.clockDuration)
      precondition(row[10].isEmpty == !span.contains(j))
      precondition(row[15].isEmpty == !span.contains(j))
      for col in 29...32 {precondition(row[col].isEmpty == (j<m.c.start))}
      precondition(row[34]=="proyeccion_rgb" && row[35].isEmpty == !span.contains(j))
      if j>m.c.start {precondition(m.percent(j)+0.0001>=m.percent(j-1))}
      if span.contains(j) {precondition((Double(row[35]) ?? 0)>0)}
    }
    // La imagen del reproductor y ambas marcas del CSV deben girar
    // juntas. Se contrasta la trayectoria completa sin cambiar la señal.
    for angle in [90,180,270] {
      let file=URL(fileURLWithPath:"build/Pulpejo-\(angle).mp4")
      let result=try Decision.run(Reader.read(file),url:file,engine:engine,level:.pulp)
      precondition(abs(result.clockDuration-m.clockDuration)<0.09)
      guard let other=result.path,let ctrl=result.pulp else {throw Problem("Faltan las marcas giradas.")}
      func rotated(_ r:CGRect) -> CGRect {
        if angle==90 {return CGRect(x:r.minY,y:1-r.maxX,width:r.height,height:r.width)}
        if angle==180 {return CGRect(x:1-r.maxX,y:1-r.maxY,width:r.width,height:r.height)}
        return CGRect(x:1-r.maxY,y:r.minX,width:r.height,height:r.width)
      }
      for (one,two) in [(path2.boxes,other.boxes),(details.control,ctrl.control)] {
        precondition(abs(one.count-two.count)<=1)
        for (a,b) in zip(one.reversed(),two.reversed()) {
          let expected=rotated(a)
          precondition(abs(expected.midX-b.midX)<0.025 && abs(expected.midY-b.midY)<0.025)
          precondition(abs(expected.width-b.width)<0.02 && abs(expected.height-b.height)<0.02)
        }
      }
    }
    precondition(m.percent(m.c.end)>=89.999 && m.percent(m.c.end-1)<90.001)
    precondition(details.quadrants.count==4 && details.quadrants.allSatisfy{$0.count==span.count})
    precondition(details.worst>=0 && details.worst<0.14)
    let review=Review(visible:m.clockStart,returned:m.end,point:.zero,reason:"medible")
    let text=review.row(key:"prueba",simulation:true,model:m,hint:nil,lightCheck:"pulpejo")
    precondition(text.split(separator:"\n").allSatisfy{$0.split(separator:",",omittingEmptySubsequences:false).count==121})
    precondition(text.contains("t90_desde_retirada_s") && text.contains("retirada_lector_s"))
    precondition(text.split(separator:"\n")[1].split(separator:",",omittingEmptySubsequences:false)[14]=="0.000000")
    do {_ = try Decision.run(clip,url:path,engine:engine,point:.zero,level:.pulp);preconditionFailure()}
    catch let p as Problem {precondition(p.message.contains("automática"))}
    for x in ["Una","Contacto","Patron"] {
      let u=URL(fileURLWithPath:"Resources/"+x+".mp4")
      do {_ = try Decision.run(Reader.read(u),url:u,engine:engine,level:.pulp);preconditionFailure()}
      catch is Problem {}
    }
    // Tampoco debe ponerse el reloj a cero al excluir una sombra.
    let shadow=URL(fileURLWithPath:"Tests/Fixtures/pulpejo-sombra.mp4")
    let trial=try Decision.run(Reader.read(shadow),url:shadow,engine:engine,level:.pulp)
    precondition(trial.pulp?.flags.contains("borde_inicial")==true)
    precondition(abs(trial.clockStart-4.361111)<0.003)
    precondition(trial.c.start==trial.shot!.lowerBound+1)
    precondition(abs(trial.clockDuration-1.055556)<0.03)
    for name in ["pulpejo-asincrono","pulpejo-flash"] {
      let bad=URL(fileURLWithPath:"Tests/Fixtures/"+name+".mp4")
      let decoded=try Reader.read(bad)
      do {_ = try Decision.run(decoded,url:bad,engine:engine,level:.pulp);preconditionFailure()}
      catch let p as Problem {
        precondition(p.message.contains(name=="pulpejo-flash" ? "reflejo":"mitad"))
      }
    }
    for name in ["pulpejo-inicial-sin-reposo","pulpejo-flash-sin-reposo"] {
      let bad=URL(fileURLWithPath:"Tests/Fixtures/"+name+".mp4")
      let decoded=try Reader.read(bad)
      do {_ = try Decision.run(decoded,url:bad,engine:engine,level:.pulp);preconditionFailure()}
      catch let p as Problem {precondition(p.message.contains("Sin reposo previo"))}
    }
    for (name,reason) in [("pulpejo-oculto","tiempos locales"),("pulpejo-pico","tres canales")] {
      let bad=URL(fileURLWithPath:"Tests/Fixtures/"+name+".mp4")
      let decoded=try Reader.read(bad)
      do {_ = try Decision.run(decoded,url:bad,engine:engine,level:.pulp);preconditionFailure()}
      catch let p as Problem {precondition(p.message.contains(reason))}
    }
    // Tres falsos positivos de 2.1.2 y una falsa recuperación de la
    // primera variante. Se incluye además el destello breve de D.
    for (name,reason) in [("0430","destello"),("0624","mitades"),("0670","mitades"),("0514","cuadrantes"),("1268","destello")] {
      let u=URL(fileURLWithPath:"Tests/Fixtures/caso-"+name+".mp4")
      let movie=try Reader.read(u)
      do {_ = try Decision.run(movie,url:u,engine:engine,level:.pulp);preconditionFailure("Aceptó "+name)}
      catch let problem as Problem {precondition(problem.message.contains(reason),problem.message)}
    }
    // Guante azul junto a otro dedo, con dos orientaciones y otro caso con tres dedos.
    for (name,withdrawal,expected,flag,rotated) in [("0282",2.50,0.624,"cociente_local",true),
       ("1112",2.75,1.082,"contraste_local",false),("0464",2.30556,1.319,"cociente_local",true)] {
      let u=URL(fileURLWithPath:"Tests/Fixtures/caso-"+name+".mp4")
      let a=try Decision.run(Reader.read(u),url:u,engine:engine,level:.pulp)
      precondition(a.pulp!.flags.contains(flag),name)
      precondition(abs(a.clockStart-withdrawal)<0.03 && abs(a.clockDuration-expected)<0.30)
      precondition(a.path!.boxes.allSatisfy{(rotated ? 1-$0.midY : $0.midX)<0.45})
      let j=a.c.end
      precondition(a.t[j-1]<a.end && a.end<=a.t[j] && a.percent(j-1)<90 && a.percent(j)>=90)
      let w=(a.end-a.t[j-1])/(a.t[j]-a.t[j-1])
      precondition(abs((1-w)*a.percent(j-1)+w*a.percent(j)-90)<0.00001)
      let rows=a.export14().split(separator:"\n").dropFirst()
      for line in rows {
        let r=line.split(separator:",",omittingEmptySubsequences:false)
        precondition(r.count==136 && r[34]==(a.pulp!.chromatic ? "cociente_local":"proyeccion_rgb"))
        precondition(abs(Double(r[7])!-a.end)<0.000001)
      }
    }
    // Controles luminosos que produjeron tiempos en versiones anteriores.
    for name in ["reflejo-0002","reflejo-0420","reflejo-0422","reflejo-0423","reflejo-0424",
                 "luz-0475","luz-0476","luz-0477","luz-0479","prueba-0632","prueba-0633","prueba-0210",
                 "prueba-0312","prueba-0420","prueba-0530","prueba-0603","lampara-0217"] {
      let u=URL(fileURLWithPath:"Tests/Fixtures/"+name+".mp4")
      do { _=try Decision.run(Reader.read(u),url:u,engine:engine,level:.pulp)
           preconditionFailure("Destello aceptado "+name) }
      catch let p as Problem {precondition(p.message.hasPrefix("Posible destello local"),p.message)}
    }
    for name in ["0060","0061","0296","0299","0471","0473"] {
      let u=URL(fileURLWithPath:"Tests/Fixtures/multiple-"+name+".mp4")
      do { _=try Decision.run(Reader.read(u),url:u,engine:engine,level:.pulp)
           preconditionFailure("Control con varios dedos aceptado "+name) }
      catch let p as Problem {
        precondition(p.message.hasPrefix(name.hasPrefix("00") ? "Posible destello local" : "Se detectó otra retirada"),p.message)
      }
    }
    for name in ["0018","0111","0113","0508"] {
      let u=URL(fileURLWithPath:"Tests/Fixtures/fondo-"+name+".mp4")
      do { _=try Decision.run(Reader.read(u),url:u,engine:engine,level:.pulp)
           preconditionFailure("Control de fondo claro aceptado "+name) }
      catch let p as Problem {
        precondition(p.message.hasPrefix(name.hasPrefix("011") ? "Posible destello local" : "La silueta y la recuperación"),p.message)
      }
    }
    for name in ["0158","0259","0324"] {
      let u=URL(fileURLWithPath:"Tests/Fixtures/mitad-"+name+".mp4")
      do { _=try Decision.run(Reader.read(u),url:u,engine:engine,level:.pulp)
           preconditionFailure("Asimetría aceptada "+name) }
      catch let p as Problem {precondition(p.message.hasPrefix("El cambio se concentra"),p.message)}
    }
    // Comprobar la trayectoria en las coordenadas mostradas tras el giro.
    for (name,x,y) in [("0121",0.29,0.74),("0138",0.74,0.74),("0144",0.68,0.26)] {
      let u=URL(fileURLWithPath:"Tests/Fixtures/claro-"+name+".mp4")
      let z=try Decision.run(Reader.read(u),url:u,engine:engine,level:.pulp)
      precondition(z.pulp?.flags.contains("silueta_cromatica")==true)
      precondition(z.path!.boxes.allSatisfy{hypot($0.midX-x,$0.midY-y)<0.08})
      precondition(z.clockStart<z.t[z.shot!.lowerBound] && z.clockDuration>0)
    }
    let anchor=PadMap.Patch(digit:3,center:CGPoint(x:0.4,y:0.3),
      polygon:[CGPoint(x:0.38,y:0.28),CGPoint(x:0.41,y:0.28),CGPoint(x:0.4,y:0.32)],
      scale:0.1,seed:CGPoint(x:0.4,y:0.26))
    let map=PadMap(photos:[.init(time:2.1,regions:[anchor])],tolerance:0.015)
    precondition(map.near(2.1) != nil && map.near(2.14)==nil && map.near(0)==nil)
    s.anatomyReview=map
    s.error="Falta una punta estable al final."
    for kind in ["mapa","luz"] {
      if kind=="luz" { s.anatomyReview=nil;s.error="Posible destello local." }
      let card=Content(s:s).info(clip).frame(width:307,height:423).preferredColorScheme(.light)
      let panel=ImageRenderer(content:card)
      guard let cg=panel.cgImage else {throw Problem("Falta panel de rechazo.")}
      try NSBitmapImageRep(cgImage:cg).representation(using:.png,properties:[:])?.write(to:URL(fileURLWithPath:"build/"+kind+"214.png"))
    }
    s.anatomyReview=map
    s.clear()
    precondition(s.anatomyReview==nil && !s.findingFingers && s.result==nil)
    let home = Content(s:s).home.frame(width:890,height:570)
    let app=NSApplication.shared
    app.setActivationPolicy(.prohibited)
    let view=NSHostingView(rootView:home.preferredColorScheme(.light))
    view.frame=NSRect(x:0,y:0,width:890,height:570)
    let hidden=NSWindow(contentRect:view.frame,styleMask:[.borderless],backing:.buffered,defer:false)
    hidden.contentView=view
    view.layoutSubtreeIfNeeded()
    if let rep=view.bitmapImageRepForCachingDisplay(in:view.bounds) {
      view.cacheDisplay(in:view.bounds,to:rep)
      try rep.representation(using:.png,properties:[:])?.write(to:URL(fileURLWithPath:"build/hogar21.png"))
    }
    let cover=ImageRenderer(content:home)
    if let cg=cover.cgImage {
      try NSBitmapImageRep(cgImage:cg).representation(using:.png,properties:[:])?.write(to:URL(fileURLWithPath:"build/inicio21.png"))
    }
    let chart=Curve(m:m,cursor:m.end,pick:{_ in}).frame(width:720,height:238)
    let picture=ImageRenderer(content:chart)
    if let cg=picture.cgImage {
      try NSBitmapImageRep(cgImage:cg).representation(using:.png,properties:[:])?.write(to:URL(fileURLWithPath:"build/curva215.png"))
    }
    s.result=m
    let side=Content(s:s).info(clip).frame(width:307,height:423).preferredColorScheme(.light)
    let render=ImageRenderer(content:side)
    guard let cg=render.cgImage else {throw Problem("Falta el panel de Pulpejo.")}
    try NSBitmapImageRep(cgImage:cg).representation(using:.png,properties:[:])?.write(to:URL(fileURLWithPath:"build/panel21.png"))
    let detailsView=Content(s:s).comparisonDetails(quality)
    if let cg=ImageRenderer(content:detailsView).cgImage {
      try NSBitmapImageRep(cgImage:cg).representation(using:.png,properties:[:])?.write(to:URL(fileURLWithPath:"build/calculo216.png"))
    }
    var variable=m
    let relativeTimes=m.t[m.c.start...].map{$0-m.clockStart}
    let changes=relativeTimes.map{10*$0}
    variable.motorReview=MotorReview.evaluate(relativeTimes,details.quadrants.map{Array($0.suffix(relativeTimes.count))},
        quality:quality,control:changes,amplitude:10,worst:0.02,gap:0.02)
    precondition(variable.motorReview?.context == .exposure)
    s.result=variable
    let caution=Content(s:s).comparisonDetails(quality)
    if let cg=ImageRenderer(content:caution).cgImage {
      try NSBitmapImageRep(cgImage:cg).representation(using:.png,properties:[:])?.write(to:URL(fileURLWithPath:"build/variable217.png"))
    }
    let times=(0...180).map{Double($0)/30}
    let zones=Array(repeating:times.map{pow(10,-$0/m.clockDuration)},count:4)
    var sample=m
    sample.quality=Stability.evaluate(times,zones,startFrame:1/30.0)
    precondition(sample.quality?.reportPoint==true)
    sample.motorReview=MotorReview.evaluate(times,zones,quality:sample.quality!,
        control:Array(repeating:-21,count:times.count),amplitude:10,worst:0.02,gap:0.03)
    precondition(sample.motorReview?.engine == .crossing)
    s.result=sample
    let stableDetails=Content(s:s).comparisonDetails(sample.quality!)
    if let cg=ImageRenderer(content:stableDetails).cgImage {
      try NSBitmapImageRep(cgImage:cg).representation(using:.png,properties:[:])?.write(to:URL(fileURLWithPath:"build/motores217.png"))
    }
    let confirmed=Content(s:s).info(clip).frame(width:307,height:423).preferredColorScheme(.light)
    if let cg=ImageRenderer(content:confirmed).cgImage {
      try NSBitmapImageRep(cgImage:cg).representation(using:.png,properties:[:])?.write(to:URL(fileURLWithPath:"build/estable216.png"))
    }

    var reflection=sample
    reflection.quality?.glareVotes=3
    s.result=reflection
    let amber=Content(s:s).info(clip).frame(width:307,height:423).preferredColorScheme(.light)
    guard let warning=ImageRenderer(content:amber).cgImage else {throw Problem("Falta aviso RGB.")}
    try NSBitmapImageRep(cgImage:warning).representation(using:.png,properties:[:])?.write(to:URL(fileURLWithPath:"build/aviso2111.png"))
    let warningDetail=Content(s:s).comparisonDetails(reflection.quality!)
    if let cg=ImageRenderer(content:warningDetail).cgImage {
      try NSBitmapImageRep(cgImage:cg).representation(using:.png,properties:[:])?.write(to:URL(fileURLWithPath:"build/avisoDetalle2111.png"))
    }
    // Un tiempo bien repetible en la curva puede proceder de cuadros
    // sin información de color nueva. El panel debe distinguir ambos casos.
    let repeated=SpatialReview(state:.regular,repeated:0.72,longest:0.57,sparse:true)
    var frozen=sample
    frozen.motorReview=MotorReview.evaluate(times,zones,quality:sample.quality!,
        control:Array(repeating:-21,count:times.count),amplitude:10,worst:0.02,gap:0.03,spatial:repeated)
    precondition(frozen.motorReview?.context == .limited && frozen.motorReview!.limitsPoint)
    precondition(frozen.motorReview?.value == nil)
    frozen.quality?.reportPoint=false
    s.result=frozen
    let frozenDetail=Content(s:s).comparisonDetails(frozen.quality!)
    if let cg=ImageRenderer(content:frozenDetail).cgImage {
      try NSBitmapImageRep(cgImage:cg).representation(using:.png,properties:[:])?.write(to:URL(fileURLWithPath:"build/repetidos218.png"))
    }
    // Un cambio de amplitud puro mantiene la dirección de color. Un componente
    // adicional solo en rojo durante el retorno rompe esa proporcionalidad.
    let ticks=(0...150).map {Double($0)/30}
    let rgb=ticks.map { t -> RGB in
      let k=max(0,1-t/2)
      return RGB(r:160+5*k,g:124+24*k,b:93+12*k)
    }
    let pure=Array(repeating:rgb,count:4)
    let direct=ColorRisk.spectral(ticks,pure,crossing:2)!
    precondition(direct.count==12 && direct[8]<1e-8)
    var blend=pure
    for j in 0..<4 {
      for k in 18...40 {blend[j][k].r+=7}
    }
    let mixed=ColorRisk.spectral(ticks,blend,crossing:2)!
    precondition(mixed[5]>0.15 && mixed[8]>0.15)
    var invalid=blend
    invalid[2][50].g = .infinity
    precondition(ColorRisk.spectral(ticks,invalid,crossing:2)==nil)
    precondition(ColorRisk.spectral(ticks,[rgb],crossing:2)==nil)
    precondition(ColorRisk.spectral([0,0],pure,crossing:2)==nil)
    if let folder=ProcessInfo.processInfo.environment["CAPILAR_CIFRAS_FIXTURES"] {
      let base=URL(fileURLWithPath:folder)
      for (name,file) in [("ajuste","prueba/0281.mp4"),("repetido","largas/0013.mp4"),("control","cierre/0554.mp4")] {
        let url=base.appendingPathComponent(file)
        let result=try Decision.run(Reader.read(url,preparingPulp:true),url:url,engine:engine,level:.pulp)
        guard let q=result.quality else {throw Problem("Faltan datos de la lectura.")}
        precondition(q.reportPoint==q.limitations.isEmpty && abs(q.crossing.value-result.clockDuration)<1e-7)
        if name=="control" {
          precondition(q.glareWarning && result.colorEstimate?.light==true && result.pointSupport==nil)
        }
        let csv=result.export14().split(separator:"\n").map{$0.split(separator:",",omittingEmptySubsequences:false)}
        let fields=PointSupport.fields(result.pointSupport,point:q.reportPoint)
        precondition(csv[0].suffix(2).map(String.init)==PointSupport.csvNames)
        precondition(csv.dropFirst().allSatisfy{$0.suffix(2).map(String.init)==fields})
        if let support=result.pointSupport {
          precondition(support.proposed && q.state == .stable && q.identity?.reliable==true)
          precondition(support.reason==(name=="ajuste" ? "cruce_y_ajuste" : "color_repetido"))
          precondition(!q.glareWarning && result.colorEstimate?.light==false)
          precondition(q.reportPoint==(PointSupport.Policy.bundled?.mode=="principal"))
          if !q.reportPoint {precondition(q.limitations.map(\.rawValue)==[support.reason])}
        }
        s.result=result
        let preview=ImageRenderer(content:Content(s:s).comparisonDetails(q))
        guard let cg=preview.cgImage else {throw Problem("Falta el panel de la comprobación.")}
        try NSBitmapImageRep(cgImage:cg).representation(using:.png,properties:[:])?.write(
          to:URL(fileURLWithPath:"build/cifras-"+name+".png"))
      }
    }
    if let folder=ProcessInfo.processInfo.environment["CAPILAR_COLOR_FIXTURES"] {
      for id in ["0039","0252","0533"] {
        let url=URL(fileURLWithPath:folder).appendingPathComponent("luces/"+id+".mp4")
        let value=try Decision.run(Reader.read(url,preparingPulp:true),url:url,engine:engine,level:.pulp)
        guard let q=value.quality,let estimate=value.colorEstimate else {throw Problem("Falta la revisión del color.")}
        precondition(q.reportPoint && abs(q.crossing.value-value.clockDuration)<1e-6)
        if let lo=estimate.lo,let hi=estimate.hi {
          precondition(lo<q.crossing.value && hi>q.crossing.value)
          if estimate.light {precondition(lo<=q.crossing.lower && hi>=q.crossing.upper)}
        }
        let csv=value.export14().split(separator:"\n").map{$0.split(separator:",",omittingEmptySubsequences:false)}
        precondition(csv[0].dropLast(2).suffix(4).map(String.init)==ColorRisk.csvNames)
        precondition(csv.dropFirst().allSatisfy{$0.dropLast(2).suffix(4).map(String.init)==ColorRisk.fields(estimate)})
        s.result=value
        let renderer=ImageRenderer(content:Content(s:s).comparisonDetails(q))
        guard let cg=renderer.cgImage else {throw Problem("No se pudo dibujar el rango.")}
        try NSBitmapImageRep(cgImage:cg).representation(using:.png,properties:[:])?.write(
            to:URL(fileURLWithPath:"build/color-"+id+".png"))
      }
    }
    if let folder=ProcessInfo.processInfo.environment["CAPILAR_CURVE_FIXTURES"] {
      for (path,alert) in [("prueba/0238.mp4",false), ("formas/0149.mp4",true)] {
        let u=URL(fileURLWithPath:folder).appendingPathComponent(path)
        let result=try Decision.run(Reader.read(u,preparingPulp:true),url:u,engine:engine,level:.pulp)
        guard let q=result.quality,let d=result.motorReview else {throw Problem("Falta revisión.")}
        let exported=result.export14().split(separator:"\n").map{$0.split(separator:",",omittingEmptySubsequences:false)}
        precondition(exported[0][122]=="curva_familia" && exported[0][129]=="alerta_luz_tardia")
        precondition(d.lightConflict==alert)
        for row in exported.dropFirst() {
          precondition(row.count==136 && abs(Double(row[8])!-q.crossing.value)<1e-6)
          if alert {
            precondition(row[129]=="1" && row[122...128].allSatisfy{$0.isEmpty})
          } else {
            precondition(row[123]=="apoyo_experimental" && !q.reportPoint)
            precondition(row[122]=="Potencia" && row[129].isEmpty)
            precondition(abs(Double(row[124])!-d.curve!.seconds)<1e-6)
          }
        }
        s.result=result
        let image=ImageRenderer(content:Content(s:s).comparisonDetails(q))
        guard let cg=image.cgImage else {throw Problem("Falta la revisión de curvas.")}
        try NSBitmapImageRep(cgImage:cg).representation(using:.png,properties:[:])?.write(
          to:URL(fileURLWithPath:alert ? "build/luz2114.png" : "build/curvas2114.png"))
      }
    }
    // El guion de Sesgo13 proporciona un archivo sintético de desarrollo.
    if let filename=ProcessInfo.processInfo.environment["CAPILAR_REFRESH_FIXTURE"] {
      let url=URL(fileURLWithPath:filename)
      let input=try Reader.read(url,preparingPulp:true)
      let tested=try Decision.run(input,url:url,engine:engine,level:.pulp)
      guard let q=tested.quality,q.reportPoint,let update=tested.motorReview?.refresh else {
        throw Problem("Falta la estimación por cambios en la escena de desarrollo.")
      }
      let csv=tested.export14().split(separator:"\n").map{$0.split(separator:",",omittingEmptySubsequences:false)}
      precondition(csv[0][117]=="t90_entre_cambios_s")
      for row in csv.dropFirst() {
        precondition(row.count==136 && abs(Double(row[8])!-q.crossing.value)<1e-6)
        precondition(abs(Double(row[117])!-update.value)<1e-6)
        precondition(abs(Double(row[118])!-(update.value-q.crossing.value))<1e-6)
        precondition(Int(row[119])==update.zones && Int(row[120])==update.runs)
        precondition(abs(Double(row[121])!-update.longest)<1e-6)
      }
      var limited=q
      limited.reportPoint=false
      precondition(MotorReview.fields(tested.motorReview,quality:limited).dropLast(8).suffix(5).allSatisfy{$0.isEmpty})
      limited=q
      limited.glareVotes=3
      precondition(MotorReview.fields(tested.motorReview,quality:limited).dropLast(8).suffix(5).allSatisfy{$0.isEmpty})
      s.result=tested
      let preview=ImageRenderer(content:Content(s:s).comparisonDetails(q))
      guard let image=preview.cgImage else {throw Problem("Falta la comparación entre cruces.")}
      try NSBitmapImageRep(cgImage:image).representation(using:.png,properties:[:])?.write(
        to:URL(fileURLWithPath:"build/entreCambios2113.png"))
    }
    print("Pulpejo, referencia, exclusión de cuadros, exportación, lectura ciega y controles correctos.")
  }
}
