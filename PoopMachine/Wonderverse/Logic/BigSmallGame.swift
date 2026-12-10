import CoreGraphics
import Foundation

/// Big and Small World (`bigSmallWorld`): the rounds, free of SpriteKit/UIKit so they are unit-tested.
/// Two (later three) of the same thing in different sizes; the question is "which one is big / small / the biggest /
/// the smallest?". Pacing and layout are the shared ChoicePacing and ChoiceLayout.
struct BigSmallGame: Equatable {
    static let things = ["apple", "ant", "aeroplane", "alligator"]              // approved art: obj_<word>
    static let standIns: [String: String] = ["apple": "🍎", "ant": "🐜", "aeroplane": "✈️", "alligator": "🐊"]
    enum Ask: String, Equatable { case big, small, biggest, smallest }
    struct Round: Equatable { let count: Int; let ask: Ask }
    /// One trip, easiest first: two sizes, then three.
    static let rounds: [Round] = [
        .init(count: 2, ask: .big), .init(count: 2, ask: .small), .init(count: 2, ask: .big),
        .init(count: 3, ask: .biggest), .init(count: 3, ask: .smallest), .init(count: 3, ask: .biggest),
    ]
    /// How large each size is drawn (largest first). Neighbours differ by a quarter or more, so the difference is plain.
    static let scales: [Int: [CGFloat]] = [2: [1.0, 0.55], 3: [1.0, 0.72, 0.46]]
    static func scale(count: Int, rank: Int) -> CGFloat { scales[count]?[rank] ?? 1 }

    /// `ranks[k]` is the size of the picture at place k (0 = largest); `answer` is the place that is asked for.
    struct Scene: Equatable { let thing: String; let ask: Ask; let ranks: [Int]; let answer: Int }

    static func scene(trip: Int, index: Int) -> Scene {
        var rng = SplitMix(UInt64(trip) &* 977 &+ UInt64(index) &+ 31)
        let r = rounds[index % rounds.count]
        let ranks = rng.shuffled(Array(0..<r.count))
        let wanted = (r.ask == .big || r.ask == .biggest) ? 0 : r.count - 1
        return Scene(thing: things[(trip + index) % things.count], ask: r.ask, ranks: ranks, answer: ranks.firstIndex(of: wanted) ?? 0)
    }

    private(set) var trip = 0
    private(set) var index = 0
    private(set) var tripsDone = 0
    var scene: Scene { Self.scene(trip: trip, index: index) }

    /// On to the next round; true when that finished a trip (a new one starts with other things and places).
    @discardableResult mutating func advance() -> Bool {
        if index + 1 < Self.rounds.count { index += 1; return false }
        index = 0; trip += 1; tripsDone += 1
        return true
    }
}

extension BigSmallGame {
    /// The phase 1 size demonstration: the chosen thing grows when it is the big one and shrinks when it is the small one,
    /// so the size word is shown, not just named. Returns the peak scale of the demonstration.
    static func demo(_ ask: Ask) -> CGFloat { ask == .big || ask == .biggest ? 1.45 : 0.55 }
    /// The size a found thing keeps on the trip's ladder (big ones big, small ones small).
    static func ladderScale(_ ask: Ask) -> CGFloat { ask == .big || ask == .biggest ? 1.0 : 0.5 }
}
