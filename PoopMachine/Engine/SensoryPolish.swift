import CoreGraphics
import Foundation

/// Phase 4 of the ChatGPT per-game review (art/review/chatgpt_game_review/phase4_sensory.txt): the 14 simple sensory
/// games get instant touch feedback, a squish on contact, sounds that never get annoying, endless replay and a calm
/// (Reduce Motion) version. The shared, pure pieces live here; scripts/check_phase4_sensory.py checks every game uses
/// them and PoopMachineTests/SensoryPolishTests.swift tests the numbers.
enum SensoryPolish {
    /// A squash-and-settle on contact: squashes to (sx, sy) over `down` seconds, then springs back to 1 over `up`
    /// seconds (a small overshoot of `overshoot` on the way). `t` is seconds since contact; nil = not squished.
    struct Squash: Equatable {
        var sx: CGFloat, sy: CGFloat, down: Double, up: Double, overshoot: CGFloat = 0
        func scale(at t: Double) -> CGSize {
            guard t >= 0 else { return CGSize(width: 1, height: 1) }
            if t < down {
                let u = CGFloat(t / down)
                return CGSize(width: 1 + (sx - 1) * u, height: 1 + (sy - 1) * u)
            }
            let u = min(1, (t - down) / up)
            guard u < 1 else { return CGSize(width: 1, height: 1) }
            // ease back with one gentle overshoot that dies away
            let k = CGFloat(1 - u)
            let bounce = CGFloat(sin(u * .pi)) * overshoot
            return CGSize(width: 1 + (sx - 1) * k * k - bounce * 0.5, height: 1 + (sy - 1) * k * k + bounce)
        }
        var total: Double { down + up }
    }

    /// At most `perSecond` events in any one second, and never two closer than `minGap` (seconds). Used for sounds and
    /// haptics so a smear of taps stays pleasant.
    struct Gate: Equatable {
        var perSecond: Int, minGap: Double
        private(set) var times: [Double] = []
        init(perSecond: Int, minGap: Double = 0) { self.perSecond = perSecond; self.minGap = minGap }
        mutating func allow(_ now: Double) -> Bool {
            times.removeAll { now - $0 >= 1 }
            if let last = times.last, now - last < minGap { return false }
            guard times.count < perSecond else { return false }
            times.append(now)
            return true
        }
    }

    /// Pitch variation, as a playback-rate multiplier in [lo, hi], from a 0…1 position (size, speed, height …).
    static func pitch(_ x: Double, lo: Double, hi: Double) -> Double { lo + (hi - lo) * min(1, max(0, x)) }

    /// C-major pentatonic steps (semitones above C4 = MIDI 60) up to `top` Hz; ChatGPT's pitch rule for chimes.
    static func pentatonic(upTo top: Double) -> [Int] {
        let steps = [0, 2, 4, 7, 9]
        var out: [Int] = []
        for oct in 0..<4 { for s in steps { let m = 60 + oct * 12 + s; if hz(m) <= top + 0.5 { out.append(m) } } }
        return out
    }
    static func hz(_ midi: Int) -> Double { 440 * pow(2, Double(midi - 69) / 12) }
    /// The pentatonic note for a 0…1 position (0 = lowest).
    static func note(_ x: Double, upTo top: Double) -> Int {
        let n = pentatonic(upTo: top)
        return n[min(n.count - 1, max(0, Int(min(1, max(0, x)) * Double(n.count))))]
    }

    /// Points to test along a finger's path so a fast smear never skips anything (spacing ≤ `step`).
    static func sweep(from a: CGPoint, to b: CGPoint, step: CGFloat) -> [CGPoint] {
        let d = hypot(b.x - a.x, b.y - a.y)
        let n = max(1, Int((d / max(1, step)).rounded(.up)))
        return (1...n).map { i in let u = CGFloat(i) / CGFloat(n); return CGPoint(x: a.x + (b.x - a.x) * u, y: a.y + (b.y - a.y) * u) }
    }

    // ChatGPT's numbers, per game (phase4_sensory.txt).
    static let bubblePopSquash = Squash(sx: 1.2, sy: 0.8, down: 0.05, up: 0.0)
    static let bubbleBurst: Double = 0.22, bubbleCalmFade: Double = 0.12
    static let chainSquash = Squash(sx: 1.15, sy: 1.15, down: 0.05, up: 0.04)
    static let chainStagger: Double = 0.065
    static let balloonSquash = Squash(sx: 0.92, sy: 1.12, down: 0.08, up: 0.18)
    static let jellyCalmDent: CGFloat = 8
    static let flushLand = Squash(sx: 1.25, sy: 0.7, down: 0.08, up: 0.22)
    static let soundboardSquash = Squash(sx: 1.18, sy: 0.78, down: 0.065, up: 0.215, overshoot: 0.08)
    static let pianoPress: CGFloat = 4, pianoSquash: CGFloat = 0.08, pianoRelease: Double = 0.11
    static let paintSquash = Squash(sx: 1.15, sy: 1, down: 0.06, up: 0.14)
    static let fireworksDragGap: Double = 0.18, fireworksDragDistance: CGFloat = 45
    static let kaleidoBloom = Squash(sx: 1.1, sy: 1.1, down: 0.1, up: 0.18)
    static let wheelPress: CGFloat = 0.97, wheelPointerBend: Double = 12 * .pi / 180, wheelPointerBack: Double = 0.09
    static let rocketBonk = Squash(sx: 1.15, sy: 0.85, down: 0.05, up: 0.22)
    static let peekCover = Squash(sx: 1, sy: 0.85, down: 0.06, up: 0.18)
    static let peekReveal: Double = 2.5, peekGiggleGap: Double = 0.5
    static let dinoLand = Squash(sx: 1.2, sy: 0.75, down: 0.06, up: 0.3)
}
