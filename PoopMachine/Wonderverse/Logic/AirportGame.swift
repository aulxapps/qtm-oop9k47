import Foundation

/// Miniature Airport (`miniatureAirport`): the plans for the shared StepsGame. Load the bags, board the passengers, take off and land.
enum AirportGame {
    static let standIns: [String: String] = ["suitcase": "🧳", "backpack": "🎒", "teddy": "🧸", "bunny": "🐰", "duck": "🦆", "ticket": "🎫"]
    static let plans: [[MakeStep]] = [
        [.carry("bags", ["suitcase", "backpack", "teddy"]), .tap("load", 3), .tap("takeoff", 2)],
        [.carry("tickets", ["ticket"]), .carry("passengers", ["bunny", "duck"]), .tap("board", 3)],
        [.tap("land", 3), .carry("unload", ["suitcase", "backpack"]), .tap("wave", 1)],
    ]
    static let lines: [String: String] = [
        "bags": "The aeroplane is ready. Bring the suitcase, the backpack and teddy.",
        "load": "Press to load the bags.",
        "takeoff": "Press to take off. Whoosh!",
        "tickets": "Tickets, please! Bring the ticket.",
        "passengers": "Bunny and duck are flying today.",
        "board": "Press to climb the steps.",
        "land": "Here comes a plane! Press to bring it down gently.",
        "unload": "Unload the suitcase and the backpack.",
        "wave": "Press to wave hello!",
    ]
    /// The picture on the big button for each press step (this game's art key).
    static let tools: [String: String] = ["load": "belt", "takeoff": "go", "board": "go", "land": "landing", "wave": "wave"]
    static let toolStandIns: [String: String] = ["belt": "🛄", "go": "🛫", "landing": "🛬", "wave": "👋"]
}
