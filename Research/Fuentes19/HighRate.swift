import Foundation

// Solo para el banco de películas nativas a 50 y 60 Hz. Los dos muestreos
// controlan el cruce original, sin estimar tiempos a partir de la frecuencia.
enum HighRate {
  static func check(_ reading:PhoneReading, file:URL, model:SourceRisk) throws -> Bool {
    guard !reading.rejectReflection, reading.quality.state == .stable,
          reading.quality.identity?.reliable == true, !reading.quality.glareWarning,
          reading.quality.limitations.allSatisfy({ $0 == .repeated || $0 == .disagreement }) else {return false}
    let clip = try Reader.read(file,preparingPulp:true)
    guard (49...61).contains(clip.fps) else {return false}
    let frames: [PixelFrame]
    if let palm=clip.palm { frames=palm.frames }
    else { frames=try Footage.decode(file,clip,from:0,seconds:clip.time.last!+0.02,palmar:true).frames }
    guard frames.count==clip.time.count else {return false}
    for phase in 0...1 {
      let zero=clip.time[phase]
      let indices=stride(from:phase,to:frames.count,by:2)
      let sub=Clip(time:indices.map{clip.time[$0]-zero}, traces:[], aspect:clip.aspect,
                   offset:clip.offset+zero, palm:PalmFrames(url:file,frames:indices.map{frames[$0]}))
      let part=try PhoneReading.evaluate(sub,url:file,hdr:reading.hdr).forPresentation()
      guard model.review(part.measurement)?.accepted == true,
            abs(part.offset+part.measurement.clockStart-reading.offset-reading.measurement.clockStart)<=0.10,
            abs(part.quality.crossing.value-reading.quality.crossing.value)<=0.15 else {return false}
    }
    return true
  }
}
