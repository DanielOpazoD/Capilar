import Foundation
@main struct Bench {
 static func main() throws {
  let engine=try Decision.engine()
  for arg in CommandLine.arguments.dropFirst() {
    try autoreleasepool {
      let u=URL(fileURLWithPath:arg)
      var r:[String:Any]=["id":u.deletingPathExtension().lastPathComponent]
      do {
        let clip=try Reader.read(u, preparingPulp: true)
        let z=try Decision.run(clip,url:u,engine:engine,level:.pulp)
        let span=z.shot!,detail=z.pulp!,path=z.path!
        r["seconds"]=z.clockDuration;r["onset"]=z.clockStart;r["peak"]=z.release;r["first"]=z.t[span.lowerBound];r["end"]=z.end
        r["x"]=z.area.rect.midX;r["y"]=z.area.rect.midY;r["zones"]=z.zones;r["flags"]=detail.flags;r["fold"]=detail.crease
        r["coords"]=span.map{ i in
          let b=path.boxes[i-span.lowerBound]
          return [z.t[i],b.midX,b.midY,b.width,b.height]
        }
        if let s=ProcessInfo.processInfo.environment["EXPORT"] {
          try z.export14().write(toFile:s,atomically:true,encoding:.utf8)
        }
      }catch {r["reason"]=error.localizedDescription}
      print(String(decoding:try JSONSerialization.data(withJSONObject:r,options:[.sortedKeys]),as:UTF8.self))
    }
  }
 }
}
