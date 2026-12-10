import CoreGraphics
import Foundation

/// Phase 5 of the ChatGPT review (art/review/chatgpt_game_review/phase5_plan.txt): the last 32 games get a
/// "meaningful moment" — each successful action makes the thing the child acted on react with its own funny, 3D
/// reaction (ChatGPT's numbers), and a calm (Reduce Motion) version that only fades a soft highlight.
/// Pure: the table and the timing rules. Kit/Phase5Reactions.swift turns a reaction into SpriteKit actions.
/// Checked by scripts/check_phase5_polish.py and PoopMachineTests/Phase5PolishTests.swift.
enum Phase5Polish {
    enum Extra: String, Equatable { case none, bubbles, droplets, flip }

    struct Reaction: Equatable {
        var hop: CGFloat = 0          // pt up and back, per hop
        var hops = 1
        var sink: CGFloat = 0         // pt down first (beach: sinks into the sand, then pops up)
        var tilt: Double = 0          // degrees, alternating ±
        var tilts = 1
        var shakeX: CGFloat = 0       // pt sideways, alternating ±
        var shakes = 0
        var sx: CGFloat = 1           // squash / stretch at the peak (1 = none)
        var sy: CGFloat = 1
        var duration: Double = 0.4    // the whole reaction, seconds
        var calmFade: Double = 0.18   // calm: a soft highlight fades in and out over this
        var extra: Extra = .none
    }

    /// ChatGPT's reaction for each game, keyed by game id.
    static let reactions: [String: Reaction] = [
        // Learning adventures
        "numberIsland": .init(hop: 12, tilt: 8, tilts: 2, sx: 1.10, sy: 0.88, duration: 0.4, calmFade: 0.18),
        "colourLab": .init(sx: 1.15, sy: 0.92, duration: 0.45, calmFade: 0.25, extra: .bubbles),
        "shapeFactory": .init(hop: 16, tilt: 6, tilts: 1, sx: 1.0, sy: 0.88, duration: 0.35, calmFade: 0.15),
        "littleSupermarket": .init(hop: 6, tilt: 12, tilts: 1, sx: 1.0, sy: 0.92, duration: 0.3, calmFade: 0.15),
        "patternRailway": .init(tilt: 7, tilts: 3, shakeX: 20, shakes: 1, sx: 0.92, sy: 1.0, duration: 0.45, calmFade: 0.15),
        "numberConstruction": .init(tilt: 10, tilts: 2, shakeX: 5, shakes: 2, sx: 1.0, sy: 0.9, duration: 0.4, calmFade: 0.18),
        "puzzleKingdom": .init(hop: 10, tilt: 8, tilts: 1, sx: 1.0, sy: 0.94, duration: 0.35, calmFade: 0.12),
        "shadowTheatre": .init(tilt: 10, tilts: 1, shakeX: 12, shakes: 1, sx: 1.08, sy: 1.08, duration: 0.4, calmFade: 0.2),
        "memoryMansion": .init(tilt: 10, tilts: 1, duration: 0.4, calmFade: 0.15, extra: .flip),
        "musicalRainbow": .init(tilt: 6, tilts: 2, sx: 1.0, sy: 1.08, duration: 0.35, calmFade: 0.18),
        "animalOrchestra": .init(hop: 12, tilt: 10, tilts: 2, sx: 1.0, sy: 0.88, duration: 0.4, calmFade: 0.18),
        "buildARobot": .init(hop: 8, hops: 2, tilt: 8, tilts: 2, sx: 1.0, sy: 0.94, duration: 0.65, calmFade: 0.15),
        // Immersive discovery worlds
        "animalKingdom": .init(tilt: 12, tilts: 1, shakeX: 10, shakes: 1, sx: 1.0, sy: 0.92, duration: 0.45, calmFade: 0.2),
        "oceanParadise": .init(tilt: 10, tilts: 2, shakeX: 12, shakes: 1, sx: 1.0, sy: 0.9, duration: 0.5, calmFade: 0.2, extra: .bubbles),
        "constructionParadise": .init(hop: 8, tilt: 5, tilts: 1, sx: 1.0, sy: 0.9, duration: 0.35, calmFade: 0.18),
        "bubbleUniverse": .init(shakeX: 8, shakes: 1, sx: 1.25, sy: 0.8, duration: 0.18, calmFade: 0.15),
        "snowWonderland": .init(tilt: 6, tilts: 4, shakeX: 10, shakes: 2, sx: 1.0, sy: 0.92, duration: 0.4, calmFade: 0.18),
        "miniatureAirport": .init(hop: 8, tilt: 6, tilts: 1, sx: 1.0, sy: 0.92, duration: 0.4, calmFade: 0.18),
        "interactiveDollhouse": .init(hop: 6, hops: 2, tilt: 8, tilts: 1, sx: 1.0, sy: 0.92, duration: 0.35, calmFade: 0.18),
        "magicalBeach": .init(hop: 12, sink: 5, tilt: 6, tilts: 2, sx: 1.0, sy: 0.9, duration: 0.4, calmFade: 0.2),
        "puppetTheatre": .init(hop: 10, tilt: 15, tilts: 1, shakeX: 6, shakes: 2, sx: 1.0, sy: 0.9, duration: 0.5, calmFade: 0.18),
        "animalFashionStudio": .init(hop: 10, tilt: 12, tilts: 2, sx: 1.0, sy: 0.92, duration: 0.5, calmFade: 0.15),
        "robotWorkshop": .init(hop: 8, tilt: 10, tilts: 1, sx: 1.0, sy: 0.92, duration: 0.35, calmFade: 0.18),
        "pirateIsland": .init(hop: 18, tilt: 12, tilts: 1, sx: 1.0, sy: 0.9, duration: 0.45, calmFade: 0.2),
        "spaceStation": .init(hop: 10, tilt: 8, tilts: 1, sx: 1.0, sy: 0.92, duration: 0.5, calmFade: 0.18),
        "fantasyCastle": .init(hop: 6, tilt: 8, tilts: 1, sx: 1.0, sy: 1.10, duration: 0.45, calmFade: 0.2),
        "happyFarm": .init(hop: 10, hops: 2, tilt: 8, tilts: 2, sx: 1.0, sy: 0.88, duration: 0.45, calmFade: 0.18),
        // Creative and sensory worlds
        "musicalWaterPark": .init(sx: 1.0, sy: 1.10, duration: 0.4, calmFade: 0.2, extra: .droplets),
        "toyWorkshop": .init(hop: 12, tilt: 10, tilts: 2, sx: 1.0, sy: 0.92, duration: 0.5, calmFade: 0.15),
        "paintStudio": .init(tilt: 15, tilts: 1, shakeX: 8, shakes: 1, duration: 0.4, calmFade: 0.18),
        // Original games (SwiftUI Canvas): bath and monster use these numbers in their own draw code
        "bath": .init(tilt: 8, tilts: 2, sx: 1.0, sy: 0.9, duration: 0.4, calmFade: 0.18),
        "monster": .init(sx: 1.18, sy: 1.0, duration: 0.5, calmFade: 0.15),
    ]

    /// The 32 Phase 5 games.
    static var games: [String] { reactions.keys.sorted() }

    /// One beat of the reaction at `t` seconds in: (dx, dy, rotation radians, scaleX, scaleY). Rests outside it.
    static func pose(_ r: Reaction, at t: Double) -> (dx: CGFloat, dy: CGFloat, rot: Double, sx: CGFloat, sy: CGFloat) {
        guard t >= 0, t < r.duration, r.duration > 0 else { return (0, 0, 0, 1, 1) }
        let u = t / r.duration
        let fade = 1 - u
        var dy: CGFloat = 0
        if r.sink > 0, u < 0.25 { dy = -r.sink * CGFloat(sin(u / 0.25 * .pi)) }
        else if r.hop > 0 { let v = r.sink > 0 ? (u - 0.25) / 0.75 : u; dy = r.hop * CGFloat(abs(sin(v * Double(max(1, r.hops)) * .pi))) }
        let rot = r.tilts > 0 ? sin(u * Double(r.tilts) * 2 * .pi) * r.tilt * .pi / 180 * fade : 0
        let dx = r.shakes > 0 ? r.shakeX * CGFloat(sin(u * Double(r.shakes) * 2 * .pi)) * CGFloat(fade) : 0
        let k = CGFloat(sin(u * .pi))
        return (dx, dy, rot, 1 + (r.sx - 1) * k, 1 + (r.sy - 1) * k)
    }

    /// Calm (Reduce Motion): only the highlight's opacity changes — up and back down within `calmFade`.
    static func calmGlow(_ r: Reaction, at t: Double) -> Double {
        guard t >= 0, t < r.calmFade * 2, r.calmFade > 0 else { return 0 }
        return t < r.calmFade ? t / r.calmFade : 1 - (t - r.calmFade) / r.calmFade
    }

    // ChatGPT's shared rules
    static let maxEffectsPerSecond = 4
    static let maxSimultaneousEffects = 3
    static let oopsyGap: Double = 8          // an Oopsy reaction at most once every 8 s
    static let oopsyMaxLength: Double = 0.8  // and never longer than 800 ms

    /// Effects gate: at most 4 a second and 3 at once; extra ones are dropped, never queued.
    struct EffectGate {
        private var starts: [Double] = []
        private var lengths: [Double] = []
        mutating func allow(at t: Double, length: Double) -> Bool {
            var keep: [(Double, Double)] = []
            for (s, l) in zip(starts, lengths) where t - s < 1 || t < s + l { keep.append((s, l)) }
            starts = keep.map { $0.0 }; lengths = keep.map { $0.1 }
            let lastSecond = starts.filter { t - $0 < 1 }.count
            let playing = zip(starts, lengths).filter { t < $0 + $1 }.count
            guard lastSecond < maxEffectsPerSecond, playing < maxSimultaneousEffects else { return false }
            starts.append(t); lengths.append(length)
            return true
        }
    }
}
