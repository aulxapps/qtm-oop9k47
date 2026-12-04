import Foundation

/// Around the World (`aroundTheWorld`): the table of rounds for the shared QuizGame. Visit a place and find the animal that lives there.
enum WorldGame {
    /// Pictures of things (`obj_<word>`) and of this game's own art (`world_<key>`), with development stand-ins.
    static let standIns: [String: String] = ["penguin": "🐧", "camel": "🐫", "monkey": "🐒", "whale": "🐋", "giraffe": "🦒", "panda": "🐼", "alligator": "🐊", "kangaroo": "🦘", "polarbear": "🐻‍❄️", "turtle": "🐢"]
    static let arts: [String: String] = ["snow": "🏔️", "desert": "🏜️", "jungle": "🌴", "ocean": "🌊", "savanna": "🌾", "bamboo": "🎋", "river": "🏞️", "outback": "🪃", "arctic": "🧊", "reef": "🪸"]
    /// Choices the app draws itself (no art file).
    static let drawn: [String: String] = [:]
    static let questions: [String: String] = [
        "snow": "A land of snow and ice. Who lives here?",
        "desert": "A hot sandy desert. Who lives here?",
        "jungle": "A leafy green jungle. Who lives here?",
        "ocean": "The deep blue ocean. Who lives here?",
        "savanna": "A wide grassy plain. Who lives here?",
        "bamboo": "A bamboo forest. Who lives here?",
        "river": "A warm slow river. Who lives here?",
        "outback": "The red outback. Who lives here?",
        "arctic": "The icy north. Who lives here?",
        "reef": "A coral reef. Who lives here?",
    ]
    static let names: [String: String] = [
        "polarbear": "polar bear",
    ]
    static let answers: [String: String] = [
        "snow": "penguin",
        "desert": "camel",
        "jungle": "monkey",
        "ocean": "whale",
        "savanna": "giraffe",
        "bamboo": "panda",
        "river": "alligator",
        "outback": "kangaroo",
        "arctic": "polarbear",
        "reef": "turtle",
    ]
    static let rounds: [QuizRound] = [
        .init("snow", ["penguin", "camel", "monkey"], 0),
        .init("desert", ["whale", "camel", "penguin"], 1),
        .init("jungle", ["giraffe", "whale", "monkey"], 2),
        .init("ocean", ["whale", "giraffe", "camel"], 0),
        .init("savanna", ["monkey", "giraffe", "penguin"], 1),
        .init("bamboo", ["kangaroo", "panda", "turtle"], 1),
        .init("river", ["alligator", "polarbear", "kangaroo"], 0),
        .init("outback", ["turtle", "panda", "kangaroo"], 2),
        .init("arctic", ["polarbear", "alligator", "panda"], 0),
        .init("reef", ["kangaroo", "turtle", "polarbear"], 1),
    ]
}
