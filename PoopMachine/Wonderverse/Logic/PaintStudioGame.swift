import Foundation

/// Magical Paint Studio (`paintStudio`): the plans for the shared StepsGame. Bring the paints, brush the picture to life and add a sparkle.
enum PaintStudioGame {
    static let standIns: [String: String] = ["pinkpaint": "🩷", "yellowpaint": "💛", "bluepaint": "💙", "greenpaint": "💚", "glitter": "✨", "frame": "🖼️"]
    static let plans: [[MakeStep]] = [
        [.carry("paints", ["pinkpaint", "yellowpaint", "bluepaint"]), .tap("brush", 4), .tap("sparkle", 1)],
        [.carry("paints", ["greenpaint", "yellowpaint"]), .tap("brush", 3), .carry("shine", ["glitter"]), .tap("sparkle", 1)],
        [.tap("sketch", 2), .carry("paints", ["bluepaint", "pinkpaint", "greenpaint"]), .tap("brush", 4), .carry("hang", ["frame"])],
    ]
    static let lines: [String: String] = [
        "paints": "Bring the paints.",
        "brush": "Press to paint. Swish, swish!",
        "sparkle": "Press for a magic sparkle!",
        "shine": "Add some glitter.",
        "sketch": "Press to draw the picture first.",
        "hang": "Put it in a frame.",
    ]
    /// The picture on the big button for each press step (this game's art key).
    static let tools: [String: String] = ["brush": "brush", "sparkle": "wand", "sketch": "pencil"]
    static let toolStandIns: [String: String] = ["brush": "🖌️", "wand": "🪄", "pencil": "✏️"]
}
