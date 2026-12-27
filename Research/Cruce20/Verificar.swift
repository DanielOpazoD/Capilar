import Foundation

@main struct Verification {
  static func main() throws {
    guard let model=SourceRisk.crossingModel else {throw Problem("Falta el selector local.")}
    for path in CommandLine.arguments.dropFirst() {
      try autoreleasepool {
        let url=URL(fileURLWithPath:path)
        let reading=try PhoneReading.analyze(url).forPresentation()
        let m=reading.measurement
        let old=SourceRisk.bundled?.review(m)?.accepted == true
        let added = !old && model.crossingSupported(m)
        precondition((m.halfSecondCandidate == true) == (old || added || LocalConsensus.accepts(m)))
        let row:[String:Any]=["id":url.deletingPathExtension().lastPathComponent,
            "t":reading.quality.crossing.value,"old":old,"extra":added,
            "supported":m.crossingEvidence?.supported == true,
            "onset":m.clockStart,"point":reading.seconds != nil]
        print(String(decoding:try JSONSerialization.data(withJSONObject:row),as:UTF8.self))
      }
    }
  }
}
