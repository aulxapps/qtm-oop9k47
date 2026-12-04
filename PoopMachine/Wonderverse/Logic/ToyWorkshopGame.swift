import Foundation

/// Interactive Toy Workshop (`toyWorkshop`): the plans for the shared StepsGame. Make a toy car, a toy boat and a teddy bear, then wrap them up.
enum ToyWorkshopGame {
    static let standIns: [String: String] = ["wheel": "🛞", "block": "🟨", "bow": "🎀", "sail": "⛵", "buttons": "🔘", "ribbon": "🎗️"]
    static let plans: [[MakeStep]] = [
        [.carry("parts", ["wheel", "block"]), .tap("hammer", 3), .tap("paint", 2), .carry("wrap", ["bow"])],
        [.carry("rig", ["sail"]), .tap("sand", 3), .tap("paint", 2)],
        [.carry("stitch", ["buttons", "ribbon"]), .tap("stuff", 3), .tap("hug", 1)],
    ]
    static let lines: [String: String] = [
        "parts": "Let's make a toy car! Bring the wheel and the block.",
        "hammer": "Press the hammer. Tap, tap, tap!",
        "paint": "Press to paint it.",
        "wrap": "Wrap it with a bow.",
        "rig": "A toy boat! Bring the sail.",
        "sand": "Press to sand it smooth.",
        "stitch": "A teddy bear! Bring the buttons and the ribbon.",
        "stuff": "Press to fill it with fluff.",
        "hug": "Press to give it its first hug.",
    ]
    /// The picture on the big button for each press step (this game's art key).
    static let tools: [String: String] = ["hammer": "hammer", "paint": "brush", "sand": "sandpaper", "stuff": "fluff", "hug": "hug"]
    static let toolStandIns: [String: String] = ["hammer": "🔨", "brush": "🖌️", "sandpaper": "🧽", "fluff": "☁️", "hug": "🤗"]
}
