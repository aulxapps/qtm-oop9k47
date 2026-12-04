import Foundation

/// Construction Paradise (`constructionParadise`): the building plans for the shared StepsGame.
enum ConstructionGame {
    static let standIns: [String: String] = ["brick": "🧱", "plank": "🪵", "window": "🪟", "roof": "🔺", "door": "🚪", "block": "🟨", "flag": "🚩", "rope": "🪢"]
    /// House, tower, bridge.
    static let plans: [[MakeStep]] = [
        [.carry("walls", ["brick", "plank", "window"]), .tap("lift", 3), .carry("top", ["roof", "door"]), .tap("paint", 2)],
        [.carry("blocks", ["brick", "block", "plank"]), .tap("lift", 4), .carry("flagpole", ["flag"])],
        [.tap("dig", 3), .carry("deck", ["plank", "rope", "brick"]), .tap("hammer", 3)],
    ]
    static let lines: [String: String] = [
        "walls": "Let's build a house! Bring the bricks, the plank and the window.", "lift": "Press the crane to lift!", "top": "Now the roof and the door.",
        "paint": "Press to paint it!", "blocks": "Let's build a tower! Bring the building things.", "flagpole": "Put the flag on top.",
        "dig": "Let's build a bridge! Press the digger to dig.", "deck": "Bring the plank, the rope and the brick.", "hammer": "Press the hammer. Tap, tap, tap!",
    ]
    /// The picture on the big button for each press step (art name, development stand-in).
    static let tools: [String: (art: String, standIn: String)] = [
        "lift": ("construction_crane", "🏗️"), "paint": ("construction_brush", "🖌️"), "dig": ("construction_digger", "🚜"), "hammer": ("construction_hammer", "🔨"),
    ]
}
