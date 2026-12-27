import Foundation

@main struct PointSupportTest {
  static func main() throws {
    func leaf(_ v:Double)->ColorEnvelope.Ensemble {
      .init(offset:0,trees:[[[-1,0,0,0,v]]])
    }
    let engine=PointSupport(schema:1,count:43,accuracy:leaf(7),error:leaf(0.1),forests:leaf(1.9),
                            threshold:["color_repetido":0.85,"cruce_y_ajuste":0.75])
    var x=Array(repeating:0.0,count:43)
    x[0]=0.02;x[1]=1.0/180;x[7] = -0.05;x[8]=1.5;x[21]=1;x[22]=1;x[42]=0.08
    let values:[String:Any]=[
      "point":false,"limits":["cruce_y_ajuste"],"state":"estable","follow":"sin_patron",
      "spatial":"sin_patron","locked":true,"rescued":false,"seconds":6,"following":18,
      "needed":15,"optical":0.02,"rest":0.02,"fit":5.7,"power":1.5,"longest":0.1,
      "gap":0.05,"shift":0.01,"reps":64,"fitReps":64,"localConflict":false,"localGreen":6,
      "localHold":0.04,"freshLeft":2,"freshRight":2,"colorFeatures":x,
      "learnedLight":false,"learnedScore":-1.8]
    func check(_ edit:[String:Any])->PointSupport.Result? {
      let data=try! JSONSerialization.data(withJSONObject:values.merging(edit){_,new in new})
      return engine.assess(try! JSONDecoder().decode(PointSupport.Input.self,from:data))
    }
    let original=check([:])!
    precondition(original.proposed && original.reason=="cruce_y_ajuste")
    let repeatOnly=["limits":["color_repetido"]]
    precondition(check(repeatOnly)?.proposed==true)
    let veto:[String:Any]=["point":true,"limits":["cruce_y_ajuste","color_repetido"],
      "state":"no_alcanzada","follow":"control_variable","spatial":"desigual","locked":false,
      "rescued":true,"seconds":10.1,"following":10,"optical":0.08,"rest":NSNull(),
      "fit":NSNull(),"longest":0.35,"gap":0.35,"shift":0.35,"reps":47,"fitReps":47,
      "colorFeatures":[0.0],"learnedLight":true,"learnedScore":NSNull()]
    for (key,value) in veto {precondition(check([key:value])==nil,key)}
    for (key,value) in ["localConflict":true,"localGreen":5.6,"localHold":0.35,
                          "freshLeft":0,"freshRight":0] as [String:Any] {
      precondition(check(["limits":["color_repetido"],key:value])==nil,key)
    }
    for index in [0,1,9,12,16,20,21,22,23,42] {
      var bad=x
      bad[index] = [21,22,42].contains(index) ? 0 : index==9 ? -1:4
      precondition(check(["colorFeatures":bad])==nil,"Entrada "+String(index))
    }
    let trial=PointSupport.Policy(mode:"comparacion",methods:[original.reason])
    precondition(!trial.allows(original,crossing:4.99) && trial.allows(original,crossing:5))
    precondition(!trial.allows(original,crossing:10.01))
    precondition(!trial.allows(check(repeatOnly)!,crossing:6))
    precondition(!PointSupport.Policy(mode:"externo",methods:[original.reason]).allows(original,crossing:6))
    precondition(PointSupport.fields(nil,point:true)==["",""])
    precondition(PointSupport.fields(original,point:false)==["comparacion","cruce_y_ajuste"])
    print("Selector de cifras · vetos, cadencia, vías y límites de presentación correctos.")
  }
}
