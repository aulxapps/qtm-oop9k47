import SwiftUI
import UIKit

/// One world's game-selection library. LEARN shows only educational games, FUN only
/// entertainment & sensory games. Big covers, spoken names, direct selection.
struct LibraryView: View {
    let world: World
    @State private var appeared = false
    @State private var tapped: String?
    @State private var shake: String?

    private var entries: [CatalogEntry] { GameCatalog.entries(for: world) }

    var body: some View {
        GeometryReader { geo in
            // Layout follows the available window width only (iPhone, iPad, Split View, iPhone Duo outer/inner).
            let wide = geo.size.width > 600
            let sidePad: CGFloat = wide ? 40 : 16
            let gap: CGFloat = wide ? 26 : 16
            let usable = geo.size.width - SafeArea.leading - SafeArea.trailing - 2 * sidePad
            let minCover: CGFloat = wide ? 230 : 150
            let count = min(5, max(2, Int((usable + gap) / (minCover + gap))))
            let cols = Array(repeating: GridItem(.flexible(), spacing: gap), count: count)
            ZStack(alignment: .top) {
                LibraryBackdrop(world: world)

                ScrollView(.vertical, showsIndicators: false) {
                    VStack(spacing: wide ? 26 : 18) {
                        Color.clear.frame(height: (wide ? 120 : 100) + SafeArea.top)
                        LazyVGrid(columns: cols, spacing: wide ? 28 : 18) {
                            ForEach(Array(entries.enumerated()), id: \.element.id) { i, e in
                                GameCoverCard(entry: e, index: i, pressed: tapped == e.id, shaking: shake == e.id)
                                    .onTapGesture { select(e) }
                                    .opacity(appeared ? 1 : 0)
                                    .offset(y: appeared ? 0 : 40)
                                    .animation(.spring(response: 0.55, dampingFraction: 0.75).delay(Double(i) * 0.05), value: appeared)
                            }
                            // Both developer switches only: prototypes of new mechanics, outside the approved catalogue.
                            ForEach(Array(PrototypeCatalog.entries(for: world).enumerated()), id: \.element.id) { i, e in
                                GameCoverCard(entry: e, index: entries.count + i, pressed: tapped == e.id, shaking: shake == e.id)
                                    .onTapGesture { select(e) }
                                    .opacity(appeared ? 1 : 0)
                            }
                            // Developer switch only: tracker titles that are not built yet, as non-playable tiles.
                            ForEach(GameCatalog.roadmap(for: world)) { g in
                                PlannedGameTile(game: g).opacity(appeared ? 1 : 0)
                            }
                        }
                        .padding(.leading, sidePad + SafeArea.leading)
                        .padding(.trailing, sidePad + SafeArea.trailing)
                        Color.clear.frame(height: 110)
                    }
                }

                LibraryHeader(world: world)
                    .padding(.top, SafeArea.top + 6)
                    .padding(.leading, SafeArea.leading)
                    .padding(.trailing, SafeArea.trailing)
            }
            .overlay(alignment: .bottomTrailing) {
                WorldSwitchButton(target: world.other)
                    .padding(.trailing, 18 + SafeArea.trailing)
                    .padding(.bottom, SafeArea.bottom + 14)
            }
        }
        .ignoresSafeArea()
        .onAppear {
            appeared = true
            Sfx.chime(world == .learn ? 79 : 84)
        }
    }

    private func select(_ e: CatalogEntry) {
        guard tapped == nil else { return }
        Haptics.tap()
        guard e.isUnlocked else {
            // No purchase prompts for children: locked covers just wiggle. Unlocking lives behind the parental gate.
            Sfx.click()
            withAnimation(.default) { shake = e.id }
            DispatchQueue.main.asyncAfter(deadline: .now() + 0.5) { shake = nil }
            return
        }
        Sfx.boing()
        FunnyVoice.shared.teach(e.spokenName)
        withAnimation(.spring(response: 0.3, dampingFraction: 0.5)) { tapped = e.id }
        DispatchQueue.main.asyncAfter(deadline: .now() + 0.9) {
            AppNav.shared.play(e)
            tapped = nil
        }
    }
}

// MARK: - Roadmap tile (developer switch only; never shown to children, never playable)

struct PlannedGameTile: View {
    let game: ApprovedGame
    @ScaledMetric(relativeTo: .headline) private var titleSize: CGFloat = 17

    var body: some View {
        VStack(spacing: 0) {
            Color.clear
                .aspectRatio(0.9, contentMode: .fit)
                .frame(maxWidth: .infinity)
                .overlay {
                    VStack(spacing: 10) {
                        Image(systemName: "paintbrush.pointed.fill")
                            .font(.system(size: 34, weight: .bold))
                        Text("In production")
                            .font(.system(size: 14, weight: .heavy, design: .rounded))
                    }
                    .foregroundStyle(game.world.deep.opacity(0.55))
                }
                .background(game.world.tint.opacity(0.22))
            Text(game.title)
                .font(.system(size: titleSize, weight: .black, design: .rounded))
                .foregroundStyle(game.world.deep.opacity(0.6))
                .multilineTextAlignment(.center)
                .lineLimit(2)
                .minimumScaleFactor(0.7)
                .frame(maxWidth: .infinity, minHeight: 50)
                .padding(.horizontal, 8)
                .background(Color(red: 1, green: 0.98, blue: 0.94).opacity(0.7))
        }
        .clipShape(RoundedRectangle(cornerRadius: 26, style: .continuous))
        .overlay(RoundedRectangle(cornerRadius: 26, style: .continuous)
            .strokeBorder(game.world.deep.opacity(0.45), style: StrokeStyle(lineWidth: 3, dash: [9, 7])))
        .allowsHitTesting(false)                       // not a button: nothing to open yet
        .accessibilityElement()
        .accessibilityLabel("\(game.title). In production, not playable yet.")
        .accessibilityIdentifier("planned.\(game.id)")
    }
}

// MARK: - Header

struct LibraryHeader: View {
    let world: World
    @ScaledMetric(relativeTo: .largeTitle) private var headSize: CGFloat = 40
    @ScaledMetric(relativeTo: .subheadline) private var subSize: CGFloat = 17

    var body: some View {
        HStack(alignment: .center, spacing: 14) {
            Button {
                Sfx.whoosh(); Haptics.tap()
                AppNav.shared.home()
            } label: {
                ZStack {
                    Circle().fill(.white).shadow(color: world.deep.opacity(0.25), radius: 8, y: 4)
                    Image(systemName: "house.fill")
                        .font(.system(size: 30, weight: .black))
                        .foregroundStyle(world.deep)
                }
                .frame(width: 74, height: 74)
            }
            .buttonStyle(SquishButtonStyle())
            .accessibilityLabel("Home")

            VStack(alignment: .leading, spacing: 0) {
                Text(world.title)
                    .font(.system(size: min(headSize, 52), weight: .black, design: .rounded))
                    .foregroundStyle(world.deep)
                    .lineLimit(1).minimumScaleFactor(0.6)
                Text(world.subtitle)
                    .font(.system(size: min(subSize, 24), weight: .heavy, design: .rounded))
                    .lineLimit(1).minimumScaleFactor(0.7)
                    .foregroundStyle(world.deep.opacity(0.75))
            }
            .padding(.horizontal, 18).padding(.vertical, 6)
            .background(Capsule().fill(.white.opacity(0.88)).shadow(color: world.deep.opacity(0.18), radius: 10, y: 4))
            Spacer(minLength: 70)          // room for the parent lock in the corner
        }
        .padding(.horizontal, 16)
    }
}

/// Little portal to the other world (LEARN ↔ FUN) without going through the homepage.
struct WorldSwitchButton: View {
    let target: World
    var body: some View {
        Button {
            Sfx.whoosh(); Haptics.tap()
            FunnyVoice.shared.teach(target.spoken)
            AppNav.shared.open(target)
        } label: {
            HStack(spacing: 8) {
                Image(systemName: target == .learn ? "book.fill" : "balloon.2.fill")
                    .font(.system(size: 22, weight: .black))
                Text(target.title)
                    .font(.system(size: 24, weight: .black, design: .rounded))
            }
            .foregroundStyle(target.deep)
            .padding(.horizontal, 22).padding(.vertical, 16)
            .background(Capsule().fill(target.tint).shadow(color: target.deep.opacity(0.3), radius: 10, y: 5))
            .overlay(Capsule().stroke(.white, lineWidth: 4))
        }
        .buttonStyle(SquishButtonStyle())
        .accessibilityLabel("Go to \(target.title)")
    }
}

struct SquishButtonStyle: ButtonStyle {
    func makeBody(configuration: Configuration) -> some View {
        configuration.label
            .scaleEffect(configuration.isPressed ? 0.88 : 1)
            .animation(.spring(response: 0.25, dampingFraction: 0.55), value: configuration.isPressed)
    }
}

// MARK: - Backdrop

/// The inside of the doorway the child just flew through (from the approved homepage art),
/// softened, with drifting sparkles. Replaced by dedicated library artwork when supplied.
struct LibraryBackdrop: View {
    let world: World

    var body: some View {
        ZStack {
            if OopsyBrand.showsOopsyHome, let img = ArtLoader.image(world == .fun ? "oopsy_library_fun_bg" : "oopsy_library_learning_bg") {
                // Developer-only Oopsy preview: the world the child walked into, washed so the covers stay readable.
                Image(uiImage: img).resizable().scaledToFill().overlay(Color.white.opacity(0.35))
            } else if let img = ArtLoader.image("library_\(world.rawValue)") {
                Image(uiImage: img).resizable().scaledToFill()
            } else {
                LinearGradient(colors: [world.tint, .white], startPoint: .top, endPoint: .bottom)
            }
            // Supplied room art is shown at full richness; only a faint wash at the very bottom keeps the
            // lowest row of covers legible over the rug (the old 25-35% white wash made rooms look faded).
            LinearGradient(colors: [.clear, .clear, .white.opacity(0.12)], startPoint: .top, endPoint: .bottom)
            TimelineView(.animation) { tl in
                Canvas { ctx, size in
                    let t = tl.date.timeIntervalSinceReferenceDate
                    for i in 0..<36 {
                        let fx = Double((i * 7919) % 1000) / 1000, fy = Double((i * 104729) % 1000) / 1000
                        let x = (fx * size.width + sin(t * 0.4 + Double(i)) * 30)
                        var y = (fy - t * 0.012 * (0.5 + fx)).truncatingRemainder(dividingBy: 1)
                        if y < 0 { y += 1 }
                        let r = 2.5 + 2.5 * fx
                        let a = 0.25 + 0.3 * (sin(t * 2 + Double(i)) + 1) / 2
                        ctx.fill(Path(ellipseIn: CGRect(x: x - r, y: y * size.height - r, width: r * 2, height: r * 2)),
                                 with: .color(.white.opacity(a)))
                    }
                }
            }
            .allowsHitTesting(false)
        }
        .ignoresSafeArea()
    }
}

// MARK: - Cover card

struct GameCoverCard: View {
    let entry: CatalogEntry
    let index: Int
    let pressed: Bool
    let shaking: Bool
    @State private var cover: UIImage?
    @ScaledMetric(relativeTo: .headline) private var titleSize: CGFloat = 17   // Dynamic Type

    var body: some View {
        TimelineView(.animation(minimumInterval: 1.0 / 30)) { tl in
            let t = tl.date.timeIntervalSinceReferenceDate
            let bob = UIAccessibility.isReduceMotionEnabled ? 0 : sin(t * 1.6 + Double(index) * 0.9) * 4
            card
                .offset(y: bob)
                .rotationEffect(.degrees(shaking ? sin(t * 60) * 5 : 0))
        }
        .scaleEffect(pressed ? 1.08 : 1)
        .onAppear {
            guard cover == nil else { return }
            DispatchQueue.main.async { cover = CoverFactory.cover(for: entry) }
        }
        .accessibilityElement()
        .accessibilityLabel(entry.title)
        .accessibilityValue(entry.isUnlocked ? "" : "Locked. A grown-up can unlock it.")
        .accessibilityAddTraits(.isButton)
        .accessibilityIdentifier("game.\(entry.id)")
    }

    private var card: some View {
        VStack(spacing: 0) {
            // Fixed-shape box first, image laid over it, so a cover can never widen its grid column.
            Color.clear
                .aspectRatio(0.9, contentMode: .fit)
                .frame(maxWidth: .infinity)
                .overlay {
                    if let cover {
                        Image(uiImage: cover).resizable().scaledToFill()
                    } else {
                        entry.world.tint
                    }
                }
                .clipped()
            .overlay(alignment: .topTrailing) {
                if !entry.isUnlocked {
                    Image(systemName: "lock.fill")
                        .font(.system(size: 18, weight: .black))
                        .foregroundStyle(Color(red: 0.45, green: 0.25, blue: 0.02))
                        .padding(11)
                        .background(Circle().fill(Color(red: 0.78, green: 0.48, blue: 0.06)).offset(y: 3))
                        .background(Circle().fill(LinearGradient(colors: Enamel.gold, startPoint: .top, endPoint: .bottom)))   // gold enamel coin
                        .padding(8)
                }
            }
            Text(entry.title)
                .font(.system(size: titleSize, weight: .black, design: .rounded))
                .foregroundStyle(entry.world.deep)
                .multilineTextAlignment(.center)
                .lineLimit(2)
                .minimumScaleFactor(0.7)
                .frame(maxWidth: .infinity, minHeight: 50)
                .padding(.horizontal, 8)
                .background(LinearGradient(colors: entry.world == .learn ? Enamel.mint : Enamel.lavender, startPoint: .top, endPoint: .bottom))   // enamel title slab
        }
        .clipShape(RoundedRectangle(cornerRadius: 26, style: .continuous))
        .overlay(RoundedRectangle(cornerRadius: 26, style: .continuous).stroke(.white, lineWidth: 5))
        // White rims alone are ~1.5:1 against the cream room walls; a soft outer ring in the world's
        // colour plus a firmer shadow keeps every cover clearly separated from the artwork.
        .overlay(RoundedRectangle(cornerRadius: 28, style: .continuous).stroke(entry.world.deep.opacity(0.35), lineWidth: 2).padding(-2.5))
        .background(RoundedRectangle(cornerRadius: 28, style: .continuous).fill(entry.world.deep.opacity(0.85)).offset(y: 9))   // extruded slab side
        .shadow(color: entry.world.deep.opacity(0.38), radius: 14, y: 12)
        .saturation(entry.isUnlocked ? 1 : 0.55)
    }
}

/// Builds covers: supplied illustrated cover if bundled (cover_<id>), otherwise a live snapshot of
/// the real game with its hero character, so every cover shows the actual game environment.
enum CoverFactory {
    private static var cache: [String: UIImage] = [:]

    static func cover(for e: CatalogEntry) -> UIImage? {
        if let c = cache[e.id] { return c }
        let img: UIImage? = MainActor.assumeIsolated { render(e) }
        if let img { cache[e.id] = img }
        return img
    }

    @MainActor private static func render(_ e: CatalogEntry) -> UIImage? {
        if let art = ArtLoader.image(e.coverAsset) { return art }
        let size = CGSize(width: 360, height: 400)
        let content: AnyView
        switch e.kind {
        case .classic(let tmpl):
            let seed = e.id.utf8.reduce(UInt64(7)) { $0 &* 31 &+ UInt64($1) }
            let game = ProceduralGameEngine.makeGame(template: tmpl, seed: seed)
            // Warm the game up silently so the snapshot shows it in motion.
            SoundEngine.suppressed = true; FunnyVoice.suppressed = true
            for i in 0..<100 { game.step(to: Double(i) / 60, size: size) }
            SoundEngine.suppressed = false; FunnyVoice.suppressed = false
            content = AnyView(Canvas(opaque: true) { ctx, _ in game.render(in: ctx) }.frame(width: size.width, height: size.height))
        case .premium, .prototype:
            content = AnyView(LinearGradient(colors: [e.world.tint, .white], startPoint: .top, endPoint: .bottom).frame(width: size.width, height: size.height))
        }
        let view = ZStack(alignment: .bottomTrailing) {
            content
            Canvas { ctx, sz in
                var c = ctx
                c.translateBy(x: sz.width / 2, y: sz.height / 2)
                if !Cartoon.draw(e.hero, in: c, size: sz.width * 0.9) {
                    c.draw(Text(e.hero).font(.system(size: sz.width * 0.75)), at: .zero, anchor: .center)
                }
            }
            .frame(width: e.isPremiumHero ? 230 : 150, height: e.isPremiumHero ? 230 : 150)
            .shadow(color: .black.opacity(0.18), radius: 6, y: 4)
            .padding(e.isPremiumHero ? 65 : 8)
        }
        .frame(width: size.width, height: size.height)
        let r = ImageRenderer(content: view)
        r.scale = 2
        return r.uiImage
    }
}

private extension CatalogEntry {
    var isPremiumHero: Bool { if case .premium = kind { return true }; return false }
}

/// The device's real safe-area insets (the library ignores the safe area for its full-bleed backdrop).
enum SafeArea {
    private static var window: UIWindow? {
        UIApplication.shared.connectedScenes.compactMap { $0 as? UIWindowScene }.flatMap(\.windows).first { $0.isKeyWindow }
    }
    static var top: CGFloat { window?.safeAreaInsets.top ?? 44 }
    static var bottom: CGFloat { window?.safeAreaInsets.bottom ?? 20 }
    /// Side insets can be asymmetric (landscape notch side, iPhone Duo inner display); read both.
    static var leading: CGFloat { window?.safeAreaInsets.left ?? 0 }
    static var trailing: CGFloat { window?.safeAreaInsets.right ?? 0 }
}
