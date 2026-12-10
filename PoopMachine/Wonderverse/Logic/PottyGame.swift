import Foundation

/// Potty Training Adventure (`pottyAdventure`): the plans for the shared StepsGame. The potty routine, one calm step at a time: sit, try, wipe, flush, wash hands.
enum PottyGame {
    static let standIns: [String: String] = ["paper": "🧻", "soap": "🧼", "towel": "🧺", "stool": "🪜"]
    static let plans: [[MakeStep]] = [
        [.tap("sit", 1), .tap("go", 3), .carry("wipe", ["paper"]), .tap("flush", 1), .carry("wash", ["soap", "towel"])],
        [.carry("step", ["stool"]), .tap("sit", 1), .tap("go", 3), .carry("wipe", ["paper"]), .tap("flush", 1), .carry("wash", ["soap", "towel"])],
    ]
    static let lines: [String: String] = [
        "sit": "Press to sit down.",
        "go": "Now we sit and try, nice and relaxed. Take your time, and press when you're ready.",
        "wipe": "All done! Bring the paper to wipe, front to back.",
        "flush": "Press to flush. Bye bye!",
        "wash": "Wash hands with soap, then dry with the towel.",
        "step": "The big toilet! Bring the step stool.",
    ]
    /// The picture on the big button for each press step (this game's art key).
    static let tools: [String: String] = ["sit": "sit", "go": "wait", "flush": "flush"]
    static let toolStandIns: [String: String] = ["sit": "🧒", "wait": "⏳", "flush": "🌀"]
}
