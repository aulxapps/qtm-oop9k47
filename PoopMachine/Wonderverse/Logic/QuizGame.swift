import Foundation

/// Shared, pure rules for question-and-choices games whose rounds are a fixed table: each round has a prompt, two to
/// four choices and one right answer. A trip is `perTrip` rounds in table order; the places of the choices are
/// shuffled (the same trip and round always look the same). Pacing and layout are ChoicePacing and ChoiceLayout.
/// Mirrored in scripts/gamecheck.py.
struct QuizRound: Equatable {
    let prompt: String
    let choices: [String]
    let answer: Int
    init(_ prompt: String, _ choices: [String], _ answer: Int) { self.prompt = prompt; self.choices = choices; self.answer = answer }
}

struct QuizGame: Equatable {
    /// A round as it is shown: choices in their shuffled places, `answer` is the place of the right one.
    struct Shown: Equatable { let prompt: String; let choices: [String]; let answer: Int }

    let rounds: [QuizRound]
    let perTrip: Int
    private(set) var trip = 0
    private(set) var index = 0
    private(set) var tripsDone = 0

    init(rounds: [QuizRound], perTrip: Int) { self.rounds = rounds; self.perTrip = perTrip }

    static func shown(_ rounds: [QuizRound], perTrip: Int, trip: Int, index: Int) -> Shown {
        let r = rounds[(trip * perTrip + index) % rounds.count]
        var rng = SplitMix(UInt64(trip) &* 613 &+ UInt64(index) &+ 17)
        let order = rng.shuffled(Array(r.choices.indices))
        return Shown(prompt: r.prompt, choices: order.map { r.choices[$0] }, answer: order.firstIndex(of: r.answer) ?? 0)
    }
    var shown: Shown { Self.shown(rounds, perTrip: perTrip, trip: trip, index: index) }

    /// On to the next round; true when that finished a trip.
    @discardableResult mutating func advance() -> Bool {
        if index + 1 < perTrip { index += 1; return false }
        index = 0; trip += 1; tripsDone += 1
        return true
    }
}
