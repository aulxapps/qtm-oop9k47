import CoreGraphics
import Foundation

/// Little Supermarket (`littleSupermarket`): rules and layout, free of SpriteKit/UIKit so they are unit-tested.
///
/// Loop: choose a picture shopping list → find its four things on the shelf (two other things are there too) → put
/// them in the basket, each one ticked off on the list → tap the till → Panda scans them → choose another list.
/// Nothing can go wrong: something that is not on the list simply goes back on the shelf. No timer, no score.
struct SupermarketGame: Equatable {
    struct List: Equatable { let id: String; let title: String; let items: [String] }
    static let lists: [List] = [
        .init(id: "fruit", title: "Fruit", items: ["apple", "banana", "orange", "grapes"]),
        .init(id: "breakfast", title: "Breakfast", items: ["bread", "milk", "egg", "honey"]),
        .init(id: "dinner", title: "Dinner", items: ["carrot", "tomato", "corn", "cheese"]),
    ]
    /// Stand-in pictures (development only); the art is `obj_<word>`.
    static let standIns: [String: String] = ["apple": "🍎", "banana": "🍌", "orange": "🍊", "grapes": "🍇", "bread": "🍞", "milk": "🥛",
                                              "egg": "🥚", "honey": "🍯", "carrot": "🥕", "tomato": "🍅", "corn": "🌽", "cheese": "🧀"]

    enum Stage: Equatable { case choose, shop, till, scanning }
    enum Drop: Equatable { case added, notOnList, alreadyIn, ignored }
    private(set) var stage: Stage = .choose
    private(set) var list: Int?
    private(set) var basket: [String] = []
    private(set) var scanned = 0
    private(set) var trips = 0

    var current: List? { list.map { Self.lists[$0] } }
    /// What is on the shelf: the list's four things plus two from the next list (they are not wanted today).
    var shelf: [String] {
        guard let i = list else { return [] }
        let extra = Self.lists[(i + 1) % Self.lists.count].items.prefix(2)
        let w = Self.lists[i].items
        return [w[0], extra[0], w[1], w[2], extra[1], w[3]]                  // mixed in, always the same places
    }
    var stillNeeded: [String] { (current?.items ?? []).filter { !basket.contains($0) } }

    @discardableResult mutating func choose(_ i: Int) -> Bool {
        guard stage == .choose, Self.lists.indices.contains(i) else { return false }
        list = i; basket = []; scanned = 0; stage = .shop; return true
    }
    /// Something was dropped on the basket.
    @discardableResult mutating func drop(_ word: String) -> Drop {
        guard stage == .shop, let l = current else { return .ignored }
        if basket.contains(word) { return .alreadyIn }
        guard l.items.contains(word) else { return .notOnList }
        basket.append(word)
        if stillNeeded.isEmpty { stage = .till }
        return .added
    }
    @discardableResult mutating func startTill() -> Bool {
        guard stage == .till else { return false }
        stage = .scanning; scanned = 0; return true
    }
    /// The next thing over the scanner, or nil when everything is through.
    mutating func scanNext() -> String? {
        guard stage == .scanning, scanned < basket.count else { return nil }
        scanned += 1; return basket[scanned - 1]
    }
    var allScanned: Bool { stage == .scanning && scanned == basket.count }
    mutating func finish() {
        guard allScanned else { return }
        trips += 1; list = nil; basket = []; scanned = 0; stage = .choose
    }
    /// Back to the lists from anywhere. Keeps the trips made.
    mutating func startAgain() { let t = trips; self = SupermarketGame(); trips = t }
}

/// Screen layout from the window size and safe-area insets only (origin at the window centre, y up).
struct SupermarketLayout {
    struct Insets { var top: CGFloat, bottom: CGFloat, left: CGFloat, right: CGFloat }
    static let actionRadius: CGFloat = 40

    var wide = false
    var backButton = CGRect.zero
    var listsButton = CGPoint.zero            // back to the lists (top right, 36 pt radius)
    var strip = CGRect.zero                   // the picture list with ticks
    var slot: CGFloat = 56
    var shelf = CGRect.zero
    var spots: [CGPoint] = []                 // six places on the shelf (3 × 2)
    var itemSize: CGFloat = 90
    var cards: [CGPoint] = []                 // three list cards
    var cardSize: CGFloat = 120
    var basket = CGRect.zero
    var action = CGPoint.zero                 // the till

    func stripSlot(_ k: Int, of n: Int) -> CGPoint {
        CGPoint(x: strip.midX + (CGFloat(k) - CGFloat(n - 1) / 2) * (slot + 8), y: strip.midY)
    }

    static func compute(width W: CGFloat, height H: CGFloat, insets ins: Insets) -> SupermarketLayout {
        var L = SupermarketLayout()
        let safe = CGRect(x: -W / 2 + ins.left, y: -H / 2 + ins.bottom, width: W - ins.left - ins.right, height: H - ins.top - ins.bottom)
        L.backButton = CGRect(x: safe.minX + 14, y: safe.maxY - 10 - 72, width: 72, height: 72)
        L.listsButton = CGPoint(x: safe.maxX - 14 - 36, y: L.backButton.midY)
        L.wide = safe.width > safe.height * 1.25
        let r = actionRadius, band = L.backButton.minY - 10
        if L.wide {
            // list in the header; shelf on the left; basket and till in a column on the right
            L.strip = CGRect(x: L.backButton.maxX + 12, y: L.backButton.minY, width: L.listsButton.x - 36 - 12 - L.backButton.maxX - 12, height: 72)
            L.slot = min(60, L.strip.width / 4 - 8)
            let col = CGRect(x: safe.minX + safe.width * 0.62, y: safe.minY + 14, width: safe.width * 0.38 - 10, height: band - safe.minY - 14)
            let bw = min(col.width * 0.8, 240, (col.height - 2 * r - 12) / 0.6)
            L.basket = CGRect(x: col.midX - bw / 2, y: col.minY, width: bw, height: bw * 0.6)
            L.action = CGPoint(x: col.midX, y: L.basket.maxY + 12 + r)
            L.shelf = CGRect(x: safe.minX + 10, y: safe.minY + 14, width: safe.width * 0.62 - 20, height: band - safe.minY - 14)
        } else {
            let sh = min(84, (safe.width - 20) / 4 * 0.9)
            L.strip = CGRect(x: safe.minX + 10, y: band - sh, width: safe.width - 20, height: sh)
            L.slot = min(sh - 12, L.strip.width / 4 - 8)
            let bw = min(safe.width * 0.42, 240, safe.width - 2 * (14 + 2 * r + 8))     // always clear of the till
            L.basket = CGRect(x: safe.midX - bw / 2, y: safe.minY + 14, width: bw, height: bw * 0.6)
            L.action = CGPoint(x: safe.maxX - 14 - r, y: safe.minY + 14 + r)
            let bottom = max(L.basket.maxY, L.action.y + r) + 14
            L.shelf = CGRect(x: safe.minX + 10, y: bottom, width: safe.width - 20, height: L.strip.minY - 10 - bottom)
        }
        let cw = L.shelf.width / 3, ch = L.shelf.height / 2
        L.itemSize = min(cw * 0.82, ch * 0.82, min(W, H) * 0.24)
        L.spots = (0..<6).map { k in CGPoint(x: L.shelf.minX + (CGFloat(k % 3) + 0.5) * cw, y: L.shelf.maxY - (CGFloat(k / 3) + 0.5) * ch) }
        L.cardSize = min(cw * 0.88, L.shelf.height * 0.7, 210)
        L.cards = (0..<3).map { k in CGPoint(x: L.shelf.minX + (CGFloat(k) + 0.5) * cw, y: L.shelf.midY) }
        return L
    }

    func cardIndex(at p: CGPoint) -> Int? {
        cards.firstIndex { abs($0.x - p.x) <= cardSize / 2 && abs($0.y - p.y) <= cardSize / 2 }
    }
}
