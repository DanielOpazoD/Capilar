import Foundation

// El análisis alinea el extremo libre hacia arriba tras verificar su orientación.
// La señal de color nunca se usa para elegir entre dedos ni para completar un tramo tapado.
enum Pulp {
  private static func debug(_ args:Any...) {
    if ProcessInfo.processInfo.environment["PULP_DIAG"]=="1" {
      FileHandle.standardError.write(Data((args.map{String(describing:$0)}.joined(separator:" ")+"\n").utf8))
    }
  }
  struct Site {
    var x,y,d,s,c: Double
    func at(_ across: Double, _ down: Double) -> CGPoint {
      CGPoint(x:x+d*(across*c+down*s),y:y+d*(-across*s+down*c))
    }
    func box(_ p: CGPoint,_ scale: Double,_ f: PixelFrame) -> CGRect {
      let a = d*scale, w = Double(f.width), h = Double(f.height)
      return CGRect(x:(p.x-a)/w,y:(p.y-a)/h,width:2*a/w,height:2*a/h)
    }
    func similar(_ p: Site, _ margin: Double) -> Bool {
      hypot(x-p.x,y-p.y) < margin*d && abs(p.d/d-1)<0.18 && abs(p.s-s)<0.23
    }
  }
  private struct Sample {
    let rgb: RGB
    let high: Double
    var color: Double { 100*log(max(1,rgb.g)/max(1,rgb.r)) }
  }
  private static func value(_ f: PixelFrame, _ p: CGPoint, _ r: Double) -> Sample? {
    let x = Int(p.x.rounded()), y = Int(p.y.rounded()), m = Int(ceil(r))
    guard r>=1, f.within(x,y,m+1) else {return nil}
    var a=0, b=0, c=0, n=0, high=0
    for v in y-m...y+m {
      for u in x-m...x+m where pow(Double(u)-p.x,2)+pow(Double(v)-p.y,2)<=r*r {
        let k = 3*(v*f.width+u)
        a += Int(f.bytes[k]); b += Int(f.bytes[k+1]); c += Int(f.bytes[k+2])
        if f.bytes[k]>=252 {high+=1}
        n+=1
      }
    }
    guard n>0 else {return nil}
    return Sample(rgb:RGB(r:Double(a),g:Double(b),b:Double(c))/Double(n),high:Double(high)/Double(n))
  }
  // Separación adaptativa por luminancia roja sobre un fondo de contraste.
  private static func threshold(_ f: PixelFrame) -> Int {
    var hist = [Int](repeating:0,count:256), total=0, n=0
    for k in stride(from:0,to:f.bytes.count,by:9) {
      let val=Int(f.bytes[k])
      hist[val]+=1; total+=val; n+=1
    }
    var sum=0, count=0, best=0.0, cut=0
    for i in 0..<255 {
      count+=hist[i];sum+=hist[i]*i
      if count==0 || count==n {continue}
      let a=Double(sum)/Double(count), b=Double(total-sum)/Double(n-count)
      let score=Double(count*(n-count))*(b-a)*(b-a)
      if score>best {best=score;cut=Int((a+b)/2)}
    }
    return max(28,cut)
  }
  // Alternativa para un fondo claro. Solo delimita la silueta, sin
  // transformar los valores de color de la señal ni exigir piel al operador.
  private static func tissue(_ f:PixelFrame,_ x:Int,_ y:Int)->Bool {
    let k=3*(y*f.width+x)
    let r=Int(f.bytes[k]),g=Int(f.bytes[k+1]),b=Int(f.bytes[k+2])
    return r>36 && g>20 && (r-g)*10>r && (r-b)*6>r && 5*g>4*b
  }
  private static func brightField(_ f:PixelFrame)->Bool {
    var n=0,neutral=0
    for y in stride(from:2,to:f.height-2,by:5) {
      for x in stride(from:2,to:f.width-2,by:5) {
        let k=3*(y*f.width+x)
        let r=Int(f.bytes[k]),g=Int(f.bytes[k+1]),b=Int(f.bytes[k+2])
        if min(r,g,b)>105 && r-g<17 && max(r,g,b)-min(r,g,b)<72 {neutral+=1}
        n+=1
      }
    }
    return n>0 && neutral*3>n
  }
  private static func outlines(_ f: PixelFrame,_ cut: Int) -> [Site] {
    let w=f.width, h=f.height
    let mask=f.bytes
    func hit(_ x:Int,_ y:Int)->Bool {cut<0 ? tissue(f,x,y) : Int(mask[3*(y*w+x)])>cut}
    // Rastrear desde la falange, exigiendo una única banda hasta el extremo.
    let y=Int(0.61*Double(h))
    let zone=y
    var candidates=[Int]()
    var u=1
    while u<w-1 {
      if !hit(u,y) {u+=1;continue}
      let l=u
      while u<w-1 && hit(u,y) {u+=1}
      if u-l>min(w,h)/8 && (l+u)>w/5 && (l+u)<w*9/5 {candidates.append((l+u)/2)}
    }
    return candidates.compactMap { seed -> Site? in
    var mid=seed, y=zone, ranges=[(Int,Int,Int)]()
    while y>h/24 {
      if !hit(mid,y) {break}
      var a=mid, b=mid
      while a>0 && hit(a-1,y) {a-=1}
      while b<w-1 && hit(b+1,y) {b+=1}
      if a<2 || b>w-3 || b-a>4*w/5 {return nil}
      let next=(a+b)/2
      if abs(next-mid)>max(5,w/16) {return nil}
      ranges.append((y,next,b-a+1)); mid=next; y-=1
    }
    guard y>h/24, y<h/2, ranges.count>h/7 else {return nil}
    let top=y+1
    let slice=ranges.filter{$0.0>=top+h/12 && $0.0<=min(zone,top+h/3)}
    guard slice.count>h/13 else {return nil}
    let widths=slice.map{Double($0.2)}
    let mean=Double(slice.count)
    let mx=Double(slice.reduce(0){$0+$1.1})/mean, my=Double(slice.reduce(0){$0+$1.0})/mean
    var cross=0.0, variance=0.0
    for (v,a,_) in slice {
      let dy=Double(v)-my
      cross+=dy*(Double(a)-mx); variance+=dy*dy
    }
    let slope=cross/max(1,variance), c=1/hypot(1,slope), s=slope*c, d=med(widths)*c
    guard abs(slope)<0.73,d>max(20,0.14*Double(min(w,h))), d<min(0.67*Double(w),0.47*Double(h)),
      widths.max()!-widths.min()!<0.54*d else {return nil}
    let origin=mx-slope*my
    var tip=Double(h)
    for (v,x,n) in ranges where Double(v-top)<d {
      tip=min(tip,(Double(x)-origin)*s+Double(v)*c-abs(s)*Double(n)/2)
    }
    let middle=tip+0.57*d
    let q=Site(x:origin+middle*s,y:middle*c,d:d,s:s,c:c)
    func on(_ a:Double,_ b:Double)->Bool {
      let p=q.at(a,b), x=Int(p.x.rounded()),y=Int(p.y.rounded())
      return f.within(x,y,1) && hit(x,y)
    }
    // Exigir bordes libres, extremo redondo y piel continua hasta la región de contraste.
    guard !on(0,-0.64),on(0,-0.37),on(0,1.18),on(-0.21,1.06),on(0.21,1.06),
      !on(-0.42,-0.47),!on(0.42,-0.47) else {return nil}
    for a in [-1.0,1.0] {
      for b in [-0.23,0.0,0.25] {
        if !on(a*0.31,b) || on(a*0.61,b) {return nil}
      }
    }
    return q
    }
  }
  // Un pliegue transversal bajo la almohadilla aporta evidencia positiva de cara palmar.
  // Se mide en varias columnas para evitar confundir una mancha puntual con un pliegue.
  private static func fold(_ f: PixelFrame,_ q: Site) -> Double {
    var best=0.0
    for row in 13...68 {
      for slope in [-0.19,0.0,0.19] {
      let offset=Double(row)*0.025
      var contrast=[Double]()
      for x in [-0.26,-0.13,0,0.13,0.26] {
        let b=offset+0.20*x*x+slope*x
        func g(_ v: Double) -> Double? {
          value(f,q.at(x,v),max(1.05,q.d*0.025))?.rgb.g
        }
        if let center=g(b),let left=g(b-0.095),let right=g(b+0.095) {
          contrast.append(100*(min(left,right)-center)/max(30,center))
        }
      }
      if contrast.count==5 { best=max(best,contrast.sorted()[1]) }
    }
    }
    return best
  }
  private static func nailFraction(_ f: PixelFrame,_ site: Site) throws -> Double {
    let map=try NailNetwork.shared.get().segment(f)
    let n=NailNetwork.size
    var count=0,total=0
    for y in 0..<n {
      let dy=(Double(y)+0.5)*Double(f.height)/Double(n)-site.y
      if abs(dy)>0.34*site.d {continue}
      for x in 0..<n {
        let dx=(Double(x)+0.5)*Double(f.width)/Double(n)-site.x
        if dx*dx+dy*dy<0.34*0.34*site.d*site.d {
          total+=1
          if map[y*n+x]>0.70 {count+=1}
        }
      }
    }
    return Double(count)/Double(max(1,total))
  }
  // El operador se identifica por cambio respecto al fondo y pérdida de la oclusión.
  // También sirven guantes blancos, azules o negros. No se requiere detectar su uña.
  // Exigir coincidencia bilateral a dos o más alturas en cada cuadro
  // de contacto. Usar la referencia destapada solo para la geometría.
  private static func localShaft(_ frames:[PixelFrame],_ q:Site,_ clear:Int,
                                 _ ref:Range<Int>,_ left:Int) -> Bool {
    guard ref.count>=2 else {return false}
    func profile(_ index:Int,_ level:Double) -> LocalSupport.Axis? {
      let values=(-20...20).compactMap { j in
        value(frames[index],q.at(0.04*Double(j),level),1.1)?.rgb.r
      }
      return LocalSupport.axis(values)
    }
    var support=0
    for level in [0.89,1.13,1.30] {
      guard let open=profile(clear,level) else {continue}
      var complete=true
      for j in ref {
        guard let test=profile(left+j,level) else {complete=false;continue}
        if !LocalSupport.sameAxis(test,open) {return false}
      }
      if complete {support+=1}
    }
    return support>=2
  }

  private static func departure(_ frames: [PixelFrame], _ t:[Double], _ q: Site,
                                _ first:Int, _ paths:[[Site]], _ chroma:Bool, _ retry:Retry,local:Bool) throws -> (Int,Range<Int>?,Bool) {
    guard first>=3 else {throw Problem("Falta el comienzo de la retirada. Incluye unos cuadros del dedo cubierto.")}
    let left=max(0,first-Int(ceil(1.2/max(0.01,t[first]-t[first-1]))))
    let points = (-6...6).flatMap { i in (-6...5).compactMap { j -> CGPoint? in
      let a=Double(i)*0.14,b=Double(j)*0.14
      if hypot(a,b)>0.95 || b>0.42 { return nil }
      let p=q.at(a,b)
      return frames[first].within(Int(p.x),Int(p.y),3) ? p:nil
    }}
    func sample(_ i:Int) -> [RGB] {
      points.map{frames[i].color(Int($0.x),Int($0.y),1)}
    }
    let target=sample(first)
    let profile=(left...first).map(sample)
    let radius=q.d*0.39
    let center=points.indices.filter{hypot(points[$0].x-q.x,points[$0].y-q.y)<radius}
    let sides=points.indices.filter{hypot(points[$0].x-q.x,points[$0].y-q.y)>0.57*q.d}
    guard center.count>=9,sides.count>12 else {throw Problem("El campo no permite seguir la retirada.")}
    func fraction(_ ids:[Int],_ a:[RGB],_ b:[RGB],_ lim:Double)->Double {
      Double(ids.filter{a[$0].delta(b[$0])>lim}.count)/Double(ids.count)
    }
    let cut=max(18.0,0.14*med(center.map{target[$0].r}))
    let changes=profile.map{fraction(sides,$0,target,cut)}
    let over=profile.map{fraction(center,$0,target,cut*0.80)}
    let end=profile.count-1
    // Encontrar la última fase de cobertura contigua a la apertura.
    // Al superponerse dos pieles muy parecidas, la franja lateral
    // puede moverse sin producir un gran cambio en el centro.
    let wings = [-1.0,1.0].map { sign in
      sides.filter { j in
        let p=points[j],dx=p.x-q.x,dy=p.y-q.y
        return sign*(dx*q.c-dy*q.s)>0.53*q.d && abs(dx*q.s+dy*q.c)<0.34*q.d
      }
    }
    func band(_ i:Int)->Double {
      wings.filter{$0.count>=5}.map{fraction($0,profile[i],target,cut)}.max() ?? 0
    }
    var before=end-1
    while before>0 && changes[before]<0.21 && over[before]<0.73 {before-=1}
    let byWing = before<1 || t[first]-t[left+before]>=0.44
    if byWing {
      before=end-1
      while before>0 && band(before)<(retry == .cover ? 0.50 : 0.65) {before-=1}
    }
    guard before>=1,t[first]-t[left+before]<0.44 else {throw Problem(noWing)}
    let dt=med(Array(zip(t.dropFirst(),t).map(-)))
    let minStep=max(0,before-Int(ceil(0.54/dt)))
    // La pérdida de cobertura confirma el sentido del movimiento. Buscar hacia atrás
    // el primer cambio de la superficie móvil, también si aún cubría el pulpejo.
    let activity=(1...end).map{ i -> Double in
      let step=points.indices.map { min(50.0,profile[i][$0].delta(profile[i-1][$0])) }
      return step.reduce(0,+)/Double(step.count)
    }
    let localNoise=med(Array(activity[max(0,minStep-5)..<min(end,minStep+2)]))
    let threshold=max(1.9,min(7.8,localNoise*2.5))
    var last=end
    while last>minStep+1 && activity[last-1]<threshold {last-=1}
    var onset=last
    while onset>minStep+1 {
      if activity[onset-2]>=threshold {onset-=1}
      else if onset>=minStep+3 && activity[onset-3]>threshold*1.6 && activity[onset-2]>threshold*0.60 {onset-=2}
      else {break}
    }
    // La cámara puede moverse junto a la mano. Comparar el arranque de la retirada
    // con el movimiento simultáneo de la falange proximal, sin entrar en la zona de retorno.
    let body=(-4...4).flatMap{a in [0.88,1.04,1.20,1.36].map{b in q.at(Double(a)*0.14,b)}}
    func common(_ i:Int) -> Double {
      let one=frames[left+i],two=frames[left+i-1]
      let diffs=body.compactMap{p -> Double? in
        let x=Int(p.x),y=Int(p.y)
        guard one.within(x,y,2) else {return nil}
        return min(50.0,one.color(x,y,1).delta(two.color(x,y,1)))
      }
      return diffs.reduce(0,+)/Double(max(diffs.count,1))
    }
    // Un desplazamiento pequeño solo inicia el reloj si se separa de la mano
    // y progresa hacia la apertura observada en los siguientes cuadros.
    while onset<last && activity[onset-1]<max(8,threshold) {
      let v=activity[onset-1],rest=common(onset)
      let previous=med(Array(activity[max(0,onset-8)..<(onset-1)]))
      if v>max(1.8,rest*1.15,previous*1.30) && (v>max(1.85,previous*2.7) || activity[onset]>v*1.23) {break}
      onset+=1
    }
    let move=left+onset
    let duration=t[first]-t[move]
    // Admitir una salida gradual solo cuando la actividad documenta un
    // barrido completo, sin saltos y con reposo antes del primer cuadro.
    let gradual=local && retry == .none && !chroma && paths.last?.count==1 &&
      duration>0.53 && duration<=0.72 && onset>=4 && last>onset+4 &&
      t[first]-t[left+last]<=0.12 &&
      med(Array(activity[onset-4..<onset-1]))<threshold &&
      med(Array(activity[onset-1..<last]))>2*threshold &&
      (onset-1..<last).allSatisfy{activity[$0]>threshold*0.50} &&
      activity[onset-1]>1.5*common(onset)
    guard onset>=2,activity[last-1]>=threshold,duration<=0.53 || gradual,
      t[move]-t[move-1]<=0.09 else {throw Problem("No hay un inicio de retirada identificable. Evita pausas o saltos en el video.",
        support:duration>0.53 && duration<=0.72 && paths.last?.count==1 ? .geometry : .none)}
    let ref=max(0,onset-3)..<onset
    let side=med(ref.map{changes[$0]}), inside=med(ref.map{over[$0]})
    debug("move",t[move],t[first],side,inside,"activity",activity.suffix(14))
    let block=med(ref.map{ j in med(center.map{profile[j][$0].r})}) / max(1,med(center.map{target[$0].r}))
    let darkGlove = block<0.48 && inside>0.92 && changes[onset-1]>0.015
    // Dos pieles similares pueden tener poco contraste en reposo. En ese
    // caso exigir una franja que atraviese el centro durante la retirada,
    // cambio lateral extenso y dos cuadros consecutivos de evidencia.
    let moving = (onset-1..<end).map { i in
      fraction(center,profile[i],target,cut*0.65)
    }
    let edgeCrossed = side>0.19 && t[first]-t[move]<=0.32 &&
      zip(moving,moving.dropFirst()).contains{min($0,$1)>0.25 && max($0,$1)>0.5}
    // En un contacto piel con piel puede parecer invariable el centro.
    // Exigir entonces que un mismo lado quede tapado de forma unilateral,
    // que se despeje progresivamente y que el centro cambie durante el paso.
    let lateral = [-1.0,1.0].contains { sign in
      let edge=sides.filter { j in
        let p=points[j],dx=p.x-q.x,dy=p.y-q.y
        return sign*(dx*q.c-dy*q.s)>0.54*q.d && abs(dx*q.s+dy*q.c)<0.35*q.d
      }
      if edge.count<5 || (moving.max() ?? 0.0) < 0.28 || end-onset<2 {return false}
      let sweep=(onset-1...end).map{fraction(edge,profile[$0],target,cut)}
      return sweep[0]>=0.85 && sweep[1]>=0.65 &&
        zip(sweep,sweep.dropFirst()).allSatisfy{$1-$0<=0.17} && activity[onset-1]>1.5*common(onset)
    }
    // Aceptar un borde lateral solo si ocupa una banda completa
    // durante el contacto y retrocede sin atravesar el lado contrario.
    let crossing = t[first]-t[move]<=0.32 && activity[onset-1]>1.35*common(onset) &&
      (moving.max() ?? 0)>=0.35 && wings.indices.contains { i in
        let a=wings[i],b=wings[1-i]
        guard a.count>=6,b.count>=6 else {return false}
        let span=(onset-2...end)
        let edge=span.map {fraction(a,profile[$0],target,cut)}
        return min(edge[0],edge[1])>=0.86 &&
          span.allSatisfy{fraction(b,profile[$0],target,cut)<0.20} &&
          zip(edge,edge.dropFirst()).allSatisfy{$1-$0<=0.16}
      }
    // Una superficie de color parecido puede perderse en el perfil
    // mientras la red todavía detecta la oclusión central. Exigir
    // retirada unilateral, sin salto temporal ni arrastre de la cámara.
    let retreat = retry == .cover && byWing && ref.count>=2 &&
      t[first]-t[move]<=0.30 && activity[onset-1]>max(2.5,1.75*common(onset)) &&
      wings.indices.contains { i in
        let active=wings[i],other=wings[1-i]
        guard active.count>=5,other.count>=5 else {return false}
        let span=(onset-2...end)
        let edge=span.map{fraction(active,profile[$0],target,cut)}
        return min(edge[0],edge[1])>=0.58 && edge.last==0 &&
          span.allSatisfy{fraction(other,profile[$0],target,cut)<0.26} &&
          zip(edge,edge.dropFirst()).allSatisfy{$1-$0<=0.20}
      }
    guard !byWing || crossing || retreat else {throw Problem(noWing)}
    let paleCover = chroma && inside>0.93 && block>0.72 && t[first]-t[move]<=0.25 &&
      activity[onset-1]>max(5.0,2*common(onset)) && ref.allSatisfy { j in
        let pale=center.filter { i in
          let z=profile[j][i]
          return min(z.r,z.g,z.b)>124 && max(z.r,z.g,z.b)-min(z.r,z.g,z.b)<36
        }
        let edge=med(sides.map{profile[j][$0].delta(target[$0])})
        return pale.count*5>=center.count*4 && edge>=3
      }
    // Una cobertura compacta (p. ej. guante del mismo color que el fondo)
    // puede desaparecer sobre el centro sin alterar el borde exterior.
    // Confirmar por separado el cambio anatómico, nunca por color final.
    let centralCover = retry == .cover && ref.count>=2 && inside>0.85 &&
      ref.allSatisfy{over[$0]>=0.75} && t[first]-t[move]<=0.32 &&
      activity[onset-1]>max(2.4,1.6*common(onset)) && (side>0.025 || inside>=0.99)
    let movingSkin = retry == .cover && ref.count>=2 && side>0.16 &&
      t[first]-t[move]<=0.25 && activity[onset-1]>max(2.8,2*common(onset)) &&
      ref.allSatisfy{band($0)>=0.65} && (moving.max() ?? 0)>0.09
    guard (retreat && (moving.max() ?? 0)>=0.14) || movingSkin || centralCover || paleCover || crossing || (lateral && side>0.22 && t[first]-t[move]<=0.30) || edgeCrossed || (side>0.125 && inside>0.21) || (inside>0.80 && side>0.07) || darkGlove ||
      (side>0.28 && med(ref.map{fraction(center,profile[$0],target,cut*0.42)})>0.54) else {
      throw Problem(noCover)
    }
    // Comprobar el eje de la falange que permanece visible bajo la presión.
    var offsets=[Double]()
    for j in ref {
      let f=frames[left+j]
      let threshold=Double(Self.threshold(f))
      for down in [0.89,1.13,1.30] {
        func edge(_ sign:Double)->Double? {
          for step in 0...21 {
            let p=q.at(Double(step)*0.04*sign,down)
            guard let a=value(f,p,1.1) else {return nil}
            let outside = chroma ? !tissue(f,Int(p.x.rounded()),Int(p.y.rounded())) : a.rgb.r<threshold
            if outside {return Double(step)*0.04}
          }
          return nil
        }
        if let l=edge(-1),let r=edge(1), l>0.17, r>0.17, (0.69...1.46).contains(l+r) {
          offsets.append(abs(l-r)*0.5)
        }
      }
    }
    // Una medición de desplazamiento no se revoca. La vía local solo
    // cubre la ausencia total de bordes con el umbral de imagen completa.
    if gradual && !(inside>0.5 && side>0.18 && offsets.count>=4 && med(offsets)<0.10) {
      throw Problem("La retirada gradual no mantiene el eje del dedo.")
    }
    let localAxis = offsets.isEmpty && local && retry == .none && !chroma &&
      paths.last?.count==1 && inside>0.85 && t[first]-t[move]<=0.30 &&
      localShaft(frames,q,first,ref,left)
    guard localAxis || (offsets.count>=min(4,ref.count*2) && med(offsets)<0.19) else {
      throw Problem("La falange cambió de posición durante la oclusión.",
        support:offsets.isEmpty && paths.last?.count==1 ? .geometry : .none)
    }
    // Si otro dedo se destapa a la vez, nunca desempatar por amplitud de color.
    for other in paths.last ?? [] where abs(other.x-q.x)>q.d*0.65 {
      var b=other
      var index=paths.count-1
      while index>0 {
        let matched=paths[index-1].filter{b.similar($0,0.20)}
        if matched.count != 1 {break}
        b=matched[0];index-=1
      }
      if index>1 && abs(t[index]-t[first])<0.48 {
        let a=value(frames[index],b.at(0,0),0.18*b.d)
        let z=value(frames.last!,other.at(0,0),0.18*other.d)
        if let a, let z, a.color-z.color>2.8 {throw Problem("Dos dedos se destapan y cambian de color. No se puede elegir con seguridad.")}
      }
    }
    // Un pulpejo expuesto anteriormente puede aportar reposo. Una oclusión intermedia
    // entre dos períodos libres tras una primera maniobra implica más de un evento.
    var runs=[Range<Int>](), open:Int?
    for j in 0..<move {
      let seen=paths[j].contains(where:{q.similar($0,0.40)})
      if seen && open==nil {open=j}
      if !seen,let start=open {
        if j-start>=3 {runs.append(start..<j)}
        open=nil
      }
    }
    if runs.count>1 {throw Problem("Se observan varias retiradas sobre el mismo dedo. Recorta una sola.")}
    if let r=runs.first, t[r.lowerBound]>0.32 && t[r.upperBound-1]-t[r.lowerBound]>0.25 {
      throw Problem("Hay una segunda maniobra o se perdió el sitio. Recorta una sola retirada.")
    }
    let baseline=runs.first.flatMap { r in
      t[r.lowerBound]<0.28 && t[r.upperBound-1]-t[r.lowerBound]>0.24 ? r : nil
    }
    return (move,baseline,localAxis)
  }
  // Partición sin solapamiento, solo dentro del disco que generó la curva principal.
  // Cada píxel pertenece a un solo cuadrante definido sobre el eje del dedo.
  // El centro, el radio y los tiempos permanecen fijos.
  private static func sectors(_ f:PixelFrame,_ site:Site,
                              visit:((RefreshReview.Pixel)->Void)?=nil) -> [RGB]? {
    let x=Int(site.x.rounded()),y=Int(site.y.rounded()),r=0.215*site.d,m=Int(ceil(r))
    guard f.within(x,y,m+1) else {return nil}
    var red=[Int](repeating:0,count:4),green=red,blue=red,count=red
    for v in y-m...y+m {
      for u in x-m...x+m {
        let dx=Double(u)-site.x,dy=Double(v)-site.y
        if dx*dx+dy*dy>r*r {continue}
        let j=(dx*site.c-dy*site.s>=0 ? 1:0)+(dy*site.c+dx*site.s>=0 ? 2:0)
        let k=3*(v*f.width+u)
        count[j]+=1;red[j]+=Int(f.bytes[k]);green[j]+=Int(f.bytes[k+1]);blue[j]+=Int(f.bytes[k+2])
        visit?(.init(address:k,sector:j,color:RGB(r:Double(f.bytes[k]),g:Double(f.bytes[k+1]),b:Double(f.bytes[k+2]))))
      }
    }
    guard count.allSatisfy({$0>=12}) else {return nil}
    return (0..<4).map{RGB(r:Double(red[$0]),g:Double(green[$0]),b:Double(blue[$0]))/Double(count[$0])}
  }
  // Solo corregir variaciones multiplicativas compartidas por los tres
  // canales de la zona vecina. La palidez nunca determina la ganancia.
  private static func illumination(_ control:[Sample],_ t:[Double]) -> [Double]? {
    let tail=t.indices.filter{t[$0]>=t.last!-T90.tailSeconds}
    let rgb=[control.map{$0.rgb.r},control.map{$0.rgb.g},control.map{$0.rgb.b}]
    var normalized=[[Double]]()
    for channel in rgb {
      let color=T90.filter3(channel)
      let base=med(tail.map{color[$0]})
      guard base>20 else {return nil}
      normalized.append(color.map{$0/base})
    }
    let gains=t.indices.map{j in med(normalized.map{$0[j]})}
    let center=med(gains)
    let deviation=med(gains.map{abs($0-center)})
    guard deviation>0.006,deviation<0.04,gains.allSatisfy({abs($0-1)<0.085}) else {return nil}
    for band in normalized {
      let mismatch=med(t.indices.map{abs(band[$0]-gains[$0])})
      if mismatch>max(0.006,deviation*0.80) {return nil}
    }
    return gains
  }
  private static func alignedGain(_ frames:[PixelFrame],_ sites:[Site],_ first:Int,
                                  _ gains:[Double],_ time:[Double]) -> Bool {
    let tail=time.indices.filter {time[$0]>=time.last!-T90.tailSeconds}
    let initial=time.indices.filter {time[$0]<=time[0]+0.4}
    let shift=med(initial.map{gains[$0]})-1
    guard abs(shift)>=0.020 else {return false}
    for side in [-0.21,0.21] {
      var levels=[Double]()
      for (i,s) in sites.enumerated() {
        guard let z=value(frames[first+i],s.at(side,1.10),s.d*0.09), z.high<0.02 else {return false}
        levels.append(z.rgb.r+z.rgb.g+z.rgb.b)
      }
      let base=med(tail.map{levels[$0]})
      guard base>=90 else {return false}
      let observed=med(initial.map{levels[$0]})/base-1
      guard observed*shift>0, abs(observed-shift)<0.018,
            med(time.indices.map{abs(levels[$0]/base-gains[$0])})<0.015 else {return false}
    }
    return true
  }

  // En dos mitades opuestas, ambas señales de un lado deben poder
  // separarse de las otras dos para considerarlo un adelanto persistente.
  // Evita rechazar por ruido de un cuadrante o por un único fotograma.
  private static func separateHalves(_ z:[[Double]],_ t:[Double],_ p:Int,_ end:Int) -> Bool {
    for (a,b,c,d) in [(0,2,1,3),(0,1,2,3)] {
      var start=p,direction=0
      for i in p...end {
        let left=min(z[a][i],z[b][i])-max(z[c][i],z[d][i])
        let right=min(z[c][i],z[d][i])-max(z[a][i],z[b][i])
        let sign=left>0.08 ? 1 : (right>0.08 ? -1 : 0)
        if sign != direction {start=i;direction=sign}
        if sign != 0 && t[i]-t[start]>=0.30 {return true}
      }
    }
    return false
  }
  // La primera imagen con silueta completa puede conservar una sombra
  // del borde del operador. Exigir salto local de luminancia en dos
  // canales, distinto del cambio global, antes de usar el cuadro siguiente.
  private static func edgeShadow(_ z:[[RGB]],_ t:[Double]) -> Bool {
    guard t.count>=4, t[1]-t[0]<=0.069 else {return false}
    let red=z.map { a in med(a[1...3].map{$0.r})-a[0].r }
    let green=z.map { a in med(a[1...3].map{$0.g})-a[0].g }
    return red.indices.contains{j in
      red[j]>3 && red[j]-red.min()!>3 && green[j]>1 && green[j]-green.min()!>3
    }
  }
  // Cambio temprano observado desde cada lado del dedo. El disco central
  // sigue siendo la única fuente del tiempo. Los discos periféricos solo pueden vetarlo.
  private struct Early {
    let residual, fraction, projected: Double
  }
  private static func earlySignal(_ z:[RGB],_ p:Int,_ tail:[Int],_ early:[Int]) -> Early {
    let r=T90.filter3(z.map{$0.r}),g=T90.filter3(z.map{$0.g}),b=T90.filter3(z.map{$0.b})
    let y=r.indices.map{100*log(max(1,g[$0])/max(1,r[$0]))}
    let baseline=med(tail.map{y[$0]}), residual=med(early.map{y[$0]})-baseline
    let rr=med(tail.map{r[$0]}),gg=med(tail.map{g[$0]}),bb=med(tail.map{b[$0]})
    let dr=r[p]-rr,dg=g[p]-gg,db=b[p]-bb
    let norm=max(1,dr*dr+dg*dg+db*db)
    var projected=[Double]()
    for k in early {
      projected.append(((r[k]-rr)*dr+(g[k]-gg)*dg+(b[k]-bb)*db)/norm)
    }
    return Early(residual:residual,fraction:residual/max(1,y[p]-baseline),projected:med(projected))
  }
  private static func earlyConflict(_ traces:[[RGB]],_ frames:[PixelFrame],_ sites:[Site],
                                    _ first:Int,_ t:[Double],_ main:T90.Curve) -> Bool {
    let p=main.peak
    let early=t.indices.filter{t[$0]-t[p]>=0.09999 && t[$0]-t[p]<=0.40001}
    guard early.count>=3 else {return false}
    let tail=t.indices.filter{t[$0]>=t.last!-T90.tailSeconds}
    let zones=traces.map{earlySignal($0,p,tail,early)}
    for (a,b,c,d,x,y) in [(0,2,1,3,0.20,0.0),(0,1,2,3,0.0,0.20)] {
      let drift=(zones[a].projected+zones[b].projected-zones[c].projected-zones[d].projected)*0.5
      let change=(zones[a].residual+zones[b].residual-zones[c].residual-zones[d].residual)*0.5
      guard abs(drift)>0.10,change*drift>0,abs(change)>main.amp*0.20 else {continue}
      var left=[RGB](),right=[RGB]()
      for (j,s) in sites.enumerated() {
        let f=frames[first+j]
        guard let l=value(f,s.at(-x,-y),0.095*s.d), let r=value(f,s.at(x,y),0.095*s.d) else {return true}
        left.append(l.rgb);right.append(r.rgb)
      }
      let outer=earlySignal(left,p,tail,early).fraction-earlySignal(right,p,tail,early).fraction
      if abs(outer)>0.25 && drift*outer>0 {return true}
    }
    return false
  }
  // En una silueta delimitada por color se puede recortar un lado
  // pálido. La proyección normalizada por cuadrante ocultaría entonces
  // diferencias de amplitud. Comprobarlas con una escala común,
  // en el pico y en los siguientes 80–250 ms, dentro y en el borde.
  private static func unbalancedMask(_ z:[[RGB]],_ frames:[PixelFrame],_ sites:[Site],
                                     _ first:Int,_ time:[Double],_ main:T90.Curve)->Bool {
    let p=main.peak
    let window=time.indices.filter{time[$0]-time[p]>=0.08 && time[$0]-time[p]<=0.25}
    guard window.count>=2 else {return false}
    let tail=time.indices.filter{time[$0]>=time.last!-T90.tailSeconds}
    func contrast(_ v:[RGB])->(Double,Double) {
      let x=earlySignal(v,p,tail,[p]).residual/main.amp
      let y=earlySignal(v,p,tail,window).residual/main.amp
      return (x,y)
    }
    let a=z.map(contrast)
    for (i,j,k,l,x,y) in [(0,2,1,3,0.20,0.0),(0,1,2,3,0.0,0.20)] {
      let peak=0.5*(a[i].0+a[j].0-a[k].0-a[l].0)
      let next=0.5*(a[i].1+a[j].1-a[k].1-a[l].1)
      guard abs(peak)>0.30,abs(next)>0.15,peak*next>0 else {continue}
      var left=[RGB](),right=[RGB]()
      for (index,site) in sites.enumerated() {
        let frame=frames[first+index]
        guard let one=value(frame,site.at(-x,-y),0.095*site.d),
              let two=value(frame,site.at(x,y),0.095*site.d) else {return true}
        left.append(one.rgb);right.append(two.rgb)
      }
      let aSide=contrast(left),bSide=contrast(right)
      let outer=aSide.0-bSide.0,after=aSide.1-bSide.1
      if abs(outer)>0.25 && abs(after)>0.25 && outer*peak>0 && after*peak>0 {return true}
    }
    return false
  }
  // Confirmación espacial independiente sobre dos pares de discos disjuntos.
  // La media conjunta puede ocultar el adelanto sostenido de un lado.
  private static func pairedRecovery(_ f:[PixelFrame],_ sites:[Site],_ first:Int,
                                     _ time:[Double],_ main:T90.Curve) ->Bool {
    let p=main.peak,end=main.end
    let tail=time.indices.filter{time[$0]>=time.last!-T90.tailSeconds}
    for (u,v) in [(0.185,0.0),(0.0,0.185)] {
      var sides=[[Double]]()
      for sign in [-1.0,1.0] {
        var series=[Double]()
        for (i,q) in sites.enumerated() {
          guard let a=value(f[first+i],q.at(sign*u,sign*v),q.d*0.092) else {return false}
          series.append(a.color)
        }
        let data=T90.filter3(series)
        let base=med(tail.map{data[$0]})
        let span=data[p]-base
        guard span>max(2.0,0.50*main.amp),span<1.6*main.amp else {return false}
        sides.append(T90.temporal(data.map{($0-base)/span},time,p))
      }
      var signed=0.0,energy=0.0
      for j in p+1...end {
        let diff=sides[0][j]-sides[1][j]
        signed+=diff*(time[j]-time[j-1])
        energy+=diff*diff*(time[j]-time[j-1])
      }
      let span=time[end]-time[p]
      debug("disc",u,signed/span,sqrt(energy/span))
      if abs(signed)>0.065*span || energy>0.135*0.135*span {return false}
    }
    return true
  }
  // Rotar solo para el análisis. Las coordenadas públicas se expresan en la
  // imagen presentada al usuario, una vez aplicada la orientación de la pista.
  private static func turned(_ f: PixelFrame, _ turns: Int) -> PixelFrame {
    if turns == 0 {return f}
    let w=f.width,h=f.height
    var bytes=[UInt8](repeating:0,count:w*h*3)
    for y in 0..<h {
      for x in 0..<w {
        let a=3*(y*w+x)
        var b=x*h+(h-1-y)
        if turns == 2 {b=w*h-1-(y*w+x)}
        if turns == 3 {b=(w-1-x)*h+y}
        b *= 3
        bytes[b]=f.bytes[a]; bytes[b+1]=f.bytes[a+1]; bytes[b+2]=f.bytes[a+2]
      }
    }
    return PixelFrame(bytes:bytes,width:turns==2 ? w:h,height:turns==2 ? h:w)
  }
  private static func inverseBox(_ r:CGRect,_ turns:Int) -> CGRect {
    switch turns {
    case 1: return CGRect(x:r.minY,y:1-r.maxX,width:r.height,height:r.width)
    case 2: return CGRect(x:1-r.maxX,y:1-r.maxY,width:r.width,height:r.height)
    case 3: return CGRect(x:1-r.maxY,y:r.minX,width:r.height,height:r.width)
    default: return r
    }
  }
  // Una sola elección geométrica previa a la curva. Jamás probar otras
  // orientaciones para rescatar un resultado vetado por la señal de color.
  private static func orient(_ raw:[PixelFrame],_ t:[Double],_ chroma:Bool=false) throws -> (Int,Bool) {
    let n=raw.count
    let checkpoints=[0.0,0.19,0.40].map { delay in
      t.lastIndex(where:{$0<=t[n-1]-delay}) ?? 0
    }
    var valid=[Int]()
    for turn in 0..<4 {
      try Task.checkCancellation()
      let a=turned(raw[n-1],turn)
      let top=outlines(a,chroma ? -1 : threshold(a))
      if top.isEmpty {continue}
      var remaining=top
      for i in checkpoints.dropFirst() {
        let f=turned(raw[i],turn)
        let tips=outlines(f,chroma ? -1 : threshold(f))
        remaining=remaining.filter{site in tips.contains(where:{site.similar($0,0.26)})}
      }
      if !remaining.isEmpty {valid.append(turn)}
    }
    if valid.count>1 {throw Problem("Hay varias orientaciones posibles de la mano. Separa los dedos y deja el extremo libre.")}
    // Solo si no hay ninguna orientación estable por contraste.
    // No se reintenta si hubo ambigüedad, fallo de retirada o veto óptico.
    if valid.isEmpty && !chroma {return try orient(raw,t,true)}
    guard let turn=valid.first else {throw Problem("Falta una punta estable al final. Muestra el pliegue y separa los dedos del fondo.")}
    return (turn,chroma)
  }
  private enum Retry {case none,cover,halves}
  private static let noWing="No se distingue el dedo que se retira."
  private static let noCover="El movimiento no coincide con una oclusión del pulpejo."
  // Observar la misma punta en la oclusión, al despejarse y al final.
  // La red no modifica las coordenadas ni la marca temporal.
  private static func visibility(_ f:[PixelFrame],_ sites:[Site],_ first:Int,_ move:Int,
                                 _ retry:Retry) throws ->Bool {
    guard let net=PadNet.shared,move>=2 else {return false}
    func mask(_ i:Int,_ q:Site) throws -> PadNet.Mask {
      try net.infer(f[i].bytes,width:f[i].width,height:f[i].height,channels:3,
        center:q.at(0,0),diameter:q.d,s:q.s,c:q.c)
    }
    for j in [0,sites.count/2,sites.count-1] {
      let m=try mask(first+j,sites[j])
      debug("pad",j,m.core,m.probability.filter{$0>0.5}.count)
      if !m.exposed {return false}
    }
    if retry == .cover {
      for i in [move-2,move-1] {
        let m=try mask(i,sites[0])
        debug("covered",i,m.core)
        if m.core>0.15 {return false}
      }
    }
    return true
  }
  private static let idle="El pulpejo permanece visible. No se identificó una retirada sobre él."
  static func run(_ clip:Clip,url:URL,legacy:Bool=false) throws -> Measurement {
    let t=clip.time
    guard clip.step<=0.069, t.last!<=40 else {throw Problem("Usa un video de hasta 40 s y al menos 15 cuadros por segundo.")}
    let frames: [PixelFrame]
    if let palm = clip.palm, palm.url == url {
      frames = palm.frames
    } else {
      frames = try Footage.decode(url,clip,from:0,seconds:t.last!+0.02,palmar:true).frames
    }
    guard frames.count==t.count else {throw Problem("No se pudieron alinear todos los cuadros. Conserva la velocidad original.")}
    // Si el entorno es claro y poco cromático, el rojo de la piel
    // puede no delimitar el dedo. Elegir el método por el fondo
    // antes de examinar movimiento, palidez o recuperación.
    let light=brightField(frames.last!)
    let (turns,chroma)=try orient(frames,t,light)
    var f=[PixelFrame]()
    f.reserveCapacity(t.count)
    for frame in frames {
      try Task.checkCancellation()
      f.append(turned(frame,turns))
    }
    var paths=[[Site]]()
    for a in f {
      try Task.checkCancellation()
      paths.append(outlines(a,chroma ? -1 : threshold(a)))
    }
    // La ruta de referencia solo se utiliza para reproducir los experimentos de 2.1.5.
    // Agotar primero la secuencia original. Ninguna vía de apoyo puede
    // sustituir una lectura aceptada ni combinarse con la ventana larga.
    let candidate: Measurement
    do {
      candidate=try select(clip,f,paths,turns,chroma,T90.tailSeconds,local:false)
    } catch let original as Problem where !legacy {
      if original.retrySignal {
        do {
          try Task.checkCancellation()
          let alternate=try select(clip,f,paths,turns,chroma,Stability.longWindow,local:false)
          return try reviewed(alternate,rescued:true)
        } catch is CancellationError {throw CancellationError()}
          catch {debug("segunda referencia",error.localizedDescription)}
      }
      guard original.support != .none else {throw original}
      do {
        try Task.checkCancellation()
        let balance=original.support == .exposure
        let retry=try select(clip,f,paths,turns,chroma,T90.tailSeconds,
                             local:!balance,balance:balance)
        let assisted=try reviewed(retry,rescued:false)
        guard let q=assisted.quality,!q.reportPoint else {throw original}
        switch original.support {
        case .none: throw original
        case .geometry: guard q.limitations.contains(.axis) || q.limitations.contains(.gradual) else {throw original}
        case .spectrum: guard q.limitations.contains(.spectrum) else {throw original}
        case .exposure: guard q.limitations.contains(.exposureSupport) else {throw original}
        }
        return assisted
      } catch is CancellationError {throw CancellationError()}
        catch {debug("apoyo",error.localizedDescription);throw original}
    }
    if legacy {return candidate}
    var result=try reviewed(candidate,rescued:false)
    // La vía auxiliar solo se ejecuta tras todos los vetos y en la trayectoria elegida.
    if let quality=result.quality,quality.reportPoint,quality.state == .stable,
       let trace=result.pulp,let region=result.shot,!trace.chromatic,trace.gains==nil,
       quality.glareVotes != nil,!quality.glareWarning,!quality.rescued,
       result.motorReview?.localStatus != .conflict {
      let time=t[region].map{$0-result.clockStart}
      let revised=try RefreshReview.inspect(time,trace.sectorRGB,trace.optical,quality:quality) { i in
        try Task.checkCancellation()
        var samples=[RefreshReview.Pixel]()
        guard sectors(f[region.lowerBound+i],trace.sites[i],visit:{samples.append($0)}) != nil else {return []}
        return samples
      }
      result.motorReview?.refresh=revised
    }
    PointSupport.review(&result)
    return result
  }

  private static func reviewed(_ m: Measurement, rescued: Bool) throws -> Measurement {
    guard let detail=m.pulp,let region=m.shot,let move=m.movementIndex,move>0 else {
      throw Problem("No se pudo acotar el inicio de la retirada.")
    }
    // Este veto es posterior a la elección única y a los reintentos.
    // No habilita otro dedo ni otra referencia.
    if let issue=detail.identity?.conflict {throw Problem(issue.rawValue)}
    if detail.spatial.state == .extreme {
      throw Problem("El cambio de color y su ritmo difieren mucho entre zonas. Centra el pulpejo y repite con luz uniforme.")
    }
    let index = m.c.start-region.lowerBound
    let t = m.t[m.c.start...].map { $0-m.clockStart }
    let zones = detail.quadrants.map { Array($0.dropFirst(index)) }
    guard let quality = Stability.evaluate(t,zones,startFrame:m.t[move]-m.t[move-1],
          restDifference:detail.restDifference,rescued:rescued),
          abs(quality.crossing.value-m.clockDuration)<1e-6 else {
      throw Problem("No se pudo evaluar la estabilidad del color.")
    }
    let sectorRGB=detail.sectorRGB.map{Array($0.dropFirst(index))}
    // Un patrón RGB ambiguo no basta para suprimir un intervalo.
    // Esperar también la revisión de la cola, la resolución y la referencia.
    let votes=GlareReview.votes(t,sectorRGB,crossing:quality.crossing.value)
    let suspectLight = quality.state == .uncertain && quality.fitted == nil &&
        m.t[region.lowerBound]-m.clockStart>0.20 &&
        t.last!>=max(2,3*quality.crossing.value) &&
        (votes ?? 0)>=3
    if rescued {
      // Una alternativa nunca entrega una cifra puntual. Si aún hay
      // pendiente, exigir además reposo previo y asíntota concordantes.
      let corroborated = abs(quality.restDifference ?? .infinity)<=0.15 &&
        abs(quality.offset ?? .infinity)<=0.03 && quality.cuts>=2 &&
        quality.slope != nil && m.spread<0.12
      guard quality.state == .stable || corroborated,
            let fitted=quality.fitted,abs(fitted.value-m.clockDuration)<=0.15,
            detail.worst<0.085,m.release-m.clockStart<=0.30,
            quality.sensitivity<=0.17 else {
        throw Problem("La segunda referencia no confirma la estabilidad.")
      }
    }
    var result=m
    // La comparación es posterior a la decisión original. No se intenta
    // otro sitio, reloj ni referencia si el análisis secundario se abstiene.
    var presentation=quality
    presentation.identity=detail.identity
    presentation.glareVotes=votes
    let flags=detail.flags.split(separator:"|")
    let routes=[PointLimit.axis,.gradual,.exposureSupport,.spectrum].filter {flags.contains(Substring($0.rawValue))}
    if !routes.isEmpty {
      presentation.limitations+=routes
      presentation.reportPoint=false
    }
    result.motorReview=MotorReview.evaluate(t,zones,quality:presentation,
        control:Array(detail.color.dropFirst(index)),amplitude:m.c.strength,
        worst:detail.worst,gap:m.spread,spatial:detail.spatial,sectorRGB:sectorRGB)
    if !routes.isEmpty {
      let balanced=routes.contains(.exposureSupport)
      let c=m.clockDuration
      // Un único mecanismo auxiliar. Un ajuste secundario ausente
      // no sustituye al ajuste libre, que es obligatorio.
      guard routes.count==1, !rescued, quality.state == .stable, let fitted=quality.fitted,
            abs(fitted.value-c)<=max(0.15,0.08*c),
            abs(quality.restDifference ?? .infinity)<=0.06,
            detail.spatial.state == .regular,
            detail.worst<=0.08,m.spread<=max(0.10,0.08*c),t[0]<=min(0.75,0.28*c),
            let review=result.motorReview, review.follow.state != .unstable,
            review.follow.opticalRange <= (balanced ? 0.08 : 0.05),
            review.anchor.map({abs($0.value-c)<=max(0.15,0.08*c)}) ?? true else {
        throw Problem("El contraste local no basta para confirmar la señal en el mismo pulpejo.")
      }
    }
    if let review=result.motorReview {
      presentation.limitations+=review.pointLimits
    } else {presentation.limitations.append(.missingReview)}
    if suspectLight {
      if LightCaution.requiresRejection(presentation.limitations,control:result.motorReview?.follow.state) {
        throw Problem("Posible reflejo en varias zonas. El inicio quedó cubierto y el color no se pudo confirmar. Repite con luz difusa.")
      }
      presentation.limitations.append(.possibleGlare)
    }
    if !presentation.limitations.isEmpty {presentation.reportPoint=false}
    if let review=result.motorReview,!detail.chromatic,detail.gains==nil {
      result.motorReview?.curve=CurveCheck.inspect(t,zones,sectorRGB,quality:presentation,
                                    review:review,worst:detail.worst,gap:m.spread)
    }
    result.quality=presentation
    // Lectura cerrada. Este resultado secundario nunca selecciona otro dedo,
    // mueve el reloj ni vuelve a habilitar una medición rechazada.
    result.colorEstimate=ColorRisk.assess(result)
    return result
  }

  private static func select(_ clip: Clip, _ f: [PixelFrame], _ paths: [[Site]],
                             _ turns: Int, _ chroma: Bool, _ window: Double,local:Bool,balance:Bool=false) throws -> Measurement {
    let t=clip.time
    guard let last=paths.last,!last.isEmpty else {throw Problem("Falta una punta visible al final. Usa fondo oscuro y separa los dedos.")}
    var found=[Measurement](), reason:Error?
    // Un dedo vecino que permaneció expuesto nunca debe ocultar el
    // motivo de rechazo de un dedo que sí se destapó.
    var exposed:Error?,selected:Site?,blocked:Site?,failures=0
    for end in last {
      do {found.append(try measure(clip,f,paths,end,turns,chroma,window:window,local:local,balance:balance));selected=end}
      catch is CancellationError {throw CancellationError()}
      catch let problem as Problem where problem.message==idle {exposed=problem}
      catch {
        reason=error;failures+=1
        if let problem=error as? Problem,problem.message==noCover || problem.message==noWing {blocked=end}
      }
    }
    if !local,!balance,found.isEmpty,failures==1,let blocked {
      do {found.append(try measure(clip,f,paths,blocked,turns,chroma,.cover,window:window))}
      catch is CancellationError {throw CancellationError()}
      catch {debug("cover rejected",error.localizedDescription)}
    }
    guard found.count<2 else {throw Problem("Más de un pulpejo con recuperación. Recorta una sola maniobra.")}
    if let initial=found.first,let info=initial.pulp,let range=initial.shot {
      let p=initial.c.start-range.lowerBound,end=initial.c.end-range.lowerBound
      var result=initial
      if balance && (failures>0 || !info.flags.contains(PointLimit.exposureSupport.rawValue)) {
        throw Problem("No se aisló una única variación de luz.")
      }
      if separateHalves(info.quadrants,Array(t[range]),p,end) {
        let veto=Problem("Una mitad del pulpejo recupera el color antes que la otra. Revisa el sitio y los reflejos.",retrySignal:failures==0)
        guard !local,!balance,let selected,failures==0 else {throw veto}
        do {result=try measure(clip,f,paths,selected,turns,chroma,.halves,window:window)}
        catch is CancellationError {throw CancellationError()}
        catch {debug("halves rejected",error.localizedDescription);throw veto}
      }
      guard let detail=result.pulp else {throw Problem("Falta la señal del pulpejo.")}
      if detail.earlyConflict {
        throw Problem("Las dos mitades del pulpejo cambian a ritmos distintos al comienzo. Revisa los reflejos y la posición del dedo.")
      }
      if detail.possibleFlash {
        throw Problem("No se puede distinguir el retorno de un destello tras una oclusión prolongada sin reposo visible.")
      }
      // Veto final. En ausencia de reposo previo, el color final es
      // la única referencia disponible. Exigir el doble de contraste
      // y comprobar el cambio conjunto de los canales también en el pico.
      // Aplicar tras la selección única para no habilitar otro dedo.
      let hidden=t[range.lowerBound]-t[result.c.onset]
      let weak=result.c.strength<2*4.2
      if detail.flags.split(separator:"|").contains("discordancia_cruces_locales"),
         (hidden>0.20 || weak), detail.worst>=0.10 {
        throw Problem("La señal de las cuatro zonas es insuficiente para resolver la diferencia entre los tiempos locales.")
      }
      if !detail.hasRest || result.c.strength<10 {
        let tail=range.filter{t[$0]>=t.last!-T90.tailSeconds}
        let peak=result.area.rgb[result.c.start]
        let dr=peak.r-med(tail.map{result.area.rgb[$0].r})
        let dg=peak.g-med(tail.map{result.area.rgb[$0].g})
        let db=peak.b-med(tail.map{result.area.rgb[$0].b})
        if result.c.strength<10 && dr>0.30*dg && db>0.80*dg {
          throw Problem("Contraste débil y cambio simultáneo de los tres canales. Revisa la iluminación.")
        }
        if !detail.hasRest && !(result.c.strength>2*4.2 && dg>0 && dr+db<1.20*dg) {
          throw Problem("Sin reposo previo, el contraste no separa bien el cambio de color de un reflejo. Usa luz estable o incluye el pulpejo antes de cubrirlo.")
        }
        // En una retirada rápida también puede haber un destello.
        // Sin reposo visible, pedir el mismo patrón de cambio simultáneo
        // en el pico y en las pendientes medidas durante la recuperación.
        if !detail.hasRest && detail.flashSpectrum && dr>0.30*dg && db>0.80*dg {
          throw Problem("Sin reposo previo, el pico y la curva no permiten descartar un destello. Incluye el dedo antes de cubrirlo.")
        }
      }
      if detail.ambiguousLight && !(failures==0 && detail.flags.contains(PointLimit.spectrum.rawValue)) {
        throw Problem("Posible destello local. El cambio de color también es compatible con un reflejo. Usa luz difusa y evita brillos en el pulpejo.",
          support:failures==0 && detail.hasRest ? .spectrum : .none)
      }
      if detail.competingTip {
        throw Problem("Se detectó otra retirada con cambio de color en un dedo vecino. Recorta una sola maniobra.")
      }
      if detail.unbalancedMask {
        throw Problem("El cambio se concentra en un lado del pulpejo y su borde. Revisa los reflejos y la separación de los dedos.")
      }
      // La silueta por color puede cambiar cuando palidece la piel.
      // No combinar ese recurso con el rescate óptico por cociente. En
      // esta vía exigir separación adicional del azul respecto del verde.
      if detail.flags.split(separator:"|").contains("silueta_cromatica") {
        if detail.chromatic {
          throw Problem("La silueta y la recuperación dependen del mismo contraste de color. Se necesita mejor separación entre el dedo y el fondo.")
        }
        if detail.maskSpectrum {
          throw Problem("Posible destello local sobre fondo claro. El azul acompaña demasiado al verde. Usa luz difusa y sin reflejos.")
        }
      }
      if failures>0 && window != T90.tailSeconds { throw Problem("Varios candidatos a la retirada.") }
      return result
    }
    if failures != 1, let problem = reason as? Problem { throw Problem(problem.message) }
    throw reason ?? exposed ?? Problem("No se confirmó el pulpejo.")
  }
  // Dos referencias distintas. La pendiente con respecto a la meseta
  // puede sesgarse por saltos de exposición o cuantización al final.
  // Comparar además el primer quinto con el tramo tardío ANTES del T90.
  // Una cola plana prolongada agrava la duda si los tres canales acompañan.
  // Se aplica tras resolver el dedo para no cambiar a un vecino.
  private static func ambiguousLight(_ data:[Sample],_ t:[Double],_ main:T90.Curve,
                                     _ red:Double,_ blue:Double,_ uncertainMask:Bool,_ noRest:Bool)->Bool {
    let p=main.peak,stop=main.end,n=stop-p+1
    guard n>=5 else {return false}
    let early=p..<(p+max(3,n/5)),late=(p+3*n/5)...stop
    func change(_ k:KeyPath<RGB,Double>)->Double {
      med(early.map{data[$0].rgb[keyPath:k]})-med(late.map{data[$0].rgb[keyPath:k]})
    }
    let r=change(\.r),g=change(\.g),b=change(\.b)
    // Si la silueta depende de la cromaticidad y no hay reposo,
    // un azul casi igual al verde es ambiguo aun con poca variación roja.
    if uncertainMask && g>4 && r>0.10*g && b>0.85*g {return true}
    // Si solo hay referencia al final, pedir mayor separación azul-verde.
    // Dos contrastes temporales deben coincidir también en el canal rojo.
    if noRest && g>4 && blue>0.80 && red>0.15 && b>0.75*g && r>0.15*g {return true}
    guard g>4,r>0.20*g,b>0.70*g else {return false}
    let eighty=(p...stop).first{main.values[$0]<=main.baseline+0.20*main.amp} ?? stop
    // Umbrales empíricos de abstención, sin interpretación fisiológica.
    // La lentitud por sí sola nunca invalida una señal.
    let tail=t[stop]-t[eighty]>0.55
    let shared=red>0.20 && blue>0.78 && red+blue>1.10
    if b>0.75*g && (tail || shared) {return true}
    // Segunda estimación con la meseta incluida. Los dos intervalos
    // pueden discrepar si cambia la cuantización. Ante contraste escaso
    // y contribución considerable de rojo y azul no arriesgar un tiempo.
    guard blue>0.70 else {return false}
    let nearNeutral=b>0.90*g
    let weak=main.amp<10 && blue>0.80
    let mixed=main.amp<3*4.2 && r>0.30*g && red>0.30
    return nearNeutral || weak || mixed
  }
  // La máscara de piel puede perder temporalmente un dedo pálido. Verificar
  // si hubo otra retirada sobre una punta final aunque su traza se corte.
  // Ninguna de estas regiones se usa para calcular el tiempo.
  private static func competingTip(_ frames:[PixelFrame],_ t:[Double],_ first:Int,
                                   _ move:Int,_ anchor:Site,_ candidates:[Site])->Bool {
    let after=(first..<frames.count).prefix {t[$0]-t[first]<=0.24}
    let before=max(0,move-3)..<move
    guard before.count>=2,after.count>=3 else {return false}
    for s in candidates where abs(s.x-anchor.x)>0.65*anchor.d {
      let p=s.at(0,0),radius=0.16*s.d
      guard let end=value(frames.last!,p,radius) else {continue}
      let covered=before.compactMap{value(frames[$0],p,radius)?.rgb.delta(end.rgb)}
      let residual=after.compactMap { j -> Double? in
        guard let a=value(frames[j],p,radius),a.rgb.r>a.rgb.g,a.rgb.r>a.rgb.b else {return nil}
        return a.color-end.color
      }
      guard covered.count>=2,residual.count>=2 else {continue}
      if med(covered)>20 && med(residual)>3 {return true}
    }
    return false
  }
  // El dedo que queda visible al final determina una pista, nunca una
  // puntuación de recuperación. La pista nueva solo puede vetar la original.
  private static func identity(_ f:[PixelFrame],_ paths:[[Site]],_ sites:[Site],
                               _ t:[Double],_ first:Int,_ move:Int,_ rest:Range<Int>?) -> FingerReview {
    let target=sites[0], last=sites.last!
    let otherTips=paths.last!.filter {abs($0.x-last.x)>0.65*last.d}
    var report=FingerReview(neighbors:otherTips.count)
    // La ida desde el primer cuadro libre debe reproducir la vuelta. Una
    // bifurcación, una fusión o una permuta no se resuelve eligiendo otro dedo.
    for j in 1..<sites.count {
      let candidates=paths[first+j].filter { sites[j-1].similar($0,0.19) }
      guard candidates.count==1, candidates[0].similar(sites[j],0.001) else {
        report.conflict = .track
        return report
      }
    }
    // Volver al tramo previo a la oclusión por posición y diámetro de
    // falange. No inferir qué pulpejo recibió presión por la señal RGB.
    if let rest {
      let sample=rest.filter {t[$0]<=t[rest.upperBound-1]-0.15}
      let matches=sample.map {i in paths[i].filter {target.similar($0,0.40)}}
      let single=matches.compactMap{$0.count==1 ? $0[0]:nil}
      report.linked=sample.count>=4 && single.count*4>=3*sample.count
      if matches.contains(where:{$0.count>1}) {report.conflict = .track;return report}
      if report.linked {
        report.displacement=med(single.map {hypot($0.x-target.x,$0.y-target.y)/target.d})
      }
    }
    let before=(0..<move).filter {t[move]-t[$0]<=0.32}
    let visible=before.filter {i in paths[i].contains {target.similar($0,0.19)}}
    report.covered=before.count>=3 && visible.count*4<=before.count
    guard !otherTips.isEmpty else {return report}
    for tip in otherTips {
      let sign=tip.x>last.x ? 1.0 : -1.0
      var back=[tip]
      for j in stride(from:paths.count-2,through:0,by:-1) {
        let match=paths[j].filter {back.last!.similar($0,0.19)}
        guard match.count==1 else {break}
        // El orden de las falanges no puede invertirse ni los dos
        // contornos converger en el mismo sitio después de la retirada.
        if j>=first {
          let q=sites[j-first]
          if (match[0].x-q.x)*sign<0.50*min(q.d,match[0].d) {
            report.conflict = .track
            return report
          }
        }
        back.append(match[0])
      }
      let start=t.count-back.count, other=back.last!
      // Si el dedo aún era visible antes de la retirada pero un vecino
      // estaba cubierto, su desaparición tardía puede ser solo un barrido.
      let neighborCovered=before.filter {i in !paths[i].contains {other.similar($0,0.24)}}
      if before.count>=4,visible.count*4>=3*before.count,
         neighborCovered.count*4>=3*before.count, start>=move,
         t[start]-t[move]<0.85,first>move {
        report.conflict = .sweep
        return report
      }
      // Dos frentes de compresión pueden salir por lados opuestos. Para
      // reconocerlos no hay que esperar que ambas puntas estén del todo
      // a la vista. Comparar cada flanco exterior con la misma falange libre.
      func exterior(_ s:Site,_ sign:Double,_ opened:Int) -> Bool {
        guard before.count>=3,opened>=move,t[opened]-t[move]<=0.85 else {return false}
        let clear=t.count-1
        var changed=0,available=0
        for x in [0.61,0.72,0.81] {
          for y in [-0.25,-0.12,0.0,0.12,0.25] {
            let p=s.at(x*sign,y)
            guard let free=value(f[clear],p,1.25) else {continue}
            let differences=before.suffix(6).compactMap {i in value(f[i],p,1.25)?.rgb.delta(free.rgb)}
            guard differences.count>=3 else {continue}
            available+=1
            if med(differences)>25 {changed+=1}
          }
        }
        return available>=6 && changed*3>=2*available
      }
      if report.covered,neighborCovered.count*4>=3*before.count,
         exterior(target,-sign,first),exterior(other,sign,start) {
        report.conflict = .doubleContact
        return report
      }
      if let rest,report.linked {
        let paired=rest.compactMap {i -> Double? in
          let a=paths[i].filter{target.similar($0,0.40)}
          let b=paths[i].filter{other.similar($0,0.40)}
          guard a.count==1,b.count==1 else {return nil}
          return (b[0].x-a[0].x)*sign/min(a[0].d,b[0].d)
        }
        if paired.count>=3,med(paired)<0.5 {report.conflict = .track;return report}
      }
      let entry=max(move,start)
      guard t[entry]-t[move]<=0.85 else {report.allChecked=false;continue}
      func contrast(_ i:Int) -> Double? {
        let s=back[t.count-1-i]
        guard let pad=value(f[i],s.at(0,0),s.d*0.16),
              let shaft=value(f[i],s.at(0,0.94),s.d*0.12),
              min(pad.rgb.r,shaft.rgb.r)>35, pad.high<0.05 else {return nil}
        return pad.color-shaft.color
      }
      let early=(entry..<t.count).prefix{t[$0]-t[entry]<=0.24}.compactMap(contrast)
      let tail=(start..<t.count).suffix(24).filter{t.last!-t[$0]<=0.45}.compactMap(contrast)
      guard early.count>=4,tail.count>=4,t.last!-t[entry]>0.75 else {report.allChecked=false;continue}
      var base=med(tail)
      // Si el vecino quedó visible, una deriva tardía del vídeo puede
      // imitar un cambio. Exigir que el pulpejo vecino también difiera
      // del reposo observado antes de la compresión.
      if let rest, start<=rest.lowerBound {
        let prior=rest.filter {t[$0]<=t[rest.upperBound-1]-0.15}.compactMap(contrast)
        if prior.count>=4 {base=max(base,med(prior))}
      }
      let delta=med(early)-base
      report.neighborChange=max(delta,report.neighborChange ?? delta)
      let level=med(tail)
      let noise=med(tail.map{abs($0-level)})
      // Confirmar un cambio sostenido sobre el vecino respecto de su
      // propia falange. Este cambio solo puede impedir una lectura.
      if delta>max(2.8,6*noise),early.filter({$0>base+2.0}).count*4>=3*early.count {
        report.conflict = .active
        return report
      }
    }
    return report
  }

  private static func measure(_ clip:Clip,_ f:[PixelFrame],_ paths:[[Site]],_ anchor:Site,_ turns:Int,_ chroma:Bool,_ retry:Retry = .none,window:Double,local:Bool=false,balance:Bool=false) throws -> Measurement {
    let t=clip.time
    var back=[anchor]
    for i in (0..<(t.count-1)).reversed() {
      let near=paths[i].filter{back.last!.similar($0,0.19)}
      guard near.count==1 else {break}
      back.append(near[0])
    }
    let sites=Array(back.reversed()), first=t.count-sites.count, q=sites[0]
    let time=Array(t[first...])
    guard first>1 else {throw Problem(idle)}
    guard time.last!-time[0]>0.90, zip(time.dropFirst(),time).allSatisfy({$0-$1<0.098}) else {
      throw Problem("Faltan cuadros estables del pulpejo después de la retirada.")
    }
    let (move,before,localAxis)=try departure(f,t,q,first,paths,chroma,retry,local:local)
    let rest=before != nil
    if retry != .none {
      guard try visibility(f,sites,first,move,retry) else {throw Problem("Pulpejo sin confirmación anatómica.")}
    }
    let indices=[sites.count/4,sites.count/2,sites.count-1]
    let crease=med(indices.map{fold(f[first+$0],sites[$0])})
    debug("crease",crease,"site",q.x,q.y,q.d,"times",t[move],time[0])
    guard crease>=1.8 else {throw Problem("No se distingue el pliegue palmar. Incluye la punta y el primer pliegue con buena luz.")}
    var central=[Sample](),reference=[Sample](),boxes=[CGRect](),controls=[CGRect]()
    var tracks=Array(repeating:[Double](),count:5)
    for (i,s) in sites.enumerated() {
      let frame=f[first+i], center=s.at(0,0),adj=s.at(0,1.10)
      guard let a=value(frame,center,s.d*0.215),let b=value(frame,adj,s.d*0.16),
        a.rgb.g>24,a.rgb.r>a.rgb.g*1.018,a.rgb.r>a.rgb.b, b.rgb.r>b.rgb.g else {
        throw Problem("La piel o el control de luz se perdieron durante el seguimiento.")
      }
      central.append(a);reference.append(b)
      boxes.append(inverseBox(s.box(center,0.215,frame),turns));controls.append(inverseBox(s.box(adj,0.16,frame),turns))
      for (j,p) in [center,s.at(0.145,0),s.at(-0.145,0),s.at(0,0.145),s.at(0,-0.145)].enumerated() {
        guard let m=value(frame,p,s.d*0.10) else {throw Problem("Falta una subzona completa del pulpejo.")}
        tracks[j].append(m.color)
      }
    }
    guard let main=T90.curve(central.map{$0.color},time,window:window) else {throw Problem("Sin recuperación local sostenida o sin color final estable.",retrySignal:true)}
    let curves=tracks.compactMap{T90.curve($0,time,sub:true,window:window)}
    let p=main.peak,end=main.end,span=time[main.end]-time[main.peak]
    let allowed=max(0.22,0.25*span)
    func support(_ a:[T90.Curve]) -> Int {
      a.filter{abs(time[$0.end]-time[end])<allowed}.count
    }
    func discrepancy(_ a:[T90.Curve]) -> Double {
      a.isEmpty ? .infinity:med(a.map{abs(time[$0.end]-time[end])})
    }
    let partition=support(curves)<4 || discrepancy(curves)>=max(0.12,0.16*span)
    let tail=central.indices.filter{time[$0]>=time.last!-window}
    let bg=med(tail.map{reference[$0].color})
    let delta=reference[p].color-bg
    guard abs(delta)<max(2.0,0.39*main.amp),main.amp-delta>3.6 else {
      throw Problem("La piel vecina cambió a la vez. Revisa la exposición.")
    }
    // La compensación ya se aplicaba a los sectores después del veto.
    // Aplicarla al contraste central únicamente si la variación es común
    // a tres canales y también está presente en dos discos laterales.
    let gains=illumination(reference,time)
    var spectrumSamples=central
    if balance {
      guard let gains,rest,!chroma,support(curves)>=2,main.amp>=6,retry == .none,
            alignedGain(f,sites,first,gains,time) else {
        throw Problem("No hay control de iluminación independiente.")
      }
      spectrumSamples=central.indices.map { Sample(rgb:central[$0].rgb/gains[$0],high:central[$0].high) }
    }
    let r=spectrumSamples[p].rgb.r-med(tail.map{spectrumSamples[$0].rgb.r})
    let g=spectrumSamples[p].rgb.g-med(tail.map{spectrumSamples[$0].rgb.g})
    let b=spectrumSamples[p].rgb.b-med(tail.map{spectrumSamples[$0].rgb.b})
    // Separar destellos de color con la pendiente de toda la recuperación.
    let g0=spectrumSamples[p].rgb.g-g, b0=spectrumSamples[p].rgb.b-b
    var cross=0.0, power=0.0, redCross=0.0, bluePower=0.0
    for j in p...end {
      let green=spectrumSamples[j].rgb.g-g0
      cross+=green*(spectrumSamples[j].rgb.b-b0)
      redCross+=green*(spectrumSamples[j].rgb.r-spectrumSamples[p].rgb.r+r)
      bluePower+=pow(spectrumSamples[j].rgb.b-b0,2)
      power+=green*green
    }
    let ratio=cross/max(1,power)
    // Si el azul está cerca del verde, comprobar el rojo a lo largo
    // de toda la curva y exigir coherencia entre canales y subzonas.
    let redSlope=redCross/max(1,power)
    // Veto conjunto al reflejo. Si rojo y azul acompañan demasiado al
    // verde, las tres pendientes por separado pueden parecer aceptables.
    guard redSlope+ratio<1.20 else {
      throw Problem("Los tres canales de color cambian juntos. Evita reflejos en la piel y el guante.",retrySignal:rest,support:rest && retry == .none && gains != nil ? .exposure : .none)
    }
    let lowRed = abs(redSlope)<0.22 && abs(r)<g*0.30
    let aligned = cross>0 && cross*cross>0.90*power*bluePower
    let confirm = !partition && support(curves)==5 && lowRed && aligned &&
      abs(delta)<1.0 && main.amp>6 && time[0]-t[move]<=0.25 && b<g
    // Con reposo visible y variación pequeña del rojo, contrastar el
    // color con controles locales temporales y espaciales adicionales.
    let checkLocal = rest && abs(redSlope)<0.17 && abs(r)<0.25*g && ratio<0.95 &&
      ratio>=0.75 && support(curves)>=3 && abs(delta)<1 && main.amp>=6 &&
      time[0]-t[move]<=0.32 && b<g && aligned
    guard g>5, abs(r)<max(6,g*0.64), b>0.085*g, b<1.04*g,ratio>0.08,
          ratio<0.88 || (ratio<0.96 && confirm) || checkLocal else {
      throw Problem("El cambio se parece a una sombra o un destello. Usa iluminación difusa.",retrySignal:rest,support:rest && retry == .none && gains != nil ? .exposure : .none)
    }
    // Nunca usar la uña del operador como ancla. Comprobar la zona ya destapada.
    for i in [sites.count-1,sites.count/2] {
      if try nailFraction(f[first+i],sites[i])>0.18 {throw Problem("Posible uña sobre la zona. Muestra la cara de la huella.")}
    }
    var split=Array(repeating:[RGB](),count:4)
    for (i,s) in sites.enumerated() {
      guard let parts=sectors(f[first+i],s) else {throw Problem("El pulpejo ocupa muy pocos píxeles para separar cuatro zonas.")}
      for j in 0..<4 {split[j].append(parts[j])}
    }
    // Si el azul sigue de cerca al verde, no admitir una lectura nueva
    // solo por el ajuste conjunto. Exigir además la comprobación de los
    // cruces independientes que se aplicaba en la versión 2.1.1.
    var extraCheck = ratio>=0.88 && !confirm
    if partition && ratio>=0.75 {
      let caution=Problem("El cambio de color puede deberse a un reflejo. Prueba con luz difusa.",retrySignal:true)
      let witnesses = support(curves)>=2 &&
        curves.allSatisfy({abs(time[$0.end]-time[end])<=2*allowed}) &&
        (p...end).first(where:{main.values[$0]<=main.baseline+0.2*main.amp}).map{time[end]-time[$0]<=0.50} == true
      let independent=split.compactMap { z in
        T90.curve(z.map{100*log(max(1,$0.g)/max(1,$0.r))},time,sub:true,window:window)
      }
      let verified = witnesses && support(independent)==4 && discrepancy(independent)<max(0.12,0.16*span) &&
        independent.allSatisfy({abs(time[$0.peak]-time[p])<=0.14 && $0.amp>=0.5*main.amp})
      if !verified {
        guard checkLocal else {throw caution}
        extraCheck=true
      }
    }
    let ambiguous=ambiguousLight(spectrumSamples,time,main,redSlope,ratio,chroma && !rest,!rest)
    let spectrum = ambiguous && local && !localAxis && time[0]-t[move]<=0.53 && !chroma && rest &&
      !partition && !extraCheck && main.amp>=10 && support(curves)==5 &&
      LocalSupport.spectrum(split,time,peak:p,end:end)
    let lateral=earlyConflict(split,f,sites,first,time,main)
    let maskConflict=chroma && unbalancedMask(split,f,sites,first,time,main)
    let glare = !rest && time[0]-t[move]>0.20 && ratio>=0.75 && redSlope>0.22
    if let gains {
      for j in 0..<4 {
        for i in time.indices {split[j][i]=split[j][i]/gains[i]}
      }
    }
    if balance && !LocalSupport.spectrum(split,time,peak:p,end:end,controlled:true) {
      throw Problem("La compensación de luz no se confirma en las cuatro zonas.")
    }
    let shadow = p==0 && !partition && edgeShadow(split,time)
    let peak=shadow ? 1 : p
    let optical=T90.Curve(peak:peak,end:end,baseline:main.baseline,amp:main.amp,values:main.values)
    let result:T90.Agreement
    var chromatic=false
    if retry == .halves {
      // Una iluminación desigual puede alterar la proyección RGB.
      // Comprobar la misma partición con cociente cromático y verde,
      // y exigir coherencia independiente en los discos y en los bordes.
      guard !lateral,!glare,!shadow,ratio<0.75,support(curves)>=4,
        !unbalancedMask(split,f,sites,first,time,main),
        pairedRecovery(f,sites,first,time,optical),
        let second=try? T90.joint(split,time,optical,chromatic:true,window:window),
        !separateHalves(second.regions,time,peak,second.end),
        second.worst<0.10,abs(time[second.end]-time[end])<=0.18,
        time[peak]-time[0]<=0.11 else {throw Problem("Discordancia persistente entre mitades.")}
      result=second;chromatic=true
    } else {
    do {result=try T90.joint(split,time,optical,window:window)}
    catch let original as Problem {
      // Solo ante una discordancia RGB. El cociente atenúa variaciones
      // de brillo, el verde conserva parte de la señal local. Se exige
      // acuerdo de los discos de control y del cruce central por separado.
      guard !lateral,!glare,!shadow,ratio<0.75,support(curves)>=4,
        time[peak]-time[0]<=0.10,
        let second=try? T90.joint(split,time,optical,chromatic:true,window:window),
        abs(time[second.end]-time[end])<=0.20,
        let eighty=(peak...second.end).first(where:{second.signal[$0]<=0.20}),
        time[second.end]-time[eighty]<=0.44 else {throw original}
      result=second
      chromatic=true
    }
    }
    if retry != .none {
      // Las lecturas nuevas necesitan una fase terminal bien delimitada.
      guard let e=(peak...result.end).first(where:{result.signal[$0]<=0.20}),
        time[result.end]-time[e]<=0.42,abs(time[result.end]-time[end])<=0.17,
        time[0]-t[move]<=0.25 else {throw Problem("Fase terminal imprecisa.")}
    }
    if extraCheck {
      guard result.worst<0.095, abs(time[result.end]-time[end])<0.17, result.gap<0.14,
        abs(time[end]-time[(p...end).first(where:{main.values[$0]<=main.baseline+0.2*main.amp}) ?? p])<0.48
        else {throw Problem("La comprobación local no descarta un reflejo.")}
    }
    var rgb=Array(repeating:RGB(),count:first), smoothed=Array(repeating:1.0,count:first)
    rgb+=central.map{$0.rgb};smoothed+=result.signal
    let c=Candidate(trace:0,start:first+peak,end:first+result.end,onset:move,baseline:0,peak:1,
                    strength:main.amp,score:1.0-result.worst,smoothed:smoothed)
    let path=Trajectory(boxes:boxes,quality:Array(repeating:1,count:sites.count),reference:"pulpejo_meseta_final",pixels:q.d)
    var alerts=[String]()
    if balance {alerts.append(PointLimit.exposureSupport.rawValue)}
    if time[0]-t[move]>0.53 {alerts.append(PointLimit.gradual.rawValue)}
    if spectrum {alerts.append(PointLimit.spectrum.rawValue)}
    if localAxis {alerts.append(PointLimit.axis.rawValue)}
    if retry == .cover {alerts.append("apertura_segmentada")}
    if retry == .halves {alerts.append("mitades_segmentadas")}
    if chroma {alerts.append("silueta_cromatica")}
    if extraCheck {alerts.append("contraste_local")}
    if chromatic {alerts.append("cociente_local")}
    if ratio>=0.88 {alerts.append("contraste_rojo")}
    alerts.append("cuatro_cuadrantes")
    if shadow {alerts.append("borde_inicial")}
    if gains != nil {alerts.append("luz_compensada")}
    if partition {alerts.append("discordancia_cruces_locales")}
    if turns != 0 {alerts.append("giro_"+String(90*turns))}
    if !rest {alerts.append("sin_reposo_visible")}
    if central[p].high>0.1 {alerts.append("rojo_al_limite")}
    if time[0]-t[move]>0.20 {alerts.append("ocultacion_prolongada")}
    let competing=chroma && competingTip(f,t,first,move,anchor,paths.last ?? [])
    // Reposo solo como control posterior. Se omiten los últimos 0,15 s
    // antes de cubrir para evitar la entrada del operador y los duplicados.
    var restDifference:Double?
    if let before {
      var values=[Double]()
      for j in before where t[j] <= t[before.upperBound-1]-0.15 {
        let matches=paths[j].filter{q.similar($0,0.40)}
        guard matches.count==1,let site=matches.first,
              let sample=value(f[j],site.at(0,0),site.d*0.215) else {continue}
        values.append(sample.color)
      }
      if values.count>=4 {
        restDifference=(med(values)-med(tail.map{central[$0].color}))/main.amp
      }
    }
    let colors=split.map{zone in zone.map{100*log(max(1,$0.g)/max(1,$0.r))}}
    let spatial=SpatialReview.evaluate(time,colors,peak:peak,end:result.end,
        amplitude:main.amp,window:window) {
      var discs=Array(repeating:[Double](),count:4)
      for (i,s) in sites.enumerated() {
        for j in 0..<4 {
          let point=s.at(j%2==0 ? -0.13:0.13,j<2 ? -0.13:0.13)
          guard let sample=value(f[first+i],point,s.d*0.083) else {return nil}
          discs[j].append(sample.color)
        }
      }
      return discs
    }
    let finger=identity(f,paths,sites,t,first,move,before)
    debug("identity",finger)
    let detail=PulpTrace(sites:sites,sectorRGB:split,identity:finger,spatial:spatial,optical:optical,quadrants:result.regions,worst:result.worst,gains:gains,control:controls,color:reference.map{$0.color},clipped:central.map{$0.high},crease:crease,hasRest:rest,restDifference:restDifference,flags:alerts.joined(separator:"|"),earlyConflict:lateral,possibleFlash:glare,flashSpectrum:ratio>0.80 && redSlope>0.30,chromatic:chromatic,ambiguousLight:ambiguous,unbalancedMask:maskConflict,competingTip:competing,maskSpectrum:chroma && (ratio>0.85 || (ratio>0.75 && redSlope>0.10)))
    return Measurement(pulp:detail,c:c,t:t,area:Trace(rect:boxes[peak],rgb:rgb),spread:result.gap,zones:4,contact:true,local:true,
        shot:first..<t.count,path:path,movementIndex:move,lightCheck:"pulpejo")
  }
}
extension Measurement {
  var clockStart: Double { if pulp != nil, let j=movementIndex {return t[j]};return release }
  var clockDuration: Double {end-clockStart}
  func exportPulp(_ detail:PulpTrace) -> String {
    guard let span=shot,let path,let move=movementIndex else {return ""}
    var rows=["version,metodo,t_s,evento,retirada_s,despeje_s,pico_s,fin_s,desde_retirada_s,t90_visible_s,rojo,verde,azul,log_GR_x100,recuperacion_pct,roi_x,roi_y,roi_ancho,roi_alto,control_x,control_y,control_ancho,control_alto,control_log_GR_x100,fraccion_rojo_252,zonas,dispersion_s,referencia,avisos,q1_pct,q2_pct,q3_pct,q4_pct,desacuerdo_max_rms,metodo_color,ganancia_referencia"]
    func v(_ x:Double)->String{String(format:"%.6f",x)}
    func rect(_ a:CGRect)->[String]{[a.minX,a.minY,a.width,a.height].map(v)}
    let extra=RecoveryQuality.fields(quality,clock:clockStart)+MotorReview.fields(motorReview,quality:quality)+ColorRisk.fields(colorEstimate)
      + PointSupport.fields(pointSupport,point:quality?.reportPoint==true)
    rows[0]+=","+(RecoveryQuality.csvNames+MotorReview.csvNames+ColorRisk.csvNames+PointSupport.csvNames).joined(separator:",")
    let landmarks=[clockStart,t[span.lowerBound],release,end,clockDuration,seconds].map(v)
    for i in t.indices {
      var e=[String]()
      if i==move {e.append("retirada")}
      if i==span.lowerBound {e.append("despeje")}
      if i==c.start {e.append("pico")}
      if i==c.end {e.append("T90")}
      if let start=quality?.stableFrom, abs(t[i]-clockStart-start)<1e-7 {e.append("meseta")}
      var row=["2.1.16","pulpejo",v(t[i]),e.joined(separator:"|")]+landmarks
      if span.contains(i) {
        let k=i-span.lowerBound, rgb=area.rgb[i]
        row += [v(rgb.r),v(rgb.g),v(rgb.b),v(detail.legacy[k]),i>=c.start ? v(percent(i)):""]
        row += rect(path.boxes[k])+rect(detail.control[k])
        row += [v(detail.color[k]),v(detail.clipped[k])]
      } else {row+=Array(repeating:"",count:15)}
      row += [String(zones),v(spread),reference,detail.flags]
      if span.contains(i),i>=c.start {
        row+=detail.quadrants.map{v(100*(1-$0[i-span.lowerBound]))}
      } else {row+=Array(repeating:"",count:4)}
      row += [v(detail.worst),detail.chromatic ? "cociente_local":"proyeccion_rgb"]
      if span.contains(i) {
        row.append(v(detail.gains?[i-span.lowerBound] ?? 1))
      } else {row.append("")}
      rows.append((row+extra).joined(separator:","))
    }
    return rows.joined(separator:"\n")+"\n"
  }
}

extension Measurement {
  var pulpWindow: PulpWindow {
    guard pulp != nil, let quality, let last = t.last else { return .ordinary }
    let conflict = colorEstimate?.light == true || motorReview?.lightConflict == true ||
      motorReview?.follow.state == .variable || motorReview?.localStatus == .conflict
    return quality.window(elapsed: last - clockStart, conflict: conflict)
  }
}
