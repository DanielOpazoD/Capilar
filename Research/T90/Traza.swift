import Foundation

// Entrada por línea de pares tiempo,valor separados por espacios. Para las
// señales externas el valor crece con el color. Para las ideales es la
// fracción residual. Una traza escalar jamás equivale a cuatro zonas medidas.
@main
struct TraceStudy {
  static func scalar(_ t: [Double], _ y: [Double]) -> Double? {
    guard t.count >= 13, t.last! - t[0] > 0.9 else { return nil }
    let a = T90.filter3(y)
    let tail = t.indices.filter { t[$0] >= t.last! - T90.tailSeconds }
    let base = med(tail.map { a[$0] })
    let peak = t.indices.filter { t[$0]-t[0] <= 0.165 }.min { a[$0] < a[$1] }!
    let span = base - a[peak]
    guard span > 0 else { return nil }
    let smooth = T90.temporal(a.map { (base-$0)/span }, t, peak)
    let fit = T90.decreasing(smooth, from: peak)
    guard let j = (peak+1..<t.count).first(where: { fit[$0] <= 0.1 }) else { return nil }
    return T90.interpolate(t[j-1], t[j], left: (1-fit[j-1])*100, right: (1-fit[j])*100)
  }

  static func main() {
    while let line = readLine() {
      let pairs = line.split(separator: " ").map { $0.split(separator: ",").map { Double($0)! } }
      let t = pairs.map { $0[0] }
      let y = pairs.map { $0[1] }
      precondition(zip(t,t.dropFirst()).allSatisfy { $0 < $1 })
      if CommandLine.arguments.contains("--scalar") {
        print(scalar(t,y).map { String($0) } ?? "NA")
      } else {
        // Comparación a fotogramas idénticos. Se aísla el efecto de
        // representar el cambio con 28 niveles de verde.
        var values = [String]()
        for rounded in [false,true] {
          let g = y.map { 105 + 28*$0 }.map { rounded ? $0.rounded() : $0 }
          let zone = g.map { RGB(r:180,g:$0,b:80) }
          guard let c = T90.curve(g.map { 100 * log($0/180) },t),
                let q = try? T90.joint(Array(repeating:zone,count:4),t,c)
          else { values.append("NA"); continue }
          let j = q.end
          let end = T90.interpolate(t[j-1], t[j], left:(1-q.signal[j-1])*100,right:(1-q.signal[j])*100)
          values.append(String(end))
        }
        print(values.joined(separator:" "))
      }
    }
  }
}
