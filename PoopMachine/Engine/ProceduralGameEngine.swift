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

    static func generate(_ rng: inout SeededRandom) -> Palette {
        func frac(_ x: Double) -> Double { x - floor(x) }
        let base = rng.double()
        let start = rng.double()
        let randomStyle = rng.int(0..<4)
        let style = LaunchOptions.paletteStyle ?? randomStyle
        let bg: [Color]
        let dark: Bool
        var sat = 0.85, bri = 1.0
        var hueStart = start, hueSpan = 1.0
        switch style {
        case 0: // night sky: rainbow toys on deep color
            bg = [Color(hue: base, saturation: 0.75, brightness: 0.22), Color(hue: frac(base + 0.12), saturation: 0.8, brightness: 0.38)]
            dark = true
        case 1: // pastel day
            bg = [Color(hue: base, saturation: 0.22, brightness: 1.0), Color(hue: frac(base + 0.1), saturation: 0.35, brightness: 0.96)]
            dark = false
            sat = 0.9; bri = 0.92
        case 2: // bold: accents from the opposite side of the color wheel for contrast
            bg = [Color(hue: base, saturation: 0.85, brightness: 0.75), Color(hue: frac(base + 0.08), saturation: 0.95, brightness: 0.5)]
            dark = true
            sat = 0.7; hueStart = base + 0.25; hueSpan = 0.5
        default: // deep sea / sunset
            bg = [Color(hue: base, saturation: 0.6, brightness: 0.12), Color(hue: frac(base - 0.08), saturation: 0.7, brightness: 0.28)]
            dark = true
        }
        var swatches = (0..<8).map { i in Swatch(h: frac(hueStart + hueSpan * Double(i) / 8), s: sat, b: bri) }
        swatches.shuffle(using: &rng)
        return Palette(background: bg, swatches: swatches, isDark: dark)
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
        let c = config(index: index, sessionSeed: sessionSeed)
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

    static func config(index: Int, sessionSeed: UInt64) -> GameConfig {
        var rng = SeededRandom(seed: SeededRandom.mix(sessionSeed, UInt64(bitPattern: Int64(index))))
        let template = LaunchOptions.forcedTemplate ?? Self.template(for: index, sessionSeed: sessionSeed)
        let palette = Palette.generate(&rng)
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
