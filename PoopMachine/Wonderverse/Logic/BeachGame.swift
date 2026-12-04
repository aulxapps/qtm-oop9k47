import Foundation

/// Magical Beach (`magicalBeach`): the plans for the shared StepsGame. Build a sandcastle, sail the toys and dig up shells.
enum BeachGame {
    static let standIns: [String: String] = ["bucket": "🪣", "spade": "🥄", "shell": "🐚", "flag": "🚩", "boat": "⛵", "duck": "🦆", "star": "⭐"]
    static let plans: [[MakeStep]] = [
        [.tap("dig", 3), .carry("build", ["bucket", "spade", "shell"]), .tap("pat", 3), .carry("top", ["flag"])],
        [.carry("sail", ["boat", "duck"]), .tap("waves", 3)],
        [.tap("dig", 4), .carry("treasure", ["shell", "star"])],
    ]
    static let lines: [String: String] = [
        "dig": "Press to dig the sand.",
        "build": "Bring the bucket, the spade and a shell.",
        "pat": "Press to pat the castle smooth.",
        "top": "A flag for the top!",
        "sail": "The water is calm. Put the boat and the duck in.",
        "waves": "Press to make little waves.",
        "treasure": "Look what we found! A shell and a starfish.",
    ]
    /// The picture on the big button for each press step (this game's art key).
    static let tools: [String: String] = ["dig": "digging", "pat": "hand", "waves": "wave"]
    static let toolStandIns: [String: String] = ["digging": "⛏️", "hand": "🖐️", "wave": "🌊"]
}
