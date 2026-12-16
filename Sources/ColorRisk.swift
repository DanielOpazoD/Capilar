import Foundation

// La misma trayectoria y la misma referencia que el cruce principal.
// La proyección ortogonal mide si cambia la dirección del retorno en RGB.
// Movimiento, ruido y luz pueden modificarla incluso sin reflejo especular.
enum ColorRisk {
  static let names = [
    "oculto","paso","t50","t63","t80","tramo_medio","tramo_final","desacuerdo","potencia",
    "rms","deriva","asintota","reposo","recorte","separacion","peor_zona","luz",
    "ventanas","repetido","racha","reflejo","identidad","meseta","via_auxiliar",
    "verde","luma","inicial","pares","zonas","pausa","falta_local",
    "verde_pico","rojo_verde","azul_verde","variacion_pico","desvio_inicio","desvio_medio",
    "desvio_final","desvio_cola","desvio_extremo","rojo_medio","azul_medio","pendiente_cruce"
  ]

  static func spectral(_ t:[Double],_ colors:[[RGB]],crossing c:Double) -> [Double]? {
    guard t.count>=8,c.isFinite,c>0,t[0].isFinite,t[0]>=0,t[0]<c,
          zip(t,t.dropFirst()).allSatisfy({$0<$1 && $1.isFinite}),
          colors.count==4,colors.allSatisfy({$0.count==t.count && $0.allSatisfy({
            $0.r.isFinite && $0.g.isFinite && $0.b.isFinite
          })}) else {return nil}
    let end=t.last!
    let peak=t.indices.filter{t[$0]<=t[0]+min(0.1,c*0.1)}
    let tail=t.indices.filter{t[$0]>=max(c,end-Stability.longWindow)}
    guard tail.count>=3 else {return nil}
    let windows=[(0.0,0.25),(0.25,0.70),(0.70,1.20),(1.20,1.80)]
    let blocks=windows.map{l,u in t.indices.filter{t[$0]>=l*c && t[$0]<u*c}}
    var amplitude=[Double](),rg=[Double](),bg=[Double]()
    var drift=Array(repeating:[Double](),count:4)
    var midR=[Double](),midB=[Double](),slopes=[Double]()
    for row in colors {
      func center(_ x:[Int])->RGB {
        RGB(r:med(x.map{row[$0].r}),g:med(x.map{row[$0].g}),b:med(x.map{row[$0].b}))
      }
      let a=center(peak),z=center(tail)
      let red=a.r-z.r,green=a.g-z.g,blue=a.b-z.b
      let norm=red*red+green*green+blue*blue
      guard norm>=1,norm.isFinite else {return nil}
      amplitude.append(green)
      rg.append(red/max(1,green))
      bg.append(blue/max(1,green))
      for (k,block) in blocks.enumerated() where !block.isEmpty {
        var values=[Double](),rs=[Double](),bs=[Double]()
        for i in block {
          let r=row[i].r-z.r,g=row[i].g-z.g,b=row[i].b-z.b
          let lambda=(red*r+green*g+blue*b)/norm
          let x=r-lambda*red,y=g-lambda*green,u=b-lambda*blue
          values.append(sqrt((x*x+y*y+u*u)/norm))
          rs.append(x/sqrt(norm));bs.append(u/sqrt(norm))
        }
        drift[k].append(med(values))
        if k==1 {midR.append(med(rs));midB.append(med(bs))}
      }
      func level(_ start:Double,_ stop:Double)->Double? {
        let ix=t.indices.filter{start*c<=t[$0] && t[$0]<stop*c}
        return ix.isEmpty ? nil : (med(ix.map{row[$0].g})-z.g)/max(1,green)
      }
      if let left=level(0.8,0.95),let right=level(1.05,1.2) {slopes.append(left-right)}
    }
    let variation=(amplitude.max()!-amplitude.min()!)/max(1,med(amplitude))
    var result=[med(amplitude),med(rg),med(bg),variation]
    result+=drift.map{$0.isEmpty ? -1 : med($0)}
    result+=[drift.flatMap{$0}.max() ?? -1,med(midR),med(midB),med(slopes)]
    return result.allSatisfy(\.isFinite) ? result : nil
  }

  static func features(_ m:Measurement) -> [Double]? {
    guard let p=m.pulp,let d=m.motorReview,let q=m.quality,
          let region=m.shot,region.contains(m.c.start),q.observed.count==4,
          m.t.indices.contains(m.c.start) else {return nil}
    let c=q.crossing.value
    let t=m.t[m.c.start...].map{$0-m.clockStart}
    let colors=p.sectorRGB.map{Array($0.dropFirst(m.c.start-region.lowerBound))}
    guard let optics=spectral(t,colors,crossing:c) else {return nil}
    let a=q.observed[0].value,b=q.observed[1].value,u=q.observed[2].value
    let fit=q.fitted.map{($0.value-c)/c} ?? -2
    var v=[t[0]/c,q.frame/c,a/c,b/c,u/c,(u-b)/c,(c-u)/c,fit,q.power ?? -1]
    v+=[q.error ?? -1,(q.slope ?? 0)*c,q.offset ?? -2,q.restDifference ?? -2,
        q.sensitivity/c,m.spread/c,p.worst,d.follow.opticalRange]
    v+=[d.follow.delta.map{$0/c} ?? -2,p.spatial.repeated,p.spatial.longest/c,
        Double(q.glareVotes ?? -1),q.identity?.reliable==true ? 1:0,
        q.state == .stable ? 1:0,q.rescued || p.gains != nil || p.chromatic ? 1:0]
    if let e=d.endpoint {
      v+=[(e.green-c)/c,(e.luma-c)/c,(e.early-c)/c,e.pairError/c,e.zoneError/c,e.pause/c,0]
    } else {v+=[0,0,0,0,0,0,1]}
    v+=optics
    return v.count==names.count && v.allSatisfy(\.isFinite) ? v : nil
  }
}

extension ColorRisk {
  static let csvNames=["modelo_color_min_s","modelo_color_max_s","modelo_color_reflejo","modelo_color_estado"]

  static func fields(_ value:ColorEnvelope.Output?) -> [String] {
    guard let value else {return ["","","","sin_evaluacion"]}
    func format(_ v:Double?) -> String {v.map{String(format:"%.6f",$0)} ?? ""}
    return [format(value.lo),format(value.hi),value.light ? "1":"0",
            value.lo == nil ? "solo_luz":"rango_experimental"]
  }

  static func assess(_ m:Measurement) -> ColorEnvelope.Output? {
    guard let model=ColorEnvelope.bundled,let q=m.quality,let x=features(m) else {return nil}
    return model.predict(x,crossing:q.crossing.value,lo:q.crossing.lower,hi:q.crossing.upper,
                         state:q.state.rawValue)
  }
}

extension PointSupport {
  // Solo puede modificar la presentación de la medida ya calculada.
  // Las trazas, los relojes, las referencias y las comparaciones no se recalculan.
  static func review(_ m:inout Measurement) {
    guard var q=m.quality,!q.reportPoint,q.limitations.count==1,
          q.limitations[0] == .disagreement || q.limitations[0] == .repeated,
          let d=m.motorReview,let spatial=d.spatial,let color=m.colorEstimate,
          !color.light,let policy=Policy.bundled,policy.mode != "externo",let model=bundled,let x=ColorRisk.features(m) else {return}
    let v=d.endpoint
    let row=Input(point:q.reportPoint,state:q.state.rawValue,limits:q.limitations.map(\.rawValue),
        locked:q.identity?.reliable==true,rescued:q.rescued,follow:d.follow.state.rawValue,
        spatial:spatial.state.rawValue,seconds:q.crossing.value,following:d.followUp,needed:d.needed,
        optical:d.follow.opticalRange,rest:q.restDifference,fit:q.fitted?.value,power:q.power,
        longest:spatial.longest,gap:m.spread,shift:q.sensitivity,reps:q.replicates,fitReps:q.fitReplicates,
        localConflict:v?.conflict,localGreen:v?.green,localHold:v?.pause,
        freshLeft:v?.before,freshRight:v?.after,colorFeatures:x,learnedLight:color.light,learnedScore:color.score)
    guard let result=model.assess(row),policy.allows(result,crossing:q.crossing.value) else {return}
    m.pointSupport=result
    guard policy.mode=="principal" else {return}
    q.limitations.removeAll()
    q.reportPoint=true
    m.quality=q
  }
}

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
          d.follow.state == .consistent, spatial.state == .regular,
          d.followUp >= d.needed, m.colorEstimate?.light == false,
          !q.glareWarning, let x = ColorRisk.features(m), x.count == 43,
          (0...2).contains(x[20]), x[23] == 0, abs(x[12]) <= 0.04,
          (0...0.30).contains(spatial.longest), (0...0.045).contains(x[16]),
          (0...0.40).contains(m.spread), (0...0.30).contains(q.sensitivity),
          (0...0.25).contains(x[0]) else { return nil }
    let c = q.crossing.value
    guard (0.5...10).contains(c) else { return nil }
    guard let value = score(x,at:c) else { return nil }
    return Review(score:value, threshold:x[18] >= 0.30 ? 0.90 : 0.80)
  }

  func score(_ x:[Double], at c:Double) -> Double? {
    guard schema == 1, count == 57, x.count == 43 else { return nil }
    let extra = [c,abs(x[7])*c,abs(x[12]),x[19]*c,x[14]*c,x[13]*c,
                 x[0]*c,abs(x[10]),abs(x[11]),abs(x[24])*c,abs(x[25])*c,
                 abs(x[17]),x[9]*c,x[42]*x[31]]
    let v = (x+extra).map { Double(Float($0)) }
    guard v.count == count, v.allSatisfy(\.isFinite),
          let margin = model.score(v), margin.isFinite else { return nil }
    return 1/(1+exp(-margin))
  }
}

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
