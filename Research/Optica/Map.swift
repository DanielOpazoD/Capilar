import Foundation
@main struct MapAudit {
 static func main() throws {
  for arg in CommandLine.arguments.dropFirst() {
    let u=URL(fileURLWithPath:arg),clip=try Reader.read(u)
    let ts=ProcessInfo.processInfo.environment["INSTANTS"]?.split(separator:",").compactMap{Double($0)}
    var rows=[[String:Any]]()
    if let map=try PadMap.scan(u,clip:clip,instants:ts) {
      for f in map.photos {
        for z in f.regions {
          rows.append(["learned":z.learned,"t":f.time,"digit":z.digit,"x":z.center.x,"y":z.center.y,"d":z.scale,"seed":[z.seed.x,z.seed.y],"contour":z.polygon.map{[$0.x,$0.y]}])
        }
      }
    }
    let result:[String:Any]=["id":u.deletingPathExtension().lastPathComponent,"regions":rows]
    print(String(decoding:try JSONSerialization.data(withJSONObject:result,options:[.sortedKeys]),as:UTF8.self))
  }
 }
}
