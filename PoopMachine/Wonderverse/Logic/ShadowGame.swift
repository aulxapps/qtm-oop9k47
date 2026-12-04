import Foundation

/// Shadow Theatre (`shadowTheatre`): the table of rounds for the shared QuizGame. A shadow appears on the little stage: whose shadow is it?
enum ShadowGame {
    /// Pictures of things (`obj_<word>`) and of this game's own art (`shadow_<key>`), with development stand-ins.
    static let standIns: [String: String] = ["apple": "🍎", "ant": "🐜", "aeroplane": "✈️", "alligator": "🐊"]
    static let arts: [String: String] = [:]
    /// Choices the app draws itself (no art file).
    static let drawn: [String: String] = [:]
    static let questions: [String: String] = [
        "apple": "Whose shadow is this?",
        "ant": "Whose shadow is this?",
        "aeroplane": "Whose shadow is this?",
        "alligator": "Whose shadow is this?",
        "appleflip": "The shadow turned round! Whose is it?",
        "antflip": "The shadow turned round! Whose is it?",
        "aeroplaneflip": "The shadow turned round! Whose is it?",
        "alligatorflip": "The shadow turned round! Whose is it?",
    ]
    static let names: [String: String] = [:]
    static let answers: [String: String] = [
        "apple": "apple",
        "ant": "ant",
        "aeroplane": "aeroplane",
        "alligator": "alligator",
        "appleflip": "apple",
        "antflip": "ant",
        "aeroplaneflip": "aeroplane",
        "alligatorflip": "alligator",
    ]
    static let rounds: [QuizRound] = [
        .init("apple", ["apple", "ant", "aeroplane"], 0),
        .init("alligator", ["ant", "alligator", "apple"], 1),
        .init("aeroplane", ["alligator", "apple", "aeroplane"], 2),
        .init("ant", ["ant", "aeroplane", "alligator"], 0),
        .init("apple", ["alligator", "apple", "ant"], 1),
        .init("alligatorflip", ["alligator", "aeroplane", "ant"], 0),
        .init("antflip", ["apple", "ant", "alligator"], 1),
        .init("aeroplaneflip", ["ant", "alligator", "aeroplane"], 2),
        .init("appleflip", ["apple", "aeroplane", "alligator"], 0),
        .init("alligatorflip", ["apple", "alligator", "aeroplane"], 1),
    ]
}
