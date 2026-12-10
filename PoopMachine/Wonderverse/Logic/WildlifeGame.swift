import Foundation

/// Australian Wildlife Discovery (`wildlifeDiscovery`): the table of rounds for the shared QuizGame. Meet an Australian animal and find where it lives.
enum WildlifeGame {
    /// Pictures of things (`obj_<word>`) and of this game's own art (`wildlife_<key>`), with development stand-ins.
    static let standIns: [String: String] = [:]
    static let arts: [String: String] = ["koala": "🐨", "wombat": "🐻", "platypus": "🦫", "kangaroo": "🦘", "kookaburra": "🐦", "emu": "🦤", "echidna": "🦔", "possum": "🐿️", "frog": "🐸", "cockatoo": "🦜", "gumtree": "🌳", "burrow": "🕳️", "creek": "💧", "grassland": "🌾", "branch": "🪵", "log": "🪹", "hollow": "🕳"]
    /// Choices the app draws itself (no art file).
    static let drawn: [String: String] = [:]
    static let questions: [String: String] = [
        "koala": "Here is a koala. Where does it live?",
        "wombat": "A wombat! Where does it live?",
        "platypus": "A platypus! Where does it swim?",
        "kangaroo": "A kangaroo! Where does it hop?",
        "kookaburra": "A kookaburra! Where does it sit and laugh?",
        "emu": "An emu! Where does it run?",
        "echidna": "An echidna! Where does it hide?",
        "possum": "A possum! Where does it sleep?",
        "frog": "A green tree frog! Where does it swim?",
        "cockatoo": "A cockatoo! Where does it nest?",
    ]
    static let names: [String: String] = [
        "gumtree": "in the gum tree",
        "burrow": "in the burrow",
        "creek": "in the creek",
        "grassland": "on the grassy plain",
        "branch": "on the branch",
        "log": "in the hollow log",
        "hollow": "in the tree hollow",
    ]
    static let answers: [String: String] = [
        "koala": "gumtree",
        "wombat": "burrow",
        "platypus": "creek",
        "kangaroo": "grassland",
        "kookaburra": "branch",
        "emu": "grassland",
        "echidna": "log",
        "possum": "hollow",
        "frog": "creek",
        "cockatoo": "hollow",
    ]
    static let rounds: [QuizRound] = [
        .init("koala", ["gumtree", "creek", "burrow"], 0),
        .init("wombat", ["grassland", "burrow", "branch"], 1),
        .init("platypus", ["gumtree", "burrow", "creek"], 2),
        .init("kangaroo", ["grassland", "creek", "burrow"], 0),
        .init("kookaburra", ["creek", "branch", "burrow"], 1),
        .init("emu", ["hollow", "grassland", "creek"], 1),
        .init("echidna", ["log", "branch", "creek"], 0),
        .init("possum", ["creek", "grassland", "hollow"], 2),
        .init("frog", ["creek", "log", "branch"], 0),
        .init("cockatoo", ["burrow", "hollow", "creek"], 1),
    ]
}

extension WildlifeGame {
    /// How each animal goes home in the phase 1 world: hoppers bounce, birds fly, climbers go up, diggers go down into it.
    enum Move: String { case hop, fly, climb, dig, waddle }
    static let move: [String: Move] = ["kangaroo": .hop, "frog": .hop, "kookaburra": .fly, "cockatoo": .fly, "koala": .climb, "possum": .climb,
                                       "wombat": .dig, "echidna": .dig, "platypus": .dig, "emu": .waddle]
}
