import AVFoundation
import Foundation

// Auditoría de la estimación de tamaño. Los tiempos de referencia no entran en el lector.
@main struct Pistas {
  static func main() throws {
    print("grupo,id,fps,estimacion_archivo,estimacion_pista,umbral,desfase,paso_minimo")
    for path in CommandLine.arguments.dropFirst() {
      try autoreleasepool {
        let url = URL(fileURLWithPath:path)
        let asset = AVURLAsset(url:url)
        guard let track = asset.tracks(withMediaType:.video).first else { throw CocoaError(.fileReadCorruptFile) }
        let size = track.naturalSize
        let pixelScale = min(1,320/max(size.width,size.height))
        let limit = Int(42_000_000 / (size.width * size.height * pixelScale * pixelScale))
        let fps = Double(track.nominalFrameRate)
        let estimated = Int((asset.duration.seconds * fps).rounded())
        let video = Int((track.timeRange.duration.seconds * fps).rounded())
        print("\(url.deletingLastPathComponent().lastPathComponent),\(url.deletingPathExtension().lastPathComponent),\(fps),\(estimated),\(video),\(limit),\(track.timeRange.start.seconds),\(track.minFrameDuration.seconds)")
      }
    }
  }
}
