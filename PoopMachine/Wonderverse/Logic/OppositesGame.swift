import Foundation

/// Opposites Adventure (`oppositesAdventure`): the table of rounds for the shared QuizGame. See one thing and find its opposite.
enum OppositesGame {
    /// Pictures of things (`obj_<word>`) and of this game's own art (`opposites_<key>`), with development stand-ins.
    static let standIns: [String: String] = [:]
    static let arts: [String: String] = ["hot": "🍲", "cold": "🍦", "big": "🐘", "small": "🐭", "up": "🎈", "down": "⚓", "day": "☀️", "night": "🌙", "open": "📭", "closed": "📦", "full": "🥛", "empty": "🫙", "wet": "🦆", "dry": "🐥", "fast": "🐇", "slow": "🐌", "long": "🧣", "short": "🎀", "awake": "🐱", "asleep": "😴"]
    /// Choices the app draws itself (no art file).
    static let drawn: [String: String] = [:]
    static let questions: [String: String] = [
        "hot": "This soup is hot. Which one is cold?",
        "big": "The elephant is big. Which one is small?",
        "up": "The balloon is up. Which one is down?",
        "day": "This is day. Which one is night?",
        "open": "This box is open. Which one is closed?",
        "full": "This glass is full. Which one is empty?",
        "wet": "This duck is wet. Which one is dry?",
        "fast": "The rabbit is fast. Which one is slow?",
        "long": "This scarf is long. Which one is short?",
        "awake": "This cat is awake. Which one is asleep?",
    ]
    static let names: [String: String] = [:]
    static let answers: [String: String] = [
        "hot": "cold",
        "big": "small",
        "up": "down",
        "day": "night",
        "open": "closed",
        "full": "empty",
        "wet": "dry",
        "fast": "slow",
        "long": "short",
        "awake": "asleep",
    ]
    static let rounds: [QuizRound] = [
        .init("hot", ["cold", "small", "down"], 0),
        .init("big", ["night", "small", "cold"], 1),
        .init("up", ["closed", "cold", "down"], 2),
        .init("day", ["night", "down", "small"], 0),
        .init("open", ["small", "closed", "night"], 1),
        .init("full", ["dry", "empty", "slow"], 1),
        .init("wet", ["dry", "short", "asleep"], 0),
        .init("fast", ["empty", "asleep", "slow"], 2),
        .init("long", ["short", "slow", "dry"], 0),
        .init("awake", ["empty", "asleep", "short"], 1),
    ]
}

extension OppositesGame {
    /// How each word acts itself out in the phase 1 world (the pair strip): a movement, a size change or a gentle effect.
    enum Act: String { case rise, sink, zip, creep, grow, shrink, glow, twinkle, snow, rain, pop }
    static let act: [String: Act] = ["up": .rise, "down": .sink, "fast": .zip, "slow": .creep, "big": .grow, "small": .shrink,
                                     "day": .glow, "night": .twinkle, "hot": .glow, "cold": .snow, "wet": .rain, "dry": .glow,
                                     "awake": .pop, "asleep": .creep, "open": .grow, "closed": .shrink, "full": .grow, "empty": .shrink,
                                     "long": .grow, "short": .shrink]
    /// Opposite words act opposite ways where it can be shown with movement or size.
    static func acts(_ a: String, _ b: String) -> (Act, Act) { (act[a] ?? .pop, act[b] ?? .pop) }
}
