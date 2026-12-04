import Foundation

/// Happy Little Farm (`happyFarm`): the plans for the shared StepsGame. Feed and milk the cow, collect the eggs and grow carrots.
enum FarmGame {
    static let standIns: [String: String] = ["hay": "🌾", "bucket": "🪣", "corn": "🌽", "egg": "🥚", "basket": "🧺", "seeds": "🌰", "carrot": "🥕"]
    static let plans: [[MakeStep]] = [
        [.carry("feed", ["hay", "bucket"]), .tap("milk", 3), .tap("pat", 1)],
        [.carry("scatter", ["corn"]), .tap("collect", 3), .carry("eggs", ["egg", "basket"])],
        [.carry("plant", ["seeds"]), .tap("water", 3), .tap("grow", 2), .carry("harvest", ["carrot"])],
    ]
    static let lines: [String: String] = [
        "feed": "Good morning, cow! Bring the hay and the bucket.",
        "milk": "Press to milk the cow.",
        "pat": "Press to pat her. Moo!",
        "scatter": "The hens are hungry. Bring the corn.",
        "collect": "Press to look in the nests.",
        "eggs": "Put the egg in the basket.",
        "plant": "Time to plant! Bring the seeds.",
        "water": "Press to water them.",
        "grow": "Press to let the sun shine.",
        "harvest": "Pull up the carrot!",
    ]
    /// The picture on the big button for each press step (this game's art key).
    static let tools: [String: String] = ["milk": "milking", "pat": "hand", "collect": "nest", "water": "can", "grow": "sun"]
    static let toolStandIns: [String: String] = ["milking": "🥛", "hand": "🖐️", "nest": "🪺", "can": "💧", "sun": "☀️"]
}
