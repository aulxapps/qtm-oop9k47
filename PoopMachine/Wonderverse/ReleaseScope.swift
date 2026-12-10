import Foundation

/// The release: all 89 games, 42 LEARN + 47 FUN (owner decision, 11 Dec 2026: "OOPSY must ship all 89 games in the
/// final internal build, not 25 or 63"; it replaces the 25-game first release of 6 Dec 2026).
///
/// The list is every catalogue route in catalogue order (scripts/check_release_scope.py proves it matches GameCatalog
/// exactly, with no duplicates and a scene for every game). In internal TestFlight builds (the internal build flag) every
/// asset-complete game is shown; App Store builds still also require each premium game's owner approval
/// (inDevelopment == false) — nothing is submitted to Apple without the owner. The developer switches stay DEBUG-only.
/// Originals are no longer hidden by their premium successors: all 89 are playable side by side.

enum ReleaseScope {
    static let learn: [String] = [
        "alphabetVillage", "numberIsland", "colourLab", "phonicsExpress", "shapeFactory", "writingGarden",
        "first500Words", "livingStorybooks", "littleSupermarket", "patternRailway", "bigSmallWorld",
        "numberConstruction", "puzzleKingdom", "weatherScientist", "discoverUniverse", "seedToFlower",
        "wildlifeDiscovery", "oceanLab", "feelingsVillage", "recyclingCentre", "shadowTheatre", "whatHappensNext",
        "oppositesAdventure", "aroundTheWorld", "roadSafetyTown", "memoryMansion", "musicalRainbow", "animalDoctor",
        "pottyAdventure", "healthyHabits", "animalOrchestra", "buildARobot", "abc", "traceLetters", "counting",
        "colorsShapes", "colorSort", "shadowMatch", "bodyParts", "feelings", "animalSafari", "shapeCatcher",
    ]
    static let fun: [String] = [
        "carWash", "wonderMachine", "animalKingdom", "dinoNursery", "oceanParadise", "trainJourney", "littleBakery",
        "myLittleDragon", "constructionParadise", "themePark", "iceCreamFactory", "animalSpa", "bubbleUniverse",
        "squishyMonsterLand", "snowWonderland", "surpriseEggKingdom", "ultimatePoopMachine", "miniatureAirport",
        "interactiveDollhouse", "magicalBeach", "puppetTheatre", "animalFashionStudio", "robotWorkshop",
        "pirateIsland", "kineticSand", "spaceStation", "fantasyCastle", "happyFarm", "musicalWaterPark",
        "toyWorkshop", "paintStudio", "bubblePop", "flush", "bath", "dinoStomp", "piano", "soundboard",
        "fingerPaint", "balloon", "fireworks", "monster", "jelly", "peekaboo", "chainPop", "spaceZoom",
        "spinningWheel", "kaleidoscope",
    ]
    /// Flagships, polished first.
    static let flagships: [String] = ["ultimatePoopMachine", "carWash", "alphabetVillage"]
    /// All 89 ship, so an original game is never hidden behind its premium successor (GameCatalog.replacedBy is kept
    /// as the record of which premium game grew out of which original).
    static let replacementsHideOriginals = false

    static let ids: Set<String> = Set(learn + fun)
    static func contains(_ id: String) -> Bool { ids.contains(id) }
    static func world(of id: String) -> World? { learn.contains(id) ? .learn : (fun.contains(id) ? .fun : nil) }

    /// Whether the release list governs what is shown and routable. Always in Release builds; in DEBUG builds the
    /// developer switch (`-devGames YES`) lifts it.
    static var enforced: Bool { !GameCatalog.showsInDevelopment }
}
