import Foundation

/// What a grown-up told us during first launch. Stored only on this device (UserDefaults), never sent anywhere, never
/// used for analytics. The nickname is optional; leaving it empty stores nothing.
struct LearningProfile: Equatable, Codable {
    enum Interest: String, CaseIterable, Codable, Identifiable {
        case lettersWords, numbersShapes, creativity, memoryProblems
        var id: String { rawValue }
        var title: String {
            switch self {
            case .lettersWords: return "Letters & words"
            case .numbersShapes: return "Numbers & shapes"
            case .creativity: return "Creativity"
            case .memoryProblems: return "Memory & puzzles"
            }
        }
    }
    enum Stage: String, CaseIterable, Codable, Identifiable {
        case starting, exploring, confident
        var id: String { rawValue }
        var title: String { switch self { case .starting: return "Just starting"; case .exploring: return "Exploring"; case .confident: return "Confident" } }
        var detail: String {
            switch self {
            case .starting: return "New to letters and numbers"
            case .exploring: return "Knows a few already"
            case .confident: return "Ready for a challenge"
            }
        }
    }

    /// 2...5, or nil for "another age" (then picks are balanced and not age-filtered).
    var age: Int?
    var nickname: String?
    var interests: Set<Interest> = []
    var stage: Stage = .exploring

    static let ages = 2...5
    private static let key = "oopsyLearningProfile"

    static func load() -> LearningProfile? {
        guard let d = UserDefaults.standard.data(forKey: key) else { return nil }
        return try? JSONDecoder().decode(LearningProfile.self, from: d)
    }
    func save() {
        var p = self; p.nickname = Self.clean(nickname)
        if let d = try? JSONEncoder().encode(p) { UserDefaults.standard.set(d, forKey: Self.key) }
    }
    static func forget() { UserDefaults.standard.removeObject(forKey: key) }

    /// Letters, spaces, apostrophes and hyphens only, at most 16 characters; anything else is dropped. Empty → nil.
    static func clean(_ s: String?) -> String? {
        guard let s else { return nil }
        let kept = s.unicodeScalars.filter { CharacterSet.letters.contains($0) || " '’-".unicodeScalars.contains($0) }
        let t = String(String.UnicodeScalarView(kept)).trimmingCharacters(in: .whitespaces)
        return t.isEmpty ? nil : String(t.prefix(16))
    }
}

/// Picks games for the profile from what this child can actually see (never an unapproved or hidden route).
enum Recommender {
    struct Tags { let interests: Set<LearningProfile.Interest>; let minAge: Int; let level: Int }   // level 1 simple … 3 harder

    /// Every catalogue route, tagged once. Unknown routes get balanced defaults.
    static let tags: [String: Tags] = {
        typealias I = LearningProfile.Interest
        func t(_ i: [I], _ a: Int, _ l: Int) -> Tags { Tags(interests: Set(i), minAge: a, level: l) }
        return [
            // original games
            "abc": t([.lettersWords], 2, 1), "traceLetters": t([.lettersWords], 3, 2), "counting": t([.numbersShapes], 2, 1),
            "colorsShapes": t([.numbersShapes], 2, 1), "colorSort": t([.numbersShapes, .memoryProblems], 2, 1),
            "shadowMatch": t([.memoryProblems], 3, 2), "bodyParts": t([.lettersWords], 2, 1), "feelings": t([.lettersWords], 3, 1),
            "animalSafari": t([.lettersWords, .memoryProblems], 2, 1), "bubblePop": t([.creativity], 2, 1), "flush": t([.creativity], 2, 1),
            "bath": t([.creativity], 2, 1), "dinoStomp": t([.lettersWords], 3, 2), "piano": t([.creativity], 2, 1),
            "soundboard": t([.creativity], 2, 1), "fingerPaint": t([.creativity], 2, 1), "balloon": t([.creativity], 2, 1),
            "fireworks": t([.creativity], 2, 1), "monster": t([.creativity], 2, 1), "jelly": t([.creativity], 2, 1),
            "peekaboo": t([.memoryProblems], 2, 1), "chainPop": t([.memoryProblems], 3, 2), "spaceZoom": t([.creativity], 3, 1),
            "shapeCatcher": t([.numbersShapes], 2, 1), "spinningWheel": t([.memoryProblems], 2, 1), "kaleidoscope": t([.creativity], 2, 1),
            // premium LEARN
            "alphabetVillage": t([.lettersWords], 2, 1), "phonicsExpress": t([.lettersWords], 3, 2), "first500Words": t([.lettersWords], 2, 1),
            "writingGarden": t([.lettersWords], 4, 3), "livingStorybooks": t([.lettersWords], 3, 2), "numberIsland": t([.numbersShapes], 2, 1),
            "littleSupermarket": t([.numbersShapes, .lettersWords], 3, 2), "shapeFactory": t([.numbersShapes], 2, 1),
            "patternRailway": t([.memoryProblems, .numbersShapes], 3, 2), "bigSmallWorld": t([.numbersShapes], 2, 1),
            "numberConstruction": t([.numbersShapes], 4, 3), "puzzleKingdom": t([.memoryProblems], 3, 2), "colourLab": t([.creativity, .numbersShapes], 2, 1),
            "weatherScientist": t([.memoryProblems], 4, 2), "discoverUniverse": t([.memoryProblems], 4, 3), "seedToFlower": t([.memoryProblems], 3, 2),
            "wildlifeDiscovery": t([.lettersWords], 3, 2), "oceanLab": t([.memoryProblems], 3, 2), "feelingsVillage": t([.lettersWords], 3, 1),
            "animalDoctor": t([.memoryProblems], 3, 2), "pottyAdventure": t([.memoryProblems], 2, 1), "healthyHabits": t([.memoryProblems], 3, 1),
            "roadSafetyTown": t([.memoryProblems], 4, 2), "recyclingCentre": t([.memoryProblems], 3, 2), "memoryMansion": t([.memoryProblems], 4, 3),
            "shadowTheatre": t([.memoryProblems], 3, 2), "animalOrchestra": t([.creativity], 2, 1), "musicalRainbow": t([.creativity], 2, 1),
            "buildARobot": t([.memoryProblems, .numbersShapes], 4, 3), "whatHappensNext": t([.memoryProblems], 4, 3),
            "oppositesAdventure": t([.lettersWords], 3, 2), "aroundTheWorld": t([.lettersWords], 4, 2),
        ]
    }()

    static func tags(for id: String) -> Tags {
        tags[id] ?? Tags(interests: [.creativity], minAge: 2, level: 1)
    }

    /// Higher = better fit. Interests matter most, then age, then how close the level is to the skill stage.
    static func score(_ id: String, profile p: LearningProfile) -> Int {
        let t = tags(for: id)
        var s = 0
        let overlap = t.interests.intersection(p.interests).count
        s += p.interests.isEmpty ? 10 : overlap * 30
        if let age = p.age {
            if t.minAge > age { s -= 40 }                       // too old for this child: pushed far down
            else { s += 10 - (age - t.minAge) * 2 }             // closer to the child's age first
        }
        let target: Int = { switch p.stage { case .starting: return 1; case .exploring: return 2; case .confident: return 3 } }()
        s += 12 - abs(t.level - target) * 6
        return s
    }

    /// Picks from the entries passed in (callers pass only child-visible games), best first, stable for ties.
    static func picks(from entries: [CatalogEntry], profile: LearningProfile, limit: Int = 6) -> [CatalogEntry] {
        entries.enumerated()
            .sorted { a, b in
                let sa = score(a.element.id, profile: profile), sb = score(b.element.id, profile: profile)
                return sa != sb ? sa > sb : a.offset < b.offset
            }
            .prefix(limit).map(\.element)
    }

    /// What the child can see right now (respects the release gate: hidden premium games are never suggested).
    static func visibleEntries() -> [CatalogEntry] {
        GameCatalog.entries(for: .learn) + GameCatalog.entries(for: .fun)
    }
}
