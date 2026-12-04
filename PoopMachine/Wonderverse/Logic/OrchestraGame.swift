import Foundation

/// Animal Orchestra (`animalOrchestra`): the plans for the shared StepsGame. Hand out the instruments, then conduct the animal band.
enum OrchestraGame {
    static let standIns: [String: String] = ["drum": "🥁", "trumpet": "🎺", "guitar": "🎸", "violin": "🎻", "flute": "🪈"]
    static let plans: [[MakeStep]] = [
        [.carry("trio", ["drum", "trumpet", "guitar"]), .tap("play", 4)],
        [.carry("duo", ["violin", "flute"]), .tap("tune", 2), .tap("play", 4)],
        [.tap("count", 3), .carry("band", ["drum", "flute", "guitar"]), .tap("finale", 4)],
    ]
    static let lines: [String: String] = [
        "trio": "The cats want to play! Give them the drum, the trumpet and the guitar.",
        "play": "Press to conduct. One note each time!",
        "duo": "The frogs play soft music. Give them the violin and the flute.",
        "tune": "Press to tune up.",
        "count": "The bears are ready. Press to count them in: one, two, three!",
        "band": "Give them the drum, the flute and the guitar.",
        "finale": "Press for the big finale!",
    ]
    /// The picture on the big button for each press step (this game's art key).
    static let tools: [String: String] = ["play": "baton", "tune": "baton", "count": "baton", "finale": "baton"]
    static let toolStandIns: [String: String] = ["baton": "🪄"]
}
