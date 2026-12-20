#if os(iOS)
import SwiftUI
import PhotosUI
import CoreTransferable
import UniformTypeIdentifiers

@main struct CapilarPhone: App {
  init() { PhoneMovie.clearAbandonedCopies() }
  var body: some Scene {
    WindowGroup { PhoneScreen().preferredColorScheme(.light) }
  }
}

private struct ImportedVideo: Transferable {
  let movie: PhoneMovie
  static var transferRepresentation: some TransferRepresentation {
    FileRepresentation(importedContentType: .movie) { item in
      ImportedVideo(movie: try PhoneMovie.copy(item.file, from: .photos))
    }
  }
}

@MainActor private final class AnalysisSession: ObservableObject {
  enum Stage {
    case home
    case waiting
    case result(PhoneMovie, PhoneReading)
    case failure(String)
  }
  @Published var stage = Stage.home
  @Published var progress: Double?
  private var ticket = UUID()
  private var task: Task<Void,Never>?

  func clear() {
    ticket = UUID()
    task?.cancel()
    task = nil
    stage = .home
    progress = nil
  }

  func run(_ acquire: @escaping @Sendable () async throws -> PhoneMovie) {
    clear()
    let key = ticket
    stage = .waiting
    task = Task.detached(priority: .userInitiated) { [weak self] in
      do {
        let movie = try await acquire()
        try Task.checkCancellation()
        await self?.update(0, key)
        let result = try PhoneReading.analyze(movie.url) { [weak self] value in
          Task { @MainActor [weak self] in self?.update(value, key) }
        }
        try Task.checkCancellation()
        let visible = try result.forPresentation()
        await self?.finish(.result(movie, visible), key)
      } catch {
        guard !Task.isCancelled else { return }
        let reason: String
        if error is Problem || error is Withdrawal {
          reason = error.localizedDescription
        } else {
          reason = "No se pudo abrir el video. Comprueba que esté descargado y prueba el original en MOV o MP4."
        }
        await self?.finish(.failure(reason), key)
      }
    }
  }

  private func update(_ value: Double, _ key: UUID) {
    guard ticket == key, case .waiting = stage else { return }
    progress = max(progress ?? 0,value)
  }
  private func finish(_ next: Stage,_ key: UUID) {
    guard ticket == key else { return }
    task = nil
    stage = next
  }
}

private struct PhoneScreen: View {
  @StateObject private var session = AnalysisSession()
  @State private var guide = false
  @State private var showPhotos = false
  @State private var showFiles = false
  @State private var camera = false
  @State private var laboratory = false
  @State private var clip: PhotosPickerItem?
  @State private var captured: PhoneMovie?
  @Environment(\.scenePhase) private var scene

  var body: some View {
    ZStack {
      Palette.mist.ignoresSafeArea()
      switch session.stage {
      case .home:
        ScrollView {
          HomePanel(record: { camera = true }, photos: { showPhotos = true },
                    files: { showFiles = true }, guide: { guide = true },
                    example: { session.run { try PhoneMovie.sample() } }, lab: { laboratory = true })
        }
      case .waiting:
        VStack(spacing: 20) {
          AppMark().frame(width: 60, height:60).clipShape(RoundedRectangle(cornerRadius:16))
          if let p = session.progress {
            Text(p >= 0.96 ? "Siguiendo el pulpejo" : "Leyendo el video").font(.title2.bold())
            if p >= 0.96 { ProgressView() } else { ProgressView(value:p).frame(maxWidth:245) }
          } else {
            Text("Preparando el archivo").font(.title2.bold())
            ProgressView()
          }
          Button("Cancelar") { session.clear() }.buttonStyle(WideAction(light:true))
        }.padding(32)
      case .failure(let reason):
        ScrollView {
          VStack(alignment:.leading,spacing:20) {
            Image(systemName:"viewfinder").font(.largeTitle).foregroundStyle(Palette.sea)
            Text("Sin medición").font(.largeTitle.bold())
            Text(reason).font(.title3).fixedSize(horizontal:false,vertical:true)
            Button("Ver guía de grabación") { guide = true }.buttonStyle(WideAction(light:true))
            Button("Volver al inicio") { session.clear() }.buttonStyle(WideAction())
          }.padding(26)
        }
      case .result(let movie,let reading):
        ScrollView { ReadingPanel(movie:movie,reading:reading) { session.clear() } }
      }
      if scene != .active {
        Palette.ink.ignoresSafeArea().overlay(AppMark().frame(width:64,height:64))
          .accessibilityLabel("Capilar en pausa")
      }
    }.tint(Palette.sea).foregroundStyle(Palette.ink)
      .sheet(isPresented:$guide) { Instructions() }
      .photosPicker(isPresented:$showPhotos,selection:$clip,matching:.videos,
                    preferredItemEncoding:.current)
      .onChange(of:clip) { _, item in
        guard let item else { return }
        clip = nil
        session.run {
          guard let transfer = try await item.loadTransferable(type:ImportedVideo.self) else {
            throw Problem("Fotos no pudo entregar el video original. Prueba desde Archivos.")
          }
          return transfer.movie
        }
      }
      .fileImporter(isPresented:$showFiles,allowedContentTypes:[.movie,.video,.mpeg4Movie,.quickTimeMovie]) { file in
        session.run { try PhoneMovie.copy(file.get(), from:.files) }
      }
      .fullScreenCover(isPresented:$laboratory) {
        RecordingView(research:true) { _ in laboratory = false }
      }
      .fullScreenCover(isPresented:$camera,onDismiss:{
        if let take = captured {
          captured = nil
          session.run { take }
        }
      }) {
        RecordingView { movie in
          captured = movie
          camera = false
        }
      }
      #if DEBUG
      .onAppear {
        guard case .home = session.stage else { return }
        if ProcessInfo.processInfo.arguments.contains("-CapilarDemo") {
          session.run { try PhoneMovie.sample() }
        }
      }
      #endif
  }
}
#endif
