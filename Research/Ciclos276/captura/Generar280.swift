import AVFoundation
import Foundation

/// Estímulos deterministas. El observador externo solo recibe la luz ideal
/// y sus propias marcas. No lee ninguna muestra de la cámara.
@main
struct Generator {
  typealias R = RegionalCapture
  static let marks = [13,44,73,116,151,211,249,294,348,401]
  static let modes = ["rapido","lento","debil","detenido89","detenido895","minimo91",
                      "destello","deriva","tardio"]
  static func value(_ mode:String, _ t:Double) -> Double {
    if t < -1.1 { return 1 }
    if t < 0 { return 0 }
    let limit:Double
    switch mode {
    case "detenido89","deriva": limit=0.89
    case "detenido895","destello": limit=0.895
    case "minimo91": limit=0.91
    default: limit=1
    }
    let period = mode=="rapido" ? 1.5 : mode=="tardio" ? 9.7 : 7.0
    return min(limit,1-pow(10,-t/period))
  }

  static func idealGreen(_ mode:String, _ t:Double) -> Double {
    let end = mode=="debil" ? 152.0:118.0
    return 160*exp(log(end/160)*value(mode,t))
  }

  static func beacon(_ s:Double) -> Bool {
    marks.contains { s >= (Double($0)-0.5)/30 && s < (Double($0)+4.5)/30 }
  }

  static func camera(_ i:Int, _ mode:String) -> [Double] {
    let s = Double(i)/30
    let t = s-2.9
    var g = idealGreen(mode,t)
    if mode=="deriva" { g -= max(0,min(1,(t-6)/2))*2.5 }
    if mode=="destello" && t>=8.2 && t<8.3 { g -= 4 }
    // El generador BGRA compartido suma textura en [-3,4].
    return [g-0.5,144,141,145,140,130,131,beacon(s) ? 206:44]
  }

  struct Row: Encodable {
    let us:Int
    let counts,beacon:Int
    let trigger:Bool
  }
  struct External: Encodable {
    let schema = "capilar-photodiode-280"
    let origin = "synthetic"
    let independent = true
    let dark = 20
    let countError = 2
    let timingUS = 500
    let rows:[Row]
  }
  static func source(_ mode:String) -> External {
    var rows = [Row]()
    for i in 0...3600 {
      let us = i*4000
      let s = Double(us-171000)/1_003_000
      let g = idealGreen(mode,s-2.9)
      let light = 20000*pow(g/160,2.2)
      rows.append(Row(us:us,counts:20+Int(light.rounded())+(i%3-1),
                      beacon:beacon(s) ? 3010:210,trigger:s>=2.9))
    }
    return External(rows:rows)
  }
  static func main() throws {
    let folder = URL(fileURLWithPath:CommandLine.arguments[1],isDirectory:true)
    let selected = Array(CommandLine.arguments.dropFirst(2))
    let encoder = JSONEncoder()
    encoder.outputFormatting = [.sortedKeys]
    for mode in modes where selected.isEmpty || selected.contains(mode) {
      try encoder.encode(source(mode)).write(to:folder.appendingPathComponent(mode+"-fuente.json"))
      let rates = [12,2]
      let takes = try rates.map { try R.Take(bitrate:$0*1_000_000,sync:true,compareCore:true) }
      for i in 0..<420 {
        if i>0 { Thread.sleep(forTimeInterval:0.055) }
        try autoreleasepool {
          let sample = try StudyRunner.make(i,mode,values:camera(i,mode))
          for take in takes {
            try StudyTest.check(try take.push(sample,settings:StudyTest.settings),"Cuadro omitido")
          }
        }
      }
      for (rate,take) in zip(rates,takes) {
        let report = try take.finish()
        try encoder.encode(report).write(to:folder.appendingPathComponent(mode+"-\(rate).json"))
      }
      print(mode)
    }
  }
}
