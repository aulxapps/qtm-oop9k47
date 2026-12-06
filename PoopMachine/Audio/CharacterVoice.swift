import AVFoundation

/// Default character voices, made only from the device's own offline speech (AVSpeechSynthesizer): each character is
/// a distinct mix of accent, pitch and pace. No recordings, no downloads, no cloned or real-person voices, no Personal
/// Voice, and none of Apple's "novelty" voices. Letter sounds and teaching lines keep their own clear voices (Phonics
/// and FunnyVoice.teach are not changed by any profile). Parents can switch character voices off, or hear every
/// character, behind the grown-ups lock; with them off, every line uses the original Oopsy voice.
enum CharacterVoice: String, CaseIterable, Identifiable {
    case oopsy, teacher, bunny, elephant, monkey, duck, teddy, penguin, lionCub, robot, doctor, captain, dragon, baker

    var id: String { rawValue }

    struct Profile: Equatable {
        let name: String
        let accent: String      // BCP-47 language of the device voice
        let pitch: Float        // AVSpeechUtterance.pitchMultiplier (0.5...2)
        let rate: Float         // AVSpeechUtterance.rate (0...1; default 0.5)
        let sample: String      // what the parent hears in the preview
    }

    var profile: Profile {
        switch self {
        case .oopsy:    return Profile(name: "Oopsy", accent: "en-AU", pitch: 1.75, rate: 0.50, sample: "Oops! Let's play!")
        case .teacher:  return Profile(name: "Teacher", accent: "en-AU", pitch: 1.10, rate: 0.42, sample: "B is for ball. Find the ball!")
        case .bunny:    return Profile(name: "Bunny", accent: "en-AU", pitch: 1.85, rate: 0.48, sample: "Hop, hop! Hello, friend!")
        case .elephant: return Profile(name: "Elephant", accent: "en-GB", pitch: 0.90, rate: 0.42, sample: "Hello! I'm big and gentle.")
        case .monkey:   return Profile(name: "Monkey", accent: "en-US", pitch: 1.70, rate: 0.52, sample: "Ooh! Swing with me!")
        case .duck:     return Profile(name: "Duck", accent: "en-GB", pitch: 1.80, rate: 0.50, sample: "Splish splash! Quack!")
        case .teddy:    return Profile(name: "Teddy", accent: "en-GB", pitch: 1.20, rate: 0.43, sample: "A big soft cuddle for you.")
        case .penguin:  return Profile(name: "Penguin", accent: "en-US", pitch: 1.55, rate: 0.47, sample: "Waddle, waddle! Brr, it's snowy!")
        case .lionCub:  return Profile(name: "Lion cub", accent: "en-AU", pitch: 1.30, rate: 0.46, sample: "Rawr! That's my happy roar!")
        case .robot:    return Profile(name: "Robot", accent: "en-US", pitch: 1.00, rate: 0.44, sample: "Beep boop. Let's build!")
        case .doctor:   return Profile(name: "Doctor", accent: "en-US", pitch: 1.15, rate: 0.44, sample: "Let's help our friend feel better.")
        case .captain:  return Profile(name: "Captain", accent: "en-AU", pitch: 0.95, rate: 0.45, sample: "Ahoy! Off we sail!")
        case .dragon:   return Profile(name: "Little dragon", accent: "en-GB", pitch: 1.40, rate: 0.46, sample: "Puff! A tiny warm puff!")
        case .baker:    return Profile(name: "Baker", accent: "en-US", pitch: 1.25, rate: 0.45, sample: "Mix, mix, mix! Yum!")
        }
    }

    /// Who speaks a route's invitation and reactions (games without a clear host use Oopsy; learning games use the
    /// calm teacher; the free-play toys keep Oopsy). Every route ID resolves; unknown IDs fall back to Oopsy.
    static func forRoute(_ id: String) -> CharacterVoice {
        switch id {
        case "alphabetVillage", "phonicsExpress", "first500Words", "writingGarden", "livingStorybooks", "numberIsland",
             "shapeFactory", "patternRailway", "bigSmallWorld", "numberConstruction", "puzzleKingdom", "colourLab",
             "weatherScientist", "discoverUniverse", "seedToFlower", "feelingsVillage", "healthyHabits", "roadSafetyTown",
             "recyclingCentre", "memoryMansion", "shadowTheatre", "musicalRainbow", "whatHappensNext", "oppositesAdventure",
             "abc", "traceLetters", "counting", "colorsShapes", "colorSort", "shadowMatch", "bodyParts", "feelings":
            return .teacher
        case "animalDoctor", "pottyAdventure": return .doctor
        case "wildlifeDiscovery", "animalSafari": return .lionCub
        case "oceanLab", "oceanParadise", "magicalBeach", "bath", "musicalWaterPark": return .duck
        case "aroundTheWorld", "snowWonderland": return .penguin
        case "animalOrchestra", "piano", "soundboard": return .monkey
        case "littleSupermarket", "littleBakery", "iceCreamFactory": return .baker
        case "buildARobot", "robotWorkshop", "wonderMachine", "spaceStation", "spaceZoom": return .robot
        case "pirateIsland", "trainJourney", "miniatureAirport", "carWash", "constructionParadise": return .captain
        case "myLittleDragon", "dinoNursery", "fantasyCastle": return .dragon
        case "animalSpa", "happyFarm", "animalFashionStudio", "peekaboo": return .bunny
        case "interactiveDollhouse", "toyWorkshop", "puppetTheatre", "surpriseEggKingdom": return .teddy
        case "animalKingdom", "squishyMonsterLand", "monster", "dinoStomp": return .elephant   // big, gentle stompers
        default: return .oopsy
        }
    }

    // MARK: Safety limits (checked by tests and scripts/check_character_voices.py)
    static let pitchRange: ClosedRange<Float> = 0.85...1.9   // understandable; never chipmunk-shrill or growly
    static let rateRange: ClosedRange<Float> = 0.40...0.52   // never faster than normal speech
    static let accents: Set<String> = ["en-AU", "en-GB", "en-US"]

    /// Parents can turn character voices off (Oopsy then speaks every line). On by default.
    static let enabledKey = "characterVoices"
    static var enabled: Bool { UserDefaults.standard.object(forKey: enabledKey) as? Bool ?? true }

    /// A plain, standard device voice for the accent: never a novelty voice ("Bahh", "Bells", "Whisper"…), never a
    /// Personal Voice, preferring enhanced quality when the parent has downloaded one. nil = the system default.
    static func deviceVoice(for accent: String) -> AVSpeechSynthesisVoice? {
        if let v = cache[accent] { return v }
        let candidates = AVSpeechSynthesisVoice.speechVoices().filter { v in
            v.language == accent && !isNovelty(identifier: v.identifier) && !v.voiceTraits.contains(.isPersonalVoice)
                && !v.voiceTraits.contains(.isNoveltyVoice)
        }
        let pick = candidates.max { $0.quality.rawValue < $1.quality.rawValue } ?? AVSpeechSynthesisVoice(language: accent)
        cache[accent] = pick
        return pick
    }
    static func isNovelty(identifier: String) -> Bool {
        identifier.contains("speech.synthesis.voice.") || identifier.lowercased().contains("eloquence")
    }
    private static var cache: [String: AVSpeechSynthesisVoice?] = [:]
}
