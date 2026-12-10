import Foundation

/// Little Weather Scientist (`weatherScientist`): the table of rounds for the shared QuizGame. Look at the weather, then choose what we need for it.
enum WeatherGame {
    /// Pictures of things (`obj_<word>`) and of this game's own art (`weather_<key>`), with development stand-ins.
    static let standIns: [String: String] = ["sunhat": "👒", "umbrella": "☂️", "mittens": "🧤", "kite": "🪁"]
    static let arts: [String: String] = ["sunny": "☀️", "rainy": "🌧️", "snowy": "🌨️", "windy": "🌬️"]
    static let questions: [String: String] = [
        "sunny": "It is sunny! What do we wear on our head?",
        "rainy": "It is raining! What keeps us dry?",
        "snowy": "It is snowing! What keeps our hands warm?",
        "windy": "It is windy! What can we fly?",
    ]
    static let names: [String: String] = [:]
    static let answers: [String: String] = [
        "sunny": "sunhat",
        "rainy": "umbrella",
        "snowy": "mittens",
        "windy": "kite",
    ]
    static let rounds: [QuizRound] = [
        .init("sunny", ["sunhat", "mittens", "umbrella"], 0),
        .init("rainy", ["kite", "umbrella", "sunhat"], 1),
        .init("snowy", ["sunhat", "kite", "mittens"], 2),
        .init("windy", ["kite", "mittens", "sunhat"], 0),
        .init("rainy", ["umbrella", "mittens", "kite"], 0),
        .init("windy", ["umbrella", "kite", "mittens"], 1),
        .init("sunny", ["kite", "sunhat", "mittens"], 1),
        .init("snowy", ["mittens", "umbrella", "sunhat"], 0),
    ]
}

extension WeatherGame {
    /// The weather that happens in the world when the child picks the right thing for it (phase 1 world).
    static let effect: [String: String] = ["sunny": "sun", "rainy": "rain", "snowy": "snow", "windy": "wind"]
}
