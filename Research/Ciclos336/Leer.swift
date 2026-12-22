import Foundation
@main
struct Leer {
    struct Row: Codable {
        var key:String
        var result:String
        var estimate:Double?
        var lo:Double?
        var hi:Double?
        var detail:String
        var screen:String?
        var elapsed:Double
    }
    static func main() throws {
        for path in CommandLine.arguments.dropFirst() {
            try autoreleasepool {
                let url = URL(fileURLWithPath:path)
                let begin = Date()
                var row = Row(key:url.deletingPathExtension().lastPathComponent, result:"rechazo", detail:"", elapsed:0)
                do {
                    let s = try PhoneReading.analyze(url).forPresentation()
                    row.result = s.seconds == nil ? "intervalo" : "cifra"
                    row.estimate = s.seconds
                    row.screen = s.measurement.pulpWindow.title ?? row.result
                    row.lo = s.quality.crossing.lower
                    row.hi = s.quality.crossing.upper
                    row.detail = s.status
                } catch {
                    row.detail = error.localizedDescription
                }
                row.elapsed = Date().timeIntervalSince(begin)
                FileHandle.standardOutput.write(try JSONEncoder().encode(row))
                FileHandle.standardOutput.write(Data([10]))
            }
        }
    }
}
