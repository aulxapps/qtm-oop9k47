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
    /// Frame counts of the optional 3D clips (art/handoff/flagship_assets.csv). A clip plays only when every frame
    /// <clip>_00..<count-1> is bundled; a partial delivery never plays (the procedural motion runs instead).
    static let clipFrames: [String: Int] = ["upm_machine_wobble": 12, "upm_hopper_chomp": 8, "upm_poop_plop": 8, "upm_toilet_swirl": 12]
    /// With the single 3D machine body, each round still looks new: a gentle pastel tint per round (none, soft blue,
    /// light green, cream), RGB 0…1, blended lightly so the art stays recognisable.
    static let bodyTints: [(r: Double, g: Double, b: Double)?] = [nil, (0.78, 0.90, 1.0), (0.80, 0.95, 0.84), (1.0, 0.95, 0.84)]
    static let bodyTintBlend: Double = 0.22
    static func bodyTint(round: Int) -> (r: Double, g: Double, b: Double)? { bodyTints[((round % bodyTints.count) + bodyTints.count) % bodyTints.count] }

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
    /// Mirrors PlaygroundScene's physics bounds: the play area is CGRect(−W/2, −H/2 + 20, W, H − 110), so its top edge
    /// is H/2 − 90 and its floor −H/2 + 20 (checked by scripts/check_ultimatePoopMachine.py). A food's body is a circle of
    /// radius 0.42 × its smaller side, at most `foodRadiusFactor × foodSide`.
    static let playTopInset: CGFloat = 90, playFloorInset: CGFloat = 20, foodRadiusFactor: CGFloat = 0.42
    /// Highest point a dragged food's centre can physically reach in a window of height H.
    static func foodCeiling(_ s: CGSize) -> CGFloat { s.height / 2 - playTopInset - foodRadiusFactor * min(s.width, s.height) * 0.12 }
    /// How much of the hopper's height a dragged food's centre can actually reach (0 = unreachable).
    static func hopperReach(_ L: Layout, _ s: CGSize) -> CGFloat { max(0, min(L.hopper.maxY, foodCeiling(s)) - L.hopper.minY) }

    static func layout(_ s: CGSize) -> Layout {
        let W = s.width, H = s.height
        // Portrait / iPad: the machine sits slightly above centre. In short windows (iPhone landscape, small Split
        // View) the hopper would rise above the reachable ceiling, so the machine moves down until the whole hopper
        // (top at +0.60 × side) is reachable, and shrinks only if it would otherwise sink through the floor.
        let ceiling = foodCeiling(s) - 4, floor = -H / 2 + playFloorInset
        let side = min(W * 0.58, H * 0.42, (ceiling - floor) / 1.10)
        let m = CGPoint(x: W * 0.06, y: min(H * 0.08, ceiling - side * 0.60))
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

    // MARK: Optional flagship art (art/handoff/flagship_assets.csv): hopper lid + chomp clip, flush handle

    /// Canvas sizes and clear margin of the optional sprites, exactly as specified (24 px transparent margin).
    static let lidCanvas = CGSize(width: 512, height: 320), handleCanvas = CGSize(width: 256, height: 256), artMargin: CGFloat = 24
    /// The chomp clip plays only when all of upm_hopper_chomp_00..07 are bundled (never a stuttering partial clip).
    static let lidChompFrames = 8
    /// Largest lid lift, and the smallest touch target (pt) for anything a child taps.
    static let lidMaxOpen: CGFloat = 0.6, minTouch: CGFloat = 44

    /// Where the optional pieces sit. The lid is visual only (never a touch target): its content spans the hopper drop
    /// zone's width and fills its top band, hinged at the content's bottom-left. The handle sits on the toilet's
    /// upper right and is tappable (the same flush as the VoiceOver action), with at least a 44 pt target.
    struct Extras: Equatable {
        let lidHinge: CGPoint, lidSize: CGSize, lidAnchor: CGPoint
        /// How far the lid may lift (radians) so its free corner stays below the top bar; 0 when there is no room.
        let lidOpenAngle: CGFloat
        let handle: CGPoint, handleSide: CGFloat, handleHitRadius: CGFloat
    }

    static func extras(_ L: Layout, _ s: CGSize) -> Extras {
        let cw = lidCanvas.width - 2 * artMargin, ch = lidCanvas.height - 2 * artMargin
        let k = L.hopper.width / cw                                       // points per pixel
        let w = L.hopper.width, h = ch * k                                // the lid's visible content
        let hinge = CGPoint(x: L.hopper.minX, y: L.hopper.maxY - h)       // content top = hopper top (already reachable)
        // Rotating about the hinge, the free corner rises to r·sin(base + a); keep it below the top bar.
        let room = s.height / 2 - playTopInset - hinge.y
        let r = hypot(w, h), base = atan2(h, w)
        let open = room >= r ? lidMaxOpen : max(0, min(lidMaxOpen, asin(max(-1, min(1, room / r))) - base))
        let hs = L.toiletSide / 3                                         // 256 of the toilet's 768 px canvas
        return Extras(lidHinge: hinge, lidSize: CGSize(width: lidCanvas.width * k, height: lidCanvas.height * k),
                      lidAnchor: CGPoint(x: artMargin / lidCanvas.width, y: artMargin / lidCanvas.height), lidOpenAngle: open,
                      handle: CGPoint(x: L.toilet.x + L.toiletSide * 0.40, y: L.toilet.y + L.toiletSide * 0.28),
                      handleSide: hs, handleHitRadius: max(minTouch / 2, hs * 0.6))
    }

    /// True only when every frame 0..<count is available.
    static func completeClip(_ count: Int, has: (Int) -> Bool) -> Bool { count > 0 && (0..<count).allSatisfy(has) }

    /// Smallest signed angle from a to b (−π…π), for turning the crank with a finger.
    static func angleDelta(_ a: Double, _ b: Double) -> Double {
        var d = b - a
        while d > .pi { d -= 2 * .pi }
        while d < -.pi { d += 2 * .pi }
        return d
    }
}

extension PoopMachineGame {
    /// Phase 2 polish (art/review/chatgpt_game_review/phase2_flagships.txt): lights chase while the full machine churns,
    /// the poop squashes as it lands, the machine gives one final bounce and the reveal is held before the next churn.
    enum Polish {
        /// Which tummy light glows brightest while a full machine is churning (it runs round three times per poop);
        /// nil when the machine is not churning.
        static func chase(progress: Double) -> Int? {
            guard progress > 0, progress < 1 else { return nil }
            return min(capacity - 1, Int(progress * Double(capacity * 3)) % capacity)
        }
        static let chaseScale: CGFloat = 1.3
        /// The poop lands this long after it leaves the chute, and squashes by this much.
        static let landAfter: TimeInterval = 0.45
        static let landSquash: CGFloat = 0.12
        /// The machine's final hop, as a share of its size.
        static let finalBounce: CGFloat = 0.03
        /// The reveal is held: cranking does not churn again until this long after a plop.
        static let revealHold: TimeInterval = 1.8
        static func churns(now: TimeInterval, revealUntil: TimeInterval) -> Bool { now >= revealUntil }
    }
}
