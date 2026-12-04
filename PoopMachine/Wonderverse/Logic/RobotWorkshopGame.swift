import Foundation

/// Robot Workshop (`robotWorkshop`): the plans for the shared StepsGame. Three robots need help: new power, a little oil, and a spring to dance.
enum RobotWorkshopGame {
    static let standIns: [String: String] = ["battery": "🔋", "oilcan": "🫗", "wheel": "🛞", "bulb": "💡", "spring": "🌀"]
    static let plans: [[MakeStep]] = [
        [.carry("power", ["battery"]), .tap("screw", 3), .tap("start", 1)],
        [.carry("fix", ["oilcan", "wheel"]), .tap("polish", 3), .carry("light", ["bulb"]), .tap("start", 1)],
        [.carry("bounce", ["spring", "battery"]), .tap("screw", 2), .tap("dance", 3)],
    ]
    static let lines: [String: String] = [
        "power": "This robot is sleepy. Bring a new battery.",
        "screw": "Press to tighten the screws.",
        "start": "Press the button to wake it up!",
        "fix": "This robot squeaks. Bring the oil can and a wheel.",
        "polish": "Press to polish it shiny.",
        "light": "Its light is out. Bring a bulb.",
        "bounce": "This robot wants to dance. Bring a spring and a battery.",
        "dance": "Press to make it dance!",
    ]
    /// The picture on the big button for each press step (this game's art key).
    static let tools: [String: String] = ["screw": "screwdriver", "start": "button", "polish": "cloth", "dance": "music"]
    static let toolStandIns: [String: String] = ["screwdriver": "🪛", "button": "🔘", "cloth": "🧽", "music": "🎵"]
}
