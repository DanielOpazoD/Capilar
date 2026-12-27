import Foundation

@main
struct SignalTest {
  static func main() throws {
    // Las precondiciones siguen activas al compilar con -O.
    let eps = 1e-10
    precondition(abs(T90.interpolate(0.03, 0.10, left: 86, right: 91) - 0.086) < eps)
    precondition(T90.interpolate(0, 1, left: 90, right: 90) == 1)
    precondition(T90.interpolate(0, 1, left: 81, right: 89) == 1)
    precondition(T90.filter3([2, 3, 2, 5]) == [2, 2, 3, 5])
    let fit = T90.decreasing([4, 0.9, 0.3, 0.7, 0.1], from: 1)
    precondition(fit == [4, 1, 0.5, 0.5, 0.1])
    let filtered = T90.temporal([1, 0.8, 0.4, 0.2], [0, 0.2, 0.25, 0.4], 0)
    precondition(abs(filtered[1] - 2.0 / 3.0) < eps && filtered[0] == 1)
    let t = (0...180).map { Double($0)/30 }
    let y = t.map { 105 + 28 * pow(10, -$0/2) }
    let x = y.map { 100 * log($0/180) }
    guard let c = T90.curve(x, t) else { fatalError("Se perdió la curva de referencia") }
    precondition(c.peak == 0)
    let zone = y.map { RGB(r: 180, g: $0, b: 80) }
    let quadrants = Array(repeating: zone, count: 4)
    let m = try T90.joint(quadrants, t, c)
    let j = m.end
    let finish = T90.interpolate(t[j-1], t[j], left: (1-m.signal[j-1])*100, right: (1-m.signal[j])*100)
    precondition(abs(finish - 2) < 0.02 && m.worst == 0 && m.gap == 0)
    let shifted = t.map { $0 + 0.14 }
    let late = try T90.joint(quadrants, shifted, c)
    precondition(late.end == j && abs(shifted[j] - t[j] - 0.14) < eps)
    // Los casos patológicos deben quedar sin tiempo.
    precondition(T90.curve([], []) == nil)
    precondition(T90.curve(Array(repeating: 1, count: t.count), t) == nil)
    precondition(T90.curve(x, Array(t.dropFirst())) == nil)
    var broken = t
    broken[4] = broken[3]
    precondition(T90.curve(x, broken) == nil)
    broken[4] = .nan
    precondition(T90.curve(x, broken) == nil)
    precondition((try? T90.joint([zone], t, c)) == nil)
    var discordant = quadrants
    discordant[3] = t.map { RGB(r: 180, g: 105 + 28 * pow(10, -$0/0.6), b: 80) }
    precondition((try? T90.joint(discordant, t, c)) == nil)
    let other = try T90.joint(quadrants, t, c, chromatic: true)
    precondition(other.end > 0 && other.signal[other.end] <= 0.1)
    print("T90 · interpolación, filtros, origen, proyección, concordancia y rechazos verificados.")
  }
}
