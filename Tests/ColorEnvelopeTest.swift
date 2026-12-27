import Foundation

@main struct ColorEnvelopeTest {
  static func main() {
    typealias Model=ColorEnvelope
    func leaf(_ value:Double)->Model.Ensemble {
      .init(offset:0,trees:[[[-1,0,0,0,value]]])
    }
    let opt=Model.Ensemble(offset:0,trees:[[[7,0.5,1,2,0],[-1,0,0,0,-1],[-1,0,0,0,1]]])
    func envelope(_ upper:Double=0.06) -> Model {
      Model(schema:1,count:43,lower:leaf(-0.10),upper:leaf(upper),optics:opt,
            stable:1,uncertain:2,threshold:0)
    }
    var x=[Double](repeating:0,count:43)
    x[1]=1/120
    func estimate(_ state:String="estable") -> Model.Output? {
      envelope().predict(x,crossing:4,lo:1,hi:6,state:state)
    }
    let normal=estimate()!
    precondition(!normal.light && abs(normal.lo!-4*exp(-0.1))<1e-10)
    precondition(abs(normal.hi!-4*exp(0.06))<1e-10)
    let less=estimate("sin_confirmar")!
    precondition(less.lo!<normal.lo! && less.hi!>normal.hi!)
    precondition(estimate("no_alcanzada")?.lo==nil)
    x[7]=0.9
    let suspect=estimate()!
    precondition(suspect.light && suspect.lo==1 && suspect.hi==6)
    precondition(estimate("no_alcanzada")?.light==true)
    precondition(envelope(5).predict(x,crossing:4,lo:1,hi:6,state:"estable")?.hi==nil)
    precondition(estimate("estado_ajeno")==nil)
    x[1]=1/240
    precondition(estimate()==nil)
    x[1]=1/120
    x[5] = .nan
    precondition(estimate()==nil)
    x.removeLast()
    precondition(estimate()==nil)
    for node:[Double] in [[0,0,0,0,0],[4,0,1,1,0],[50,0,1,1,0],[-1,0,0,0,.nan],[0]] {
      precondition(Model.Ensemble(offset:0,trees:[[node]]).score([0])==nil)
    }
    print("Rango asimétrico, muestreo, alerta, meseta y árboles incompatibles comprobados.")
  }
}
