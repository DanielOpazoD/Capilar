import AVFoundation
import Foundation

@main
struct Generator {
  typealias R=RegionalCapture
  static let modes=["escalera","rapido","lento","ganancia","deriva","testigo",
                    "detenido89","detenido895","reanudado","minimo91","local",
                    "transferencia","obstruccion","tardio"]
  static let levels=[0.48,0.91,-0.10,0.87,0.24,0.98,0.64,0.08,1.07,0.76,
                     0.32,0.89,0.00,0.80,0.56,0.94,0.16,0.84,0.40,0.70]
  let index:Int
  var mode:String { Self.modes[index] }
  var slope:Double { index==0 ? 1.001 : 0.998+Double(index%5)*0.0007 }
  var trigger:Double { 2.82+Double(index%5)*0.023 }
  var pulses:[Int] {
    var values=[13,44,76,116,157,207,245,298,348,401]
    if index>0 {
      for j in 1..<9 {
        values[j]+=(j%2==0 ? 1:-1)*(3+(index*3+j*7)%5)
      }
    }
    return values
  }
  func flash(_ s:Double) -> Bool {
    pulses.contains { s >= (Double($0)-0.5)/30 && s < (Double($0)+4.5)/30 }
  }
  func physical(_ t:Double) -> Double {
    if t < -1.1 { return 1 }
    if t < 0 { return 0 }
    if index==0 { return Self.levels[min(19,Int(t*2))] }
    let duration:Double
    switch mode {
    case "rapido": duration=1.65
    case "lento": duration=7.35
    case "ganancia": duration=6.2
    case "testigo": duration=7.65
    case "tardio": duration=9.6
    default:duration=6.8
    }
    let shape=0.82+Double(index%4)*0.22
    let x=1-pow(10,-pow(t/duration,shape))
    switch mode {
    case "detenido89","local": return min(0.89,x)
    case "deriva","detenido895","obstruccion": return min(0.895,x)
    case "minimo91": return min(0.91,x)
    case "reanudado": return min(x,0.888+max(0,t-7.9)*0.055)
    default:return x
    }
  }

  func camera(_ s:Double) -> [Double] {
    let t=s-trigger
    let q=physical(t)
    let scale=mode=="transferencia" ? -0.12:0.32
    let progress=max(0,min(1,(t-3)/3.2))
    let local=mode=="local" ? 3.2*progress:0
    let center=163-50*(q+scale*q*(1-q))-local
    let a,b:Double
    switch mode {
    case "escalera": a=1+0.008*sin(1.7*s); b=0.6*cos(3.1*s)
    case "ganancia": a=1+0.024*progress; b=0
    case "deriva","reanudado": a=1; b = -3.6*progress
    case "testigo","detenido895","minimo91","obstruccion":
      a=1-0.01*progress; b = -0.6*progress+0.4*sin(s*2.1)
    default: a=1; b=0
    }
    var g=[center,87,109,125,148,175,196].map { $0*a+b-0.5 }
    if mode=="testigo" && t>4 && t<8 { g[3]+=14 }
    if mode=="obstruccion" && t>5.4 && t<8 {
      g[1]+=17; g[3]-=19; g[6]-=13
    }
    return g+[flash(s) ? 206:44]
  }
  struct Row:Encodable {
    let us,counts,beacon:Int
    let trigger:Bool
  }
  struct Source:Encodable {
    let schema="capilar-photodiode-280"
    let origin="synthetic"
    let independent=true
    let dark=40
    let countError=3
    let timingUS=650
    let rows:[Row]
  }
  func source() -> Source {
    var rows=[Row]()
    for i in 0...3600 {
      let us=i*4000
      let s=Double(us-138500-index*3000)/(1e6*slope)
      let raw=38000*exp(-0.68*physical(s-trigger))
      rows.append(Row(us:us,counts:40+Int(raw.rounded())+((i*17+index)%5-2),
                      beacon:flash(s) ? 3050:360,trigger:s>=trigger))
    }
    return Source(rows:rows)
  }
  func generate(_ folder:URL) throws {
    let e=JSONEncoder()
    e.outputFormatting = [.sortedKeys]
    try e.encode(source()).write(to:folder.appendingPathComponent(mode+"-fuente.json"))
    let take=try R.Take(bitrate:12_000_000,sync:true,compareCore:true)
    for i in 0..<420 {
      if i>0 { Thread.sleep(forTimeInterval:0.046) }
      try autoreleasepool {
        let sample=try StudyRunner.make(i+430*index,mode,values:camera(Double(i)/30))
        try StudyTest.check(try take.push(sample,settings:StudyTest.settings),"Cuadro omitido")
      }
    }
    let capture=try take.finish()
    try e.encode(capture).write(to:folder.appendingPathComponent(mode+".json"))
    print(mode)
  }
  static func main() throws {
    let folder=URL(fileURLWithPath:CommandLine.arguments[1],isDirectory:true)
    let selected=CommandLine.arguments.dropFirst(2)
    for i in modes.indices where selected.isEmpty || selected.contains(modes[i]) {
      try Generator(index:i).generate(folder)
    }
  }
}
