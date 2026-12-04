import Foundation

/// Build a Robot (`buildARobot`): the plans for the shared StepsGame. Follow the plan: bring the parts, tighten the bolts, switch the robot on.
enum BuildARobotGame {
    static let standIns: [String: String] = ["robohead": "🤖", "robobody": "🟦", "roboarms": "🦾", "robolegs": "🦿", "antenna": "📡", "wheels": "🛞"]
    static let plans: [[MakeStep]] = [
        [.carry("body", ["robohead", "robobody", "roboarms"]), .tap("bolt", 3), .carry("legs", ["robolegs", "antenna"]), .tap("power", 1)],
        [.carry("base", ["robobody", "wheels"]), .tap("bolt", 2), .carry("top", ["robohead", "antenna"]), .tap("power", 1)],
        [.tap("plan", 2), .carry("parts", ["robohead", "roboarms", "robolegs"]), .tap("bolt", 3), .tap("power", 1)],
    ]
    static let lines: [String: String] = [
        "body": "Bring the head, the body and the arms.",
        "bolt": "Press to tighten the bolts.",
        "legs": "Now the legs and the antenna.",
        "power": "Press the button to switch it on!",
        "base": "A rolling robot! Bring the body and the wheels.",
        "top": "Now the head and the antenna.",
        "plan": "Press to look at the plan.",
        "parts": "Bring the head, the arms and the legs.",
    ]
    /// The picture on the big button for each press step (this game's art key).
    static let tools: [String: String] = ["bolt": "spanner", "power": "button", "plan": "blueprint"]
    static let toolStandIns: [String: String] = ["spanner": "🔧", "button": "🔘", "blueprint": "📐"]
}
