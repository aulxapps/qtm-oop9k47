import Foundation

/// Squishy Monster Land (`squishyMonsterLand`): the plans for the shared StepsGame. Squish, feed, dress up and hug three soft friendly monsters.
enum SquishyMonsterGame {
    static let standIns: [String: String] = ["hat": "🎩", "glasses": "👓", "cookie": "🍪", "pudding": "🍮", "star": "⭐", "ball": "⚽"]
    static let plans: [[MakeStep]] = [
        [.tap("squish", 4), .carry("dress", ["hat", "glasses"]), .tap("giggle", 2)],
        [.carry("feed", ["cookie", "pudding"]), .tap("stretch", 3), .tap("bounce", 3)],
        [.tap("poke", 3), .carry("gifts", ["star", "ball"]), .tap("hug", 2)],
    ]
    static let lines: [String: String] = [
        "squish": "Press to squish the monster!",
        "dress": "Dress it up: a hat and glasses.",
        "giggle": "Press to tickle. Hee hee!",
        "feed": "This monster is hungry. Bring the cookie and the pudding.",
        "stretch": "Press to stretch it tall!",
        "bounce": "Press to bounce. Boing!",
        "poke": "Press for a gentle poke. Wobble, wobble!",
        "gifts": "Give it the star and the ball.",
        "hug": "Press for a big squishy hug.",
    ]
    /// The picture on the big button for each press step (this game's art key).
    static let tools: [String: String] = ["squish": "hand", "stretch": "hand", "poke": "hand", "giggle": "feather", "bounce": "spring", "hug": "hug"]
    static let toolStandIns: [String: String] = ["hand": "🖐️", "feather": "🪶", "spring": "🌀", "hug": "🤗"]
}
