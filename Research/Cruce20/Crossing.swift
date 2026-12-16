import Foundation

/// Revisión adicional. Ninguna zona modifica el T90 observado.
extension SourceRisk {
  static let crossingModel: SourceRisk? = {
    guard let url = Bundle.main.url(forResource:"CrossingRisk",withExtension:"json"),
          let data = try? Data(contentsOf:url) else { return nil }
    return try? JSONDecoder().decode(SourceRisk.self,from:data)
  }()

  // El reloj puede seguir avanzando aunque el color permanezca congelado.
  // Exigir soporte temporal alrededor del cruce y concordancia local en 3/4 zonas.
  static func supported(_ time:[Double], _ zones:[[Double]], _ rgb:[[RGB]], at c:Double) -> Bool {
    guard c.isFinite, time.count >= 3, zones.count == 4, rgb.count == 4,
          zones.allSatisfy({ $0.count == time.count }),
          rgb.allSatisfy({ $0.count == time.count }) else { return false }
    let window = time.indices.dropFirst().filter { abs(time[$0]-c) <= 0.35 }
    guard !window.isEmpty else { return false }
    var before = false, after = false, votes = 0
    for (z,colors) in zip(zones,rgb) {
      var changes = 0
      for i in window {
        let a = colors[i-1], b = colors[i]
        if max(abs(a.r-b.r),abs(a.g-b.g),abs(a.b-b.b)) > 1e-5 {
          changes += 1
          if time[i] <= c && time[i] >= c-0.10 { before = true }
          if time[i] > c && time[i] <= c+0.10 { after = true }
        }
      }
      guard changes*5 >= window.count,
            let j = z.firstIndex(where: { $0 <= 0.10 }), j > 0 else { continue }
      let tc = time[j-1] + (time[j]-time[j-1])*(z[j-1]-0.10)/(z[j-1]-z[j])
      if abs(tc-c) <= 0.15 { votes += 1 }
    }
    return before && after && votes >= 3
  }

  func crossingSupported(_ m:Measurement) -> Bool {
    guard let q = m.quality, q.state == .stable, q.identity?.reliable == true,
          !q.rescued, !q.glareWarning, m.colorEstimate?.light == false,
          q.limitations.allSatisfy({ $0 == .disagreement || $0 == .repeated }),
          let d = m.motorReview, d.follow.state == .consistent,
          d.spatial?.state == .regular, d.followUp >= d.needed,
          let x = ColorRisk.features(m), x.count == 43, x[23] == 0,
          (0...2).contains(x[20]), abs(x[12]) <= 0.055,
          (0...0.04).contains(x[16]), (0...0.30).contains(x[0]),
          let trace = m.pulp, let span = m.shot, span.contains(m.c.start) else { return false }
    let c = q.crossing.value
    let minimum = c <= 5 ? 0.70 : (x[18] >= 0.30 ? 0.90 : 0.76)
    guard (0.5...10).contains(c), let s = score(x,at:c), s >= minimum else { return false }
    let start = m.c.start - span.lowerBound
    return Self.supported(m.t[m.c.start...].map { $0-m.clockStart },
                          trace.quadrants.map { Array($0.dropFirst(start)) },
                          trace.sectorRGB.map { Array($0.dropFirst(start)) }, at:c)
  }
}
