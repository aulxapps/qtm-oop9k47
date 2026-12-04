import Foundation

/// Kinetic Sand Playground (`kineticSand`): the plans for the shared StepsGame. Press, mould, smooth and slice soft play sand.
enum KineticSandGame {
    static let standIns: [String: String] = ["starmould": "⭐", "shellmould": "🐚", "heartmould": "💗", "rake": "🧹", "roller": "🛼"]
    static let plans: [[MakeStep]] = [
        [.tap("press", 3), .carry("moulds", ["starmould", "shellmould", "heartmould"]), .tap("squish", 2)],
        [.carry("tools", ["rake", "roller"]), .tap("smooth", 3), .tap("slice", 2)],
        [.tap("pour", 3), .carry("shapes", ["heartmould", "starmould"]), .tap("squish", 3)],
    ]
    static let lines: [String: String] = [
        "press": "Press the sand down flat.",
        "moulds": "Make shapes! Bring the star, the shell and the heart.",
        "squish": "Press to squish them back. Squish!",
        "tools": "Bring the rake and the roller.",
        "smooth": "Press to roll it smooth.",
        "slice": "Press to slice the sand. So satisfying!",
        "pour": "Press to pour the sand. Shhhh.",
        "shapes": "Bring the heart and the star.",
    ]
    /// The picture on the big button for each press step (this game's art key).
    static let tools: [String: String] = ["press": "press", "squish": "squish", "smooth": "rolling", "slice": "cutter", "pour": "pour"]
    static let toolStandIns: [String: String] = ["press": "👇", "squish": "✊", "rolling": "〰️", "cutter": "➖", "pour": "⏳"]
}
