import Foundation

/// Fantasy Castle (`fantasyCastle`): the plans for the shared StepsGame. Open the castle gate, dress for the royal ball and grow the castle garden.
enum CastleGame {
    static let standIns: [String: String] = ["key": "🔑", "flag": "🚩", "lantern": "🏮", "crown": "👑", "cape": "🧥", "flower": "🌸"]
    static let plans: [[MakeStep]] = [
        [.carry("gate", ["key"]), .tap("open", 2), .carry("flags", ["flag", "lantern"])],
        [.carry("royal", ["crown", "cape"]), .tap("trumpet", 3), .tap("dance", 2)],
        [.carry("plant", ["flower"]), .tap("water", 3), .tap("sparkle", 2)],
    ]
    static let lines: [String: String] = [
        "gate": "The castle gate is locked. Bring the key.",
        "open": "Press to open the gate. Creak!",
        "flags": "Hang up the flag and the lantern.",
        "royal": "The royal ball! Bring the crown and the cape.",
        "trumpet": "Press to sound the trumpet. Ta-da!",
        "dance": "Press to dance.",
        "plant": "The castle garden needs a flower.",
        "water": "Press to water it.",
        "sparkle": "Press for a little magic sparkle.",
    ]
    /// The picture on the big button for each press step (this game's art key).
    static let tools: [String: String] = ["open": "gate", "trumpet": "horn", "dance": "dance", "water": "can", "sparkle": "wand"]
    static let toolStandIns: [String: String] = ["gate": "🚪", "horn": "🎺", "dance": "💃", "can": "💧", "wand": "🪄"]
}
