import Foundation

/// The first TestFlight and App Store release: exactly 25 games, 15 LEARN + 10 FUN (owner decision, 6 Dec 2026 17:10).
///
/// All 89 games stay in source control and keep being developed, but outside this list a game is never shown, suggested,
/// navigated to or opened by a direct route in a Release build. There is no hidden switch to turn more on: the developer
/// switches (`devGames`, prototypes) compile only into DEBUG builds, so adding a game means changing this list and
/// shipping an app update through App Review.
///
/// Mapping notes (verified against the catalogue, flagged to the owner):
/// - "Counting Adventure" has no exact title: it maps to `counting` ("Counting Fun", the original counting game, like
///   the other originals in this list). The premium `numberIsland` ("Number Adventure Island") is NOT in the release.
/// - Shape Catcher was in FUN; the owner lists it under LEARN, so it now lives in LEARN.
/// - "Feelings Faces" is `feelings` (not `feelingsVillage`); "My Body" is `bodyParts`; "Colour Sorting" is `colorSort`.
enum ReleaseScope {
    static let learn: [String] = [
        "alphabetVillage", "phonicsExpress", "counting", "colorsShapes", "colorSort", "shapeCatcher", "animalSafari",
        "bodyParts", "feelings", "patternRailway", "littleSupermarket", "weatherScientist", "oceanLab", "aroundTheWorld",
        "roadSafetyTown",
    ]
    static let fun: [String] = [
        "ultimatePoopMachine", "carWash", "dinoNursery", "iceCreamFactory", "surpriseEggKingdom", "animalSpa", "kineticSand",
        "paintStudio", "musicalWaterPark", "littleBakery",
    ]
    /// Flagships, polished first.
    static let flagships: [String] = ["ultimatePoopMachine", "carWash", "alphabetVillage"]

    static let ids: Set<String> = Set(learn + fun)
    static func contains(_ id: String) -> Bool { ids.contains(id) }
    static func world(of id: String) -> World? { learn.contains(id) ? .learn : (fun.contains(id) ? .fun : nil) }

    /// Whether the release list governs what is shown and routable. Always in Release builds; in DEBUG builds the
    /// developer switch (`-devGames YES`) lifts it so the other 64 games can still be built, tested and reviewed.
    static var enforced: Bool { !GameCatalog.showsInDevelopment }
}
