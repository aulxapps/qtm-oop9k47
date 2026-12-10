import Foundation

/// From Seed to Flower (`seedToFlower`): the table of rounds for the shared QuizGame. How a plant grows: what comes next, and what does it need?
enum SeedGame {
    /// Pictures of things (`obj_<word>`) and of this game's own art (`seed_<key>`), with development stand-ins.
    static let standIns: [String: String] = [:]
    static let arts: [String: String] = ["seed": "🌰", "sprout": "🌱", "bud": "🌷", "flower": "🌼", "thirsty": "🥀", "shade": "🌑", "pot": "🪴", "water": "💧", "sun": "☀️", "bee": "🐝"]
    static let questions: [String: String] = [
        "seed": "Here is a seed. What grows from it next?",
        "sprout": "A little sprout! What comes next?",
        "bud": "A bud! What will it open into?",
        "thirsty": "The plant is thirsty. What does it need?",
        "shade": "The plant is in the dark. What does it need?",
        "pot": "An empty pot. What do we plant in it?",
        "flower": "The flower is open. Who comes to visit?",
    ]
    static let names: [String: String] = [:]
    static let answers: [String: String] = [
        "seed": "sprout",
        "sprout": "bud",
        "bud": "flower",
        "thirsty": "water",
        "shade": "sun",
        "pot": "seed",
        "flower": "bee",
    ]
    static let rounds: [QuizRound] = [
        .init("seed", ["sprout", "flower", "bee"], 0),
        .init("sprout", ["seed", "bud", "sun"], 1),
        .init("bud", ["pot", "sprout", "flower"], 2),
        .init("thirsty", ["water", "bee", "seed"], 0),
        .init("shade", ["water", "sun", "pot"], 1),
        .init("pot", ["bee", "seed", "sun"], 1),
        .init("seed", ["bud", "water", "sprout"], 2),
        .init("thirsty", ["sun", "water", "flower"], 1),
        .init("bud", ["flower", "seed", "bee"], 0),
        .init("flower", ["pot", "water", "bee"], 2),
    ]
}

extension SeedGame {
    /// The pot's plant after `steps` right answers of `total` (phase 1 world): a seed, then a sprout that grows taller,
    /// a bud, and a flower on the last answer. Every right answer changes the picture or its size.
    static func growth(_ steps: Int, of total: Int) -> (art: String, scale: CGFloat) {
        let n = max(1, total), s = min(max(0, steps), n)
        if s == 0 { return ("seed", 0.55) }
        if s == n { return ("flower", 1.0) }
        let f = CGFloat(s) / CGFloat(n)                              // 0 < f < 1
        if f < 0.5 { return ("sprout", 0.6 + f * 0.6) }              // sprout, taller with each answer
        return ("bud", 0.75 + (f - 0.5) * 0.5)                       // bud, opening
    }
    /// The bee only visits a finished flower.
    static func beeVisits(_ steps: Int, of total: Int) -> Bool { steps >= max(1, total) }
}
