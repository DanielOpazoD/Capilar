import Foundation

/// Revisión adicional. Ninguna zona modifica el T90 observado.
extension SourceRisk {
  static let crossingModel: SourceRisk? = {
    guard let url = Bundle.main.url(forResource:"CrossingRisk",withExtension:"json"),
          let data = try? Data(contentsOf:url) else { return nil }
    return try? JSONDecoder().decode(SourceRisk.self,from:data)
  }()

  func crossingSupported(_ m:Measurement) -> Bool {
    guard let q = m.quality, q.state == .stable, q.identity?.reliable == true,
          !q.rescued, !q.glareWarning, m.colorEstimate?.light == false,
          q.limitations.allSatisfy({ $0 == .disagreement || $0 == .repeated }),
          let d = m.motorReview, d.follow.state == .consistent,
          d.spatial?.state == .regular, d.followUp >= d.needed,
          let x = ColorRisk.features(m), x.count == 43, x[23] == 0,
          (0...2).contains(x[20]), abs(x[12]) <= 0.055,
          (0...0.04).contains(x[16]), (0...0.30).contains(x[0]) else { return false }
    let c = q.crossing.value
    let minimum = c <= 5 ? 0.70 : (x[18] >= 0.30 ? 0.90 : 0.76)
    guard (0.5...10).contains(c), let s = score(x,at:c), s >= minimum else { return false }
    return m.crossingEvidence?.supported == true
  }
}
