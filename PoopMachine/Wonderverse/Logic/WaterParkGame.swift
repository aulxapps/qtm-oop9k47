import Foundation

/// Musical Water Park (`musicalWaterPark`): the plans for the shared StepsGame. Every splash plays a note: fountains, a water slide and a pool full of toys.
enum WaterParkGame {
    static let standIns: [String: String] = ["duck": "🦆", "boat": "⛵", "ball": "⚽", "floatring": "🛟"]
    static let plans: [[MakeStep]] = [
        [.tap("splash", 4), .carry("float", ["duck", "boat"])],
        [.carry("riders", ["duck", "floatring"]), .tap("slide", 3), .tap("splash", 2)],
        [.carry("play", ["ball", "boat", "duck"]), .tap("fountain", 4)],
    ]
    static let lines: [String: String] = [
        "splash": "Press to splash. Every splash sings!",
        "float": "Put the duck and the boat in the water.",
        "riders": "The water slide! Bring the duck and the float ring.",
        "slide": "Press to slide down. Wheee!",
        "play": "Fill the pool with the ball, the boat and the duck.",
        "fountain": "Press to play the fountain.",
    ]
    /// The picture on the big button for each press step (this game's art key).
    static let tools: [String: String] = ["splash": "drop", "slide": "go", "fountain": "jet"]
    static let toolStandIns: [String: String] = ["drop": "💧", "go": "▶️", "jet": "⛲"]
}
