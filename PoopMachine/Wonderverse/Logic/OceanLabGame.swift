import Foundation

/// Ocean Discovery Laboratory (`oceanLab`): the table of rounds for the shared QuizGame. Drop a thing in the water tank: will it float or sink?
enum OceanLabGame {
    /// Pictures of things (`obj_<word>`) and of this game's own art (`oceanlab_<key>`), with development stand-ins.
    static let standIns: [String: String] = ["duck": "🦆", "rock": "🪨", "leaf": "🍃", "key": "🔑", "boat": "⛵", "coin": "🪙", "ball": "⚽", "spoon": "🥄", "feather": "🪶", "anchor": "⚓"]
    static let arts: [String: String] = ["float": "🛟", "sink": "🫧"]
    /// Choices the app draws itself (no art file).
    static let drawn: [String: String] = [:]
    static let questions: [String: String] = [
        "duck": "Here is a duck. Does it float or sink?",
        "rock": "Here is a rock. Does it float or sink?",
        "leaf": "Here is a leaf. Does it float or sink?",
        "key": "Here is a key. Does it float or sink?",
        "boat": "Here is a boat. Does it float or sink?",
        "coin": "Here is a coin. Does it float or sink?",
        "ball": "Here is a ball. Does it float or sink?",
        "spoon": "Here is a spoon. Does it float or sink?",
        "feather": "Here is a feather. Does it float or sink?",
        "anchor": "Here is an anchor. Does it float or sink?",
    ]
    static let names: [String: String] = [
        "float": "it floats",
        "sink": "it sinks",
    ]
    static let answers: [String: String] = [
        "duck": "float",
        "rock": "sink",
        "leaf": "float",
        "key": "sink",
        "boat": "float",
        "coin": "sink",
        "ball": "float",
        "spoon": "sink",
        "feather": "float",
        "anchor": "sink",
    ]
    static let rounds: [QuizRound] = [
        .init("duck", ["float", "sink"], 0),
        .init("rock", ["float", "sink"], 1),
        .init("leaf", ["sink", "float"], 1),
        .init("key", ["sink", "float"], 0),
        .init("boat", ["float", "sink"], 0),
        .init("coin", ["float", "sink"], 1),
        .init("ball", ["sink", "float"], 1),
        .init("spoon", ["float", "sink"], 1),
        .init("feather", ["float", "sink"], 0),
        .init("anchor", ["sink", "float"], 0),
    ]
}

extension OceanLabGame {
    /// Where a thing ends up in the phase 1 water tank: floaters on the surface, sinkers on the bottom.
    static func floats(_ round: QuizRound) -> Bool { round.choices[round.answer] == "float" }
    /// The tank's surface, as a share of the tank's height from the bottom.
    static let surface: CGFloat = 0.62
}
