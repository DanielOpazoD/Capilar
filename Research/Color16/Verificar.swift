import Foundation

@main struct Verify {
  struct Row: Decodable {
    let colorFeatures:[Double]?
    let seconds,lo,hi:Double
    let state:String
  }
  static func main() throws {
    let decoder=JSONDecoder()
    let model=try decoder.decode(ColorEnvelope.self,from:Data(contentsOf:
                URL(fileURLWithPath:CommandLine.arguments[1])))
    while let line=readLine() {
      let s=try decoder.decode(Row.self,from:Data(line.utf8))
      let output=s.colorFeatures.flatMap { model.predict($0,crossing:s.seconds,
              lo:s.lo,hi:s.hi,state:s.state) }
      print(String(decoding:try JSONEncoder().encode(output),as:UTF8.self))
    }
  }
}
