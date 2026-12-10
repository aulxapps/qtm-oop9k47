import Foundation

/// Little Recycling Centre (`recyclingCentre`): the table of rounds for the shared QuizGame. Each thing goes in the right bin: paper, bottles and cans, or food.
/// Phase 3 accuracy: bins are named by what goes in them, never by a lid colour, because Australian councils differ
/// (yellow mixed recycling, blue paper, purple glass, green food and garden); the trip ends by asking a grown-up.
enum RecyclingGame {
    /// Pictures of things (`obj_<word>`) and of this game's own art (`recycling_<key>`), with development stand-ins.
    static let standIns: [String: String] = ["newspaper": "📰", "bottle": "🍾", "peel": "🍌", "box": "📦", "jar": "🫙", "core": "🍏", "envelope": "✉️", "can": "🥫", "leaves": "🍂", "eggshell": "🥚"]
    static let arts: [String: String] = ["paper": "🟦", "bottles": "🟨", "food": "🟩"]
    /// Choices the app draws itself (no art file).
    static let drawn: [String: String] = [:]
    static let questions: [String: String] = [
        "newspaper": "Where does the newspaper go?",
        "bottle": "Where does the bottle go?",
        "peel": "Where does the banana peel go?",
        "box": "Where does the cardboard box go?",
        "jar": "Where does the jar go?",
        "core": "Where does the apple core go?",
        "envelope": "Where does the envelope go?",
        "can": "Where does the can go?",
        "leaves": "Where does the pile of leaves go?",
        "eggshell": "Where does the egg shell go?",
    ]
    static let names: [String: String] = [
        "paper": "the paper and cardboard bin",
        "bottles": "the bottles, jars and cans bin",
        "food": "the food and garden scraps bin",
    ]
    static let answers: [String: String] = [
        "newspaper": "paper",
        "box": "paper",
        "envelope": "paper",
        "bottle": "bottles",
        "jar": "bottles",
        "can": "bottles",
        "peel": "food",
        "core": "food",
        "leaves": "food",
        "eggshell": "food",
    ]
    static let rounds: [QuizRound] = [
        .init("newspaper", ["paper", "bottles", "food"], 0),
        .init("bottle", ["paper", "bottles", "food"], 1),
        .init("peel", ["paper", "bottles", "food"], 2),
        .init("box", ["paper", "bottles", "food"], 0),
        .init("jar", ["paper", "bottles", "food"], 1),
        .init("core", ["paper", "bottles", "food"], 2),
        .init("envelope", ["paper", "bottles", "food"], 0),
        .init("can", ["paper", "bottles", "food"], 1),
        .init("leaves", ["paper", "bottles", "food"], 2),
        .init("eggshell", ["paper", "bottles", "food"], 2),
    ]
}
