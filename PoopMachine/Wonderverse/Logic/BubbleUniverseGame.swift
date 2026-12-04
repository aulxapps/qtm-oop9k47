import Foundation

/// Bubble Universe (`bubbleUniverse`): the plans for the shared StepsGame. Mix the bubble water, blow bubbles big and small, and pop them.
enum BubbleUniverseGame {
    static let standIns: [String: String] = ["soap": "🧼", "water": "💧", "wand": "🪄", "star": "⭐", "fish": "🐟"]
    static let plans: [[MakeStep]] = [
        [.carry("mix", ["soap", "water"]), .tap("blow", 4), .tap("pop", 3)],
        [.carry("dip", ["wand"]), .tap("giant", 4), .carry("inside", ["star", "fish"]), .tap("burst", 1)],
        [.carry("refill", ["soap", "water", "wand"]), .tap("shower", 5), .tap("catch", 3)],
    ]
    static let lines: [String: String] = [
        "mix": "Let's make bubbles! Bring the soap and the water.",
        "blow": "Press to blow bubbles!",
        "pop": "Press to pop them. Pop!",
        "dip": "Dip the wand.",
        "giant": "Press to blow one giant bubble!",
        "inside": "Put the star and the fish inside the bubble.",
        "burst": "Press to pop the giant bubble!",
        "refill": "More bubble water! Bring the soap, the water and the wand.",
        "shower": "Press for a bubble shower!",
        "catch": "Press to catch the bubbles.",
    ]
    /// The picture on the big button for each press step (this game's art key).
    static let tools: [String: String] = ["blow": "blow", "giant": "blow", "shower": "blow", "pop": "pop", "burst": "pop", "catch": "pop"]
    static let toolStandIns: [String: String] = ["blow": "🌬️", "pop": "👆"]
}
