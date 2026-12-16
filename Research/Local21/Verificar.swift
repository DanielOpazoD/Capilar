import Foundation

@main struct Verify {
  static func main() throws {
    for path in CommandLine.arguments.dropFirst() {
      try autoreleasepool {
        let url=URL(fileURLWithPath:path)
        let reading=try PhoneReading.analyze(url).forPresentation()
        let m=reading.measurement
        let old = SourceRisk.bundled?.review(m)?.accepted == true ||
                  SourceRisk.crossingModel?.crossingSupported(m) == true
        let extra = !old && LocalConsensus.accepts(m)
        precondition(m.localConsensus == extra)
        precondition((m.halfSecondCandidate == true) == (old || extra))
        let row:[String:Any]=["id":url.deletingPathExtension().lastPathComponent,
            "t":reading.quality.crossing.value,"old":old,"extra":extra,
            "onset":m.clockStart,"point":reading.seconds != nil]
        print(String(decoding:try JSONSerialization.data(withJSONObject:row),as:UTF8.self))
      }
    }
  }
}
