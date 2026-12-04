import Foundation

/// Space Station (`spaceStation`): the plans for the shared StepsGame. Suit up, launch the rocket, dock at the station and hop on the moon.
enum SpaceStationGame {
    static let standIns: [String: String] = ["spacehelmet": "🪖", "boots": "👢", "battery": "🔋", "star": "⭐", "flag": "🚩"]
    static let plans: [[MakeStep]] = [
        [.carry("suit", ["spacehelmet", "boots"]), .tap("count", 3), .tap("launch", 1)],
        [.carry("supplies", ["battery", "star"]), .tap("dock", 3), .tap("float", 2)],
        [.tap("land", 2), .carry("explore", ["flag", "boots"]), .tap("hop", 3)],
    ]
    static let lines: [String: String] = [
        "suit": "Suit up! Bring the helmet and the boots.",
        "count": "Press to count down: three, two, one!",
        "launch": "Press to blast off!",
        "supplies": "The station needs a battery and a star.",
        "dock": "Press to dock gently.",
        "float": "Press to float. Wheee!",
        "land": "The moon! Press to land softly.",
        "explore": "Bring the flag and the moon boots.",
        "hop": "Press to hop on the moon. Boing!",
    ]
    /// The picture on the big button for each press step (this game's art key).
    static let tools: [String: String] = ["count": "countdown", "launch": "launch", "dock": "dock", "float": "float", "land": "launch", "hop": "hop"]
    static let toolStandIns: [String: String] = ["countdown": "⏱️", "launch": "🚀", "dock": "🧲", "float": "🎈", "hop": "🦘"]
}
