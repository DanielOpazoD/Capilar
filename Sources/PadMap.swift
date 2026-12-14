import Foundation
import AVFoundation
import Vision

// Ayuda visual sobre fotogramas reales. Este módulo no genera medidas,
// no conoce la curva de recuperación y no puede modificar Decision.run.
struct PadMap: Sendable {
  struct Patch: Sendable {
    let digit: Int
    let center: CGPoint
    let polygon: [CGPoint]
    let scale: Double
    let seed: CGPoint
    var learned=false
    var nailLike=false
    func matches(_ other:Patch, aspect:Double)->Bool {
      guard digit==other.digit, abs(scale/other.scale-1)<0.42 else {return false}
      return hypot((center.x-other.center.x)*aspect,center.y-other.center.y)<0.55*scale
    }
  }
  struct Photo: Sendable {
    let time: Double
    let regions: [Patch]
  }
  let photos:[Photo]
  let tolerance:Double
  var reference:Photo? {
    photos.reversed().max{$0.regions.count<$1.regions.count}
  }
  func near(_ time:Double)->Photo? {
    guard let best=photos.min(by:{abs(time-$0.time)<abs(time-$1.time)}),
          abs(time-best.time)<=tolerance else {return nil}
    return best
  }

  // Planos de corte perpendiculares a cada falange distal de Vision.
  // Ajustar ambas paredes al color local, rechazar la banda si no hay
  // dos bordes o si invade una punta contigua. La salida es una zona
  // interior aproximada, no una máscara de perfusión.
  private struct Plane {
    let w,h:Int
    let rgba:[UInt8]
    init?(_ image:CGImage) {
      let width=image.width,height=image.height
      var data=[UInt8](repeating:0,count:width*height*4)
      guard data.withUnsafeMutableBytes({ raw ->Bool in
        guard let ctx=CGContext(data:raw.baseAddress,width:width,height:height,bitsPerComponent:8,
              bytesPerRow:4*width,space:CGColorSpaceCreateDeviceRGB(),
              bitmapInfo:CGImageAlphaInfo.noneSkipLast.rawValue|CGBitmapInfo.byteOrder32Big.rawValue) else {return false}
        ctx.draw(image,in:CGRect(x:0,y:0,width:width,height:height))
        return true
      }) else {return nil}
      w=width;h=height;rgba=data
    }
    func tissue(_ p:CGPoint,_ strict:Bool)->Bool {
      let u=Int(p.x.rounded()),v=Int(p.y.rounded())
      guard u>1,v>1,u<w-2,v<h-2 else {return false}
      let i=4*(v*w+u)
      let r=Int(rgba[i]),g=Int(rgba[i+1]),b=Int(rgba[i+2])
      if strict && 6*(r-g)<=r {return false}
      return r>36 && g>18 && 9*(r-g)>r && 10*(r-b)>r && 5*g>3*b
    }
    // Esta comprobación solo puede suprimir el mapa de revisión.
    // Una sola forma redondeada, incluso con probabilidad alta, es
    // insuficiente para decidir la cara de la mano.
    func nail(_ patch:Patch,scale:Double) throws ->Double {
      let n=NailNetwork.size
      let d=patch.scale*Double(h)
      let side=Int((scale*d).rounded())
      guard side>=12,side<=2*max(w,h) else {return 0}
      let ox=Int((patch.center.x*Double(w)-Double(side)/2).rounded())
      let oy=Int((patch.center.y*Double(h)-Double(side)/2).rounded())
      var rgb=[UInt8](repeating:0,count:side*side*3)
      for y in 0..<side {
        let j=max(0,min(h-1,y+oy))
        for x in 0..<side {
          let i=max(0,min(w-1,x+ox)),a=4*(j*w+i),b=3*(y*side+x)
          rgb[b]=rgba[a];rgb[b+1]=rgba[a+1];rgb[b+2]=rgba[a+2]
        }
      }
      let model=try NailNetwork.shared.get()
      let values=try model.segment(PixelFrame(bytes:rgb,width:side,height:side))
      let r=0.34*Double(n)/scale
      var count=0,positive=0
      for y in 0..<n {
        let v=Double(y)+0.5-Double(n)/2
        if abs(v)>r {continue}
        for x in 0..<n {
          let u=Double(x)+0.5-Double(n)/2
          if v*v+u*u>r*r {continue}
          count+=1
          if values[y*n+x]>0.7 {positive+=1}
        }
      }
      return Double(positive)/Double(max(1,count))
    }
    // Recuperar una punta con paredes poco contrastadas SOLO para revisión.
    // El recorte parte del eje anatómico, sin consultar la curva de color.
    func learned(_ tip:CGPoint,_ joint:CGPoint,_ digit:Int,_ adjacent:[(CGPoint,CGPoint)]) -> Patch? {
      let dx=(joint.x-tip.x)*Double(w),dy=(joint.y-tip.y)*Double(h)
      let length=hypot(dx,dy)
      guard let net=PadNet.shared,length>=16,length<0.48*Double(max(w,h)) else {return nil}
      let d=0.81*length,s=dx/length,c=dy/length
      let center=CGPoint(x:tip.x*Double(w)+0.32*dx,y:tip.y*Double(h)+0.32*dy)
      func at(_ u:Double,_ v:Double)->CGPoint {
        CGPoint(x:center.x+d*(u*c+v*s),y:center.y+d*(-u*s+v*c))
      }
      func unit(_ p:CGPoint)->CGPoint {CGPoint(x:p.x/Double(w),y:p.y/Double(h))}
      guard tissue(center,false),
        let m=try? net.infer(rgba,width:w,height:h,channels:4,center:center,diameter:d,s:s,c:c),
        m.exposed else {return nil}
      let step=2.2/32
      var left=[CGPoint](),right=[CGPoint](),mids=[Double](),widths=[Double](),rows=[Double]()
      for j in 9...21 {
        guard let (a,b)=m.band(j) else {continue}
        let l=(Double(a)-15.5)*step,r=(Double(b)-15.5)*step,v=(Double(j)-15.5)*step
        let mid=(l+r)/2,width=r-l+step
        guard abs(mid)<0.22,width>=0.56,width<1.39,tissue(at(mid,v),false) else {continue}
        // Recortar el contorno por dentro de las paredes. Todas las
        // muestras deben seguir sobre tejido y más cerca del eje elegido.
        let p=at(l+0.10*width,v),q=at(r-0.10*width,v)
        guard tissue(p,false),tissue(q,false) else {continue}
        var collision=false
        for (a,b) in adjacent {
          let u=0.32+v*0.81
          let axis=CGPoint(x:Double(w)*(a.x+u*(b.x-a.x)),y:Double(h)*(a.y+u*(b.y-a.y)))
          let own=at(0,v)
          if [p,q].contains(where:{hypot($0.x-axis.x,$0.y-axis.y)<hypot($0.x-own.x,$0.y-own.y)}) {
            collision=true
          }
        }
        if collision {continue}
        left.append(unit(p));right.append(unit(q));mids.append(mid);widths.append(width);rows.append(v)
      }
      guard rows.count>=8,let first=rows.first,let last=rows.last,last-first>=0.47,
        zip(rows,rows.dropFirst()).allSatisfy({$1-$0<2.1*step}),
        first < -0.10,last>0.15 else {return nil}
      return Patch(digit:digit,center:unit(at(med(mids),(first+last)/2)),polygon:left+right.reversed(),
                   scale:med(widths)*d/Double(h),seed:tip,learned:true)
    }
    func refine(_ tip:CGPoint,_ joint:CGPoint,_ digit:Int,_ others:[(CGPoint,CGPoint)],strict:Bool=false)->Patch? {
      func skin(_ p:CGPoint)->Bool {tissue(p,strict)}
      let dx=(joint.x-tip.x)*Double(w),dy=(joint.y-tip.y)*Double(h)
      let length=hypot(dx,dy)
      guard length>12,length<0.48*Double(max(w,h)) else {return nil}
      func at(_ u:Double,_ v:Double)->CGPoint {
        CGPoint(x:tip.x*Double(w)+dy*u+dx*v,y:tip.y*Double(h)-dx*u+dy*v)
      }
      func unit(_ p:CGPoint)->CGPoint {
        CGPoint(x:p.x/Double(w),y:p.y/Double(h))
      }
      // Si se tocan dos dedos, el corte de color no tiene dos bordes.
      // Buscar un surco más oscuro entre los dos ejes, respaldado por
      // piel a ambos lados. Nunca completar el lado que falta por simetría.
      func valley(_ sign:Double,_ y:Double,_ start:Double)->Double? {
        var nearest=Double.infinity
        for (a,b) in others {
          let x0=(a.x-tip.x)*Double(w),y0=(a.y-tip.y)*Double(h)
          let qx=(b.x-a.x)*Double(w),qy=(b.y-a.y)*Double(h)
          let den=dx*qx+dy*qy
          if den<0.5*length*hypot(qx,qy) {continue}
          let u=(y*length*length-x0*dx-y0*dy)/den
          if u < -0.40 || u>1.2 {continue}
          let side=((x0+qx*u)*dy-(y0+qy*u)*dx)/(length*length)
          if sign*(side-start)>0.39 {nearest=min(nearest,sign*(side-start))}
        }
        guard nearest<1.18 else {return nil}
        func light(_ x:Double)->Double? {
          let p=at(x,y)
          let i=Int(p.x.rounded()),j=Int(p.y.rounded())
          guard i>0,j>0,i<w-1,j<h-1 else {return nil}
          let k=4*(j*w+i)
          return Double(Int(rgba[k])+2*Int(rgba[k+1])+Int(rgba[k+2]))/4
        }
        var best:Double?,contrast=0.09
        for j in 6...14 {
          let v=Double(j)*0.05*nearest
          if v<0.18 || v>0.61 {continue}
          let x=start+v*sign,d=max(0.095,0.18*nearest)
          guard skin(at(x-d,y)),skin(at(x+d,y)),let a=light(x-d),let b=light(x+d),
                let center=light(x) else {continue}
          let score=(min(a,b)-center)/max(30,min(a,b))
          if score>contrast {best=x;contrast=score}
        }
        return best
      }
      func section(_ y:Double,_ x:Double)->(Double,Double)? {
        guard skin(at(x,y)) else {return nil}
        func edge(_ sign:Double)->Double? {
          let seam=valley(sign,y,x)
          var missing=0
          for i in 1...34 {
            if let seam,Double(i)*0.025>abs(seam-x) {return seam}
            let p=at(x+Double(i)*0.025*sign,y)
            if p.x<1 || p.y<1 || p.x>Double(w-2) || p.y>Double(h-2) {return nil}
            missing=skin(p) ? 0:missing+1
            if missing>=2 {return x+Double(i-1)*0.025*sign}
          }
          return nil
        }
        guard let l=edge(-1),let r=edge(1),r-l>0.24,r-l<1.22 else {return nil}
        return (l,r)
      }
      let samples=(0...6).compactMap{section(0.04+Double($0)*0.055,0)}
      guard samples.count>=4 else {return nil}
      let mid=med(samples.map{($0.0+$0.1)/2}),d=med(samples.map{$0.1-$0.0})
      guard abs(mid)<0.42*d,d*length>=10 else {return nil}
      var tipEdges=[Double]()
      for u in [-0.14,0,0.14] {
        var gap=0
        for j in -5...30 {
          let y=0.10-Double(j)*0.025
          gap=skin(at(mid+u*d,y)) ? 0:gap+1
          if gap==2 {tipEdges.append(y+0.025);break}
        }
      }
      guard tipEdges.count>=2 else {return nil}
      let top=med(tipEdges),center=top+0.56*d
      guard center > -0.24,center<0.57,skin(at(mid,center)) else {return nil}
      var left=[CGPoint](),right=[CGPoint]()
      for j in 0...8 {
        let y=top+d*(0.11+0.097*Double(j))
        guard let (l,r)=section(y,mid),abs((l+r)/2-mid)<0.23*d,
              r-l>=0.48*d,r-l<=1.32*d else {continue}
        left.append(unit(at(l+0.12*d,y)));right.append(unit(at(r-0.12*d,y)))
      }
      guard left.count>=6 else {return nil}
      return Patch(digit:digit,center:unit(at(mid,center)),polygon:left+right.reversed(),
                   scale:d*length/Double(h),seed:tip)
    }
  }

  static func extract(_ image:CGImage) throws->[Patch] {
    let req=VNDetectHumanHandPoseRequest()
    req.maximumHandCount=4
    try VNImageRequestHandler(cgImage:image,options:[:]).perform([req])
    guard let hands=req.results,!hands.isEmpty,let plane=Plane(image) else {return []}
    typealias Key=VNHumanHandPoseObservation.JointName
    let joints:[(Key,Key)]=[(.indexTip,.indexDIP),(.middleTip,.middleDIP),(.ringTip,.ringDIP),(.littleTip,.littleDIP)]
    var regions=[Patch](),additional=[Patch]()
    var missing=[(Int,CGPoint,CGPoint,[(CGPoint,CGPoint)])]()
    for hand in hands {
      let points=try hand.recognizedPoints(.all)
      for (index,pair) in joints.enumerated() {
        guard let a=points[pair.0],let b=points[pair.1],
          min(a.confidence,b.confidence)>0.55 else {continue}
        func norm(_ v:VNRecognizedPoint)->CGPoint {CGPoint(x:v.x,y:1-v.y)}
        var adjacent=[(CGPoint,CGPoint)]()
        for (j,keys) in joints.enumerated() where abs(j-index)==1 {
          if let c=points[keys.0],let d=points[keys.1],min(c.confidence,d.confidence)>0.55 {
            adjacent.append((norm(c),norm(d)))
          }
        }
        // Conservar los bordes nítidos. Consultar los ejes vecinos
        // solo para recuperar una silueta que quedó incompleta.
        let plain=plane.refine(norm(a),norm(b),index+2,[])
        // Un fondo marfil puede tocar la piel en una franja continua.
        // Repetir con mayor contraste solo si la primera banda se perdió.
        let split=plain ?? plane.refine(norm(a),norm(b),index+2,adjacent)
        if let patch=split ?? plane.refine(norm(a),norm(b),index+2,adjacent,strict:true) {
          regions.append(patch)
        } else {
          missing.append((index,norm(a),norm(b),adjacent))
        }
      }
    }
    let aspect=Double(image.width)/Double(image.height)
    // La localización del extremo puede variar con la orientación del cuadro.
    // Repetir Vision con media vuelta y exigir el mismo dedo y eje. Probar
    // el centro de ambas propuestas para reducir el sesgo de la semilla.
    if !missing.isEmpty {
      let flipped=VNDetectHumanHandPoseRequest()
      flipped.maximumHandCount=4
      try VNImageRequestHandler(cgImage:image,orientation:.down,options:[:]).perform([flipped])
      func delta(_ a:CGPoint,_ b:CGPoint)->Double {hypot((a.x-b.x)*aspect,a.y-b.y)}
      func mean(_ a:CGPoint,_ b:CGPoint)->CGPoint {CGPoint(x:(a.x+b.x)/2,y:(a.y+b.y)/2)}
      for (digit,a,b,near) in missing {
        let length=delta(a,b)
        var matches=[(CGPoint,CGPoint)]()
        for hand in flipped.results ?? [] {
          let pts=try hand.recognizedPoints(.all)
          let pair=joints[digit]
          guard let p=pts[pair.0],let q=pts[pair.1], min(p.confidence,q.confidence)>0.55 else {continue}
          let tip=CGPoint(x:1-p.x,y:p.y),dip=CGPoint(x:1-q.x,y:q.y)
          guard max(delta(tip,a),delta(dip,b))<length*0.85,
            abs(delta(tip,dip)/length-1)<0.28 else {continue}
          matches.append((tip,dip))
        }
        guard matches.count==1 else {continue}
        let top=mean(a,matches[0].0),bottom=mean(b,matches[0].1)
        let corrected=near.map{(CGPoint(x:$0.0.x+top.x-a.x,y:$0.0.y+top.y-a.y),
                                     CGPoint(x:$0.1.x+bottom.x-b.x,y:$0.1.y+bottom.y-b.y))}
        if let patch=plane.learned(top,bottom,digit+2,corrected)
            ?? plane.refine(top,bottom,digit+2,corrected)
            ?? plane.refine(top,bottom,digit+2,corrected,strict:true) {
          additional.append(patch)
        }
      }
    }
    // Una sugerencia adicional nunca desplaza un contorno anterior.
    for patch in additional {
      if !regions.contains(where:{hypot(($0.center.x-patch.center.x)*aspect,$0.center.y-patch.center.y)<0.9*max($0.scale,patch.scale)}) {
        regions.append(patch)
      }
    }
    var kept=regions.filter{a in
      regions.filter{b in hypot((a.center.x-b.center.x)*aspect,a.center.y-b.center.y)<0.9*max(a.scale,b.scale)}.count==1
    }
    if kept.count>=2 {
      for j in kept.indices {
        guard try plane.nail(kept[j],scale:4)>0.50 else {continue}
        kept[j].nailLike=try plane.nail(kept[j],scale:2.2)>0.70
      }
    }
    return kept
  }
  static func scan(_ url:URL,clip:Clip,instants:[Double]?=nil) throws->PadMap? {
    guard let end=clip.time.last,end>0,end<=40 else {return nil}
    let generator=AVAssetImageGenerator(asset:AVURLAsset(url:url))
    generator.appliesPreferredTrackTransform=true
    generator.maximumSize=CGSize(width:960,height:960)
    let tolerance=CMTime(seconds:clip.step*0.51,preferredTimescale:60000)
    generator.requestedTimeToleranceBefore=tolerance
    generator.requestedTimeToleranceAfter=tolerance
    var raw=[Photo]()
    let count=min(24,max(5,Int(ceil(end*2))))
    let times=instants ?? (0..<count).map{(Double($0)+0.5)*end/Double(count)}
    for t in times {
      try Task.checkCancellation()
      try autoreleasepool {
        let time=CMTime(seconds:clip.offset+t,preferredTimescale:60000)
        var actual=CMTime.invalid
        guard let cg=try? generator.copyCGImage(at:time,actualTime:&actual),actual.isNumeric else {return}
        let regions=try extract(cg)
        raw.append(Photo(time:actual.seconds-clip.offset,regions:regions))
      }
    }
    // Solo regiones repetidas. Nunca interpolar un contorno sobre una oclusión.
    var visible=[Photo]()
    for i in raw.indices {
      let a=raw[i]
      var regions=[Patch]()
      let distance=max(1.8,2*end/Double(count))
      for patch in a.regions {
        for j in [i-1,i+1] where raw.indices.contains(j) {
          if abs(a.time-raw[j].time)>=distance {continue}
          let linked=raw[j].regions.filter{patch.matches($0,aspect:clip.aspect)}
          if linked.count==1 {regions.append(patch);break}
        }
      }
      if !regions.isEmpty {visible.append(Photo(time:a.time,regions:regions))}
    }
    // Dos puntas vecinas con apariencia de uña en dos escalas y
    // dos capturas sucesivas indican posible vista dorsal. Abstenerse
    // de proponer el mapa, sin reinterpretar la medida de tiempo.
    for (a,b) in zip(visible,visible.dropFirst()) where b.time-a.time<max(1.8,2*end/Double(count)) {
      let persistent=a.regions.filter{r in r.nailLike &&
        b.regions.contains(where:{$0.nailLike && r.matches($0,aspect:clip.aspect)})}
      for r in persistent where persistent.contains(where:{
        abs(r.digit-$0.digit)==1 &&
        hypot((r.center.x-$0.center.x)*clip.aspect,r.center.y-$0.center.y)<2.4*max(r.scale,$0.scale)
      }) {return nil}
    }
    // Una única punta aislada en una imagen parcial no permite
    // revisar la relación entre varios dedos de forma fiable.
    guard visible.filter({$0.regions.count>=2}).count>=2 else {return nil}
    return PadMap(photos:visible,tolerance:clip.step*0.48)
  }
}
