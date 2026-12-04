import Foundation

/// Happy Healthy Habits (`healthyHabits`): the plans for the shared StepsGame. Brush teeth, wash hands and eat a healthy snack.
enum HealthyHabitsGame {
    static let standIns: [String: String] = ["toothbrush": "🪥", "toothpaste": "🧴", "cup": "🥤", "soap": "🧼", "towel": "🧺", "apple": "🍎", "carrot": "🥕", "water": "💧"]
    static let plans: [[MakeStep]] = [
        [.carry("ready", ["toothbrush", "toothpaste"]), .tap("brush", 4), .carry("rinse", ["cup"])],
        [.carry("soapup", ["soap"]), .tap("scrub", 4), .carry("dryhands", ["towel"])],
        [.carry("snack", ["apple", "carrot", "water"]), .tap("munch", 3)],
    ]
    static let lines: [String: String] = [
        "ready": "Time to brush teeth! Bring the toothbrush and the toothpaste.",
        "brush": "Press to brush. Round and round!",
        "rinse": "Bring the cup to rinse.",
        "soapup": "Time to wash hands! Bring the soap.",
        "scrub": "Press to scrub. Rub, rub, rub!",
        "dryhands": "Dry with the towel.",
        "snack": "Snack time! Bring the apple, the carrot and the water.",
        "munch": "Press to munch. Crunch, crunch!",
    ]
    /// The picture on the big button for each press step (this game's art key).
    static let tools: [String: String] = ["brush": "brush", "scrub": "bubbles", "munch": "munch"]
    static let toolStandIns: [String: String] = ["brush": "🪥", "bubbles": "🫧", "munch": "😋"]
}
