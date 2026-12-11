import SwiftUI

extension Notification.Name {
    /// Posted by the homepage "Grown-ups" cloud after its 3-second hold.
    static let wonderOpenParentGate = Notification.Name("WonderverseOpenParentGate")
}

/// Navigation for the Wonderverse: Home → LEARN or FUN library → a game → back to that same library.
/// Only ever touched from the main thread (UI and SpriteKit callbacks).
final class AppNav: ObservableObject {
    static let shared = AppNav()

    enum Screen: Equatable {
        case home
        case library(World)
        case game(String)          // CatalogEntry.id
    }

    @Published private(set) var screen: Screen = .home
    /// Which world the child came from (used when a game exits).
    private(set) var lastWorld: World = .learn

    init() {
        switch LaunchOptions.startScreen ?? "" {
        case "learn": screen = .library(.learn); lastWorld = .learn
        case "fun": screen = .library(.fun); lastWorld = .fun
        case let s where s.hasPrefix("game:"):
            let id = String(s.dropFirst(5))
            if let e = GameCatalog.routable(id: id) { screen = .game(id); lastWorld = e.world }   // never a game outside the release
        default: break
        }
    }

    func open(_ world: World) {
        lastWorld = world
        withAnimation(.easeInOut(duration: 0.45)) { screen = .library(world) }
    }

    func play(_ entry: CatalogEntry) {
        guard entry.isUnlocked else { return }        // no plan, no play (the root also shows a locked screen)
        guard GameCatalog.routable(id: entry.id) != nil else { return }   // only release games (DEBUG switch aside)
        lastWorld = entry.world
        withAnimation(.easeInOut(duration: 0.4)) { screen = .game(entry.id) }
    }

    /// Exiting a game always lands in that game's own library, never the other world.
    func exitGame() {
        if case .game(let id) = screen, let e = GameCatalog.entry(id: id) { lastWorld = e.world }
        withAnimation(.easeInOut(duration: 0.4)) { screen = .library(lastWorld) }
    }

    func home() {
        withAnimation(.easeInOut(duration: 0.45)) { screen = .home }
    }
}

/// Root of the new experience. (The old endless feed is still used only by the screenshot pipeline.)
struct WonderverseRootView: View {
    @ObservedObject private var nav = AppNav.shared
    @ObservedObject private var store = Store.shared
    @State private var showPremium = false

    var body: some View {
        ZStack {
            switch nav.screen {
            case .home:
                if OopsyBrand.showsOopsyHome {
                    OopsyHomeView()                   // the home (owner approval 11 Dec 2026)
                        .transition(.opacity)
                } else {
                    HomeView()                        // old playroom home: developers only (-devClassicHome)
                        .transition(.opacity)
                }
            case .library(let world):
                LibraryView(world: world)
                    .id(world)
                    .transition(.asymmetric(insertion: .scale(scale: 1.08).combined(with: .opacity), removal: .opacity))
                    .overlay { if OopsyBrand.showsOopsyHome { OopsyWelcomeBanner() } }
            case .game(let id):
                if let entry = GameCatalog.routable(id: id) {
                    // The single gate every route passes through (library taps, -startScreen deep links, prototypes):
                    // without an active plan a game is never created, only the locked screen.
                    if store.hasFullAccess || Self.debugUnlock {
                        GamePlayerView(entry: entry)
                            .transition(.asymmetric(insertion: .scale(scale: 0.9).combined(with: .opacity), removal: .opacity))
                    } else {
                        LockedGameView().transition(.opacity)
                    }
                } else {
                    Color.clear.onAppear { nav.home() }      // a game outside the release is never shown
                }
            }
        }
        .background(Color(red: 0.98, green: 0.95, blue: 0.92))
        .overlay(alignment: .bottomTrailing) {
            if !(store.hasFullAccess || Self.debugUnlock) && !isGame {
                GrownUpUnlockPill { showPremium = true }.padding(18)
            }
        }
        .fullScreenCover(isPresented: $showPremium) {
            PremiumFlow(startAtGate: true) { _ in showPremium = false }
        }
        .onAppear { GameCatalog.validate() }
    }

    private var isGame: Bool { if case .game = nav.screen { return true }; return false }

    /// Screenshot/UI-test unlock: DEBUG builds only (LaunchOptions.unlockAll is always false in Release).
    private static var debugUnlock: Bool { LaunchOptions.unlockAll }
}
