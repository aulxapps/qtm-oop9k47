import Foundation

/// Memory Mansion (`memoryMansion`): the table of rounds for the shared QuizGame. A picture shows for a moment, then a door closes over it: what was behind the door?
enum MemoryGame {
    /// Pictures of things (`obj_<word>`) and of this game's own art (`memory_<key>`), with development stand-ins.
    static let standIns: [String: String] = ["apple": "🍎", "ant": "🐜", "aeroplane": "✈️", "alligator": "🐊"]
    static let arts: [String: String] = [:]
    /// Choices the app draws itself (no art file).
    static let drawn: [String: String] = [:]
    static let questions: [String: String] = [
        "apple": "What was behind the door?",
        "ant": "What was behind the door?",
        "aeroplane": "What was behind the door?",
        "alligator": "What was behind the door?",
    ]
    static let names: [String: String] = [:]
    static let answers: [String: String] = [
        "apple": "apple",
        "ant": "ant",
        "aeroplane": "aeroplane",
        "alligator": "alligator",
    ]
    static let rounds: [QuizRound] = [
        .init("apple", ["apple", "ant", "aeroplane"], 0),
        .init("alligator", ["ant", "alligator", "apple"], 1),
        .init("ant", ["aeroplane", "alligator", "ant"], 2),
        .init("aeroplane", ["aeroplane", "apple", "alligator"], 0),
        .init("apple", ["alligator", "apple", "ant"], 1),
        .init("ant", ["ant", "apple", "aeroplane", "alligator"], 0),
        .init("aeroplane", ["alligator", "aeroplane", "ant", "apple"], 1),
        .init("alligator", ["apple", "ant", "alligator", "aeroplane"], 2),
        .init("apple", ["ant", "aeroplane", "alligator", "apple"], 3),
        .init("ant", ["aeroplane", "ant", "apple", "alligator"], 1),
    ]
}
