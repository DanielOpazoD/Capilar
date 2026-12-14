import Foundation
import Vision
import ImageIO
@main struct Pose {
  static func main() throws {
    let dir=URL(fileURLWithPath:"build/inputs")
    let keys:[(VNHumanHandPoseObservation.JointName,VNHumanHandPoseObservation.JointName)] = [(.indexTip,.indexDIP),(.middleTip,.middleDIP),(.ringTip,.ringDIP),(.littleTip,.littleDIP)]
    for f in try FileManager.default.contentsOfDirectory(at:dir,includingPropertiesForKeys:nil).sorted(by:{$0.path<$1.path}) where f.pathExtension=="png" {
      try autoreleasepool {
        let r=VNDetectHumanHandPoseRequest()
        r.maximumHandCount=1
        try VNImageRequestHandler(url:f,options:[:]).perform([r])
        if let p=try r.results?.first?.recognizedPoints(.all) {
          for (j,(a,b)) in keys.enumerated(){
            if let tip=p[a],let dip=p[b],min(tip.confidence,dip.confidence)>0.6 {
              print(f.lastPathComponent,j+2,tip.x,1-tip.y,dip.x,1-dip.y,min(tip.confidence,dip.confidence))
            }
          }
        }
      }
    }
  }
}
