import CoreGraphics
import Foundation

/// Pattern Railway (`patternRailway`): rules, pacing and layout, free of SpriteKit/UIKit so they are unit-tested.
///
/// Loop: a little train pulls in with four loaded wagons and one empty wagon. The load makes a pattern
/// (apple, ant, apple, ant, …). Three choices wait below: tap one, or carry it to the empty wagon. The right one
/// completes the train, which toots and leaves; five trains make a trip, then a new trip starts with new patterns.
/// A wrong choice just hops back; after two the right one glows. No timer, no score, nothing is lost.
struct PatternGame: Equatable {
    static let cargo = ["apple", "ant", "aeroplane", "alligator"]            // approved art: obj_<word>
    static let standIns: [String: String] = ["apple": "🍎", "ant": "🐜", "aeroplane": "✈️", "alligator": "🐊"]
    /// One rule per train of a trip, easiest first. Numbers name the kinds of load; the last wagon is the empty one.
    static let rules: [[Int]] = [
        [0, 1, 0, 1, 0],        // A B A B → A
        [0, 1, 0, 1, 0],        // A B A B → A (again, with other things)
        [0, 0, 1, 0, 0],        // A A B A → A
        [0, 1, 2, 0, 1],        // A B C A → B
        [0, 0, 1, 1, 0],        // A A B B → A
    ]
    static var trainsPerTrip: Int { rules.count }
    /// Pacing (seconds): a pause after a wrong choice so mashing cannot guess through, and time to enjoy the
    /// finished train before the next one.
    static let wrongPause: Double = 0.7
    static let correctPause: Double = 1.8
    static let hintAfterWrong = 2

    struct Train: Equatable { let shown: [String]; let answer: String; let choices: [String] }

    /// The same trip and train number always give the same train (so tests and replays are exact).
    static func train(trip: Int, index: Int) -> Train {
        var rng = SplitMix(UInt64(trip) &* 1000 &+ UInt64(index) &+ 7)
        func shuffled(_ a: [String]) -> [String] {
            var a = a
            for i in stride(from: a.count - 1, to: 0, by: -1) { a.swapAt(i, Int(rng.unit() * Double(i + 1))) }
            return a
        }
        let kinds = shuffled(cargo)
        let seq = rules[index % rules.count].map { kinds[$0] }
        let answer = seq[seq.count - 1]
        let others = kinds.filter { $0 != answer }.prefix(2)
        return Train(shown: Array(seq.dropLast()), answer: answer, choices: shuffled([answer] + others))
    }

    enum Outcome: Equatable { case correct, tryAgain(hint: Bool), ignored }
    enum Step: Equatable { case nextTrain, tripDone, wait }

    private(set) var trip = 0
    private(set) var index = 0
    private(set) var wrong = 0
    private(set) var solved = false
    private(set) var readyAt: Double = 0
    private(set) var tripsDone = 0

    var train: Train { Self.train(trip: trip, index: index) }
    var showHint: Bool { !solved && wrong >= Self.hintAfterWrong }

    /// A choice made at time `now` (seconds on the scene's own clock, which stops while the app is paused).
    @discardableResult mutating func choose(_ word: String, at now: Double) -> Outcome {
        guard !solved, now >= readyAt, train.choices.contains(word) else { return .ignored }
        if word == train.answer { solved = true; readyAt = now + Self.correctPause; return .correct }
        wrong += 1; readyAt = now + Self.wrongPause
        return .tryAgain(hint: showHint)
    }
    /// After a finished train has been enjoyed: the next train, or the end of the trip (which starts a new one).
    @discardableResult mutating func advance(at now: Double) -> Step {
        guard solved, now >= readyAt else { return .wait }
        solved = false; wrong = 0; readyAt = now
        if index + 1 < Self.trainsPerTrip { index += 1; return .nextTrain }
        index = 0; trip += 1; tripsDone += 1
        return .tripDone
    }
}

/// Screen layout from the window size and safe-area insets only (origin at the window centre, y up).
struct PatternLayout {
    struct Insets { var top: CGFloat, bottom: CGFloat, left: CGFloat, right: CGFloat }
    var backButton = CGRect.zero
    var progress = CGPoint.zero               // five dots (one per train) beside the back button
    var progressScale: CGFloat = 1
    var unit: CGFloat = 60                    // one wagon (and the engine) is `unit` wide
    var engine = CGPoint.zero                 // the engine leads on the left; the pattern reads left to right
    var wagons: [CGPoint] = []                // five wagons; the last one is the empty one
    var choices: [CGPoint] = []               // three choices
    var choiceSize: CGFloat = 100

    var slot: CGRect { let p = wagons[wagons.count - 1]; return CGRect(x: p.x - unit * 0.8, y: p.y - unit * 0.9, width: unit * 1.6, height: unit * 1.9) }

    static func compute(width W: CGFloat, height H: CGFloat, insets ins: Insets) -> PatternLayout {
        var L = PatternLayout()
        let safe = CGRect(x: -W / 2 + ins.left, y: -H / 2 + ins.bottom, width: W - ins.left - ins.right, height: H - ins.top - ins.bottom)
        L.backButton = CGRect(x: safe.minX + 14, y: safe.maxY - 10 - 72, width: 72, height: 72)
        let freeL = L.backButton.maxX + 10, freeR = safe.maxX - 10
        L.progress = CGPoint(x: (freeL + freeR) / 2, y: L.backButton.midY)
        L.progressScale = min(1, (freeR - freeL) / 150)
        let band = L.backButton.minY - 10, room = band - safe.minY - 28
        L.unit = min((safe.width - 16) / 6, 130, room * 0.36)
        L.choiceSize = min((safe.width - 20) / 3 * 0.82, 140, room * 0.40)
        let trainY = band - L.unit * 0.75 - 6
        let x0 = safe.midX - L.unit * 3
        L.engine = CGPoint(x: x0 + L.unit * 0.5, y: trainY)
        L.wagons = (0..<5).map { CGPoint(x: x0 + L.unit * (CGFloat($0) + 1.5), y: trainY) }
        let cy = safe.minY + 20 + L.choiceSize / 2, gap = min((safe.width - 20) / 3, L.choiceSize * 1.35)
        L.choices = (0..<3).map { CGPoint(x: safe.midX + (CGFloat($0) - 1) * gap, y: cy) }
        return L
    }

    func choiceIndex(at p: CGPoint) -> Int? {
        choices.firstIndex { hypot($0.x - p.x, $0.y - p.y) <= choiceSize / 2 + 6 }
    }
}
