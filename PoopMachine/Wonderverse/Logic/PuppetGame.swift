import Foundation

/// Puppet Theatre (`puppetTheatre`): the plans for the shared StepsGame. Bring the puppets on stage, open the curtain, and make them dance, sing and bow.
enum PuppetGame {
    static let standIns: [String: String] = ["lion": "🦁", "mouse": "🐭", "fox": "🦊", "owl": "🦉", "bunny": "🐰"]
    static let plans: [[MakeStep]] = [
        [.carry("puppets", ["lion", "mouse"]), .tap("curtain", 1), .tap("dance", 3), .tap("bow", 1)],
        [.carry("cast", ["fox", "owl", "bunny"]), .tap("curtain", 1), .tap("sing", 3)],
        [.tap("lights", 2), .carry("stars", ["lion", "bunny"]), .tap("dance", 3), .tap("bow", 1)],
    ]
    static let lines: [String: String] = [
        "puppets": "The show is about to start! Bring the lion and the mouse.",
        "curtain": "Press to open the curtain!",
        "dance": "Press to make them dance.",
        "bow": "Press to take a bow.",
        "cast": "A new show! Bring the fox, the owl and the bunny.",
        "sing": "Press to make them sing. La la la!",
        "lights": "Press to turn on the stage lights.",
        "stars": "Bring the lion and the bunny.",
    ]
    /// The picture on the big button for each press step (this game's art key).
    static let tools: [String: String] = ["curtain": "curtain", "dance": "dance", "bow": "clap", "sing": "music", "lights": "lamp"]
    static let toolStandIns: [String: String] = ["curtain": "🎭", "dance": "💃", "clap": "👏", "music": "🎵", "lamp": "💡"]
}
