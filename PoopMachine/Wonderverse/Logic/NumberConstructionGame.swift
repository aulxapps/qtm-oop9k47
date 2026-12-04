import Foundation

/// Number Construction (`numberConstruction`): the table of rounds for the shared QuizGame. The digger brings a row
/// of blocks (the prompt is how many); the choices are numbers, each drawn with its dots.
enum NumberConstructionGame {
    static let words = ["1": "one", "2": "two", "3": "three", "4": "four", "5": "five", "6": "six"]
    static let rounds: [QuizRound] = [
        .init("1", ["1", "2", "3"], 0),
        .init("2", ["1", "2", "3"], 1),
        .init("3", ["2", "3", "4"], 1),
        .init("4", ["3", "4", "5"], 1),
        .init("5", ["4", "5", "6"], 1),
        .init("2", ["2", "3", "4"], 0),
        .init("4", ["2", "4", "5"], 1),
        .init("3", ["1", "3", "5"], 1),
        .init("6", ["4", "5", "6"], 2),
        .init("5", ["3", "5", "6"], 1),
    ]
}
