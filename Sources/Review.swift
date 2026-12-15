import CryptoKit
import Foundation

// Una fila por lectura. Se registra también la abstención del lector o del algoritmo.
// La huella permite emparejar lecturas independientes del mismo archivo sin su nombre.
struct Review {
  var visible: Double?
  var returned: Double?
  var point: CGPoint?
  var reason: String = "medible"
  var duration: Double? {
    guard let visible, let returned, returned > visible, reason == "medible" else { return nil }
    return returned - visible
  }
  var ready: Bool { reason != "medible" || (duration != nil && point != nil) }

  static func fingerprint(_ url: URL) throws -> String {
    let input = try FileHandle(forReadingFrom: url)
    defer { try? input.close() }
    var hash = SHA256()
    while let block = try input.read(upToCount: 1_048_576), !block.isEmpty {
      hash.update(data: block)
    }
    return hash.finalize().prefix(12).map { String(format: "%02x", $0) }.joined()
  }

  func row(
    key: String, simulation: Bool, model: Measurement?, hint: Withdrawal?, lightCheck: String? = nil
  ) -> String {
    func number(_ value: Double?) -> String {
      if let value { return String(format: "%.6f", value) }
      return ""
    }
    var headline =
      "version,huella_video,simulacion,lector,visible_s,retorno_visual_s,intervalo_visual_s,x_lector,y_lector,automatico,x_auto,y_auto,inicio_auto_s,t90_visible_s,diferencia_auto_menos_visual_s,movimiento_s,desde_movimiento_s,intervalo_calibrado_s,intervalo_sin_guante_s,filtro_luz,ajuste_curva_18_s"
    let rect = model?.area.rect ?? hint?.rect
    if lightCheck == "pulpejo" || model?.pulp != nil {
      headline=headline.replacingOccurrences(of:"lector,visible_s",with:"lector,retirada_lector_s")
        .replacingOccurrences(of:"inicio_auto_s,t90_visible_s",with:"retirada_auto_s,t90_desde_retirada_s")
    }
    let diff = duration.flatMap { d in model.map { $0.clockDuration - d } }
    let decision: String
    if let m = model {
      decision = m.reference
    } else if let h = hint, h.lightCheck != nil {
      decision = h.insufficientColor ? "color_incompleto" : "posible_reflejo"
    } else {
      decision = hint == nil ? "rechazo" : "solo_retirada"
    }
    var columns = [
      "2.1.16", key, simulation ? "1" : "0", reason, number(visible), number(returned),
      number(duration), number(point.map { Double($0.x) }), number(point.map { Double($0.y) }),
      decision,
      number(rect.map { Double($0.midX) }),
      number(rect.map { Double($0.midY) }), number(model?.clockStart ?? hint?.time),
      number(model?.clockDuration),
      number(diff), number(model.flatMap { m in m.movementIndex.map { m.t[$0] } }),
      number(model?.fromMovement), number(model?.calibrated), number(model?.bare),
      model?.lightCheck ?? hint?.lightCheck ?? lightCheck ?? "", number(model?.curveTime),
    ]
    if lightCheck == "pulpejo" || model?.pulp != nil {
      headline += "," + (RecoveryQuality.csvNames+MotorReview.csvNames+ColorRisk.csvNames+PointSupport.csvNames).joined(separator:",")
      columns += RecoveryQuality.fields(model?.quality,clock:model?.clockStart ?? 0)
      columns += MotorReview.fields(model?.motorReview,quality:model?.quality)
      columns += ColorRisk.fields(model?.colorEstimate)
      columns += PointSupport.fields(model?.pointSupport,point:model?.quality?.reportPoint==true)
    }
    return headline + "\n" + columns.joined(separator: ",") + "\n"
  }
}
