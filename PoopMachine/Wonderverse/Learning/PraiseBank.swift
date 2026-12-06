import Foundation

/// Offline, contextual praise and feedback. Not a list of fixed lines: templates for the game's context × what the
/// child did × the achievement, with the child's optional nickname now and then, and a recent-history memory so the
/// same words never come twice in a row (or within the last few rounds). Everything is generated on the device;
/// nothing is recorded or sent. Rewards effort and mastery; never streaks, never pressure, never shame.
enum PraiseBank {
    enum Achievement { case correct, effort, completedRound, completedTrip, madeSomething }

    /// Context words a game supplies ("shape", "letter", "colour", "animal"…) and the thing itself ("triangle").
    struct Context { var kind: String? = nil; var thing: String? = nil }

    static let openers = ["Wow", "Yes", "Hooray", "Yay", "Brilliant", "Fantastic", "Super", "Woohoo", "Amazing", "Great"]
    static let correct = ["you did it!", "that's right!", "you found it!", "well spotted!", "you got it!", "exactly right!",
                          "you knew it!", "what a clever find!", "spot on!", "you're a star!"]
    static let found = ["You found the matching %K!", "That's the %T!", "Yes, that's the %T!", "You spotted the %T!",
                        "The %T! Well done!", "You picked the right %K!"]
    static let effort = ["Good trying!", "You kept going!", "Nice careful looking!", "Great listening!",
                         "You worked that out!", "Lovely thinking!"]
    static let round = ["You finished the round!", "That was amazing!", "What a great round!", "Look at all those stars!",
                        "You did every one!", "Brilliant work!"]
    static let trip = ["You did the whole thing!", "That was amazing!", "You're a superstar learner!",
                       "What a wonderful job!", "You should be proud!"]
    static let made = ["Look what you made!", "That's beautiful!", "What a lovely creation!", "I love your colours!",
                       "You made something special!"]
    static let named = ["That was amazing, %N!", "Well done, %N!", "You did it, %N!", "Great job, %N!",
                        "Wow, %N, you found it!", "%N, you're a star!"]

    /// Remembers the last few lines (per app run) so variety is guaranteed without storing anything about the child.
    final class History {
        private(set) var recent: [String] = []
        let size: Int
        var spoken = 0
        init(size: Int = 6) { self.size = size }
        func contains(_ s: String) -> Bool { recent.contains(s) }
        func add(_ s: String) { recent.append(s); if recent.count > size { recent.removeFirst(recent.count - size) }; spoken += 1 }
    }
    static let shared = History()

    /// Every line this achievement + context could produce (before de-duplication).
    static func candidates(_ a: Achievement, context c: Context, name: String?) -> [String] {
        var out: [String] = []
        switch a {
        case .correct:
            if let t = c.thing, !t.isEmpty {
                out += found.filter { !$0.contains("%K") || c.kind != nil }
                    .map { $0.replacingOccurrences(of: "%T", with: t).replacingOccurrences(of: "%K", with: c.kind ?? "") }
            }
            out += openers.flatMap { o in correct.map { "\(o), \($0)" } }
        case .effort: out += effort
        case .completedRound: out += round
        case .completedTrip: out += trip
        case .madeSomething: out += made
        }
        return out
    }

    /// One line for this moment, never one of the recent lines. The nickname appears at most every third line and
    /// never twice in a row.
    static func line(_ a: Achievement, context c: Context = Context(), name: String? = nil, history h: History = shared,
                     pick: (Int) -> Int = { Int.random(in: 0..<$0) }) -> String {
        let useName = name.map { !$0.isEmpty } == true && h.spoken % 3 == 2 && !(h.recent.last?.contains(name!) ?? false)
        var pool = useName ? named.map { $0.replacingOccurrences(of: "%N", with: name!) } : candidates(a, context: c, name: nil)
        if useName && a == .madeSomething { pool = ["Look what you made, \(name!)!", "That's beautiful, \(name!)!"] }
        let fresh = pool.filter { !h.contains($0) }
        let choice = (fresh.isEmpty ? pool : fresh)[pick((fresh.isEmpty ? pool : fresh).count)]
        h.add(choice)
        return choice
    }

    /// Gentle, specific help after a wrong choice: names what to look for, never "wrong" or "no".
    static func retry(context c: Context, pick: (Int) -> Int = { Int.random(in: 0..<$0) }) -> String {
        let lines = c.thing.map { t in ["Let's look again. Can you find the \(t)?", "Almost! Where is the \(t)?", "Try another one. Find the \(t)!"] }
            ?? ["Let's try another one!", "Almost! Have another go!", "Oops! Let's look again!"]
        return lines[pick(lines.count)]
    }
}
