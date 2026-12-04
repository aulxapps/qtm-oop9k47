import Foundation

/// Interactive Dollhouse (`interactiveDollhouse`): the plans for the shared StepsGame. Bedtime in the bedroom, dinner in the kitchen, bath time in the bathroom.
enum DollhouseGame {
    static let standIns: [String: String] = ["pillow": "☁️", "blanket": "🛏️", "teddy": "🧸", "cup": "🥤", "plate": "🍽️", "spoon": "🥄", "soap": "🧼", "towel": "🧺", "duck": "🦆"]
    static let plans: [[MakeStep]] = [
        [.carry("bed", ["pillow", "blanket", "teddy"]), .tap("lights", 1), .tap("lullaby", 3)],
        [.carry("table", ["cup", "plate", "spoon"]), .tap("cook", 3), .tap("serve", 1)],
        [.carry("bath", ["soap", "towel", "duck"]), .tap("splash", 3)],
    ]
    static let lines: [String: String] = [
        "bed": "Bedtime! Bring the pillow, the blanket and teddy.",
        "lights": "Press to turn the lamp down low.",
        "lullaby": "Press to play a lullaby.",
        "table": "Dinner time! Lay the cup, the plate and the spoon.",
        "cook": "Press to stir the pot.",
        "serve": "Press the bell. Dinner is ready!",
        "bath": "Bath time! Bring the soap, the towel and the duck.",
        "splash": "Press to splash!",
    ]
    /// The picture on the big button for each press step (this game's art key).
    static let tools: [String: String] = ["lights": "lamp", "lullaby": "music", "cook": "pot", "serve": "bell", "splash": "splash"]
    static let toolStandIns: [String: String] = ["lamp": "💡", "music": "🎵", "pot": "🍲", "bell": "🔔", "splash": "💦"]
}
