import Foundation

/// One title on the owner-approved tracker (4 Dec 2026). The `id` is STABLE: it is the catalogue entry id, the
/// scene route (`-startScreen game:<id>`), the cover file (`cover_<id>`), the art-manifest key and the test key.
/// Never rename an id once art or tests exist for it.
struct ApprovedGame: Identifiable, Equatable {
    let id: String
    let title: String
    let world: World

    enum Status: String {
        case planned          // on the tracker only: no route, no gameplay yet (never visible to children)
        case inDevelopment    // real route + playable scene, hidden behind the developer switch until art is approved
        case released         // approved, asset-complete and visible to children
    }
    /// The playable catalogue entry, when this title has been built.
    var entry: CatalogEntry? { GameCatalog.entry(id: id) }
    var status: Status {
        guard let e = entry else { return .planned }
        return GameCatalog.isChildVisible(e) ? .released : .inDevelopment
    }
}

extension GameCatalog {
    /// LEARN — 32 approved experiences, in tracker order.
    static let approvedLearn: [ApprovedGame] = [
        .init(id: "alphabetVillage", title: "Magical Alphabet Village", world: .learn),
        .init(id: "phonicsExpress", title: "Phonics Express", world: .learn),
        .init(id: "first500Words", title: "My First 500 Words", world: .learn),
        .init(id: "writingGarden", title: "Magic Writing Garden", world: .learn),
        .init(id: "livingStorybooks", title: "Living Storybooks", world: .learn),
        .init(id: "numberIsland", title: "Number Adventure Island", world: .learn),
        .init(id: "littleSupermarket", title: "Little Supermarket", world: .learn),
        .init(id: "shapeFactory", title: "Shape Engineering Factory", world: .learn),
        .init(id: "patternRailway", title: "Pattern Railway", world: .learn),
        .init(id: "bigSmallWorld", title: "Big and Small World", world: .learn),
        .init(id: "numberConstruction", title: "Number Construction Site", world: .learn),
        .init(id: "puzzleKingdom", title: "Puzzle Kingdom", world: .learn),
        .init(id: "colourLab", title: "Magical Colour Laboratory", world: .learn),
        .init(id: "weatherScientist", title: "Little Weather Scientist", world: .learn),
        .init(id: "discoverUniverse", title: "Discover the Universe", world: .learn),
        .init(id: "seedToFlower", title: "From Seed to Flower", world: .learn),
        .init(id: "wildlifeDiscovery", title: "Australian Wildlife Discovery", world: .learn),
        .init(id: "oceanLab", title: "Ocean Discovery Laboratory", world: .learn),
        .init(id: "feelingsVillage", title: "Feelings Village", world: .learn),
        .init(id: "animalDoctor", title: "Little Animal Doctor", world: .learn),
        .init(id: "pottyAdventure", title: "Potty Training Adventure", world: .learn),
        .init(id: "healthyHabits", title: "Happy Healthy Habits", world: .learn),
        .init(id: "roadSafetyTown", title: "Little Road Safety Town", world: .learn),
        .init(id: "recyclingCentre", title: "Little Recycling Centre", world: .learn),
        .init(id: "memoryMansion", title: "Memory Mansion", world: .learn),
        .init(id: "shadowTheatre", title: "Shadow Theatre", world: .learn),
        .init(id: "animalOrchestra", title: "Animal Orchestra", world: .learn),
        .init(id: "musicalRainbow", title: "Musical Rainbow", world: .learn),
        .init(id: "buildARobot", title: "Build a Robot", world: .learn),
        .init(id: "whatHappensNext", title: "What Happens Next?", world: .learn),
        .init(id: "oppositesAdventure", title: "Opposites Adventure", world: .learn),
        .init(id: "aroundTheWorld", title: "Around the World", world: .learn),
    ]
    /// FUN — 31 approved experiences, in tracker order.
    static let approvedFun: [ApprovedGame] = [
        .init(id: "carWash", title: "Ultimate Car Wash", world: .fun),
        .init(id: "wonderMachine", title: "The Wonder Machine", world: .fun),
        .init(id: "oceanParadise", title: "Ocean Paradise", world: .fun),
        .init(id: "dinoNursery", title: "Dinosaur Nursery", world: .fun),
        .init(id: "trainJourney", title: "Magical Train Journey", world: .fun),
        .init(id: "littleBakery", title: "Little Bakery", world: .fun),
        .init(id: "myLittleDragon", title: "My Little Dragon", world: .fun),
        .init(id: "constructionParadise", title: "Construction Paradise", world: .fun),
        .init(id: "themePark", title: "Magical Theme Park", world: .fun),
        .init(id: "iceCreamFactory", title: "Ice Cream Factory", world: .fun),
        .init(id: "animalSpa", title: "Animal Spa", world: .fun),
        .init(id: "bubbleUniverse", title: "Bubble Universe", world: .fun),
        .init(id: "squishyMonsterLand", title: "Squishy Monster Land", world: .fun),
        .init(id: "snowWonderland", title: "Snow Wonderland", world: .fun),
        .init(id: "surpriseEggKingdom", title: "Surprise Egg Kingdom", world: .fun),
        .init(id: "ultimatePoopMachine", title: "Ultimate Poop Machine", world: .fun),
        .init(id: "miniatureAirport", title: "Miniature Airport", world: .fun),
        .init(id: "interactiveDollhouse", title: "Interactive Dollhouse", world: .fun),
        .init(id: "magicalBeach", title: "Magical Beach", world: .fun),
        .init(id: "puppetTheatre", title: "Puppet Theatre", world: .fun),
        .init(id: "animalFashionStudio", title: "Animal Fashion Studio", world: .fun),
        .init(id: "robotWorkshop", title: "Robot Workshop", world: .fun),
        .init(id: "pirateIsland", title: "Pirate Discovery Island", world: .fun),
        .init(id: "kineticSand", title: "Kinetic Sand Playground", world: .fun),
        .init(id: "spaceStation", title: "Space Station", world: .fun),
        .init(id: "fantasyCastle", title: "Fantasy Castle", world: .fun),
        .init(id: "happyFarm", title: "Happy Little Farm", world: .fun),
        .init(id: "musicalWaterPark", title: "Musical Water Park", world: .fun),
        .init(id: "animalKingdom", title: "Enchanted Animal Kingdom", world: .fun),
        .init(id: "toyWorkshop", title: "Interactive Toy Workshop", world: .fun),
        .init(id: "paintStudio", title: "Magical Paint Studio", world: .fun),
    ]
    static let approved: [ApprovedGame] = approvedLearn + approvedFun
    static func approvedGame(id: String) -> ApprovedGame? { approved.first { $0.id == id } }

    /// Tracker titles that are not built yet. Shown ONLY with the developer switch, as non-playable
    /// "In production" tiles, so design and QA can see the whole catalogue. Children never see them.
    static func roadmap(for world: World) -> [ApprovedGame] {
        guard showsInDevelopment else { return [] }
        return (world == .learn ? approvedLearn : approvedFun).filter { $0.entry == nil }
    }
}
