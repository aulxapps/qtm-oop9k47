import Foundation

/// Surprise Egg Kingdom (`surpriseEggKingdom`): the plans for the shared StepsGame. Knock on a giant egg, crack it open and meet the surprise inside.
enum SurpriseEggGame {
    static let standIns: [String: String] = ["blanket": "🛏️", "star": "⭐", "bow": "🎀"]
    static let plans: [[MakeStep]] = [
        [.tap("knock", 3), .tap("crack", 2)],
        [.carry("warm", ["blanket"]), .tap("knock", 3), .tap("crack", 2)],
        [.carry("decorate", ["star", "bow"]), .tap("knock", 4), .tap("crack", 1)],
    ]
    static let lines: [String: String] = [
        "knock": "Press to knock on the egg. Knock, knock!",
        "crack": "Press to crack it open!",
        "warm": "This egg is chilly. Bring the blanket.",
        "decorate": "Decorate the egg with a star and a bow.",
    ]
    /// The picture on the big button for each press step (this game's art key).
    static let tools: [String: String] = ["knock": "knock", "crack": "crack"]
    static let toolStandIns: [String: String] = ["knock": "✊", "crack": "✨", "toy0": "🐥", "toy1": "🤖", "toy2": "🦄"]
}
