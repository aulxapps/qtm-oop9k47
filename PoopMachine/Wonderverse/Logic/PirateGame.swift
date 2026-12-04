import Foundation

/// Pirate Discovery Island (`pirateIsland`): the plans for the shared StepsGame. Read the map, sail to the island, dig, and fill the treasure chest.
enum PirateGame {
    static let standIns: [String: String] = ["map": "🗺️", "telescope": "🔭", "spade": "🥄", "coin": "🪙", "gem": "💎"]
    static let plans: [[MakeStep]] = [
        [.carry("ready", ["map", "telescope"]), .tap("sail", 3)],
        [.tap("row", 2), .carry("tools", ["spade"]), .tap("dig", 4)],
        [.carry("treasure", ["coin", "gem"]), .tap("cheer", 2)],
    ]
    static let lines: [String: String] = [
        "ready": "Ahoy! Bring the map and the telescope.",
        "sail": "Press to sail the ship.",
        "row": "Land ahoy! Press to row to the beach.",
        "tools": "Bring the spade.",
        "dig": "Press to dig. Dig, dig, dig!",
        "treasure": "We found it! Put the coin and the gem in the chest.",
        "cheer": "Press to cheer. Hooray!",
    ]
    /// The picture on the big button for each press step (this game's art key).
    static let tools: [String: String] = ["sail": "wind", "row": "oar", "dig": "digging", "cheer": "cheer"]
    static let toolStandIns: [String: String] = ["wind": "🌬️", "oar": "🚣", "digging": "⛏️", "cheer": "🎉"]
}
