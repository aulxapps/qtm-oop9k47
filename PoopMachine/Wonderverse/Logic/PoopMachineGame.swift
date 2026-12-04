import Foundation

/// Ultimate Poop Machine (`ultimatePoopMachine`): the plans for the shared StepsGame. Feed the silly machine, turn the crank, plop, and flush it away.
enum PoopMachineGame {
    static let standIns: [String: String] = ["apple": "🍎", "banana": "🍌", "carrot": "🥕", "corn": "🌽", "cheese": "🧀", "paper": "🧻", "soap": "🧼"]
    static let plans: [[MakeStep]] = [
        [.carry("feed", ["apple", "banana", "carrot"]), .tap("crank", 4), .tap("plop", 1), .tap("flush", 2)],
        [.carry("snack", ["corn", "cheese"]), .tap("rumble", 3), .tap("plop", 2), .carry("clean", ["paper", "soap"])],
        [.carry("feast", ["apple", "corn", "banana"]), .tap("crank", 3), .tap("sparkle", 2), .tap("flush", 1)],
    ]
    static let lines: [String: String] = [
        "feed": "Feed the machine! Bring the apple, the banana and the carrot.",
        "crank": "Press to turn the crank. Round and round!",
        "plop": "Press the big button. Plop!",
        "flush": "Press to flush it away. Whoosh!",
        "snack": "More food! Bring the corn and the cheese.",
        "rumble": "Press to make its tummy rumble.",
        "clean": "Bring the paper and the soap to clean up.",
        "feast": "A feast! Bring the apple, the corn and the banana.",
        "sparkle": "Press for a sparkly rainbow plop!",
    ]
    /// The picture on the big button for each press step (this game's art key).
    static let tools: [String: String] = ["crank": "crank", "rumble": "crank", "plop": "plop", "sparkle": "plop", "flush": "flush"]
    static let toolStandIns: [String: String] = ["crank": "⚙️", "plop": "💩", "flush": "🌀"]
}
