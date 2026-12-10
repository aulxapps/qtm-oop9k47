import Foundation

/// Magical Alphabet Village (`alphabetVillage`), phase 2 of the ChatGPT review: every correct action visibly changes the
/// village. In a letter room each object the child discovers (first tap) fills one dot under the letter; when every
/// object in the room has been discovered, the room is complete and that letter's house blooms on the street - a flower
/// grows beside it and stays (kept on this device only, offline).
struct VillageBloom: Equatable {
    enum Result: Equatable { case new(found: Int, of: Int), again, roomComplete }

    /// The objects discovered in the open room (reset when a room opens).
    private(set) var found: Set<String> = []
    private(set) var words: [String] = []
    /// Letters (house indices) whose rooms have been completed: their houses have flowers.
    private(set) var bloomed: Set<Int>

    init(bloomed: Set<Int> = []) { self.bloomed = bloomed }

    /// A room opens with its objects; nothing is discovered yet (a completed room can be explored again).
    mutating func open(words: [String]) { self.words = words; found = [] }

    /// The child tapped an object in the open room.
    mutating func discover(_ word: String, house: Int) -> Result {
        guard words.contains(word), !found.contains(word) else { return .again }
        found.insert(word)
        if found.count == Set(words).count { bloomed.insert(house); return .roomComplete }
        return .new(found: found.count, of: Set(words).count)
    }

    /// The flower that blooms beside a house: approved flower art, varied along the street.
    static let flowers = ["obj_daisy", "obj_tulip", "obj_sunflower", "obj_rose", "obj_flower"]
    static func flower(for house: Int) -> String { flowers[((house % flowers.count) + flowers.count) % flowers.count] }
    /// The flower's height as a share of the house width; the completed letter's size as a share of the screen width.
    static let flowerShare: Double = 0.34
    static let letterShare: Double = 0.22

    // MARK: Kept on this device (UserDefaults, offline, nothing personal)
    static let key = "alphabetVillage.bloomed"
    static func load(_ d: UserDefaults = .standard) -> Set<Int> { Set((d.array(forKey: key) as? [Int]) ?? []) }
    static func save(_ s: Set<Int>, _ d: UserDefaults = .standard) { d.set(s.sorted(), forKey: key) }
}
