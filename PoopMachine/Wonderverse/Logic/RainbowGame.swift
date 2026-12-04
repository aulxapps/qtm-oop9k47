import Foundation

/// Musical Rainbow (`musicalRainbow`): the table of rounds for the shared QuizGame. One colour is missing from the rainbow: choose it, and the rainbow plays its tune.
enum RainbowGame {
    /// Pictures of things (`obj_<word>`) and of this game's own art (`rainbow_<key>`), with development stand-ins.
    static let standIns: [String: String] = [:]
    static let arts: [String: String] = [:]
    /// Choices the app draws itself (no art file).
    static let drawn: [String: String] = ["red": "F2707B", "orange": "FFA85C", "yellow": "FFD95A", "green": "6FCF97", "blue": "6EB6F2", "purple": "A98BE0"]
    static let questions: [String: String] = [
        "red": "Which colour is missing from the rainbow?",
        "orange": "Which colour is missing from the rainbow?",
        "yellow": "Which colour is missing from the rainbow?",
        "green": "Which colour is missing from the rainbow?",
        "blue": "Which colour is missing from the rainbow?",
        "purple": "Which colour is missing from the rainbow?",
    ]
    static let names: [String: String] = [:]
    static let answers: [String: String] = [
        "red": "red",
        "orange": "orange",
        "yellow": "yellow",
        "green": "green",
        "blue": "blue",
        "purple": "purple",
    ]
    static let rounds: [QuizRound] = [
        .init("red", ["red", "green", "blue"], 0),
        .init("yellow", ["purple", "yellow", "red"], 1),
        .init("blue", ["orange", "yellow", "blue"], 2),
        .init("green", ["green", "purple", "orange"], 0),
        .init("purple", ["red", "purple", "yellow"], 1),
        .init("orange", ["yellow", "orange", "red"], 1),
        .init("green", ["yellow", "blue", "green"], 2),
        .init("red", ["orange", "red", "purple"], 1),
        .init("blue", ["blue", "purple", "green"], 0),
        .init("yellow", ["orange", "green", "yellow"], 2),
    ]
}
