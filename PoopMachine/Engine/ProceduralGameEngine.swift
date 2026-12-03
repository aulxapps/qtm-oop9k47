import SwiftUI

// MARK: - Deterministic randomness (SplitMix64)

/// Same seed → same game, so swiping back shows exactly the card you left.
struct SeededRandom: RandomNumberGenerator {
    private var state: UInt64

    init(seed: UInt64) { state = seed }

    mutating func next() -> UInt64 {
        state &+= 0x9E37_79B9_7F4A_7C15
        var z = state
        z = (z ^ (z >> 30)) &* 0xBF58_476D_1CE4_E5B9
        z = (z ^ (z >> 27)) &* 0x94D0_49BB_1331_11EB
        return z ^ (z >> 31)
    }

    mutating func double() -> Double { Double(next() >> 11) / Double(UInt64(1) << 53) }
    mutating func range(_ a: Double, _ b: Double) -> Double { b > a ? a + (b - a) * double() : a }
    mutating func cg(_ a: CGFloat, _ b: CGFloat) -> CGFloat { CGFloat(range(Double(a), Double(b))) }
    mutating func int(_ r: Range<Int>) -> Int { r.isEmpty ? r.lowerBound : Int.random(in: r, using: &self) }
    mutating func chance(_ p: Double) -> Bool { double() < p }
    mutating func pick<T>(_ items: [T]) -> T { items[int(0..<items.count)] }

    static func mix(_ a: UInt64, _ b: UInt64) -> UInt64 {
        var r = SeededRandom(seed: a ^ (b &* 0xD6E8_FEB8_6659_FD93))
        _ = r.next()
        return r.next()
    }
}

// MARK: - Building blocks

enum GameTemplate: Int, CaseIterable {
    case bubblePop, piano, peekaboo, fingerPaint, balloon, soundboard, shapeCatcher, spinningWheel
    case fireworks, flush, monster, jelly, kaleidoscope, bath
    case abc, counting, colorsShapes
    case chainPop, spaceZoom, dinoStomp, animalSafari
    case lockedTeaser
    // Added after lockedTeaser so existing raw values (used by the screenshot workflows) stay put.
    case traceLetters, shadowMatch, colorSort, bodyParts, feelings

    /// Templates that appear in the normal shuffled feed.
    static var playable: [GameTemplate] { allCases.filter { $0 != .lockedTeaser } }
}

struct Swatch {
    let h: Double, s: Double, b: Double
    var color: Color { Color(hue: h, saturation: s, brightness: b) }
    func lighter(_ amt: Double = 0.25) -> Color { Color(hue: h, saturation: max(0, s - amt), brightness: min(1, b + amt)) }
    func darker(_ amt: Double = 0.25) -> Color { Color(hue: h, saturation: min(1, s + 0.05), brightness: max(0, b - amt)) }
}

struct Palette {
    let background: [Color]
    let swatches: [Swatch]
    let isDark: Bool

    func swatch(_ i: Int) -> Swatch { swatches[((i % swatches.count) + swatches.count) % swatches.count] }
    func color(_ i: Int) -> Color { swatch(i).color }
    var foreground: Color { isDark ? .white : Color(white: 0.15) }

    /// Every game has its own soft background colour (no reds, blacks or dark blues), so swiping
    /// always feels like stepping into a new room. A small per-card hue wobble keeps repeats fresh.
    /// (top hue, top saturation, bottom hue, bottom saturation, brightness, dark?) by template raw value.
    private static let roomColors: [(Double, Double, Double, Double, Double, Bool)] = [
        (0.55, 0.22, 0.52, 0.34, 1.00, false), // bubblePop: sky blue
        (0.42, 0.22, 0.45, 0.34, 0.97, false), // piano: mint
        (0.15, 0.30, 0.12, 0.38, 1.00, false), // peekaboo: lemon
        (0.11, 0.10, 0.09, 0.20, 1.00, false), // fingerPaint: cream
        (0.58, 0.16, 0.60, 0.28, 1.00, false), // balloon: baby blue
        (0.78, 0.16, 0.75, 0.28, 1.00, false), // soundboard: lilac
        (0.07, 0.22, 0.06, 0.32, 1.00, false), // shapeCatcher: peach
        (0.48, 0.28, 0.50, 0.38, 0.97, false), // spinningWheel: aqua
        (0.74, 0.40, 0.84, 0.36, 0.78, true),  // fireworks: dusk lavender
        (0.47, 0.20, 0.44, 0.30, 1.00, false), // flush: seafoam
        (0.25, 0.28, 0.28, 0.38, 0.97, false), // monster: pistachio
        (0.92, 0.14, 0.90, 0.24, 1.00, false), // jelly: bubblegum
        (0.65, 0.18, 0.68, 0.28, 1.00, false), // kaleidoscope: periwinkle
        (0.52, 0.22, 0.55, 0.36, 1.00, false), // bath: light aqua
        (0.13, 0.18, 0.16, 0.28, 1.00, false), // abc: buttercream
        (0.33, 0.18, 0.36, 0.28, 0.98, false), // counting: light green
        (0.09, 0.20, 0.10, 0.30, 1.00, false), // colorsShapes: apricot
        (0.73, 0.14, 0.70, 0.24, 1.00, false), // chainPop: lavender
        (0.70, 0.40, 0.78, 0.44, 0.74, true),  // spaceZoom: dusk violet
        (0.30, 0.20, 0.27, 0.30, 0.97, false), // dinoStomp: sage
        (0.12, 0.20, 0.14, 0.32, 1.00, false), // animalSafari: honey sand
        (0.60, 0.04, 0.58, 0.09, 0.97, false), // lockedTeaser: silver
        (0.53, 0.12, 0.55, 0.22, 1.00, false), // traceLetters: ice blue
        (0.38, 0.14, 0.40, 0.24, 1.00, false), // shadowMatch: mint cream
        (0.12, 0.06, 0.10, 0.12, 1.00, false), // colorSort: soft cream
        (0.56, 0.14, 0.50, 0.24, 1.00, false), // bodyParts: light sky
        (0.85, 0.11, 0.80, 0.20, 1.00, false), // feelings: soft lilac pink
    ]

    /// Base hue of this card's room colour (games with their own scenery tint it with this).
    let roomHue: Double

    static func generate(_ rng: inout SeededRandom, template: GameTemplate) -> Palette {
        func frac(_ x: Double) -> Double { x - floor(x) }
        let room = roomColors[min(template.rawValue, roomColors.count - 1)]
        let wobble = rng.range(-0.015, 0.015)
        let bg = [Color(hue: frac(room.0 + wobble), saturation: room.1, brightness: room.4),
                  Color(hue: frac(room.2 + wobble), saturation: room.3, brightness: room.4 * 0.97)]
        let start = rng.double()
        var swatches = (0..<8).map { i in Swatch(h: frac(start + Double(i) / 8), s: room.5 ? 0.7 : 0.85, b: room.5 ? 1.0 : 0.95) }
        swatches.shuffle(using: &rng)
        return Palette(background: bg, swatches: swatches, isDark: room.5, roomHue: frac(room.0 + wobble))
    }
}

struct MusicalScale {
    let root: Int
    let intervals: [Int]

    func midi(_ degree: Int) -> Int {
        let n = intervals.count
        let octave = Int(floor(Double(degree) / Double(n)))
        let idx = ((degree % n) + n) % n
        return root + intervals[idx] + 12 * octave
    }
}

enum CharacterTheme: CaseIterable {
    case poopParty, farm, pets, ocean, jungle, space, fruit, vehicles, sillyFaces, bugs

    var emojis: [String] {
        switch self {
        case .poopParty: return ["💩", "😂", "🤪", "🦄", "🌈", "⭐️", "🎈"]
        case .farm: return ["🐮", "🐷", "🐑", "🐔", "🐴", "🦆", "🐸"]
        case .pets: return ["🐶", "🐱", "🐰", "🐹", "🐦", "🐢"]
        case .ocean: return ["🐳", "🐬", "🐙", "🐠", "🦀", "🐢"]
        case .jungle: return ["🦁", "🐵", "🐘", "🦒", "🐯", "🦜"]
        case .space: return ["🚀", "🌟", "🪐", "🌙", "👽", "☀️"]
        case .fruit: return ["🍓", "🍌", "🍉", "🍒", "🍍", "🥝", "🍊"]
        case .vehicles: return ["🚗", "🚒", "🚜", "🚂", "🚁", "🚌"]
        case .sillyFaces: return ["😂", "🤪", "😜", "🥳", "😆", "😝", "🤩"]
        case .bugs: return ["🐞", "🐝", "🦋", "🐛", "🐌", "🐜"]
        }
    }
}

/// Everything a mini-game needs to build one unique variation.
struct GameConfig {
    let index: Int
    let seed: UInt64
    let template: GameTemplate
    let palette: Palette
    let theme: CharacterTheme
    let characters: [String]
    let scale: MusicalScale
    let instrument: Instrument
    let variant: Int          // template-specific layout/behaviour switch (0..<12)
    let speed: Double         // 0.75...1.25
    let silliness: Double     // 0.25...1.0: how often toots and giggles appear
}

// MARK: - Engine

/// Mixes 8 templates × 4 palette styles × 10 character themes × 5 keys × 3 scales × 3 instruments ×
/// 12 layout variants × continuous speed/hue values → thousands of distinct cards.
enum ProceduralGameEngine {

    static func makeGame(index: Int, sessionSeed: UInt64) -> MiniGame {
        make(config(index: index, sessionSeed: sessionSeed))
    }

    /// Library entry point: a specific game, chosen directly by the child (fresh variation each visit).
    static func makeGame(template: GameTemplate, seed: UInt64 = UInt64.random(in: 1...UInt64.max)) -> MiniGame {
        make(config(index: 0, sessionSeed: seed, forcedTemplate: template))
    }

    private static func make(_ c: GameConfig) -> MiniGame {
        switch c.template {
        case .bubblePop: return BubblePopGame(config: c)
        case .piano: return PianoGame(config: c)
        case .peekaboo: return PeekabooGame(config: c)
        case .fingerPaint: return FingerPaintGame(config: c)
        case .balloon: return BalloonGame(config: c)
        case .soundboard: return SoundboardGame(config: c)
        case .shapeCatcher: return ShapeCatcherGame(config: c)
        case .spinningWheel: return SpinningWheelGame(config: c)
        case .fireworks: return FireworksGame(config: c)
        case .flush: return FlushGame(config: c)
        case .monster: return MonsterGame(config: c)
        case .jelly: return JellyGame(config: c)
        case .kaleidoscope: return KaleidoscopeGame(config: c)
        case .bath: return BathGame(config: c)
        case .abc: return ABCGame(config: c)
        case .counting: return CountingGame(config: c)
        case .colorsShapes: return ColorsShapesGame(config: c)
        case .chainPop: return ChainPopGame(config: c)
        case .spaceZoom: return SpaceZoomGame(config: c)
        case .dinoStomp: return DinoStompGame(config: c)
        case .animalSafari: return AnimalSafariGame(config: c)
        case .lockedTeaser: return LockedTeaserGame(config: c)
        case .traceLetters: return TraceGame(config: c)
        case .shadowMatch: return ShadowMatchGame(config: c)
        case .colorSort: return ColorSortGame(config: c)
        case .bodyParts: return BodyPartsGame(config: c)
        case .feelings: return FeelingsGame(config: c)
        }
    }

    static func config(index: Int, sessionSeed: UInt64, forcedTemplate: GameTemplate? = nil) -> GameConfig {
        var rng = SeededRandom(seed: SeededRandom.mix(sessionSeed, UInt64(bitPattern: Int64(index))))
        let template = forcedTemplate ?? LaunchOptions.forcedTemplate ?? Self.template(for: index, sessionSeed: sessionSeed)
        let palette = Palette.generate(&rng, template: template)
        let theme = rng.pick(CharacterTheme.allCases)
        var characters = theme.emojis.shuffled(using: &rng)
        // It's the Poop Machine: the star of the show is always in the cast.
        if !characters.contains("💩") {
            characters.insert("💩", at: rng.int(0..<min(3, characters.count + 1)))
        }
        let silliness = rng.range(0.25, 1.0)
        let scales: [[Int]] = [[0, 2, 4, 7, 9], [0, 2, 4, 5, 7, 9, 11], [0, 3, 5, 7, 10]]
        let scale = MusicalScale(root: rng.pick([60, 62, 64, 65, 67]),
                                 intervals: rng.chance(0.6) ? scales[0] : rng.pick(scales))
        let instrument: Instrument = rng.chance(0.05 + 0.2 * silliness) ? .toot : (rng.chance(0.55) ? .xylophone : .bell)
        return GameConfig(index: index, seed: rng.next(), template: template, palette: palette, theme: theme,
                          characters: characters, scale: scale, instrument: instrument,
                          variant: rng.int(0..<12), speed: rng.range(0.75, 1.25), silliness: silliness)
    }

    /// Each block of cards contains every template once (shuffled), and two neighbouring
    /// cards never share a template, even across block boundaries.
    static func template(for index: Int, sessionSeed: UInt64) -> GameTemplate {
        if !AccessState.fullAccess {
            // Free version: the three free games in rotation, plus a "more games" card now and then.
            let m = ((index % 5) + 5) % 5
            if m == 4 { return .lockedTeaser }
            let free = AccessState.freeTemplates
            return free[((index % free.count) + free.count) % free.count]
        }
        let n = GameTemplate.playable.count
        let block = Int(floor(Double(index) / Double(n)))
        let pos = index - block * n
        var perm = permutation(block: block, sessionSeed: sessionSeed)
        let previousLast = permutation(block: block - 1, sessionSeed: sessionSeed)[n - 1]
        if perm[0] == previousLast { perm.swapAt(0, 1) }
        return perm[pos]
    }

    private static func permutation(block: Int, sessionSeed: UInt64) -> [GameTemplate] {
        var rng = SeededRandom(seed: SeededRandom.mix(sessionSeed ^ 0x5EED_B10C, UInt64(bitPattern: Int64(block))))
        return GameTemplate.playable.shuffled(using: &rng)
    }

    /// The sound a character makes when tapped.
    static func voice(for emoji: String, variant: Int) -> Sound {
        switch emoji {
        case "🐮": return .voice(.moo)
        case "🐷": return .voice(.oink)
        case "🐑": return .voice(.baa)
        case "🐔": return .voice(.cluck)
        case "🐴", "🦄": return .voice(.neigh)
        case "🦆": return .voice(.quack)
        case "🐸": return .voice(.ribbit)
        case "🐶": return .voice(.woof)
        case "🐱": return .voice(.meow)
        case "🐦", "🦜", "🐥": return .voice(.tweet)
        case "🦁", "🐯": return .voice(.roar)
        case "🐘": return .voice(.trumpet)
        case "🐝", "🐜", "🐛": return .voice(.buzz)
        case "🐳", "🐬", "🐠", "🐙", "🦀": return .voice(.bloop)
        case "🚗", "🚌", "🚜", "🚂": return .voice(.honk)
        case "🚒", "🚁": return .voice(.siren)
        case "🐵", "😂", "🤪", "😜", "😆", "😝": return .giggle(variant)
        case "💩": return variant % 2 == 0 ? .toot(variant) : .giggle(variant)
        default:
            let options: [Sound] = [.boing, .sparkle, .giggle(variant), .pop(variant), .toot(variant)]
            return options[abs(variant) % options.count]
        }
    }
}
