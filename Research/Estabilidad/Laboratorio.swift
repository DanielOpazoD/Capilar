// Ensayo analítico del código de producción, sin la cámara ni los vetos de anatomía.
import Foundation

private struct Generator {
  var state: UInt64
  mutating func u() -> Double {
    state &+= 0x9e3779b97f4a7c15
    var z = state
    z = (z ^ (z >> 30)) &* 0xbf58476d1ce4e5b9
    z = (z ^ (z >> 27)) &* 0x94d049bb133111eb
    return (Double((z ^ (z >> 31)) >> 11) + 0.5) / 9007199254740992
  }
  mutating func normal() -> Double {
    let a = u(), b = u()
    return sqrt(-2 * log(a)) * cos(2 * .pi * b)
  }
}

private func fmt(_ x: Double?) -> String {
  guard let x, x.isFinite else { return "" }
  return String(format: "%.6f", x)
}

// Mismas señales que en el Laboratorio T90. No se conocen los valores
// verdaderos dentro de T90.joint ni Stability.evaluate.
@main
struct Lab {
  static func main() {
    print("real_s,forma,registro_en_T,ruido,replica,cruce_s,estado,meseta_s,ajuste_s,min_s,max_s,ajuste_min_s,ajuste_max_s,pendiente,desfase_asintota,fuera_tolerancia,puntual_fuera")
    var rng=Generator(state:0xd2e9af351730)
    for target in [1.0,2,3,5] {
      for shape in [1.0,0.85,1.7] {
        for length in [1.0,1.5,2,3] {
          for noise in [0.0,0.02] {
            for trial in 1...(noise==0 ? 1 : 12) {
              let t=(0...Int(30*target*length)).map {Double($0)/30}
              var zones=Array(repeating:[RGB](),count:4), center=[Double]()
              for x in t {
                let signal=pow(10.0,-pow(x/target,shape)), common=rng.normal()
                var avg=0.0
                for q in 0..<4 {
                  let g=105+28*(signal+noise*(common+rng.normal())/sqrt(2))
                  zones[q].append(RGB(r:180,g:g,b:80))
                  avg+=g/4
                }
                center.append(100*log(avg/180))
              }
              var out=[fmt(target),fmt(shape),fmt(length),fmt(noise),String(trial)]
              guard let main=T90.curve(center,t),
                    let joint=try? T90.joint(zones,t,main) else {
                print((out+["","rechazo"]+Array(repeating:"",count:10)).joined(separator:","))
                continue
              }
              let p=main.peak,j=joint.end
              let old=T90.interpolate(t[j-1],t[j],left:100*(1-joint.signal[j-1]),right:100*(1-joint.signal[j]))
              let q=Stability.evaluate(Array(t[p...]),joint.regions.map{Array($0[p...])},startFrame:1/30.0)!
              precondition(abs(old-q.crossing.value)<1e-8)
              let bad=abs(old-target)>max(0.15,0.05*target)
              out += [fmt(old),q.state == .stable && !q.reportPoint ? "estable_con_intervalo":q.state.rawValue,fmt(q.stableFrom),fmt(q.fitted?.value)]
              out += [fmt(q.crossing.lower),fmt(q.crossing.upper),fmt(q.fitted?.lower),fmt(q.fitted?.upper)]
              out += [fmt(q.slope),fmt(q.offset),bad ? "1" : "0",bad && q.reportPoint ? "1":"0"]
              print(out.joined(separator:","))
            }
          }
        }
      }
    }
  }
}
