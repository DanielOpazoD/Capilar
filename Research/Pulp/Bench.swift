import Foundation
@main struct Bench {
 static func main() throws {
  let engine=try Decision.engine()
  let legacy = ProcessInfo.processInfo.environment["CAPILAR_REFERENCE_215"] == "1"
  for arg in CommandLine.arguments.dropFirst() {
    try autoreleasepool {
      let u=URL(fileURLWithPath:arg)
      var r:[String:Any]=["id":u.deletingPathExtension().lastPathComponent]
      do {
        let clip=try Reader.read(u, preparingPulp: true)
        let z = legacy ? try Pulp.run(clip,url:u,legacy:true) : try Decision.run(clip,url:u,engine:engine,level:.pulp)
        let span=z.shot!,detail=z.pulp!,path=z.path!
        r["seconds"]=z.clockDuration;r["onset"]=z.clockStart;r["peak"]=z.release;r["first"]=z.t[span.lowerBound];r["end"]=z.end
        r["x"]=z.area.rect.midX;r["y"]=z.area.rect.midY;r["zones"]=z.zones;r["flags"]=detail.flags;r["fold"]=detail.crease
        r["coords"]=span.map{ i in
          let b=path.boxes[i-span.lowerBound]
          return [z.t[i],b.midX,b.midY,b.width,b.height]
        }
        if ProcessInfo.processInfo.environment["CAPILAR_COLOR"]=="1",
           let x=ColorRisk.features(z) {r["colorFeatures"]=x}
        if let q=z.quality {
          if ProcessInfo.processInfo.environment["CAPILAR_AUDIT"]=="1" {
            if ProcessInfo.processInfo.environment["CAPILAR_COLOR"]=="1",let v=z.colorEstimate {
              r["learnedLo"]=v.lo;r["learnedHi"]=v.hi
              r["learnedLight"]=v.light;r["learnedScore"]=v.score
            }
            if let support=z.pointSupport {
              r["pointSupport"]=support.reason;r["pointScore"]=support.score
            }
            r["glareVotes"]=q.glareVotes
            r["limits"]=q.limitations.map(\.rawValue)
            if let v=q.identity {
              r["neighbors"]=v.neighbors;r["linked"]=v.linked;r["covered"]=v.covered
              r["distance"]=v.displacement;r["checked"]=v.allChecked
              r["neighborDelta"]=v.neighborChange;r["locked"]=v.reliable
            }
          }
          r["state"]=q.state.rawValue;r["point"]=q.reportPoint;r["plateau"]=q.stableFrom
          r["lo"]=q.crossing.lower;r["hi"]=q.crossing.upper
          r["rawLo"]=q.crossing.rawLower;r["rawHi"]=q.crossing.rawUpper
          r["shift"]=q.sensitivity;r["drift"]=q.slope;r["offset"]=q.offset;r["cuts"]=q.cuts
          r["rescued"]=q.rescued;r["reps"]=q.replicates;r["fitReps"]=q.fitReplicates
          r["rest"]=q.restDifference;r["power"]=q.power
          if let f=q.fitted {
            r["fit"]=f.value;r["fitLo"]=f.lower;r["fitHi"]=f.upper
            r["fitRawLo"]=f.rawLower;r["fitRawHi"]=f.rawUpper
          }
          r["worst"]=detail.worst;r["gap"]=z.spread
          r["crossings"]=q.observed.map{[$0.value,$0.rawLower,$0.rawUpper,$0.lower,$0.upper]}
        }
        if let d=z.motorReview {
          r["context"]=d.context.rawValue;r["engine"]=d.engine.rawValue;r["comparison"]=d.value
          r["following"]=d.followUp;r["needed"]=d.needed;r["controlRange"]=d.controlRange
          r["disagreement"]=d.disagreement
          if ProcessInfo.processInfo.environment["CAPILAR_AUDIT"]=="1" {
            if ProcessInfo.processInfo.environment["CAPILAR_PAUSAS"]=="1" {
              r["pauseProbe"]=PauseProbe.inspect(z)
            }
            if d.lightConflict {r["lightConflict"]=true}
            if let v=d.curve {
              r["curveStatus"]=v.status.rawValue;r["curveFamily"]=v.family
              r["curveTime"]=v.seconds;r["curveRMS"]=v.rms;r["curveTail"]=v.late
              r["curveSimple"]=v.simple;r["curveModels"]=v.competitive
            }
            if let u=d.refresh {
              r["refresh90"]=u.value;r["refreshZones"]=u.zones
              r["refreshLongest"]=u.longest;r["refreshRuns"]=u.runs
            }
            if let e=d.endpoint {
              r["localGreen"]=e.green;r["localLuma"]=e.luma;r["early90"]=e.early
              r["localHold"]=e.pause;r["localPairs"]=e.pairError;r["localZones"]=e.zoneError
              r["localSpace"]=e.spaceCost;r["localTime"]=e.timeCost;r["localTolerance"]=e.tolerance
              r["freshLeft"]=e.before;r["freshRight"]=e.after
              r["localStatus"]=d.localStatus?.rawValue
              r["localSupport"]=e.supported;r["localConflict"]=e.conflict
            }
            r["hiddenFraction"]=d.hiddenFraction
            if let h=d.temporal {
              r["heldRun"]=h.run;r["resampling"]=h.sampling;r["zoneError"]=h.sectors
              r["greenError"]=h.green;r["timeCost"]=h.total;r["allowance"]=h.tolerance
            }
            r["heldSeconds"]=d.spatial?.heldSeconds
            r["spatial"]=d.spatial?.state.rawValue
            r["repeated"]=d.spatial?.repeated;r["longest"]=d.spatial?.longest
            r["sparse"]=d.spatial?.sparse;r["follow"]=d.follow.state.rawValue
            r["growth"]=d.follow.delta;r["votes"]=d.follow.votes
            r["optical"]=d.follow.opticalRange
          }
          if let a=d.anchor {
            r["anchor"]=a.value;r["anchorLo"]=a.lower;r["anchorHi"]=a.upper
            r["anchorSamples"]=a.samples
          }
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
