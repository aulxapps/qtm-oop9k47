import CoreGraphics
import Foundation

/// Shared, pure rules for "make it / care for it" games: a round is a short list of steps, each either *carry these
/// things to the stage* (any order, each once) or *press the big button a few times*. Finishing the last step
/// completes the round; after a pause to enjoy it, the next round begins with the next plan. Nothing is timed against
/// the child and nothing can be lost. Mirrored in scripts/gamecheck.py, checked by scripts/check_steps_kit.py.
struct MakeStep: Equatable {
    enum Kind: Equatable { case carry([String]), tap(Int) }
    let id: String
    let kind: Kind
    static func carry(_ id: String, _ items: [String]) -> MakeStep { MakeStep(id: id, kind: .carry(items)) }
    static func tap(_ id: String, _ times: Int) -> MakeStep { MakeStep(id: id, kind: .tap(times)) }
}

struct StepsGame: Equatable {
    /// Pacing (seconds on the scene's clock): each press gets its reaction before the next one counts, and a finished
    /// round is enjoyed before the next begins.
    static let reactionPause: Double = 0.5
    static let finishPause: Double = 2.4
    /// Phase 2: the finished make is shown off for this long, inside the finish pause.
    static let showcaseHold: Double = 2.0
    enum Result: Equatable { case more, stepDone, allDone, ignored }

    let plans: [[MakeStep]]
    private(set) var round = 0
    private(set) var step = 0
    private(set) var done: [String] = []          // things carried in the current step
    private(set) var taps = 0                     // presses in the current step
    private(set) var readyAt: Double = 0
    private(set) var finished = false
    private(set) var roundsDone = 0

    init(plans: [[MakeStep]]) { self.plans = plans }

    var plan: [MakeStep] { plans[round % plans.count] }
    var current: MakeStep? { finished ? nil : plan[step] }
    /// Things still to carry in the current step.
    var remaining: [String] {
        guard let c = current, case .carry(let items) = c.kind else { return [] }
        return items.filter { !done.contains($0) }
    }
    /// Ids of the steps of this round that are complete (for drawing the result so far).
    var completed: [String] { finished ? plan.map(\.id) : plan.prefix(step).map(\.id) }

    /// Everything carried onto the stage so far this round, in order (for drawing the result so far).
    var placed: [String] {
        var all: [String] = []
        for s in (finished ? plan : Array(plan.prefix(step))) { if case .carry(let items) = s.kind { all += items } }
        return all + done
    }

    private mutating func stepFinished(at now: Double) -> Result {
        done = []; taps = 0
        if step + 1 < plan.count { step += 1; readyAt = now; return .stepDone }
        finished = true; readyAt = now + Self.finishPause
        return .allDone
    }
    /// One thing brought to the stage (carried or tapped).
    @discardableResult mutating func carry(_ item: String, at now: Double) -> Result {
        guard let c = current, case .carry(let items) = c.kind, items.contains(item), !done.contains(item) else { return .ignored }
        done.append(item)
        return done.count == items.count ? stepFinished(at: now) : .more
    }
    /// One press of the big button.
    @discardableResult mutating func tap(at now: Double) -> Result {
        guard let c = current, case .tap(let times) = c.kind, now >= readyAt else { return .ignored }
        taps += 1; readyAt = now + Self.reactionPause
        return taps == times ? stepFinished(at: now) : .more
    }
    /// True once a finished round has been enjoyed: the next round (next plan) has begun.
    @discardableResult mutating func next(at now: Double) -> Bool {
        guard finished, now >= readyAt else { return false }
        finished = false; step = 0; done = []; taps = 0; round += 1; roundsDone += 1; readyAt = now
        return true
    }
}

/// A stage on top (what is being made or cared for) and a tray under it (up to three things to carry, or the big
/// button). From the window size and safe-area insets only.
struct StepsLayout: Equatable {
    var frame = StageFrame()
    var hero = CGRect.zero
    var tray = CGRect.zero
    var spots: [CGPoint] = []
    var itemSize: CGFloat = 90
    var action = CGPoint.zero
    var actionRadius: CGFloat = 44

    static func compute(width W: CGFloat, height H: CGFloat, insets ins: StageFrame.Insets) -> StepsLayout {
        var L = StepsLayout()
        L.frame = StageFrame.compute(width: W, height: H, insets: ins)
        let b = L.frame.body, trayH = min(b.height * 0.36, 150)
        L.tray = CGRect(x: b.minX, y: b.minY, width: b.width, height: trayH)
        L.hero = CGRect(x: b.minX, y: b.minY + trayH + 8, width: b.width, height: b.height - trayH - 8)
        let cell = b.width / 3
        L.itemSize = min(cell * 0.82, trayH * 0.86, 120)
        let pitch = min(cell, L.itemSize * 1.5)
        L.spots = (0..<3).map { CGPoint(x: b.midX + (CGFloat($0) - 1) * pitch, y: L.tray.midY) }
        L.action = CGPoint(x: L.tray.midX, y: L.tray.midY)
        L.actionRadius = min(46, trayH / 2 - 2)
        return L
    }
    /// Where `count` (1…3) things wait in the tray, centred.
    func places(_ count: Int) -> [CGPoint] {
        let pitch = spots.count > 1 ? spots[1].x - spots[0].x : 0
        return (0..<count).map { CGPoint(x: tray.midX + (CGFloat($0) - CGFloat(count - 1) / 2) * pitch, y: tray.midY) }
    }
}
