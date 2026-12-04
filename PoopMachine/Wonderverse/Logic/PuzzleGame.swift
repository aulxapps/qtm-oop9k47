import Foundation

/// Puzzle Kingdom (`puzzleKingdom`): the table of rounds for the shared QuizGame. A picture is cut in four; one
/// quarter is missing. A key is "<picture> <quarter>" with quarters 0 top-left, 1 top-right, 2 bottom-left,
/// 3 bottom-right. First trip: the wrong pieces come from other pictures (easy to tell apart); second trip: they are
/// other quarters of the same picture.
enum PuzzleGame {
    static let pictures = ["apple", "ant", "aeroplane", "alligator"]              // approved art: obj_<word>
    static let standIns: [String: String] = ["apple": "🍎", "ant": "🐜", "aeroplane": "✈️", "alligator": "🐊"]
    static let rounds: [QuizRound] = [
        .init("apple 3", ["apple 3", "ant 3", "aeroplane 3"], 0),
        .init("ant 0", ["apple 0", "ant 0", "alligator 0"], 1),
        .init("aeroplane 1", ["ant 1", "alligator 1", "aeroplane 1"], 2),
        .init("alligator 2", ["alligator 2", "apple 2", "aeroplane 2"], 0),
        .init("apple 0", ["ant 0", "apple 0", "alligator 0"], 1),
        .init("ant 3", ["ant 3", "ant 0", "ant 1"], 0),
        .init("alligator 1", ["alligator 2", "alligator 1", "alligator 3"], 1),
        .init("aeroplane 2", ["aeroplane 0", "aeroplane 3", "aeroplane 2"], 2),
        .init("apple 1", ["apple 1", "apple 2", "apple 3"], 0),
        .init("alligator 0", ["alligator 3", "alligator 0", "alligator 1"], 1),
    ]
    /// Picture and quarter of a key.
    static func parts(_ key: String) -> (picture: String, quarter: Int) {
        let p = key.split(separator: " ")
        return (String(p.first ?? ""), p.count > 1 ? Int(p[1]) ?? 0 : 0)
    }
}
