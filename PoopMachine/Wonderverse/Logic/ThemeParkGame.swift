import Foundation

/// Theme Park (`themePark`): the rides for the shared StepsGame. Toys get on, the ride goes, everyone is happy.
enum ThemeParkGame {
    static let standIns: [String: String] = ["teddy": "🧸", "bunny": "🐰", "duck": "🦆", "balloon": "🎈"]
    /// Carousel, little train, slide.
    static let plans: [[MakeStep]] = [
        [.carry("riders", ["teddy", "bunny", "duck"]), .tap("spin", 4)],
        [.carry("passengers", ["teddy", "duck"]), .tap("ride", 3), .carry("treat", ["balloon"])],
        [.tap("climb", 3), .carry("sliders", ["bunny", "teddy", "duck"]), .tap("whoosh", 2)],
    ]
    static let lines: [String: String] = [
        "riders": "The carousel! Help teddy, bunny and duck get on.", "spin": "Press to make it go round!",
        "passengers": "The little train! Teddy and duck want a ride.", "ride": "Press to go. Choo choo!", "treat": "A balloon for the ride home.",
        "climb": "The big slide! Press to climb the steps.", "sliders": "Who wants to slide? Bring them up.", "whoosh": "Press to slide. Whoosh!",
    ]
}
