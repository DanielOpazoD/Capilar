import Foundation
@main struct Probe {
 static func main() throws {
  let engine=try Decision.engine()
  for file in CommandLine.arguments.dropFirst() {
    try autoreleasepool {
      let url=URL(fileURLWithPath:file)
      let m=try Decision.run(Reader.read(url),url:url,engine:engine,level:.pulp)
      guard let span=m.shot,let z=m.pulp?.quadrants else {throw Problem("Falta el tramo de retorno.")}
      let p=m.c.start-span.lowerBound,end=m.c.end-span.lowerBound
      let t=Array(m.t[span])
      var longest=0.0
      for (a,b,c,d) in [(0,2,1,3),(0,1,2,3)] {
        var start=p,direction=0
        for i in p...end {
          let left=min(z[a][i],z[b][i])-max(z[c][i],z[d][i])
          let right=min(z[c][i],z[d][i])-max(z[a][i],z[b][i])
          let sign=left>0.08 ? 1 : (right>0.08 ? -1 : 0)
          if sign != direction {start=i;direction=sign}
          if sign != 0 {longest=max(longest,t[i]-t[start])}
        }
      }
      let result:[String:Any]=["id":url.deletingPathExtension().lastPathComponent,"seconds":m.clockDuration,"racha":longest]
      print(String(decoding:try JSONSerialization.data(withJSONObject:result,options:[.sortedKeys]),as:UTF8.self))
    }
  }
 }
}
