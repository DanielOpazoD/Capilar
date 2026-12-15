import Foundation
import Darwin

@main
struct Profile {
  struct Instant {
    let wall = DispatchTime.now().uptimeNanoseconds
    let cpu = clock()
    func ms(_ start: Instant) -> [Double] {
      [Double(wall-start.wall) / 1e6, Double(cpu-start.cpu)*1000 / Double(CLOCKS_PER_SEC)]
    }
  }
  static func main() throws {
    let engine = try Decision.engine()
    let files = ["Resources/Pulpejo.mp4","Tests/Fixtures/segmenta-centro.mp4",
                 "Tests/Fixtures/segmenta-pares.mp4","Tests/Fixtures/pulpejo-asincrono.mp4",
                 "Tests/Fixtures/segmenta-luz.mp4"]
    print("video,vuelta,ruta,lectura_ms,lectura_cpu_ms,analisis_ms,analisis_cpu_ms,total_ms,total_cpu_ms")
    for file in files {
      let url = URL(fileURLWithPath: file)
      var original: String?
      for i in 0...6 {
        #if BASE
        let modes = [false]
        #else
        let modes = i.isMultiple(of: 2) ? [false,true] : [true,false]
        #endif
        for fast in modes {
          try autoreleasepool {
            let start = Instant()
            #if BASE
            let clip = try Reader.read(url)
            #else
            let clip = try Reader.read(url, preparingPulp: fast)
            if fast { precondition(clip.palm != nil) }
            #endif
            let mid = Instant()
            let value: Measurement?
            let problem: String?
            do {
              value = try Decision.run(clip,url:url,engine:engine,level:.pulp)
              problem = nil
            } catch let e as Problem {
              value = nil
              problem = e.message
            }
            let finish = Instant()
            let bytes = value?.export14() ?? problem!
            if let original { precondition(bytes == original, file) }
            else { original = bytes }
            guard i > 0 else { return }
            let fields = (mid.ms(start) + finish.ms(mid) + finish.ms(start)).map { String(format: "%.4f",$0) }
            print(([url.lastPathComponent,String(i),fast ? "pulpejo" : "original"] + fields).joined(separator:","))
          }
        }
      }
    }
  }
}
