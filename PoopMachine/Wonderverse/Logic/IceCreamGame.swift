import Foundation

/// Ice Cream Factory (`iceCreamFactory`): the plans for the shared StepsGame. Churn, scoop, decorate and serve a sundae, a cone and an ice lolly.
enum IceCreamGame {
    static let standIns: [String: String] = ["vanilla": "🍨", "strawberry": "🍓", "blueberry": "🫐", "banana": "🍌", "cherry": "🍒", "sprinkles": "✨", "wafer": "🧇"]
    static let plans: [[MakeStep]] = [
        [.tap("churn", 3), .carry("scoops", ["vanilla", "strawberry", "blueberry"]), .carry("topping", ["cherry", "sprinkles"]), .tap("serve", 1)],
        [.carry("cone", ["strawberry", "banana"]), .tap("swirl", 3), .carry("wafers", ["wafer"])],
        [.tap("pour", 2), .tap("freeze", 3), .carry("dip", ["sprinkles", "cherry"])],
    ]
    static let lines: [String: String] = [
        "churn": "Let's make a sundae! Press to churn the ice cream.",
        "scoops": "Add the scoops: vanilla, strawberry and blueberry.",
        "topping": "A cherry and sprinkles on top!",
        "serve": "Ring the bell to serve!",
        "cone": "Now a cone! Add strawberry and banana.",
        "swirl": "Press to swirl it round.",
        "wafers": "Pop a wafer in.",
        "pour": "An ice lolly! Press to pour the juice.",
        "freeze": "Press to freeze it. Brrr!",
        "dip": "Dip it in sprinkles and add a cherry.",
    ]
    /// The picture on the big button for each press step (this game's art key).
    static let tools: [String: String] = ["churn": "churn", "swirl": "churn", "pour": "jug", "freeze": "freezer", "serve": "bell"]
    static let toolStandIns: [String: String] = ["churn": "🥛", "jug": "🫗", "freezer": "❄️", "bell": "🔔"]
}
