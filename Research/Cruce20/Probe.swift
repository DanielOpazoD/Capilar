import Foundation

@main struct Probe {
  static func main() throws {
    for path in CommandLine.arguments.dropFirst() {
      try autoreleasepool {
        let url=URL(fileURLWithPath:path)
        var row:[String:Any]=["id":url.deletingPathExtension().lastPathComponent]
        do {
          let reading=try PhoneReading.analyze(url).forPresentation()
          let m=reading.measurement,q=reading.quality
          row["t"]=q.crossing.value
          row["shown"]=PhoneReading.format(q.crossing.value)
          row["onset"]=m.clockStart
          row["point"]=reading.seconds != nil
          row["old"]=SourceRisk.bundled?.review(m)?.accepted == true
          #if LOCAL21
          row["swift21"]=m.localConsensus
          row["panel21"]=m.halfSecondCandidate == true
          #endif
          row["limits"]=q.limitations.map(\.rawValue)
          row["state"]=q.state.rawValue
          row["light"]=m.colorEstimate?.light
          row["follow"]=m.motorReview?.follow.state.rawValue
          row["spatial"]=m.motorReview?.spatial?.state.rawValue
          row["longEnough"]=(m.motorReview?.followUp ?? 0)>=(m.motorReview?.needed ?? .infinity)
          row["x"]=ColorRisk.features(m)
          if let p=m.pulp,let span=m.shot {
            let index=m.c.start-span.lowerBound
            row["z"]=p.quadrants.map{Array($0.dropFirst(index))}
            row["rgb"]=p.sectorRGB.map{a in a.dropFirst(index).map{[$0.r,$0.g,$0.b]}}
            row["times"]=m.t[m.c.start...].map{$0-m.clockStart}
          }
        } catch let e as Problem {row["reason"]=e.message}
        print(String(decoding:try JSONSerialization.data(withJSONObject:row,options:[.sortedKeys]),as:UTF8.self))
      }
    }
  }
}
