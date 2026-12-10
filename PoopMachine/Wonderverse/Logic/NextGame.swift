import Foundation

/// What Happens Next? (`whatHappensNext`): the table of rounds for the shared QuizGame. Look at the picture and choose what happens next.
enum NextGame {
    /// Pictures of things (`obj_<word>`) and of this game's own art (`next_<key>`), with development stand-ins.
    static let standIns: [String: String] = [:]
    static let arts: [String: String] = ["egg": "🥚", "raincloud": "🌧️", "icecube": "🧊", "caterpillar": "🐛", "dough": "🫓", "tadpole": "🐟", "snowman": "⛄", "candles": "🎂", "muddy": "🐕", "sunset": "🌇", "chick": "🐥", "puddle": "💦", "water": "💧", "butterfly": "🦋", "bread": "🍞", "frog": "🐸", "melted": "🫠", "blownout": "🕯️", "clean": "🛁", "night": "🌙"]
    /// Choices the app draws itself (no art file).
    static let drawn: [String: String] = [:]
    static let questions: [String: String] = [
        "egg": "The egg is cracking. What happens next?",
        "raincloud": "A rain cloud is coming. What happens next?",
        "icecube": "The ice is in the sun. What happens next?",
        "caterpillar": "The caterpillar made a cocoon. What comes out?",
        "dough": "The dough goes in the oven. What comes out?",
        "tadpole": "The tadpole is growing legs. What will it be?",
        "snowman": "The sun shines on the snowman. What happens next?",
        "candles": "Blow the candles! What happens next?",
        "muddy": "Puppy has muddy paws and jumps in the bath. What happens next?",
        "sunset": "The sun goes down. What comes next?",
    ]
    static let names: [String: String] = [
        "chick": "a chick",
        "puddle": "puddles",
        "water": "water",
        "butterfly": "a butterfly",
        "bread": "bread",
        "frog": "a frog",
        "melted": "it melts",
        "blownout": "the candles go out",
        "clean": "a clean puppy",
        "night": "night time",
    ]
    static let answers: [String: String] = [
        "egg": "chick",
        "raincloud": "puddle",
        "icecube": "water",
        "caterpillar": "butterfly",
        "dough": "bread",
        "tadpole": "frog",
        "snowman": "melted",
        "candles": "blownout",
        "muddy": "clean",
        "sunset": "night",
    ]
    static let rounds: [QuizRound] = [
        .init("egg", ["chick", "bread", "puddle"], 0),
        .init("raincloud", ["butterfly", "puddle", "chick"], 1),
        .init("icecube", ["bread", "chick", "water"], 2),
        .init("caterpillar", ["butterfly", "water", "puddle"], 0),
        .init("dough", ["water", "bread", "butterfly"], 1),
        .init("tadpole", ["night", "frog", "clean"], 1),
        .init("snowman", ["melted", "frog", "blownout"], 0),
        .init("candles", ["clean", "night", "blownout"], 2),
        .init("muddy", ["clean", "melted", "frog"], 0),
        .init("sunset", ["blownout", "night", "melted"], 1),
    ]
}

extension NextGame {
    /// The phase 1 story strip keeps at most this many before → after pairs in view (the whole trip).
    static func stripRows(_ total: Int) -> Int { max(1, total) }
}
