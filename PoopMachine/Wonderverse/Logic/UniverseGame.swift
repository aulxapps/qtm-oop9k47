import Foundation

/// Discover the Universe (`discoverUniverse`): the table of rounds for the shared QuizGame. The telescope shows a shape: find what it is in the sky.
enum UniverseGame {
    /// Pictures of things (`obj_<word>`) and of this game's own art (`universe_<key>`), with development stand-ins.
    static let standIns: [String: String] = [:]
    static let arts: [String: String] = ["sun": "☀️", "moon": "🌙", "earth": "🌍", "star": "⭐", "rocket": "🚀", "saturn": "🪐", "comet": "☄️", "astronaut": "🧑‍🚀"]
    static let questions: [String: String] = [
        "sun": "Find the sun.",
        "moon": "Find the moon.",
        "earth": "Find our Earth.",
        "star": "Find the star.",
        "rocket": "Find the rocket.",
        "saturn": "Find the planet with rings.",
        "comet": "Find the comet.",
        "astronaut": "Find the astronaut.",
    ]
    static let names: [String: String] = [:]
    static let answers: [String: String] = [
        "sun": "sun",
        "moon": "moon",
        "earth": "earth",
        "star": "star",
        "rocket": "rocket",
        "saturn": "saturn",
        "comet": "comet",
        "astronaut": "astronaut",
    ]
    static let rounds: [QuizRound] = [
        .init("sun", ["sun", "moon", "rocket"], 0),
        .init("moon", ["star", "moon", "earth"], 1),
        .init("rocket", ["sun", "star", "rocket"], 2),
        .init("star", ["star", "earth", "moon"], 0),
        .init("earth", ["rocket", "earth", "sun"], 1),
        .init("saturn", ["earth", "saturn", "moon"], 1),
        .init("comet", ["comet", "star", "rocket"], 0),
        .init("astronaut", ["rocket", "saturn", "astronaut"], 2),
        .init("moon", ["saturn", "comet", "moon"], 2),
        .init("sun", ["star", "sun", "comet"], 1),
    ]
}
