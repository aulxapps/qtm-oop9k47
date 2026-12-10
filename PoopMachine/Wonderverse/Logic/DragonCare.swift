import CoreGraphics
import Foundation

/// My Little Dragon (`myLittleDragon`): care rules, pacing and layout, free of SpriteKit/UIKit so they are unit-tested.
///
/// Loop ("a day"): the little dragon shows one wish at a time. Feed (three foods, one bite each) and play (three
/// games with the ball) come first, in an order that changes from day to day; then the toys are tidied into the box;
/// then the dragon rests. When it wakes a new day begins. Only the wished care starts (the others get a gentle
/// "not now"), nothing is timed against the child, nothing is lost, and the dragon is never sad or hurt.
struct DragonCare: Equatable {
    enum Care: String, CaseIterable { case feed, play, tidy, rest }
    enum Mode: Equatable { case idle, feeding, playing, tidying, resting }

    static let foods = ["apple", "carrot", "banana"]                       // art: obj_<word>
    static let toys = ["ball", "block", "teddy"]                           // what is tidied away
    static let standIns: [String: String] = ["apple": "🍎", "carrot": "🥕", "banana": "🍌", "ball": "⚽", "block": "🧱", "teddy": "🧸"]
    static let playsToHappy = 3
    /// Pacing (seconds on the scene's clock): each bite and each game gets a reaction before the next one counts,
    /// and a rest lasts long enough to feel like a nap.
    static let reactionPause: Double = 0.6
    static let restTime: Double = 4

    /// Feed and play swap places from day to day; tidy always follows them and rest always ends the day.
    static func order(day: Int) -> [Care] {
        let first: [Care] = day % 2 == 0 ? [.feed, .play] : [.play, .feed]
        return first + [.tidy, .rest]
    }

    private(set) var day = 0
    private(set) var step = 0                    // how many wishes of today are done (0…3): the hearts
    private(set) var mode = Mode.idle
    private(set) var done: [String] = []         // foods eaten or toys tidied in the current care
    private(set) var plays = 0
    private(set) var readyAt: Double = 0
    private(set) var restUntil: Double = 0
    private(set) var daysDone = 0

    var wish: Care { Self.order(day: day)[step] }
    /// What is still out during the current care.
    var remaining: [String] {
        switch mode {
        case .feeding: return Self.foods.filter { !done.contains($0) }
        case .tidying: return Self.toys.filter { !done.contains($0) }
        default: return []
        }
    }

    enum Start: Equatable { case started, notNow, busy }
    enum Result: Equatable { case more, finished, ignored }

    /// A care button. Only the dragon's wish starts; a care already going on is not interrupted.
    @discardableResult mutating func start(_ care: Care, at now: Double) -> Start {
        guard mode == .idle else { return .busy }
        guard care == wish else { return .notNow }
        done = []; plays = 0; readyAt = now
        switch care {
        case .feed: mode = .feeding
        case .play: mode = .playing
        case .tidy: mode = .tidying
        case .rest: mode = .resting; restUntil = now + Self.restTime
        }
        return .started
    }
    private mutating func finish() -> Result { mode = .idle; step += 1; return .finished }

    /// One food given to the dragon: one bite each, with a pause for the munch.
    @discardableResult mutating func feed(_ food: String, at now: Double) -> Result {
        guard mode == .feeding, now >= readyAt, Self.foods.contains(food), !done.contains(food) else { return .ignored }
        done.append(food); readyAt = now + Self.reactionPause
        return done.count == Self.foods.count ? finish() : .more
    }
    /// One game with the ball (a tap, or the ball carried to the dragon).
    @discardableResult mutating func play(at now: Double) -> Result {
        guard mode == .playing, now >= readyAt else { return .ignored }
        plays += 1; readyAt = now + Self.reactionPause
        return plays == Self.playsToHappy ? finish() : .more
    }
    /// One toy put in the box.
    @discardableResult mutating func tidy(_ toy: String) -> Result {
        guard mode == .tidying, Self.toys.contains(toy), !done.contains(toy) else { return .ignored }
        done.append(toy)
        return done.count == Self.toys.count ? finish() : .more
    }
    /// The nap ends by itself after `restTime`; then a new day begins. Nothing wakes the dragon early.
    @discardableResult mutating func wake(at now: Double) -> Bool {
        guard mode == .resting, now >= restUntil else { return false }
        mode = .idle; step = 0; day += 1; daysDone += 1; done = []; plays = 0
        return true
    }
}

/// Screen layout from the window size and safe-area insets only (origin at the window centre, y up).
struct DragonLayout {
    struct Insets { var top: CGFloat, bottom: CGFloat, left: CGFloat, right: CGFloat }
    var backButton = CGRect.zero
    var hearts = CGPoint.zero                 // three hearts (one per wish before the nap) beside the back button
    var heartsScale: CGFloat = 1
    var wide = false                          // landscape: care buttons in a 2 × 2 block on the right
    var buttons: [CGPoint] = []               // feed, play, tidy, rest (DragonCare.Care.allCases order)
    var buttonRadius: CGFloat = 40
    var stage = CGRect.zero                   // everything else happens here
    var dragonFeet = CGPoint.zero             // bottom centre of the dragon
    var dragonHeight: CGFloat = 200
    var bubble = CGPoint.zero                 // the wish bubble, beside the dragon's head
    var bubbleSize: CGFloat = 70
    var box = CGRect.zero                     // the toy box (tidy), beside the dragon
    var spots: [CGPoint] = []                 // three places on the floor for food or toys
    var itemSize: CGFloat = 90

    /// Where food or the ball is given to the dragon.
    var mouth: CGRect {
        CGRect(x: dragonFeet.x - dragonHeight * 0.5, y: dragonFeet.y, width: dragonHeight, height: dragonHeight)
    }

    static func compute(width W: CGFloat, height H: CGFloat, insets ins: Insets) -> DragonLayout {
        var L = DragonLayout()
        let safe = CGRect(x: -W / 2 + ins.left, y: -H / 2 + ins.bottom, width: W - ins.left - ins.right, height: H - ins.top - ins.bottom)
        L.backButton = CGRect(x: safe.minX + 14, y: safe.maxY - 10 - 72, width: 72, height: 72)
        let freeL = L.backButton.maxX + 10, freeR = safe.maxX - 10
        L.hearts = CGPoint(x: (freeL + freeR) / 2, y: L.backButton.midY)
        L.heartsScale = min(1, (freeR - freeL) / 110)
        let band = L.backButton.minY - 10
        L.wide = safe.width > safe.height * 1.25
        if L.wide {
            let r = min(44, (band - safe.minY - 12 - 10 - 12) / 4)
            L.buttonRadius = r
            let colW = 4 * r + 10 + 24, cx = safe.maxX - colW / 2, cy = (band + safe.minY) / 2
            L.buttons = (0..<4).map { CGPoint(x: cx + (CGFloat($0 % 2) - 0.5) * (2 * r + 10), y: cy + (0.5 - CGFloat($0 / 2)) * (2 * r + 10)) }
            L.stage = CGRect(x: safe.minX + 10, y: safe.minY + 12, width: safe.width - colW - 14, height: band - safe.minY - 12)
        } else {
            let r = min(44, (safe.width - 16 - 12) / 8)
            L.buttonRadius = r
            let gap = min((safe.width - 16 - 8 * r) / 3, 28), x0 = safe.midX - (8 * r + 3 * gap) / 2 + r
            L.buttons = (0..<4).map { CGPoint(x: x0 + CGFloat($0) * (2 * r + gap), y: safe.minY + 12 + r) }
            let floor = safe.minY + 12 + 2 * r + 12
            L.stage = CGRect(x: safe.minX + 10, y: floor, width: safe.width - 20, height: band - floor)
        }
        // the floor row (food or toys) takes the lower part of the stage; the dragon, bubble and box share the rest
        let s = L.stage, cell = s.width / 3
        let floorH = min(s.height * 0.40, 150)
        L.itemSize = min(cell * 0.82, floorH * 0.86, 120)
        L.spots = (0..<3).map { CGPoint(x: s.minX + (CGFloat($0) + 0.5) * cell, y: s.minY + floorH / 2) }
        let upper = CGRect(x: s.minX, y: s.minY + floorH, width: s.width, height: s.height - floorH)
        L.dragonHeight = min(upper.height * 0.92, upper.width * 0.46, 320)
        L.dragonFeet = CGPoint(x: upper.midX, y: upper.minY + (upper.height - L.dragonHeight) / 2)
        let side = (upper.width - L.dragonHeight) / 2            // free width on each side of the dragon
        L.bubbleSize = min(side * 0.8, L.dragonHeight * 0.5, 96)
        L.bubble = CGPoint(x: upper.midX - L.dragonHeight / 2 - side / 2, y: L.dragonFeet.y + L.dragonHeight - L.bubbleSize / 2)
        let bw = min(side * 0.88, L.dragonHeight * 0.62, 170)
        L.box = CGRect(x: upper.midX + L.dragonHeight / 2 + side / 2 - bw / 2, y: L.dragonFeet.y, width: bw, height: bw * 0.8)
        return L
    }

    func button(at p: CGPoint) -> Int? { buttons.firstIndex { hypot($0.x - p.x, $0.y - p.y) <= buttonRadius + 4 } }
}

extension DragonCare {
    /// Phase 2 (ChatGPT flagship review): how the dragon's body moves when a care is completed.
    enum Motion: Equatable { case munch, jump, nod, none }
    static func motion(_ c: Care) -> Motion {
        switch c { case .feed: return .munch; case .play: return .jump; case .tidy: return .nod; case .rest: return .none }
    }
    /// The day's wow beat comes when the last care before the nap is completed (all three hearts filled).
    static func isDayWow(step: Int) -> Bool { step == 3 }
    /// Breathing size during the nap (2% bigger), and how long the wow is held.
    static let breath: CGFloat = 1.02
    static let wowHold: TimeInterval = 2.0
}
