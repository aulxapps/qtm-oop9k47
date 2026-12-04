import Foundation

/// Animal Fashion Studio (`animalFashionStudio`): the plans for the shared StepsGame. Dress three animal models, twirl them and take their photo.
enum FashionGame {
    static let standIns: [String: String] = ["hat": "🎩", "glasses": "👓", "scarf": "🧣", "bow": "🎀", "crown": "👑", "cape": "🧥", "boots": "👢"]
    static let plans: [[MakeStep]] = [
        [.carry("outfit", ["hat", "glasses", "scarf"]), .tap("twirl", 2), .carry("finish", ["bow"]), .tap("photo", 1)],
        [.carry("royal", ["crown", "cape"]), .tap("twirl", 2), .tap("photo", 1)],
        [.tap("mirror", 1), .carry("rainy", ["boots", "scarf", "hat"]), .tap("photo", 2)],
    ]
    static let lines: [String: String] = [
        "outfit": "Cat wants a new look. Bring the hat, the glasses and the scarf.",
        "twirl": "Press to twirl!",
        "finish": "One more thing: a bow.",
        "photo": "Press to take a photo. Click!",
        "royal": "Puppy wants to be royal. Bring the crown and the cape.",
        "mirror": "Press to look in the mirror.",
        "rainy": "Bunny is going out in the rain. Bring the boots, the scarf and the hat.",
    ]
    /// The picture on the big button for each press step (this game's art key).
    static let tools: [String: String] = ["twirl": "twirl", "photo": "camera", "mirror": "mirror"]
    static let toolStandIns: [String: String] = ["twirl": "🌀", "camera": "📸", "mirror": "🪞"]
}
