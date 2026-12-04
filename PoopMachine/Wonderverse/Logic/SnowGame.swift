import Foundation

/// Snow Wonderland (`snowWonderland`): the plans for the shared StepsGame. Build a snowman, push the sledge and make an igloo cosy.
enum SnowGame {
    static let standIns: [String: String] = ["carrot": "🥕", "hat": "🎩", "scarf": "🧣", "teddy": "🧸", "bunny": "🐰", "flag": "🚩", "lantern": "🏮"]
    static let plans: [[MakeStep]] = [
        [.tap("roll", 3), .carry("dress", ["carrot", "hat", "scarf"]), .tap("snow", 2)],
        [.carry("riders", ["teddy", "bunny"]), .tap("push", 3)],
        [.tap("stack", 4), .carry("cosy", ["flag", "lantern"])],
    ]
    static let lines: [String: String] = [
        "roll": "Let's build a snowman! Press to roll the snowballs.",
        "dress": "Give him a carrot nose, a hat and a scarf.",
        "snow": "Press to make it snow!",
        "riders": "The sledge! Teddy and bunny want a ride.",
        "push": "Press to push. Wheee!",
        "stack": "An igloo! Press to stack the snow blocks.",
        "cosy": "Make it cosy: a flag and a lantern.",
    ]
    /// The picture on the big button for each press step (this game's art key).
    static let tools: [String: String] = ["roll": "snowball", "snow": "cloud", "push": "push", "stack": "block"]
    static let toolStandIns: [String: String] = ["snowball": "⚪", "cloud": "🌨️", "push": "👐", "block": "🧊"]
}
