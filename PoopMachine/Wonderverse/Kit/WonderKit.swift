import SpriteKit
import SwiftUI
import UIKit

// Shared building blocks for every Wonderverse scene (homepage, libraries' live art, premium games).
// One implementation of each effect, reused everywhere: art loading, jelly squash & stretch,
// reaction envelopes, alpha-accurate hit tests, glows, particle bursts and sound shortcuts.

// MARK: - Art loading

enum ArtLoader {
    private static var textures: [String: SKTexture] = [:]
    private static var masks: [String: AlphaMask] = [:]

    /// Loads a loose bundle image ("home_panda" → home_panda.png / .jpg). Cached.
    static func texture(_ name: String) -> SKTexture? {
        if let t = textures[name] { return t }
        guard let img = image(name) else { return nil }
        let t = SKTexture(image: img)
        t.filteringMode = .linear
        textures[name] = t
        return t
    }

    static func image(_ name: String) -> UIImage? {
        for ext in ["png", "jpg"] {
            if let p = Bundle.main.path(forResource: name, ofType: ext), let i = UIImage(contentsOfFile: p) { return i }
        }
        return UIImage(named: name)
    }

    static func exists(_ name: String) -> Bool {
        Bundle.main.path(forResource: name, ofType: "png") != nil || Bundle.main.path(forResource: name, ofType: "jpg") != nil
    }

    /// A pre-rendered animation clip: `<clip>_00`, `<clip>_01`, … (transparent PNGs, docs/FLAGSHIP_ASSETS.md), in order,
    /// stopping at the first gap. Empty when the clip is not bundled, so callers keep their still frame / procedural motion.
    static func frames(_ clip: String, max: Int = 48) -> [SKTexture] {
        var out: [SKTexture] = []
        for i in 0..<max {
            guard let t = texture(String(format: "%@_%02d", clip, i)) else { break }
            out.append(t)
        }
        return out
    }

    /// Plays a clip on a sprite at `fps` (12 by default), once or looping, and returns whether the clip exists.
    /// Under Reduce Motion the first frame is shown and nothing animates.
    @discardableResult
    static func play(_ clip: String, on sprite: SKSpriteNode, fps: Double = 12, loop: Bool = false, key: String = "clip") -> Bool {
        let f = frames(clip)
        guard !f.isEmpty else { return false }
        sprite.removeAction(forKey: key)
        if CalmMotion.enabled { sprite.texture = f[0]; return true }
        let a = SKAction.animate(with: f, timePerFrame: 1 / fps, resize: false, restore: !loop)
        sprite.run(loop ? .repeatForever(a) : a, withKey: key)
        return true
    }

    static func mask(_ name: String) -> AlphaMask? {
        if let m = masks[name] { return m }
        guard let img = image(name), let m = AlphaMask(image: img) else { return nil }
        masks[name] = m
        return m
    }
}

/// Low-resolution alpha map so taps only count on the visible part of a cut-out sprite.
struct AlphaMask {
    let w: Int, h: Int
    private let data: [UInt8]

    init?(image: UIImage, step: Int = 6) {
        guard let cg = image.cgImage else { return nil }
        let mw = max(1, cg.width / step), mh = max(1, cg.height / step)
        var buf = [UInt8](repeating: 0, count: mw * mh)
        let ok: Bool = buf.withUnsafeMutableBytes { raw in
            guard let ctx = CGContext(data: raw.baseAddress, width: mw, height: mh, bitsPerComponent: 8, bytesPerRow: mw,
                                      space: CGColorSpaceCreateDeviceGray(), bitmapInfo: CGImageAlphaInfo.alphaOnly.rawValue) else { return false }
            ctx.draw(cg, in: CGRect(x: 0, y: 0, width: mw, height: mh))
            return true
        }
        guard ok else { return nil }
        w = mw; h = mh
        data = buf
    }

    /// u, v in 0...1 with v = 0 at the TOP of the image.
    func isOpaque(u: CGFloat, v: CGFloat, threshold: UInt8 = 40) -> Bool {
        guard u >= 0, u < 1, v >= 0, v < 1 else { return false }
        // Bitmap memory is stored top row first, so v (0 = top) maps straight to the row.
        let x = Int(u * CGFloat(w)), y = Int(v * CGFloat(h))
        return data[min(h - 1, max(0, y)) * w + min(w - 1, x)] > threshold
    }
}

// MARK: - Jelly squash & stretch (SKWarpGeometryGrid)

enum JellyWarp {
    static let rows = 10
    private static let source: [SIMD2<Float>] = {
        var s: [SIMD2<Float>] = []
        for r in 0...rows { for c in 0...1 { s.append(SIMD2(Float(c), Float(r) / Float(rows))) } }
        return s
    }()

    /// squash: + taller / − flatter. sway: sideways lean of the top (fraction of width).
    /// anchorFromTop: the row that stays fixed (1 = feet, 0.64 = Plop's waist inside his cloud).
    static func apply(to node: SKSpriteNode, squash: CGFloat, sway: CGFloat, anchorFromTop: CGFloat = 1) {
        let anchor = Float(1 - anchorFromTop)
        let sy = 1 + Float(squash)
        var dst: [SIMD2<Float>] = []
        dst.reserveCapacity(source.count)
        for p in source {
            let u = p.x, vs = p.y
            if vs <= anchor { dst.append(p); continue }
            let k = vs - anchor
            let sx = 1 - Float(squash) * 0.55 * (1 - (1 - vs) * 0.4)
            dst.append(SIMD2(0.5 + (u - 0.5) * sx + Float(sway) * k * k, anchor + k * sy))
        }
        node.warpGeometry = SKWarpGeometryGrid(columns: 1, rows: rows, sourcePositions: source, destinationPositions: dst)
    }
}

/// Anticipation squash → jump & stretch → landing wobble. p = seconds since tap / duration.
struct Reaction {
    var jump: CGFloat = 0     // 0...1 of jump height
    var squash: CGFloat = 0

    static func at(_ p: Double) -> Reaction {
        guard p >= 0, p <= 1.6 else { return Reaction() }
        if p < 0.14 { return Reaction(jump: 0, squash: -0.13 * sin(p / 0.14 * .pi / 2)) }
        if p < 0.62 { let q = (p - 0.14) / 0.48; return Reaction(jump: sin(q * .pi), squash: 0.09 * cos(q * .pi)) }
        let q = p - 0.62
        return Reaction(jump: 0, squash: -0.12 * exp(-q * 5) * cos(q * 26))
    }
}

// MARK: - Procedural textures (glows, particles)

enum FXTexture {
    private static var cache: [String: SKTexture] = [:]

    private static func make(_ key: String, size: CGSize, draw: (CGContext, CGSize) -> Void) -> SKTexture {
        if let t = cache[key] { return t }
        let r = UIGraphicsImageRenderer(size: size)
        let img = r.image { draw($0.cgContext, size) }
        let t = SKTexture(image: img)
        cache[key] = t
        return t
    }

    static var glow: SKTexture {
        make("glow", size: CGSize(width: 128, height: 128)) { c, s in
            let colors = [UIColor.white.withAlphaComponent(1).cgColor, UIColor.white.withAlphaComponent(0.35).cgColor, UIColor.white.withAlphaComponent(0).cgColor] as CFArray
            let g = CGGradient(colorsSpace: CGColorSpaceCreateDeviceRGB(), colors: colors, locations: [0, 0.35, 1])!
            c.drawRadialGradient(g, startCenter: CGPoint(x: s.width / 2, y: s.height / 2), startRadius: 0,
                                 endCenter: CGPoint(x: s.width / 2, y: s.height / 2), endRadius: s.width / 2, options: [])
        }
    }

    static var beam: SKTexture {
        make("beam", size: CGSize(width: 32, height: 256)) { c, s in
            let colors = [UIColor.white.cgColor, UIColor.white.withAlphaComponent(0).cgColor] as CFArray
            let g = CGGradient(colorsSpace: CGColorSpaceCreateDeviceRGB(), colors: colors, locations: [0, 1])!
            c.drawLinearGradient(g, start: CGPoint(x: 0, y: 0), end: CGPoint(x: 0, y: s.height), options: [])
        }
    }

    static func symbol(_ name: String) -> SKTexture {
        make("sym-\(name)", size: CGSize(width: 64, height: 64)) { _, s in
            let cfg = UIImage.SymbolConfiguration(pointSize: 48, weight: .black)
            if let img = UIImage(systemName: name, withConfiguration: cfg)?.withTintColor(.white, renderingMode: .alwaysOriginal) {
                img.draw(in: CGRect(origin: .zero, size: s).insetBy(dx: 4, dy: 4))
            }
        }
    }

    static var bubble: SKTexture {
        make("bubble", size: CGSize(width: 96, height: 96)) { c, s in
            let r = CGRect(origin: .zero, size: s).insetBy(dx: 4, dy: 4)
            c.setFillColor(UIColor.white.withAlphaComponent(0.18).cgColor); c.fillEllipse(in: r)
            c.setStrokeColor(UIColor.white.withAlphaComponent(0.95).cgColor); c.setLineWidth(4); c.strokeEllipse(in: r)
            c.setFillColor(UIColor.white.withAlphaComponent(0.9).cgColor)
            c.fillEllipse(in: CGRect(x: s.width * 0.26, y: s.height * 0.22, width: s.width * 0.18, height: s.height * 0.12))
        }
    }

    /// Renders one of the 44 CartoonKit characters into a texture (used until supplied artwork replaces it).
    static func cartoon(_ key: String, size: CGFloat = 220) -> SKTexture {
        if let n = EmojiArt.name(for: key), let t = ArtLoader.texture(n) { return t }      // owner-approved picture
        if let t = cache["cartoon-\(key)-\(size)"] { return t }
        let img: UIImage = MainActor.assumeIsolated { renderCartoon(key, size: size) }
        let t = SKTexture(image: img)
        cache["cartoon-\(key)-\(size)"] = t
        return t
    }

    @MainActor static func renderCartoon(_ key: String, size: CGFloat) -> UIImage {
        let view = Canvas { ctx, sz in
            var c = ctx
            c.translateBy(x: sz.width / 2, y: sz.height / 2)       // CartoonKit draws centred on the origin
            if !Cartoon.draw(key, in: c, size: sz.width * 0.92) {
                c.draw(Text(key).font(.system(size: sz.width * 0.8)), at: .zero, anchor: .center)
            }
        }.frame(width: size, height: size)
        let r = ImageRenderer(content: view)
        r.scale = 2
        return r.uiImage ?? UIImage()
    }
}

// MARK: - Particle bursts

enum Burst {
    enum Kind { case stars, hearts, notes, bubbles, sparkles, foam, droplets }

    static let pastel: [UIColor] = [
        UIColor(red: 1.0, green: 0.85, blue: 0.29, alpha: 1), UIColor(red: 1.0, green: 0.62, blue: 0.77, alpha: 1),
        UIColor(red: 0.62, green: 0.86, blue: 1.0, alpha: 1), UIColor(red: 0.72, green: 0.94, blue: 0.77, alpha: 1),
        UIColor(red: 0.79, green: 0.66, blue: 1.0, alpha: 1),
    ]

    /// How many particles a burst may use: every burst is capped small under Reduce Motion; 0 or less is none.
    static func budget(_ count: Int, calm: Bool) -> Int { max(0, calm ? min(count, 4) : count) }

    @discardableResult
    static func emit(_ kind: Kind, at p: CGPoint, in parent: SKNode, count: Int = 14, scale: CGFloat = 1, z: CGFloat = 500) -> SKNode {
        let holder = SKNode()
        holder.position = p
        holder.zPosition = z
        let calm = CalmMotion.enabled
        let count = budget(count, calm: calm)
        guard count > 0 else { return holder }                // 0 means no burst at all (it used to still emit one per colour)
        parent.addChild(holder)
        let colors: [UIColor]
        let tex: SKTexture
        switch kind {
        case .stars: tex = FXTexture.symbol("star.fill"); colors = pastel
        case .hearts: tex = FXTexture.symbol("heart.fill"); colors = [pastel[1], UIColor(red: 1, green: 0.75, blue: 0.85, alpha: 1)]
        case .notes: tex = FXTexture.symbol("music.note"); colors = [UIColor(red: 0.56, green: 0.42, blue: 0.85, alpha: 1), pastel[2]]
        case .bubbles, .foam: tex = FXTexture.bubble; colors = [.white]
        case .sparkles: tex = FXTexture.symbol("sparkle"); colors = [pastel[0], .white]
        case .droplets: tex = FXTexture.glow; colors = [UIColor(red: 0.62, green: 0.86, blue: 1.0, alpha: 1)]
        }
        let per = max(1, count / colors.count)
        for c in colors {
            let e = SKEmitterNode()
            e.particleTexture = tex
            e.particleColor = c
            e.particleColorBlendFactor = 1
            e.numParticlesToEmit = per
            e.particleBirthRate = 4000
            e.particleLifetime = kind == .foam ? 1.8 : 1.1
            e.particleLifetimeRange = 0.4
            e.emissionAngleRange = .pi * 2
            e.particleSpeed = (kind == .foam ? 90 : 420) * scale * (calm ? 0.35 : 1)   // Reduce Motion: a soft local puff, no spray
            e.particleSpeedRange = 260 * scale * (calm ? 0.35 : 1)
            e.yAcceleration = (kind == .bubbles || kind == .foam) ? 160 * scale : -900 * scale
            e.particleAlphaSpeed = -0.8
            e.particleScale = (kind == .bubbles || kind == .foam ? 0.55 : 0.45) * scale
            e.particleScaleRange = 0.25 * scale
            e.particleRotationRange = .pi
            e.particleRotationSpeed = kind == .bubbles || calm ? 0 : 3
            e.particleBlendMode = kind == .sparkles ? .add : .alpha
            holder.addChild(e)
        }
        holder.run(.sequence([.wait(forDuration: 2.6), .removeFromParent()]))
        return holder
    }
}

// MARK: - Glow sprites

extension SKSpriteNode {
    static func glow(color: UIColor, radius: CGFloat) -> SKSpriteNode {
        let n = SKSpriteNode(texture: FXTexture.glow)
        n.size = CGSize(width: radius * 2, height: radius * 2)
        n.color = color
        n.colorBlendFactor = 1
        n.blendMode = .add
        return n
    }
}

// MARK: - Sound & voice shortcuts

enum SfxSample {
    static let placement = "oopsy_cc0_placement"
    static let all = [placement]
}

/// Game-specific one-shots (owner, 6 Dec 2026 15:58: lively, meaningful effects instead of generic tones). Each has a
/// stable bundled filename in PoopMachine/Audio/OopsyEffects and a synthesised fallback, so a missing file never
/// silences a game. Gentle only: nothing harsh or alarming; short (under 3 s); played through the same sound engine,
/// so the parent Sound switch applies. Provenance: release/audio_budget.json + the producer's manifest.
enum SampleFX: String, CaseIterable {
    // animals: each recording replaces only its own animal's synthesised voice (a cat clip is only ever a cat)
    case moo, meow = "cat_meow", woof = "dog_bark", oink, baa, ribbit, cluck, neigh, chirp = "bird_chirp"
    // game actions (names = the producer's files, oopsy_fx_<name>.wav)
    case eggTap = "egg_tap", eggHatch = "egg_hatch", iceCream = "icecream_scoop", sand = "sand_squish", paint = "paint_swish",
         build = "wood_hammer", trainWhistle = "train_whistle", treasure = "treasure_chest", robot = "robot_beep", rocket = "rocket_whoosh",
         rain = "rain_drops", splash = "water_splash", bubbles = "bubble_pop", engine = "toy_engine", heartbeat,
         dinoRoar = "dino_roar", flush = "toilet_flush", toot = "cartoon_toot", scrub = "soap_scrub", sparkle = "magic_sparkle",
         stir = "cooking_stir",
         machineChomp = "machine_chomp", gearChurn = "gear_churn", plopSquish = "plop_squish",  // Ultimate Poop Machine (flagship set)
         munch,                                                                                    // Dinosaur Nursery (flagship set)
         polishSqueak = "polish_squeak"                                                            // Car Wash (flagship set)
    // ChatGPT final asset list (art/review/chatgpt_game_review/final_assets.txt): original synthesised clips
    case peekabooReveal = "peekaboo_reveal", gulp = "monster_gulp", dinoStomp = "dino_stomp"
    // existing original clips reused (OopsyPreview), no new file
    case quack, bloop

    var file: String {
        switch self {
        case .quack: return "oopsy_preview_duck_quack_cartoon"
        case .bloop: return "oopsy_preview_bubble_pop"
        default: return "oopsy_fx_" + rawValue
        }
    }
    /// True for clips from the new effects batches (the others already ship).
    var isNew: Bool { self != .quack && self != .bloop }

    var fallback: Sound {
        switch self {
        case .moo: return .voice(.moo)
        case .meow: return .voice(.meow)
        case .woof: return .voice(.woof)
        case .oink: return .voice(.oink)
        case .baa: return .voice(.baa)
        case .ribbit: return .voice(.ribbit)
        case .cluck: return .voice(.cluck)
        case .neigh: return .voice(.neigh)
        case .chirp: return .voice(.tweet)
        case .quack: return .voice(.quack)
        case .bloop: return .voice(.bloop)
        case .eggTap: return .squeak(0)
        case .eggHatch: return .tada
        case .iceCream: return .pop(1)
        case .sand: return .squeak(2)
        case .paint, .splash: return .splash(0)
        case .build: return .plop(0)
        case .trainWhistle: return .toot(1)
        case .treasure: return .chime(88)
        case .robot: return .click
        case .rocket: return .whoosh
        case .rain: return .splash(1)
        case .bubbles: return .pop(3)
        case .engine: return .toot(0)
        case .heartbeat: return .plop(2)
        case .dinoRoar: return .voice(.roar)
        case .flush: return .flush
        case .toot: return .toot(2)
        case .scrub: return .squeak(1)
        case .sparkle: return .sparkle
        case .stir: return .plop(1)
        case .machineChomp: return .chomp
        case .gearChurn: return .wobble(1)
        case .plopSquish: return .plop(3)
        case .munch: return .chomp
        case .polishSqueak: return .squeak(1)
        case .peekabooReveal: return .chime(84)
        case .gulp: return .plop(2)
        case .dinoStomp: return .plop(0)
        }
    }

    /// The recording that replaces a synthesised animal voice. Roar is NOT mapped: the only roar clip is a baby
    /// dinosaur, so lions and tigers keep their own sound and dinosaurs ask for .dinoRoar explicitly. Elephant, bee,
    /// car horn and siren stay synthesised.
    static func animal(_ a: AnimalVoice) -> SampleFX? {
        switch a {
        case .moo: return .moo
        case .meow: return .meow
        case .woof: return .woof
        case .oink: return .oink
        case .baa: return .baa
        case .ribbit: return .ribbit
        case .cluck: return .cluck
        case .neigh: return .neigh
        case .tweet: return .chirp
        case .quack: return .quack
        case .bloop: return .bloop
        case .roar, .buzz, .honk, .siren, .trumpet: return nil
        }
    }
}

enum Sfx {
    static func boing() { SoundEngine.shared.play(.boing) }
    static func giggle() { SoundEngine.shared.play(.giggle(Int.random(in: 0...2))) }
    static func pop() { SoundEngine.shared.play(.pop(Int.random(in: 0...4))) }
    static func chime(_ n: Int = 84) { SoundEngine.shared.play(.chime(n)) }
    static func whoosh() { SoundEngine.shared.play(.whoosh) }
    static func toot() { SoundEngine.shared.play(.toot(Int.random(in: 0...2))) }
    static func drum() { SoundEngine.shared.play(.plop(0), volume: 1); SoundEngine.shared.play(.boom(0), volume: 0.35) }
    static func sparkle() { SoundEngine.shared.play(.sparkle) }
    static func tada() { SoundEngine.shared.play(.tada) }
    static func splash() { SoundEngine.shared.play(.splash(Int.random(in: 0...2)), minInterval: 0.08) }
    static func squeak() { SoundEngine.shared.play(.squeak(Int.random(in: 0...3)), minInterval: 0.09) }
    static func click() { SoundEngine.shared.play(.click) }
    /// A game-specific effect: the bundled clip when present, otherwise its synthesised fallback.
    static func fx(_ e: SampleFX, volume: Float = 0.9, minInterval: CFTimeInterval = 0.15) {
        let engine = SoundEngine.shared
        if engine.canPlaySample(e.file) { engine.play(.sample(e.file), volume: volume, minInterval: minInterval) } else { engine.play(e.fallback, volume: volume, minInterval: minInterval) }
    }
    /// Soft "landed" tick when an object settles into a target (Kenney Interface Sounds drop_001, CC0; provenance in
    /// audio/review/oopsy-cc0-kenney/manifest.json). Quiet, so a game's own reaction stays on top.
    static func place() { SoundEngine.shared.play(.sample(SfxSample.placement), volume: 0.7, minInterval: 0.12) }
    static func say(_ s: String) { FunnyVoice.shared.teach(s) }
}

// MARK: - Base scene

/// Common scene behaviour: multi-touch, a running clock, an exit hook, and state-preserving resizing.
class WonderScene: SKScene {
    var onExit: (() -> Void)?
    /// The premium game this scene plays (PremiumGame raw value), set by PremiumGameHost; picks its props (GameProps).
    var gameID: String?

    /// Window size the scene was laid out for. Live window changes (iPad Split View / Slide Over / Stage
    /// Manager, iPhone Duo fold/unfold and Split View, rotation) never rebuild the scene — that would lose
    /// the child's game. Instead a camera re-fits the laid-out design area into the new window (whole play
    /// area stays visible and reachable); the next time the game opens it is laid out natively for that size.
    private(set) var designSize: CGSize = .zero
    private let fitCamera = SKCameraNode()

    func markLaidOut() { designSize = size }

    /// Call from didChangeSize. Returns true when the scene has not been laid out yet (caller should build).
    @discardableResult
    func refitForWindowChange() -> Bool {
        guard designSize.width > 1, size.width > 1, size.height > 1 else { return true }
        let cam: SKCameraNode
        if let c = camera { cam = c } else {
            cam = fitCamera
            if cam.parent == nil { addChild(cam) }
            cam.position = CGPoint(x: designSize.width * (0.5 - anchorPoint.x), y: designSize.height * (0.5 - anchorPoint.y))
            camera = cam
        }
        cam.setScale(max(designSize.width / size.width, designSize.height / size.height))
        return false
    }
    private(set) var t: TimeInterval = 0
    private var last: TimeInterval = 0
    var dt: TimeInterval = 0

    /// Quiet room tone for this game (synthesised, see AmbientLoops.swift). nil = silence.
    var ambience: AmbientLoop? { nil }

    /// VoiceOver: what this scene is, and named actions that do what a finger would (override per game).
    var accessibilitySummary: String { "Play area" }
    var accessibilityActionNames: [String] { [] }
    func performAccessibilityAction(_ name: String) {}

    override func didMove(to view: SKView) {
        view.isMultipleTouchEnabled = true
        view.ignoresSiblingOrder = true
        if let a = ambience { SoundEngine.shared.startLoop(a) }
    }

    override func willMove(from view: SKView) {
        SoundEngine.shared.stopAllLoops()
        Phonics.shared.stop()                       // leaving a game never leaves a voice talking
        LearningNarrator.shared.stop()
    }

    /// Rest time / parental pause silences every loop; resuming brings the room tone back.
    override var isPaused: Bool {
        didSet {
            guard isPaused != oldValue else { return }
            if isPaused { SoundEngine.shared.stopAllLoops(); Phonics.shared.stop(); LearningNarrator.shared.stop() }
            else if let a = ambience { SoundEngine.shared.startLoop(a) }
        }
    }

    override func update(_ currentTime: TimeInterval) {
        dt = last == 0 ? 1.0 / 60 : min(1.0 / 20, currentTime - last)
        last = currentTime
        t += dt
        tick(dt)
    }

    /// Override for per-frame logic.
    func tick(_ dt: TimeInterval) {}
}

// MARK: - Interim textures for blocks and shapes (replaced by supplied art when bundled)

enum BlockArt {
    private static var cache: [String: SKTexture] = [:]
    static let pastel: [UIColor] = [
        UIColor(red: 0.62, green: 0.82, blue: 1.0, alpha: 1), UIColor(red: 0.70, green: 0.92, blue: 0.76, alpha: 1),
        UIColor(red: 1.0, green: 0.86, blue: 0.62, alpha: 1), UIColor(red: 0.84, green: 0.76, blue: 1.0, alpha: 1),
        UIColor(red: 1.0, green: 0.78, blue: 0.86, alpha: 1),
    ]

    /// Rounded toy block with a big letter or number.
    static func block(_ text: String, color: UIColor) -> SKTexture {
        let key = "block-\(text)-\(color.hashValue)"
        if let t = cache[key] { return t }
        let s = CGSize(width: 200, height: 200)
        let img = UIGraphicsImageRenderer(size: s).image { ctx in
            let r = CGRect(origin: .zero, size: s).insetBy(dx: 10, dy: 10)
            ctx.cgContext.setShadow(offset: CGSize(width: 0, height: 6), blur: 8, color: UIColor(white: 0.3, alpha: 0.25).cgColor)
            color.setFill(); UIBezierPath(roundedRect: r, cornerRadius: 40).fill()
            ctx.cgContext.setShadow(offset: .zero, blur: 0)
            UIColor.white.withAlphaComponent(0.35).setFill()
            UIBezierPath(roundedRect: CGRect(x: 30, y: 24, width: 140, height: 30), cornerRadius: 15).fill()
            let para = NSMutableParagraphStyle(); para.alignment = .center
            let attrs: [NSAttributedString.Key: Any] = [.font: UIFont.systemFont(ofSize: 120, weight: .black).rounded(),
                                                        .foregroundColor: UIColor(red: 0.42, green: 0.32, blue: 0.66, alpha: 1), .paragraphStyle: para]
            (text as NSString).draw(in: CGRect(x: 0, y: 26, width: 200, height: 160), withAttributes: attrs)
        }
        let t = SKTexture(image: img); cache[key] = t; return t
    }

    enum Shape: String, CaseIterable { case circle, square, triangle, rectangle, star, heart }

    static func path(_ shape: Shape, in r: CGRect) -> UIBezierPath {
        switch shape {
        case .circle: return UIBezierPath(ovalIn: r)
        case .square: return UIBezierPath(roundedRect: r, cornerRadius: r.width * 0.12)
        case .rectangle: return UIBezierPath(roundedRect: r.insetBy(dx: 0, dy: r.height * 0.25), cornerRadius: r.width * 0.08)
        case .triangle:
            let p = UIBezierPath(); p.move(to: CGPoint(x: r.midX, y: r.minY)); p.addLine(to: CGPoint(x: r.maxX, y: r.maxY)); p.addLine(to: CGPoint(x: r.minX, y: r.maxY)); p.close(); return p
        case .star:
            let p = UIBezierPath()
            for i in 0..<10 { let a = CGFloat(i) * .pi / 5 - .pi / 2, rr = (i % 2 == 0 ? 1 : 0.45) * r.width / 2
                let pt = CGPoint(x: r.midX + cos(a) * rr, y: r.midY + sin(a) * rr); i == 0 ? p.move(to: pt) : p.addLine(to: pt) }
            p.close(); return p
        case .heart:
            let p = UIBezierPath(); let w = r.width, h = r.height
            p.move(to: CGPoint(x: r.midX, y: r.maxY))
            p.addCurve(to: CGPoint(x: r.minX, y: r.minY + h * 0.3), controlPoint1: CGPoint(x: r.minX + w * 0.1, y: r.minY + h * 0.75), controlPoint2: CGPoint(x: r.minX, y: r.minY + h * 0.5))
            p.addArc(withCenter: CGPoint(x: r.minX + w * 0.25, y: r.minY + h * 0.3), radius: w * 0.25, startAngle: .pi, endAngle: 0, clockwise: true)
            p.addArc(withCenter: CGPoint(x: r.minX + w * 0.75, y: r.minY + h * 0.3), radius: w * 0.25, startAngle: .pi, endAngle: 0, clockwise: true)
            p.addCurve(to: CGPoint(x: r.midX, y: r.maxY), controlPoint1: CGPoint(x: r.maxX, y: r.minY + h * 0.5), controlPoint2: CGPoint(x: r.maxX - w * 0.1, y: r.minY + h * 0.75))
            return p
        }
    }

    /// Glossy shape piece; `outline: true` gives the dashed blueprint slot.
    static func shape(_ shape: Shape, color: UIColor, outline: Bool = false) -> SKTexture {
        let key = "shape-\(shape.rawValue)-\(color.hashValue)-\(outline)"
        if let t = cache[key] { return t }
        let s = CGSize(width: 200, height: 200)
        let img = UIGraphicsImageRenderer(size: s).image { ctx in
            let p = path(shape, in: CGRect(origin: .zero, size: s).insetBy(dx: 14, dy: 14))
            if outline {
                UIColor.white.withAlphaComponent(0.45).setFill(); p.fill()
                color.setStroke(); p.lineWidth = 8; p.setLineDash([18, 12], count: 2, phase: 0); p.stroke()
            } else {
                ctx.cgContext.setShadow(offset: CGSize(width: 0, height: 6), blur: 8, color: UIColor(white: 0.3, alpha: 0.25).cgColor)
                color.setFill(); p.fill()
                ctx.cgContext.setShadow(offset: .zero, blur: 0)
                UIColor.white.setStroke(); p.lineWidth = 7; p.stroke()
            }
        }
        let t = SKTexture(image: img); cache[key] = t; return t
    }
}

extension UIFont {
    func rounded() -> UIFont {
        guard let d = fontDescriptor.withDesign(.rounded) else { return self }
        return UIFont(descriptor: d, size: pointSize)
    }
}

/// System "Reduce Motion": games keep their feedback but drop sweeping, spinning and drifting movement.
enum CalmMotion {
    static var enabled: Bool { UIAccessibility.isReduceMotionEnabled || UserDefaults.standard.bool(forKey: "reduceMotion") || uiTesting }
    /// Set only by the UI tests (OOPSY_UI_TESTING=1): endless SwiftUI animations keep the main thread from ever
    /// going idle, and XCUITest then waits ~2 minutes before every query (build 6b158dec: 134 s for a 5 s test).
    /// Calm motion pauses them; the games themselves behave as they do under the system's Reduce Motion.
    static let uiTesting = ProcessInfo.processInfo.environment["OOPSY_UI_TESTING"] == "1"
    /// Reaction motions under Reduce Motion: rotations and flips become a gentle hop.
    static func adjust(_ m: AlphabetLoop.Motion) -> AlphabetLoop.Motion {
        guard enabled else { return m }
        switch m { case .spin, .flip, .shake, .wiggle: return .hop; default: return m }
    }
}
