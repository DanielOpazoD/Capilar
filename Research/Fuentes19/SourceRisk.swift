import Foundation

/// Selecciona un cruce ya observado. No estima el tiempo ni cambia el reloj.
struct SourceRisk: Decodable {
  let schema, count: Int
  let model: ColorEnvelope.Ensemble

  static let bundled: SourceRisk? = {
    guard let url = Bundle.main.url(forResource:"SourceRisk",withExtension:"json"),
          let data = try? Data(contentsOf:url) else { return nil }
    return try? JSONDecoder().decode(SourceRisk.self,from:data)
  }()

  struct Review {
    let score: Double
    let threshold: Double
    var accepted: Bool { score > threshold }
  }

  func review(_ m: Measurement) -> Review? {
    guard schema == 1, count == 57, let q = m.quality, q.state == .stable,
          q.identity?.reliable == true, !q.rescued,
          q.limitations.allSatisfy({ $0 == .disagreement || $0 == .repeated }),
          let d = m.motorReview, let spatial = d.spatial,
          d.follow.state.rawValue == "sin_patron", spatial.state == .regular,
          d.followUp >= d.needed, m.colorEstimate?.light == false,
          !q.glareWarning, let x = ColorRisk.features(m), x.count == 43,
          (0...2).contains(x[20]), x[23] == 0, abs(x[12]) <= 0.04,
          (0...0.30).contains(spatial.longest), (0...0.045).contains(x[16]),
          (0...0.40).contains(m.spread), (0...0.30).contains(q.sensitivity),
          (0...0.25).contains(x[0]) else { return nil }
    let c = q.crossing.value
    guard (0.5...10).contains(c) else { return nil }
    let extra = [c,abs(x[7])*c,abs(x[12]),x[19]*c,x[14]*c,x[13]*c,
                 x[0]*c,abs(x[10]),abs(x[11]),abs(x[24])*c,abs(x[25])*c,
                 abs(x[17]),x[9]*c,x[42]*x[31]]
    let v = (x+extra).map { Double(Float($0)) }
    guard v.count == count, v.allSatisfy(\.isFinite),
          let margin = model.score(v), margin.isFinite else { return nil }
    return Review(score:1/(1+exp(-margin)), threshold:x[18] >= 0.30 ? 0.90 : 0.80)
  }
}
