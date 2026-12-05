import SwiftUI
import SpriteKit

/// Developer-only PROTOTYPES of new mechanics, kept apart from the approved 63-game catalogue until the owner
/// reviews them (docs/PROTOTYPES.md). They are never in GameCatalog.all, never child-visible, and are listed only
/// when BOTH developer switches are on (launch arguments: -devGames YES -devPrototypes YES).
enum PrototypeGame: String, CaseIterable {
    case dotToDot, fingerMaze, heavyLight

    func makeScene(size: CGSize) -> WonderScene {
        switch self {
        case .dotToDot: return DotToDotScene(size: size)
        case .fingerMaze: return FingerMazeScene(size: size)
        case .heavyLight: return BalanceScene(size: size)
        }
    }
}

enum PrototypeCatalog {
    static var showsPrototypes: Bool { GameCatalog.showsInDevelopment && UserDefaults.standard.bool(forKey: "devPrototypes") }

    static let all: [CatalogEntry] = [
        .init(id: "protoDotToDot", title: "Dot-to-Dot (prototype)", spokenName: "Dot to dot!", world: .learn, kind: .prototype(.dotToDot), hero: "⭐", inDevelopment: true),
        .init(id: "protoHeavyLight", title: "Heavy and Light (prototype)", spokenName: "Heavy and light!", world: .learn, kind: .prototype(.heavyLight), hero: "🪶", inDevelopment: true),
        .init(id: "protoFingerMaze", title: "Finger Maze (prototype)", spokenName: "Finger maze!", world: .fun, kind: .prototype(.fingerMaze), hero: "🐰", inDevelopment: true),
    ]

    static func entries(for world: World) -> [CatalogEntry] {
        guard showsPrototypes else { return [] }
        return all.filter { $0.world == world }
    }
    static func entry(id: String) -> CatalogEntry? {
        guard showsPrototypes else { return nil }
        return all.first { $0.id == id }
    }
}

/// Same contract as PremiumGameHost: rest time / parental pause freezes the scene (and its speech and loops).
struct PrototypeGameHost: View {
    let game: PrototypeGame
    var paused: Bool = false
    @State private var scene: WonderScene?

    var body: some View {
        ZStack {
            Color(red: 0.98, green: 0.95, blue: 0.92)
            if let scene {
                SpriteView(scene: scene, isPaused: paused, preferredFramesPerSecond: 60, options: [.ignoresSiblingOrder])
                    .transition(.opacity)
                    .accessibilityElement()
                    .accessibilityLabel(scene.accessibilitySummary)
                    .accessibilityActions {
                        ForEach(scene.accessibilityActionNames, id: \.self) { name in
                            Button(name) { scene.performAccessibilityAction(name) }
                        }
                    }
            }
        }
        .animation(.easeOut(duration: 0.3), value: scene != nil)
        .onChange(of: paused) { _, now in scene?.isPaused = now }
        .onAppear {
            guard scene == nil else { return }
            let s = game.makeScene(size: CGSize(width: 390, height: 844))
            s.isPaused = paused
            s.scaleMode = .resizeFill
            scene = s
        }
    }
}
