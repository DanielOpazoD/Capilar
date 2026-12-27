import Foundation

// La comprobación trabaja sobre un resultado ya cerrado. No recibe la película,
// su nombre, los tiempos de referencia, el operador ni las etiquetas de la escena.
struct PointSupport: Decodable {
  struct Input: Decodable {
    let point:Bool
    let state:String
    let limits:[String]
    let locked,rescued:Bool
    let follow,spatial:String
    let seconds,following,needed,optical:Double
    let rest,fit,power:Double?
    let longest,gap,shift:Double
    let reps,fitReps:Int
    let localConflict:Bool?
    let localGreen,localHold:Double?
    let freshLeft,freshRight:Int?
    let colorFeatures:[Double]?
    let learnedLight:Bool?
    let learnedScore:Double?
  }
  struct Result: Codable {
    let reason:String
    let score:Double
    let proposed:Bool
  }

  let schema,count:Int
  let accuracy,error,forests:ColorEnvelope.Ensemble
  let threshold:[String:Double]

  func assess(_ r:Input) -> Result? {
    guard schema==1,count==43,!r.point,r.state=="estable",!r.rescued,r.locked,
          r.limits.count==1,let reason=r.limits.first,
          reason=="cruce_y_ajuste" || reason=="color_repetido",
          let cut=threshold[reason],(0.5...1).contains(cut),
          r.follow=="sin_patron",r.spatial=="sin_patron",
          let x=r.colorFeatures,x.count==43,x.allSatisfy(\.isFinite),
          let fit=r.fit,fit.isFinite,fit>0,let shape=r.power,shape.isFinite,shape>0,
          let rest=r.rest,abs(rest)<=0.055,r.learnedLight==false,
          let light=r.learnedScore,light.isFinite else {return nil}
    let c=r.seconds,m=max(0.15,0.05*c)
    guard (0.5...10.0).contains(c),r.following.isFinite,r.needed.isFinite,
          r.following>=max(2*c,r.needed),(0...0.045).contains(r.optical),
          r.reps>=48,r.fitReps>=48,[r.longest,r.gap,r.shift].allSatisfy({(0...m).contains($0)}),
          (0...0.18).contains(x[0]),c*x[1]>=1.0/37,c*x[1]<=1.0/19,
          x[7] > -1,x[8]>0,x[9]>=0,abs(x[12])<=0.08,(0...0.06).contains(x[16]),
          [0.0,1,2].contains(x[20]),x[21]==1,x[22]==1,x[23]==0,x[42]>0.05 else {return nil}
    if reason=="color_repetido" {
      guard r.localConflict==false,let green=r.localGreen,abs(green-c)<=m,
            let left=r.freshLeft,left>0,let right=r.freshRight,right>0,
            let hold=r.localHold,(0...m).contains(hold) else {return nil}
    }
    let hidden=1-pow(10,-pow(x[0]/(1+x[7]),x[8]))
    guard hidden.isFinite,hidden<=0.12 else {return nil}
    let selected=[0,1,2,3,4,7,8,9,10,11,12,13,14,15,16,17,18,19]+Array(31...42)
    let delta = -c*x[7]/m
    var values=selected.map{x[$0]}
    values += [c,abs(delta),delta,light,hidden,c*x[0],x[42]*x[31],x[31]*x[1]]
    values += [-x[7]*x[42],x[1]*c/m,x[9]/max(x[42],0.01),x[14]*c/m,x[13]*c/m]
    let v=values.map{Double(Float($0))}
    guard v.count==count,v.allSatisfy(\.isFinite),let margin=accuracy.score(v),
          let cost=error.score(v),let votes=forests.score(v),
          (0...2.000000001).contains(votes) else {return nil}
    let score=(1/(1+exp(-margin))+1-max(0,min(2,cost))/2+votes)/4
    return Result(reason:reason,score:score,proposed:score>=cut)
  }

  static let bundled:PointSupport? = {
    guard let url=Bundle.main.url(forResource:"PointSupport",withExtension:"json"),
          let data=try? Data(contentsOf:url) else {return nil}
    return try? JSONDecoder().decode(PointSupport.self,from:data)
  }()
}

extension PointSupport {
  // Ausencia de política o de un método aprobado conserva la decisión anterior.
  struct Policy: Decodable {
    let mode:String
    let methods:[String]
    func allows(_ result:Result,crossing:Double) -> Bool {
      guard result.proposed,methods.contains(result.reason) else {return false}
      return mode=="principal" || (mode=="comparacion" && (5.0...10.0).contains(crossing))
    }
    static let bundled:Policy? = {
      guard let url=Bundle.main.url(forResource:"PointPolicy",withExtension:"json"),
            let data=try? Data(contentsOf:url) else {return nil}
      return try? JSONDecoder().decode(Policy.self,from:data)
    }()
  }

  static let csvNames=["cifra_revision","cifra_freno_previo"]
  static func fields(_ support:Result?,point:Bool) -> [String] {
    guard let support else {return ["",""]}
    return [point ? "principal":"comparacion",support.reason]
  }
}
