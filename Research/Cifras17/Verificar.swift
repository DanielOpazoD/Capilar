import Foundation

@main struct Verificar {
  static func main() throws {
    let decoder=JSONDecoder()
    let model=try decoder.decode(PointSupport.self,from:Data(contentsOf:
                URL(fileURLWithPath:CommandLine.arguments[1])))
    while let line=readLine() {
      let r=try decoder.decode(PointSupport.Input.self,from:Data(line.utf8))
      print(String(decoding:try JSONEncoder().encode(model.assess(r)),as:UTF8.self))
    }
  }
}
