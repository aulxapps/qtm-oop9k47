import Foundation
import CoreGraphics

/// Ultimate Poop Machine (`ultimatePoopMachine`), the bespoke flagship (owner, 6 Dec 2026): feed real food into the
/// hopper, turn the crank to churn it, a friendly poop plops out of the chute, drag it to the toilet and flush it.
/// Pure rules and layout here (unit-tested); UltimatePoopMachineScene only draws and animates them.
/// The earlier version on the shared steps kit is in git history (before this commit).
enum PoopMachineGame {
    /// Foods the machine eats (bundled art obj_<word>).
    static let foods = ["apple", "banana", "carrot", "corn", "cheese"]
    static let standIns: [String: String] = ["apple": "🍎", "banana": "🍌", "carrot": "🥕", "corn": "🌽", "cheese": "🧀"]
    /// Foods per poop, crank needed per poop (radians: one and a half turns), poops per round.
    static let capacity = 3
    static let churnNeeded: Double = 3 * .pi
    static let poopsPerRound = 3
    /// Machine skins, one per round (bundled art).
    static let skins = ["machine_classic", "machine_turbo", "machine_rainbow"]

    enum Phase: Equatable { case hungry, full, ready }

    struct State: Equatable {
        var fed = 0
        var churn: Double = 0
        var waiting = 0            // poops out of the chute, not yet flushed
        var flushed = 0            // this round
        var rounds = 0
        var phase: Phase { fed >= PoopMachineGame.capacity ? (churn >= PoopMachineGame.churnNeeded ? .ready : .full) : .hungry }

        /// A food dropped in the hopper. Refused (false) when the tummy is already full: the child is told to crank.
        mutating func feed() -> Bool {
            guard fed < PoopMachineGame.capacity else { return false }
            fed += 1
            return true
        }

        /// The crank turned by `angle` radians (either direction counts). Turning an empty machine only rattles it.
        /// Returns true when this turn makes a poop come out (the tummy then empties for the next feed).
        mutating func crank(_ angle: Double) -> Bool {
            guard fed >= PoopMachineGame.capacity else { return false }
            churn += abs(angle)
            guard churn >= PoopMachineGame.churnNeeded else { return false }
            fed = 0; churn = 0; waiting += 1
            return true
        }

        /// A poop dropped in the toilet. Returns true when that finishes the round (then a new round starts).
        mutating func flush() -> Bool {
            guard waiting > 0 else { return false }
            waiting -= 1; flushed += 1
            guard flushed >= PoopMachineGame.poopsPerRound else { return false }
            flushed = 0; rounds += 1
            return true
        }

        /// 0…1 progress of the churn (gears, tummy light) once the machine is full.
        var churnProgress: Double { fed >= PoopMachineGame.capacity ? min(1, churn / PoopMachineGame.churnNeeded) : 0 }
    }

    /// Layout in scene coordinates (origin at the centre, y up) for a window of `size`. Works from narrow iPhone
    /// portrait to iPad landscape: everything is a fraction of the window and of the machine's side.
    struct Layout: Equatable {
        let machine: CGPoint, machineSide: CGFloat
        let hopper: CGRect
        let crank: CGPoint, crankSide: CGFloat
        let chute: CGPoint
        let toilet: CGPoint, toiletSide: CGFloat
        let foodSpawn: [CGPoint], foodSide: CGFloat
    }
    static func layout(_ s: CGSize) -> Layout {
        let W = s.width, H = s.height
        let side = min(W * 0.58, H * 0.42)
        let m = CGPoint(x: W * 0.06, y: H * 0.08)
        let hop = CGRect(x: m.x - side * 0.32, y: m.y + side * 0.18, width: side * 0.64, height: side * 0.42)   // generous drop zone
        let toiletSide = min(W, H) * 0.27
        let foodSide = min(W, H) * 0.12
        let spawn = (0..<4).map { CGPoint(x: W * (0.12 + 0.09 * CGFloat($0)), y: -H * 0.28) }
        return Layout(machine: m, machineSide: side, hopper: hop,
                      crank: CGPoint(x: m.x + side * 0.56, y: m.y - side * 0.02), crankSide: side * 0.34,
                      chute: CGPoint(x: m.x - side * 0.42, y: m.y - side * 0.36),
                      toilet: CGPoint(x: -W * 0.30, y: -H * 0.33), toiletSide: toiletSide,
                      foodSpawn: spawn, foodSide: foodSide)
    }

    /// Smallest signed angle from a to b (−π…π), for turning the crank with a finger.
    static func angleDelta(_ a: Double, _ b: Double) -> Double {
        var d = b - a
        while d > .pi { d -= 2 * .pi }
        while d < -.pi { d += 2 * .pi }
        return d
    }
}
