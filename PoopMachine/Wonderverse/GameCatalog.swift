import SwiftUI

/// The two completely separate worlds. A game belongs to exactly one of them, and exiting a game
/// always returns to its own world's library.
enum World: String, CaseIterable, Identifiable {
    case learn, fun
    var id: String { rawValue }

    var title: String { self == .learn ? "LEARN" : "FUN" }
    var subtitle: String { self == .learn ? "Discover & Explore" : "Play & Giggle" }
    var spoken: String { self == .learn ? "Learn! Discover and explore!" : "Fun! Play and giggle!" }
    var other: World { self == .learn ? .fun : .learn }

    /// Soft palette taken from the approved homepage (no red / black / dark blue).
    var tint: Color { self == .learn ? Color(red: 0.62, green: 0.84, blue: 0.70) : Color(red: 1.0, green: 0.80, blue: 0.62) }
    var deep: Color { self == .learn ? Color(red: 0.45, green: 0.33, blue: 0.70) : Color(red: 0.86, green: 0.44, blue: 0.30) }
}

/// Premium games built as SpriteKit scenes.
enum PremiumGame: String {
    case alphabetVillage, numberIsland, colourLab, phonicsExpress, shapeFactory, writingGarden, first500Words, livingStorybooks, littleSupermarket, patternRailway, bigSmallWorld, numberConstruction, puzzleKingdom, weatherScientist, discoverUniverse, seedToFlower, wildlifeDiscovery, oceanLab, feelingsVillage, recyclingCentre, shadowTheatre, whatHappensNext, oppositesAdventure, aroundTheWorld, roadSafetyTown, memoryMansion, musicalRainbow, animalDoctor, pottyAdventure, healthyHabits, animalOrchestra, buildARobot
    case carWash, wonderMachine, animalKingdom, dinoNursery, oceanParadise, trainJourney, littleBakery, myLittleDragon, constructionParadise, themePark, iceCreamFactory, animalSpa, bubbleUniverse, squishyMonsterLand, snowWonderland, surpriseEggKingdom, ultimatePoopMachine, miniatureAirport, interactiveDollhouse, magicalBeach, puppetTheatre, animalFashionStudio, robotWorkshop, pirateIsland, kineticSand, spaceStation, fantasyCastle, happyFarm, musicalWaterPark, toyWorkshop, paintStudio
}

/// How a catalogue entry is played.
enum GameKind {
    case classic(GameTemplate)     // existing Canvas mini-game, launched directly (no feed)
    case premium(PremiumGame)      // new SpriteKit game
    case prototype(PrototypeGame)  // developer-only prototype (Prototypes/): never in the catalogue, never child-visible
}

struct CatalogEntry: Identifiable {
    let id: String
    let title: String
    let spokenName: String
    let world: World
    let kind: GameKind
    /// Hero character drawn on the generated cover (Cartoon table key).
    let hero: String
    /// Gameplay works but premium artwork has not arrived yet: hidden from children
    /// (shown only with the developer switch, for testing and screenshots).
    var inDevelopment = false
    /// Bundle image used as the illustrated cover once ChatGPT artwork is supplied ("cover_<id>.jpg").
    var coverAsset: String { "cover_\(id)" }

    /// No game is free any more: everything needs OOPSY Premium (owner decision, 6 Dec 2026).
    var isFree: Bool { false }
    var isUnlocked: Bool { AccessState.fullAccess }
}

enum GameCatalog {
    static let all: [CatalogEntry] = learn + fun

    /// Developer switch (launch argument `-devGames YES`). DEBUG builds only: a Release build has no hidden way to
    /// show games outside the release list (ReleaseScope).
    static var showsInDevelopment: Bool {
        #if DEBUG
        return UserDefaults.standard.bool(forKey: "devGames")
        #else
        return false
        #endif
    }

    /// A premium game is shown to children only when the owner has approved it (inDevelopment == false)
    /// AND every premium asset in art/manifest.json is bundled — never with temporary art.
    static func isChildVisible(_ e: CatalogEntry) -> Bool {
        if case .prototype = e.kind { return false }
        guard ReleaseScope.contains(e.id) else { return false }       // the release ships all 89 games (owner, 11 Dec 2026)
        if case .premium = e.kind {
            #if OOPSY_INTERNAL
            // Internal TestFlight builds only (Codemagic `oopsy-internal-testflight` sets OOPSY_INTERNAL): every
            // asset-complete premium game, so testers see the full catalogue. App Store builds never set this flag.
            return AssetManifest.isComplete(e.id)
            #else
            return !e.inDevelopment && AssetManifest.isComplete(e.id)
            #endif
        }
        // An original game stays until its approved replacement is visible (free games are never replaced).
        if ReleaseScope.replacementsHideOriginals, let rep = replacedBy[e.id], let r = entry(id: rep), isChildVisible(r) { return false }
        return true
    }

    /// Original game → the premium experience that will replace it once approved and complete.
    /// Bubble Pop, ABC and Flush are deliberately not replaced (they were the free trio before OOPSY Premium; no game is free now).
    static let replacedBy: [String: String] = [
        "traceLetters": "writingGarden", "counting": "numberIsland", "colorSort": "colourLab",
        "colorsShapes": "shapeFactory",
        // Animal Safari (LEARN) is NOT replaced by Enchanted Animal Kingdom: the approved tracker puts that in FUN,
        // and a game is only ever replaced inside its own world. Animal Safari stays.
    ]

    /// What a child sees in a library (the developer switch shows everything, for testing).
    static func entries(for world: World) -> [CatalogEntry] {
        (world == .learn ? learn : fun).filter { showsInDevelopment || isChildVisible($0) }
    }
    static func entry(id: String) -> CatalogEntry? { all.first { $0.id == id } ?? PrototypeCatalog.entry(id: id) }

    /// Whether candidate (not yet owner-approved) art may be shown inside a Wonderverse scene: internal TestFlight
    /// builds and the DEBUG developer switch only (the same rule as premium games). App Store builds never.
    /// The original 26 games never ask for candidate art at all (scripts/check_art_isolation.py).
    static var showsCandidateArt: Bool {
        #if OOPSY_INTERNAL
        return true
        #else
        return showsInDevelopment
        #endif
    }

    /// A game that may be opened (library, deep link, a game exiting): only what a child could see, unless the DEBUG
    /// developer switch is on. Direct routes to the other 64 games land nowhere in a Release build.
    static func routable(id: String) -> CatalogEntry? {
        guard let e = entry(id: id) else { return nil }
        return (showsInDevelopment || isChildVisible(e)) ? e : nil
    }

    // MARK: LEARN — Discover & Explore (educational only)
    static let learn: [CatalogEntry] = [
        .init(id: "alphabetVillage", title: "Magical Alphabet Village", spokenName: "Magical Alphabet Village!", world: .learn, kind: .premium(.alphabetVillage), hero: "🐵", inDevelopment: true),
        .init(id: "numberIsland", title: "Number Adventure Island", spokenName: "Number Adventure Island!", world: .learn, kind: .premium(.numberIsland), hero: "🐸", inDevelopment: true),
        .init(id: "colourLab", title: "Magical Colour Laboratory", spokenName: "Magical Colour Laboratory!", world: .learn, kind: .premium(.colourLab), hero: "🦋", inDevelopment: true),
        .init(id: "phonicsExpress", title: "Phonics Express", spokenName: "Phonics Express! Choo choo!", world: .learn, kind: .premium(.phonicsExpress), hero: "🐱", inDevelopment: true),
        .init(id: "shapeFactory", title: "Shape Engineering Factory", spokenName: "Shape Engineering Factory!", world: .learn, kind: .premium(.shapeFactory), hero: "🐶", inDevelopment: true),
        .init(id: "writingGarden", title: "Magic Writing Garden", spokenName: "Magic Writing Garden!", world: .learn, kind: .premium(.writingGarden), hero: "🐞", inDevelopment: true),
        .init(id: "first500Words", title: "My First 500 Words", spokenName: "My first five hundred words!", world: .learn, kind: .premium(.first500Words), hero: "🐱", inDevelopment: true),
        .init(id: "livingStorybooks", title: "Living Storybooks", spokenName: "Living Storybooks!", world: .learn, kind: .premium(.livingStorybooks), hero: "🐛", inDevelopment: true),
        .init(id: "littleSupermarket", title: "Little Supermarket", spokenName: "Little Supermarket!", world: .learn, kind: .premium(.littleSupermarket), hero: "🐱", inDevelopment: true),
        .init(id: "patternRailway", title: "Pattern Railway", spokenName: "Pattern Railway!", world: .learn, kind: .premium(.patternRailway), hero: "🐱", inDevelopment: true),
        .init(id: "bigSmallWorld", title: "Big and Small World", spokenName: "Big and Small World!", world: .learn, kind: .premium(.bigSmallWorld), hero: "🐱", inDevelopment: true),
        .init(id: "numberConstruction", title: "Number Construction Site", spokenName: "Number Construction Site!", world: .learn, kind: .premium(.numberConstruction), hero: "🐱", inDevelopment: true),
        .init(id: "puzzleKingdom", title: "Puzzle Kingdom", spokenName: "Puzzle Kingdom!", world: .learn, kind: .premium(.puzzleKingdom), hero: "🐱", inDevelopment: true),
        .init(id: "weatherScientist", title: "Little Weather Scientist", spokenName: "Little Weather Scientist!", world: .learn, kind: .premium(.weatherScientist), hero: "🐱", inDevelopment: true),
        .init(id: "discoverUniverse", title: "Discover the Universe", spokenName: "Discover the Universe!", world: .learn, kind: .premium(.discoverUniverse), hero: "🐱", inDevelopment: true),
        .init(id: "seedToFlower", title: "From Seed to Flower", spokenName: "From Seed to Flower!", world: .learn, kind: .premium(.seedToFlower), hero: "🐱", inDevelopment: true),
        .init(id: "wildlifeDiscovery", title: "Australian Wildlife Discovery", spokenName: "Australian Wildlife Discovery!", world: .learn, kind: .premium(.wildlifeDiscovery), hero: "🐱", inDevelopment: true),
        .init(id: "oceanLab", title: "Ocean Discovery Laboratory", spokenName: "Ocean Discovery Laboratory!", world: .learn, kind: .premium(.oceanLab), hero: "🐱", inDevelopment: true),
        .init(id: "feelingsVillage", title: "Feelings Village", spokenName: "Feelings Village!", world: .learn, kind: .premium(.feelingsVillage), hero: "🐱", inDevelopment: true),
        .init(id: "recyclingCentre", title: "Little Recycling Centre", spokenName: "Little Recycling Centre!", world: .learn, kind: .premium(.recyclingCentre), hero: "🐱", inDevelopment: true),
        .init(id: "shadowTheatre", title: "Shadow Theatre", spokenName: "Shadow Theatre!", world: .learn, kind: .premium(.shadowTheatre), hero: "🐱", inDevelopment: true),
        .init(id: "whatHappensNext", title: "What Happens Next?", spokenName: "What Happens Next?!", world: .learn, kind: .premium(.whatHappensNext), hero: "🐱", inDevelopment: true),
        .init(id: "oppositesAdventure", title: "Opposites Adventure", spokenName: "Opposites Adventure!", world: .learn, kind: .premium(.oppositesAdventure), hero: "🐱", inDevelopment: true),
        .init(id: "aroundTheWorld", title: "Around the World", spokenName: "Around the World!", world: .learn, kind: .premium(.aroundTheWorld), hero: "🐱", inDevelopment: true),
        .init(id: "roadSafetyTown", title: "Little Road Safety Town", spokenName: "Little Road Safety Town!", world: .learn, kind: .premium(.roadSafetyTown), hero: "🐱", inDevelopment: true),
        .init(id: "memoryMansion", title: "Memory Mansion", spokenName: "Memory Mansion!", world: .learn, kind: .premium(.memoryMansion), hero: "🐱", inDevelopment: true),
        .init(id: "musicalRainbow", title: "Musical Rainbow", spokenName: "Musical Rainbow!", world: .learn, kind: .premium(.musicalRainbow), hero: "🐱", inDevelopment: true),
        .init(id: "animalDoctor", title: "Little Animal Doctor", spokenName: "Little Animal Doctor!", world: .learn, kind: .premium(.animalDoctor), hero: "🐱", inDevelopment: true),
        .init(id: "pottyAdventure", title: "Potty Training Adventure", spokenName: "Potty Training Adventure!", world: .learn, kind: .premium(.pottyAdventure), hero: "🐱", inDevelopment: true),
        .init(id: "healthyHabits", title: "Happy Healthy Habits", spokenName: "Happy Healthy Habits!", world: .learn, kind: .premium(.healthyHabits), hero: "🐱", inDevelopment: true),
        .init(id: "animalOrchestra", title: "Animal Orchestra", spokenName: "Animal Orchestra!", world: .learn, kind: .premium(.animalOrchestra), hero: "🐱", inDevelopment: true),
        .init(id: "buildARobot", title: "Build a Robot", spokenName: "Build a Robot!", world: .learn, kind: .premium(.buildARobot), hero: "🐱", inDevelopment: true),
        .init(id: "abc", title: "ABC Party", spokenName: "A B C Party!", world: .learn, kind: .classic(.abc), hero: "🍎"),
        .init(id: "traceLetters", title: "Letter Tracing", spokenName: "Letter tracing!", world: .learn, kind: .classic(.traceLetters), hero: "🐛"),
        .init(id: "counting", title: "Counting Fun", spokenName: "Counting fun! One, two, three!", world: .learn, kind: .classic(.counting), hero: "🍓"),
        .init(id: "colorsShapes", title: "Colours & Shapes", spokenName: "Colours and shapes!", world: .learn, kind: .classic(.colorsShapes), hero: "🦋"),
        .init(id: "colorSort", title: "Colour Sort", spokenName: "Colour sort!", world: .learn, kind: .classic(.colorSort), hero: "🍇"),
        .init(id: "shadowMatch", title: "Shadow Match", spokenName: "Shadow match!", world: .learn, kind: .classic(.shadowMatch), hero: "🐘"),
        .init(id: "bodyParts", title: "My Body", spokenName: "My body! Head, shoulders, knees and toes!", world: .learn, kind: .classic(.bodyParts), hero: "🦒"),
        .init(id: "feelings", title: "Feelings Faces", spokenName: "Feelings faces!", world: .learn, kind: .classic(.feelings), hero: "🐱"),
        .init(id: "animalSafari", title: "Animal Safari", spokenName: "Animal safari!", world: .learn, kind: .classic(.animalSafari), hero: "🦁"),
        // Owner release list (6 Dec 2026): Shape Catcher is a LEARN game (shapes), moved from FUN.
        .init(id: "shapeCatcher", title: "Shape Catcher", spokenName: "Shape catcher!", world: .learn, kind: .classic(.shapeCatcher), hero: "🐢"),
    ]

    // MARK: FUN — Play & Giggle (entertainment & sensory only)
    static let fun: [CatalogEntry] = [
        .init(id: "carWash", title: "Ultimate Car Wash", spokenName: "Ultimate car wash!", world: .fun, kind: .premium(.carWash), hero: "🐶", inDevelopment: true),
        .init(id: "wonderMachine", title: "The Wonder Machine", spokenName: "The Wonder Machine!", world: .fun, kind: .premium(.wonderMachine), hero: "🐵", inDevelopment: true),
        .init(id: "animalKingdom", title: "Enchanted Animal Kingdom", spokenName: "Enchanted Animal Kingdom!", world: .fun, kind: .premium(.animalKingdom), hero: "🦁", inDevelopment: true),
        .init(id: "dinoNursery", title: "Dinosaur Nursery", spokenName: "Dinosaur Nursery!", world: .fun, kind: .premium(.dinoNursery), hero: "🐸", inDevelopment: true),
        .init(id: "oceanParadise", title: "Ocean Paradise", spokenName: "Ocean Paradise!", world: .fun, kind: .premium(.oceanParadise), hero: "🐙", inDevelopment: true),
        .init(id: "trainJourney", title: "Magical Train Journey", spokenName: "Magical Train Journey! Choo choo!", world: .fun, kind: .premium(.trainJourney), hero: "🐷", inDevelopment: true),
        .init(id: "littleBakery", title: "Little Bakery", spokenName: "Little Bakery!", world: .fun, kind: .premium(.littleBakery), hero: "🐷", inDevelopment: true),
        .init(id: "myLittleDragon", title: "My Little Dragon", spokenName: "My Little Dragon!", world: .fun, kind: .premium(.myLittleDragon), hero: "🐷", inDevelopment: true),
        .init(id: "constructionParadise", title: "Construction Paradise", spokenName: "Construction Paradise!", world: .fun, kind: .premium(.constructionParadise), hero: "🐷", inDevelopment: true),
        .init(id: "themePark", title: "Magical Theme Park", spokenName: "Magical Theme Park!", world: .fun, kind: .premium(.themePark), hero: "🐷", inDevelopment: true),
        .init(id: "iceCreamFactory", title: "Ice Cream Factory", spokenName: "Ice Cream Factory!", world: .fun, kind: .premium(.iceCreamFactory), hero: "🐷", inDevelopment: true),
        .init(id: "animalSpa", title: "Animal Spa", spokenName: "Animal Spa!", world: .fun, kind: .premium(.animalSpa), hero: "🐷", inDevelopment: true),
        .init(id: "bubbleUniverse", title: "Bubble Universe", spokenName: "Bubble Universe!", world: .fun, kind: .premium(.bubbleUniverse), hero: "🐷", inDevelopment: true),
        .init(id: "squishyMonsterLand", title: "Squishy Monster Land", spokenName: "Squishy Monster Land!", world: .fun, kind: .premium(.squishyMonsterLand), hero: "🐷", inDevelopment: true),
        .init(id: "snowWonderland", title: "Snow Wonderland", spokenName: "Snow Wonderland!", world: .fun, kind: .premium(.snowWonderland), hero: "🐷", inDevelopment: true),
        .init(id: "surpriseEggKingdom", title: "Surprise Egg Kingdom", spokenName: "Surprise Egg Kingdom!", world: .fun, kind: .premium(.surpriseEggKingdom), hero: "🐷", inDevelopment: true),
        .init(id: "ultimatePoopMachine", title: "Ultimate Poop Machine", spokenName: "Ultimate Poop Machine!", world: .fun, kind: .premium(.ultimatePoopMachine), hero: "🐷", inDevelopment: true),
        .init(id: "miniatureAirport", title: "Miniature Airport", spokenName: "Miniature Airport!", world: .fun, kind: .premium(.miniatureAirport), hero: "🐷", inDevelopment: true),
        .init(id: "interactiveDollhouse", title: "Interactive Dollhouse", spokenName: "Interactive Dollhouse!", world: .fun, kind: .premium(.interactiveDollhouse), hero: "🐷", inDevelopment: true),
        .init(id: "magicalBeach", title: "Magical Beach", spokenName: "Magical Beach!", world: .fun, kind: .premium(.magicalBeach), hero: "🐷", inDevelopment: true),
        .init(id: "puppetTheatre", title: "Puppet Theatre", spokenName: "Puppet Theatre!", world: .fun, kind: .premium(.puppetTheatre), hero: "🐷", inDevelopment: true),
        .init(id: "animalFashionStudio", title: "Animal Fashion Studio", spokenName: "Animal Fashion Studio!", world: .fun, kind: .premium(.animalFashionStudio), hero: "🐷", inDevelopment: true),
        .init(id: "robotWorkshop", title: "Robot Workshop", spokenName: "Robot Workshop!", world: .fun, kind: .premium(.robotWorkshop), hero: "🐷", inDevelopment: true),
        .init(id: "pirateIsland", title: "Pirate Discovery Island", spokenName: "Pirate Discovery Island!", world: .fun, kind: .premium(.pirateIsland), hero: "🐷", inDevelopment: true),
        .init(id: "kineticSand", title: "Kinetic Sand Playground", spokenName: "Kinetic Sand Playground!", world: .fun, kind: .premium(.kineticSand), hero: "🐷", inDevelopment: true),
        .init(id: "spaceStation", title: "Space Station", spokenName: "Space Station!", world: .fun, kind: .premium(.spaceStation), hero: "🐷", inDevelopment: true),
        .init(id: "fantasyCastle", title: "Fantasy Castle", spokenName: "Fantasy Castle!", world: .fun, kind: .premium(.fantasyCastle), hero: "🐷", inDevelopment: true),
        .init(id: "happyFarm", title: "Happy Little Farm", spokenName: "Happy Little Farm!", world: .fun, kind: .premium(.happyFarm), hero: "🐷", inDevelopment: true),
        .init(id: "musicalWaterPark", title: "Musical Water Park", spokenName: "Musical Water Park!", world: .fun, kind: .premium(.musicalWaterPark), hero: "🐷", inDevelopment: true),
        .init(id: "toyWorkshop", title: "Interactive Toy Workshop", spokenName: "Interactive Toy Workshop!", world: .fun, kind: .premium(.toyWorkshop), hero: "🐷", inDevelopment: true),
        .init(id: "paintStudio", title: "Magical Paint Studio", spokenName: "Magical Paint Studio!", world: .fun, kind: .premium(.paintStudio), hero: "🐷", inDevelopment: true),
        .init(id: "bubblePop", title: "Bubble Pop", spokenName: "Bubble pop!", world: .fun, kind: .classic(.bubblePop), hero: "🐙"),
        .init(id: "flush", title: "Flush!", spokenName: "Flush!", world: .fun, kind: .classic(.flush), hero: "💩"),
        .init(id: "bath", title: "Bath Time", spokenName: "Bath time!", world: .fun, kind: .classic(.bath), hero: "🦆"),
        .init(id: "dinoStomp", title: "Dino Stomp", spokenName: "Dino stomp!", world: .fun, kind: .classic(.dinoStomp), hero: "🐸"),
        .init(id: "piano", title: "Silly Piano", spokenName: "Silly piano!", world: .fun, kind: .classic(.piano), hero: "🐦"),
        .init(id: "soundboard", title: "Silly Sounds", spokenName: "Silly sounds!", world: .fun, kind: .classic(.soundboard), hero: "🐷"),
        .init(id: "fingerPaint", title: "Finger Paint", spokenName: "Finger paint!", world: .fun, kind: .classic(.fingerPaint), hero: "🐞"),
        .init(id: "balloon", title: "Balloon Blast", spokenName: "Balloon blast!", world: .fun, kind: .classic(.balloon), hero: "🐰"),
        .init(id: "fireworks", title: "Fireworks", spokenName: "Fireworks!", world: .fun, kind: .classic(.fireworks), hero: "🦊"),
        .init(id: "monster", title: "Monster Munch", spokenName: "Monster munch!", world: .fun, kind: .classic(.monster), hero: "🍉"),
        .init(id: "jelly", title: "Wobbly Jelly", spokenName: "Wobbly jelly!", world: .fun, kind: .classic(.jelly), hero: "🍒"),
        .init(id: "peekaboo", title: "Peekaboo", spokenName: "Peekaboo!", world: .fun, kind: .classic(.peekaboo), hero: "🐹"),
        .init(id: "chainPop", title: "Chain Pop", spokenName: "Chain pop!", world: .fun, kind: .classic(.chainPop), hero: "🐝"),
        .init(id: "spaceZoom", title: "Space Zoom", spokenName: "Space zoom!", world: .fun, kind: .classic(.spaceZoom), hero: "🐳"),
        .init(id: "spinningWheel", title: "Spin the Wheel", spokenName: "Spin the wheel!", world: .fun, kind: .classic(.spinningWheel), hero: "🦜"),
        .init(id: "kaleidoscope", title: "Kaleidoscope", spokenName: "Kaleidoscope!", world: .fun, kind: .classic(.kaleidoscope), hero: "🦋"),
    ]

    // MARK: Authoritative catalogue (owner list of 4 Dec 2026): 32 LEARN + 31 FUN = 63 new experiences, each fixed
    // to ONE world. They are in addition to the original 26 games, which stay until an approved replacement is ready.
    // Planned titles are never shown to children until playable, approved and asset-complete.
    // The stable-ID table lives in ApprovedCatalogue.swift; these title lists are derived from it.
    static var plannedLearn: [String] { approvedLearn.map(\.title) }
    static var plannedFun: [String] { approvedFun.map(\.title) }

    /// Every playable classic template must live in exactly one world, and no planned title in both.
    static func validate() {
        let placed = all.compactMap { e -> GameTemplate? in if case .classic(let t) = e.kind { return t }; return nil }
        assert(Set(placed).count == placed.count, "A game appears in both worlds")
        assert(Set(placed) == Set(GameTemplate.playable), "A classic game is missing from the libraries")
        assert(Set(plannedLearn).isDisjoint(with: plannedFun), "A planned game is listed in both worlds")
        for e in all where plannedLearn.contains(e.title) || plannedFun.contains(e.title) {
            assert(plannedLearn.contains(e.title) == (e.world == .learn), "\(e.title) is in the wrong world")
        }
        assert(Set(approved.map(\.id)).count == 63, "The approved tracker must hold 63 unique stable ids")
        for e in all {
            guard case .premium = e.kind else { continue }
            assert(approvedGame(id: e.id)?.title == e.title && approvedGame(id: e.id)?.world == e.world, "\(e.id) does not match the approved tracker")
        }
    }
}
