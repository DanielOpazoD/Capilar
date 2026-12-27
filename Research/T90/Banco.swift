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

private struct Stats {
  var n = 0, mean = 0.0, m2 = 0.0, absolute = 0.0
  mutating func add(_ x: Double) {
    n += 1
    let delta = x - mean
    mean += delta / Double(n)
    m2 += delta * (x - mean)
    absolute += abs(x)
  }
  var bias: String { n > 0 ? fmt(mean) : "" }
  var sd: String { n > 1 ? fmt(sqrt(max(0, m2)/Double(n-1))) : "" }
  var mae: String { n > 0 ? fmt(absolute / Double(n)) : "" }
}

private struct Cell {
  let target, power, hidden, tail: Double
  let fps, noise: Int
  let rounded: Bool
  let label: String

  func residual(_ time: Double) -> Double {
    pow(10, -pow(time/target, power))
  }

  // Tiempo absoluto respecto de la retirada. Con meseta conocida y la
  // amplitud que queda al despejar, el periodo visible es este valor menos h.
  func crossing(_ peak: Double, _ base: Double = 0) -> Double {
    target * pow(-log10(0.1 * residual(peak) + 0.9 * base), 1 / power)
  }

  func run(_ seed: UInt64) -> String {
    var errors = Stats(), exposed = Stats(), delayed = Stats(), finiteTail = Stats()
    var peakLag = Stats(), smoothing = Stats(), fixed = Stats(), acceptedSlope = Stats()
    var central = 0, bad = 0, rejectedBad = 0
    let trials = (noise == 0 && fps != 0) ? 1 : 12
    for trial in 0..<trials {
      var clock = Generator(state: seed &+ UInt64(trial))
      var rng = Generator(state: (seed &+ UInt64(trial)) ^ 0x5dc03ba7e7129a4b)
      var t = [Double]()
      var time = hidden
      while time <= target + tail + 1e-10 {
        t.append(time)
        if fps == 0 { time += (0.6 + 0.8 * clock.u())/30 }
        else { time = hidden + Double(t.count)/Double(fps) }
      }
      var traces = Array(repeating: [RGB](), count: 4)
      var control = [Double]()
      let sigma = Double(noise)/100
      for time in t {
        let f = residual(time)
        let shared = sigma > 0 ? rng.normal() : 0
        var average = 0.0
        for q in 0..<4 {
          // Igual varianza común e independiente, DE de cada zona = sigma.
          let jitter = sigma > 0 ? sigma * (shared + rng.normal())/sqrt(2) : 0
          let green = 105 + 28 * (f + jitter)
          let g = rounded ? green.rounded() : green
          traces[q].append(RGB(r: 180, g: g, b: 80))
          average += g * 0.25
        }
        control.append(100 * log(average / 180))
      }
      guard let c = T90.curve(control, t) else { continue }
      central += 1
      guard let a = try? T90.joint(traces, t, c) else { continue }
      let j = a.end, p = c.peak
      let end = T90.interpolate(t[j-1], t[j], left: (1-a.signal[j-1])*100, right: (1-a.signal[j])*100)
      let base = med(t.suffix(whileAfter: t.last! - T90.tailSeconds).map(residual))
      let ideal = crossing(hidden), peak = crossing(t[p]), approx = crossing(t[p], base)
      errors.add(end-target)
      exposed.add(end-ideal)
      peakLag.add(t[p]-hidden)
      delayed.add(peak-ideal)
      finiteTail.add(approx-peak)
      smoothing.add(end-approx)
      fixed.add(t[j]-end)
      let problem = abs(end-target) > 0.5
      if problem { bad += 1 }

      // Ensayo de pendiente separado. Solo se observa, jamás veta en la aplicación.
      let first = max(t[p], t.last! - max(1, 0.5 * end))
      let part = t.indices.filter { t[$0] >= first }
      let mid = part.map { t[$0] }.reduce(0,+) / Double(part.count)
      var xx = 0.0, xy = 0.0
      for k in part {
        let dt = t[k]-mid
        xx += dt*dt
        xy += dt*(control[k]-c.baseline)
      }
      if xx > 0 && abs(xy/xx)/c.amp < 0.025 { acceptedSlope.add(end-target) }
      else if problem { rejectedBad += 1 }
    }
    let a = [String(target), String(power), fps == 0 ? "variable" : String(fps),
             String(hidden), label, String(tail), String(noise), rounded ? "8" : "float",
             String(trials), String(central), String(errors.n)]
    let b = [errors.bias, errors.sd, errors.mae, exposed.bias, exposed.sd, exposed.mae,
             fmt(crossing(hidden)-target), peakLag.bias, delayed.bias, finiteTail.bias,
             smoothing.bias, fixed.bias, String(bad), String(acceptedSlope.n),
             acceptedSlope.mae, String(rejectedBad)]
    return (a+b).joined(separator: ",")
  }
}

private extension Array where Element == Double {
  func suffix(whileAfter start: Double) -> ArraySlice<Double> {
    self[(firstIndex { $0 >= start } ?? count)...]
  }
}

@main
struct Bank {
  static func main() {
    let args = CommandLine.arguments
    let target = Double(args[1])!
    print("T_s,p,fps,oculto_s,cola,cola_s,ruido_pct,bits,total,central,emitidas,sesgo_s,de_s,mae_s,sesgo_visible_s,de_visible_s,mae_visible_s,efecto_oculto_s,demora_pico_s,efecto_pico_s,efecto_cola_s,residuo_s,redondeo_fotograma_s,errores_gt05,pasan_pendiente,mae_pendiente_s,errores_gt05_retirados")
    var seed = UInt64((target*100).rounded()) * 10000000
    for power in [0.85, 1, 1.6] {
      for fps in [15,24,30,60,0] {
        for h in [0.0,0.07,0.14,0.30] {
          seed += 1000
          for (label, tail) in [("corte",0.0), ("033",0.33), ("1s",1), ("2s",2), ("T",target), ("2T",2*target)] {
            for noise in [0,1,2,3] {
              for rounded in [false,true] {
                let c = Cell(target: target, power: power, hidden: h, tail: tail,
                             fps: fps, noise: noise, rounded: rounded, label: label)
                print(c.run(seed))
              }
            }
          }
        }
      }
    }
  }
}
