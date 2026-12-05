import Foundation

/// Oopsy's personality, introduced in stages (docs/OOPSY_HOME.md). Stage 1 (built): harmless funny moments on touch,
/// the signature phrase, gentle "try again" lines and learning-earned costumes. Later stages (animal friends
/// introducing games, sung alphabet and counting songs) reuse these types. Nothing here sells anything.
enum OopsyMoment: String, CaseIterable {
    case giggle, dance, sneeze, tumble, shoeOnHead, upsideDownBook

    /// What Oopsy says. Every line is original.
    var line: String {
        switch self {
        case .giggle: return "Hee hee! That tickles!"
        case .dance: return "Wiggle, wiggle, dance with me!"
        case .sneeze: return "Ah… ah… achoo! Oopsy!"
        case .tumble: return "Whoops! Oopsy fell over! I’m okay!"
        case .shoeOnHead: return "Is this a hat? Oopsy! It’s a shoe!"
        case .upsideDownBook: return "This book looks funny… Oopsy! It’s upside down!"
        }
    }
    /// A harmless prop shown for a funny mistake (drawn as an emoji stand-in until the painted layer exists).
    var prop: String? {
        switch self {
        case .shoeOnHead: return "👟"
        case .upsideDownBook: return "📖"
        default: return nil
        }
    }
    var motion: OopsyMotion {
        switch self {
        case .giggle: return .bounce
        case .dance: return .wiggle
        case .sneeze: return .pulse
        case .tumble: return .tumble
        case .shoeOnHead, .upsideDownBook: return .tilt
        }
    }
}

/// Reaction motions. Under Reduce Motion (system or the app's own switch) every motion becomes a gentle hop.
enum OopsyMotion: String, CaseIterable {
    case bounce, wiggle, pulse, tumble, tilt, hop
    var calm: OopsyMotion { CalmMotion.enabled ? .hop : self }
}

/// Picks the next funny moment without repeating the last one, in a fixed order so it can be tested.
struct OopsyMomentCycle {
    private(set) var index = -1
    mutating func next() -> OopsyMoment {
        index = (index + 1) % OopsyMoment.allCases.count
        return OopsyMoment.allCases[index]
    }
}

enum OopsyLines {
    /// Said when a child's answer isn't the one we wanted: never "wrong", always together.
    static let tryAgain = [OopsyBrand.signature, "Oopsy! Let’s look again together!", "Hmm, Oopsy thinks we can find it!"]
    /// Said when the child helps Oopsy find the answer.
    static let thanks = ["You found it! Thank you for helping Oopsy!", "Yay! You’re a super helper!", "Oops, I mean… hooray!"]
    static func tryAgain(_ n: Int) -> String { tryAgain[((n % tryAgain.count) + tryAgain.count) % tryAgain.count] }
    static func thanks(_ n: Int) -> String { thanks[((n % thanks.count) + thanks.count) % thanks.count] }
}

/// Costumes earned only by playing learning games (never bought, never advertised). Stored on the device.
enum OopsyWardrobe {
    struct Costume: Equatable { let id: String; let name: String; let afterLearningGames: Int }
    static let costumes = [
        Costume(id: "star_cap", name: "Star Cap", afterLearningGames: 3),
        Costume(id: "rainbow_scarf", name: "Rainbow Scarf", afterLearningGames: 6),
        Costume(id: "explorer_hat", name: "Explorer Hat", afterLearningGames: 10),
        Costume(id: "music_bow", name: "Music Bow", afterLearningGames: 15),
        Costume(id: "space_helmet", name: "Space Helmet", afterLearningGames: 20),
    ]
    private static let key = "oopsyLearningGamesFinished"
    static var learningGamesFinished: Int { UserDefaults.standard.integer(forKey: key) }
    /// Call when a learning game finishes; returns a costume just earned, if any.
    @discardableResult
    static func learningGameFinished(defaults: UserDefaults = .standard) -> Costume? {
        let n = defaults.integer(forKey: key) + 1
        defaults.set(n, forKey: key)
        return costumes.first { $0.afterLearningGames == n }
    }
    static func earned(after n: Int) -> [Costume] { costumes.filter { $0.afterLearningGames <= n } }
}

/// Original song words (not existing songs). Stage 2 adds sung audio; until then the words can be spoken.
enum OopsySongs {
    static let alphabet = [
        "A, B, C, here comes me, Oopsy dancing happily!",
        "D, E, F, G, my shoe’s on my head, silly me!",
        "H, I, J, K, L, M, N, let’s sing the letters once again!",
        "O, P, Q, R, S, T, U, Oopsy loves to learn with you!",
        "V, W, X, Y, Z, now you know your letters, yippee!",
    ]
    static let counting = [
        "One little star goes twinkle, two little stars say hi,",
        "three little stars go wobble, four stars across the sky,",
        "five little stars go tumble, Oopsy! Count them again!",
        "one, two, three, four, five, hooray, my clever friend!",
    ]
}
