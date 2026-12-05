import CoreGraphics
import Foundation

// Developer-only PROTOTYPES (not in the approved 63-game catalogue; see docs/PROTOTYPES.md).
// Three original toddler mechanics: Dot-to-Dot, Finger Maze, Heavy and Light. Rules and layouts live here so
// they can be unit-tested and mirrored line for line by scripts/check_prototypes.py. No third-party code: the
// geometry (nearest point on a polyline, hit circles, a see-saw tilt) is standard maths written here.

private func p(_ x: CGFloat, _ y: CGFloat) -> CGPoint { CGPoint(x: x, y: y) }

/// Shared play area: a square canvas inside the safe area that never sits under the back button.
struct ProtoCanvas: Equatable {
    struct Insets: Equatable { var top: CGFloat, bottom: CGFloat, left: CGFloat, right: CGFloat }
    var safe = CGRect.zero
    var backButton = CGRect.zero
    var progress = CGPoint.zero               // the set's progress dots, beside the back button
    var center = CGPoint.zero
    var side: CGFloat = 300

    static func compute(width W: CGFloat, height H: CGFloat, insets ins: Insets) -> ProtoCanvas {
        var c = ProtoCanvas()
        c.safe = CGRect(x: -W / 2 + ins.left, y: -H / 2 + ins.bottom, width: W - ins.left - ins.right, height: H - ins.top - ins.bottom)
        c.backButton = CGRect(x: c.safe.minX + 14, y: c.safe.maxY - 10 - 72, width: 72, height: 72)
        c.progress = CGPoint(x: (c.backButton.maxX + 10 + c.safe.maxX - 10) / 2, y: c.backButton.midY)
        // Wide windows: the canvas fits beside the back button and may use the full height.
        let full = min(c.safe.width - 32, c.safe.height - 32, 640)
        if c.safe.midX - full / 2 >= c.backButton.maxX + 12 {
            c.side = full; c.center = CGPoint(x: c.safe.midX, y: c.safe.midY)
        } else {
            let top = c.backButton.minY - 10
            c.side = min(c.safe.width - 32, top - c.safe.minY - 32, 640)
            c.center = CGPoint(x: c.safe.midX, y: (c.safe.minY + top) / 2)
        }
        return c
    }

    /// Unit square (0…1, y up) → scene point.
    func point(_ u: CGPoint) -> CGPoint { CGPoint(x: center.x + (u.x - 0.5) * side, y: center.y + (u.y - 0.5) * side) }
}

// MARK: - Dot-to-Dot

/// One picture: dots joined in order, then back to the first. `fill` is the outline coloured in when finished
/// (the dots themselves unless a shape needs a different outline, e.g. the star).
struct DotPicture: Equatable {
    let word: String
    let dots: [CGPoint]
    let fill: [CGPoint]
    init(_ word: String, _ dots: [CGPoint], fill: [CGPoint]? = nil) { self.word = word; self.dots = dots; self.fill = fill ?? dots }
}

struct DotToDotGame {
    static let picturesPerSet = 6
    static let celebratePause: TimeInterval = 2.4
    static let hintAfter: TimeInterval = 4.0
    /// Easiest first: four dots, then five, then six.
    static let pictures: [DotPicture] = [
        DotPicture("kite", [p(0.5, 0.92), p(0.85, 0.55), p(0.5, 0.08), p(0.15, 0.55)]),
        DotPicture("house", [p(0.15, 0.10), p(0.85, 0.10), p(0.85, 0.55), p(0.5, 0.92), p(0.15, 0.55)]),
        DotPicture("star", [p(0.5, 0.92), p(0.241, 0.124), p(0.918, 0.616), p(0.082, 0.616), p(0.759, 0.124)],
                   fill: [p(0.5, 0.92), p(0.598, 0.615), p(0.918, 0.616), p(0.659, 0.428), p(0.759, 0.124), p(0.5, 0.312),
                          p(0.241, 0.124), p(0.341, 0.428), p(0.082, 0.616), p(0.402, 0.615)]),
        DotPicture("boat", [p(0.22, 0.10), p(0.78, 0.10), p(0.92, 0.36), p(0.52, 0.36), p(0.52, 0.92), p(0.08, 0.36)]),
        DotPicture("fish", [p(0.92, 0.50), p(0.56, 0.84), p(0.08, 0.82), p(0.30, 0.50), p(0.08, 0.18), p(0.56, 0.16)]),
        DotPicture("heart", [p(0.5, 0.68), p(0.74, 0.90), p(0.92, 0.62), p(0.5, 0.08), p(0.08, 0.62), p(0.26, 0.90)]),
    ]

    private(set) var index = 0                // pictures finished so far (the current picture cycles the table)
    private(set) var next = 0                 // the dot to join next
    private(set) var finishedAt: TimeInterval?
    private(set) var lastJoinAt: TimeInterval = 0
    private(set) var setsDone = 0

    var picture: DotPicture { Self.pictures[index % Self.pictures.count] }
    var finished: Bool { finishedAt != nil }
    var inSet: Int { index % Self.picturesPerSet }

    enum Touch: Equatable { case joined(Int), finished, notYet, none }

    mutating func start(at t: TimeInterval) { lastJoinAt = t }

    /// `dot` is the dot under the finger (nil = none). Only the next dot joins; a later dot gets a gentle
    /// "not yet" (the next one glows); an already-joined dot is simply ignored.
    mutating func touch(dot k: Int?, at t: TimeInterval) -> Touch {
        guard !finished, let k else { return .none }
        guard k == next else { return k > next ? .notYet : .none }
        next += 1; lastJoinAt = t
        if next == picture.dots.count { finishedAt = t; return .finished }
        return .joined(k)
    }

    func hintDue(at t: TimeInterval) -> Bool { !finished && t - lastJoinAt >= Self.hintAfter }

    enum Advance: Equatable { case wait, next, setDone }
    mutating func advance(at t: TimeInterval) -> Advance {
        guard let f = finishedAt, t - f >= Self.celebratePause else { return .wait }
        index += 1; next = 0; finishedAt = nil; lastJoinAt = t
        if index % Self.picturesPerSet == 0 { setsDone += 1; return .setDone }
        return .next
    }
}

struct DotLayout: Equatable {
    var canvas = ProtoCanvas()
    var dotRadius: CGFloat = 20
    var hitRadius: CGFloat = 34

    static func compute(width W: CGFloat, height H: CGFloat, insets: ProtoCanvas.Insets) -> DotLayout {
        var L = DotLayout()
        L.canvas = ProtoCanvas.compute(width: W, height: H, insets: insets)
        L.dotRadius = min(28, max(18, L.canvas.side * 0.045))
        L.hitRadius = max(34, L.dotRadius * 1.7)
        return L
    }

    func points(_ pic: DotPicture) -> [CGPoint] { pic.dots.map(canvas.point) }

    /// The dot under the finger: the nearest one within the hit radius.
    func dot(at q: CGPoint, in pic: DotPicture) -> Int? {
        let ds = points(pic).enumerated().map { ($0.offset, hypot($0.element.x - q.x, $0.element.y - q.y)) }
        guard let best = ds.min(by: { $0.1 < $1.1 }), best.1 <= hitRadius else { return nil }
        return best.0
    }
}

// MARK: - Finger Maze

/// A wide winding path in the unit square, from the toy (first point) to its home (last point).
struct MazePath: Equatable {
    let toy: String
    let home: String
    let points: [CGPoint]
    init(_ toy: String, _ home: String, _ points: [CGPoint]) { self.toy = toy; self.home = home; self.points = points }
}

struct FingerMazeGame {
    static let mazesPerSet = 5
    static let celebratePause: TimeInterval = 2.4
    static let stepFactor: CGFloat = 1.6           // the toy follows at most this many corridor half-widths per move
    static let backFactor: CGFloat = 3.0           // it may be led back this far
    static let mazes: [MazePath] = [
        MazePath("bunny", "carrot", [p(0.10, 0.20), p(0.35, 0.42), p(0.65, 0.50), p(0.90, 0.80)]),
        MazePath("teddy", "blanket", [p(0.10, 0.15), p(0.80, 0.20), p(0.85, 0.45), p(0.20, 0.55), p(0.15, 0.80), p(0.90, 0.85)]),
        MazePath("monkey", "banana", [p(0.10, 0.50), p(0.30, 0.85), p(0.50, 0.15), p(0.70, 0.85), p(0.90, 0.50)]),
        MazePath("duck", "boat", [p(0.15, 0.85), p(0.15, 0.20), p(0.85, 0.20), p(0.85, 0.85)]),
        MazePath("panda", "ball", [p(0.10, 0.10), p(0.90, 0.10), p(0.90, 0.90), p(0.15, 0.90), p(0.15, 0.40), p(0.60, 0.40), p(0.60, 0.65)]),
    ]

    private(set) var index = 0
    private(set) var progress: CGFloat = 0            // distance along the path, in scene points
    private(set) var finishedAt: TimeInterval?
    private(set) var setsDone = 0

    var maze: MazePath { Self.mazes[index % Self.mazes.count] }
    var finished: Bool { finishedAt != nil }
    var inSet: Int { index % Self.mazesPerSet }

    static func length(_ pts: [CGPoint]) -> CGFloat { zip(pts, pts.dropFirst()).reduce(0) { $0 + hypot($1.1.x - $1.0.x, $1.1.y - $1.0.y) } }

    static func point(at s: CGFloat, on pts: [CGPoint]) -> CGPoint {
        var left = max(0, s)
        for (a, b) in zip(pts, pts.dropFirst()) {
            let l = hypot(b.x - a.x, b.y - a.y)
            if left <= l, l > 0 { let u = left / l; return CGPoint(x: a.x + (b.x - a.x) * u, y: a.y + (b.y - a.y) * u) }
            left -= l
        }
        return pts.last ?? .zero
    }

    /// The point of the path nearest to `q` whose distance along the path lies in lo…hi: (distance along, gap).
    static func nearest(to q: CGPoint, on pts: [CGPoint], lo: CGFloat, hi: CGFloat) -> (s: CGFloat, gap: CGFloat) {
        var best = (s: lo, gap: CGFloat.greatestFiniteMagnitude), cum: CGFloat = 0
        for (a, b) in zip(pts, pts.dropFirst()) {
            let dx = b.x - a.x, dy = b.y - a.y, l2 = dx * dx + dy * dy, l = sqrt(l2)
            let u = l2 > 0 ? min(1, max(0, ((q.x - a.x) * dx + (q.y - a.y) * dy) / l2)) : 0
            let s = min(hi, max(lo, cum + u * l))
            let c = point(at: s, on: pts), gap = hypot(q.x - c.x, q.y - c.y)
            if gap < best.gap { best = (s, gap) }
            cum += l
        }
        return best
    }

    enum Move: Equatable { case moved, waiting, home, none }

    /// The finger at `q` (scene points) on a path of `pts`. The toy follows only along the path and only a short
    /// way at a time; a finger off the path leaves it waiting where it is. Nothing is ever lost.
    mutating func drag(to q: CGPoint, along pts: [CGPoint], corridor: CGFloat, at t: TimeInterval) -> Move {
        guard !finished else { return .none }
        let total = Self.length(pts)
        let hit = Self.nearest(to: q, on: pts, lo: max(0, progress - corridor * Self.backFactor), hi: min(total, progress + corridor * Self.stepFactor))
        guard hit.gap <= corridor else { return .waiting }
        progress = hit.s
        if progress >= total - corridor * 0.5 { progress = total; finishedAt = t; return .home }
        return .moved
    }

    enum Advance: Equatable { case wait, next, setDone }
    mutating func advance(at t: TimeInterval) -> Advance {
        guard let f = finishedAt, t - f >= Self.celebratePause else { return .wait }
        index += 1; progress = 0; finishedAt = nil
        if index % Self.mazesPerSet == 0 { setsDone += 1; return .setDone }
        return .next
    }
}

struct MazeLayout: Equatable {
    var canvas = ProtoCanvas()
    var corridor: CGFloat = 30                // half-width of the path
    var toySize: CGFloat = 80

    static func compute(width W: CGFloat, height H: CGFloat, insets: ProtoCanvas.Insets) -> MazeLayout {
        var L = MazeLayout()
        L.canvas = ProtoCanvas.compute(width: W, height: H, insets: insets)
        L.corridor = min(52, max(30, L.canvas.side * 0.075))
        L.toySize = L.corridor * 2.4
        return L
    }

    func points(_ m: MazePath) -> [CGPoint] { m.points.map(canvas.point) }
}

// MARK: - Heavy and Light

struct BalanceRound: Equatable {
    let a: String
    let b: String
    init(_ a: String, _ b: String) { self.a = a; self.b = b }
}

struct BalanceGame {
    static let roundsPerSet = 5
    static let wrongPause: TimeInterval = 0.7
    static let correctPause: TimeInterval = 2.0
    static let hintAfterWrong = 2
    static let tiltPerUnit: CGFloat = 0.05      // radians per unit of weight difference
    static let maxTilt: CGFloat = 0.24
    static let weights: [String: Int] = ["feather": 1, "leaf": 1, "balloon": 1, "egg": 2, "ball": 2, "apple": 3, "teddy": 3, "block": 4, "rock": 5, "watermelon": 6]
    /// Every pair differs by at least two, so the heavy one is never in doubt.
    static let rounds: [BalanceRound] = [
        BalanceRound("rock", "feather"), BalanceRound("balloon", "watermelon"), BalanceRound("block", "leaf"), BalanceRound("feather", "apple"),
        BalanceRound("teddy", "balloon"), BalanceRound("ball", "rock"), BalanceRound("watermelon", "egg"), BalanceRound("egg", "block"),
        BalanceRound("apple", "leaf"), BalanceRound("balloon", "rock"),
    ]

    private(set) var index = 0
    private(set) var left: String?
    private(set) var right: String?
    private(set) var wrongs = 0
    private(set) var solvedAt: TimeInterval?
    private(set) var blockedUntil: TimeInterval = 0
    private(set) var setsDone = 0

    var round: BalanceRound { Self.rounds[index % Self.rounds.count] }
    var items: [String] { [round.a, round.b] }
    var heavy: String { (Self.weights[round.a] ?? 0) > (Self.weights[round.b] ?? 0) ? round.a : round.b }
    var light: String { heavy == round.a ? round.b : round.a }
    var bothPlaced: Bool { left != nil && right != nil }
    var solved: Bool { solvedAt != nil }
    var inSet: Int { index % Self.roundsPerSet }

    /// Positive = the right pan goes down. One thing on an empty scale tips it fully to that side.
    var tilt: CGFloat {
        let d = CGFloat((right.flatMap { Self.weights[$0] } ?? 0) - (left.flatMap { Self.weights[$0] } ?? 0))
        return min(Self.maxTilt, max(-Self.maxTilt, d * Self.tiltPerUnit))
    }

    /// Put one of this round's things on a pan. Refused if the pan is full or the thing is already on the scale.
    mutating func place(_ w: String, onLeft: Bool) -> Bool {
        guard !solved, items.contains(w), left != w, right != w else { return false }
        if onLeft { guard left == nil else { return false }; left = w } else { guard right == nil else { return false }; right = w }
        return true
    }

    enum Answer: Equatable { case correct, tryAgain(hint: Bool), ignored }

    /// "Tap the heavy one!" — only once both things are on the scale.
    mutating func choose(_ w: String, at t: TimeInterval) -> Answer {
        guard bothPlaced, !solved, t >= blockedUntil, items.contains(w) else { return .ignored }
        if w == heavy { solvedAt = t; return .correct }
        wrongs += 1; blockedUntil = t + Self.wrongPause
        return .tryAgain(hint: wrongs >= Self.hintAfterWrong)
    }

    enum Advance: Equatable { case wait, next, setDone }
    mutating func advance(at t: TimeInterval) -> Advance {
        guard let s = solvedAt, t - s >= Self.correctPause else { return .wait }
        index += 1; left = nil; right = nil; wrongs = 0; solvedAt = nil; blockedUntil = 0
        if index % Self.roundsPerSet == 0 { setsDone += 1; return .setDone }
        return .next
    }
}

struct BalanceLayout: Equatable {
    var canvas = ProtoCanvas()
    var pivot = CGPoint.zero
    var arm: CGFloat = 120                    // centre to the end of the beam
    var hang: CGFloat = 60                    // beam end to pan
    var panWidth: CGFloat = 110
    var itemSize: CGFloat = 90
    var tray: [CGPoint] = []                  // where the two things wait

    static func compute(width W: CGFloat, height H: CGFloat, insets: ProtoCanvas.Insets) -> BalanceLayout {
        var L = BalanceLayout()
        L.canvas = ProtoCanvas.compute(width: W, height: H, insets: insets)
        let s = L.canvas.side, c = L.canvas.center
        L.arm = s * 0.34
        L.hang = s * 0.16
        L.panWidth = s * 0.30
        L.itemSize = min(max(s * 0.22, 64), 130)
        L.pivot = CGPoint(x: c.x, y: c.y + s * 0.16)
        L.tray = [CGPoint(x: c.x - s * 0.24, y: c.y - s * 0.38), CGPoint(x: c.x + s * 0.24, y: c.y - s * 0.38)]
        return L
    }

    /// Where a pan hangs for a given tilt (left: -1, right: +1). The pans hang straight down from the beam ends.
    func pan(_ side: CGFloat, tilt: CGFloat) -> CGPoint {
        CGPoint(x: pivot.x + side * arm * cos(tilt), y: pivot.y - side * arm * sin(tilt) - hang)
    }

    /// The drop zone for each pan (generous, around the level position).
    func panZone(_ side: CGFloat) -> CGRect {
        let q = pan(side, tilt: 0)
        return CGRect(x: q.x - panWidth * 0.75, y: q.y - itemSize * 0.6, width: panWidth * 1.5, height: itemSize * 1.9)
    }
}
