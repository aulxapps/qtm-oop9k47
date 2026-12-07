import Foundation
import CoreGraphics

/// Counting Fun, premium flagship rebuild (owner, 6 Dec 2026). Same route id `counting`, same release slot, same LEARN
/// world. The child moves each object into the basket, by dragging or by tapping, and hears the recorded number once
/// for every newly counted object (true one-to-one correspondence): an object already in the basket can never be
/// counted again. A finished amount is celebrated; "Start again" and "Count with me" are always there.
///
/// Reversible: `replacesClassic` switches the route between this scene and the original CountingGame, which stays
/// in the code unchanged as fallback and history. Visuals are the original vector cartoons and drawn shapes; the
/// optional count_* art loads only through the candidate-art gate (internal / DEBUG builds), like premium art.
/// Audio: only existing recordings (numbers 0-10 = teach.number.*, FeedbackVoice), no new files.
enum CountingAdventure {
    /// true: the `counting` route opens CountingAdventureScene. false: the original CountingGame (unchanged).
    static let replacesClassic = true

    /// Exact words of the recorded numbers (teach.number.0 … teach.number.10), so each count plays its recording.
    static let words = ["Zero", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten"]
    /// Things to count: the original vector cartoons (approved drawings), never candidate art.
    static let things: [(word: String, plural: String, cartoon: String)] = [
        ("apple", "apples", "🍎"), ("duck", "ducks", "🦆"), ("star", "stars", "⭐️"), ("puppy", "puppies", "🐶"),
        ("strawberry", "strawberries", "🍓"), ("car", "cars", "🚗"), ("frog", "frogs", "🐸"), ("balloon", "balloons", "🎈"),
        ("banana", "bananas", "🍌"), ("fish", "fish", "🐟"),
    ]
    /// Amounts per round: small first, growing to ten, then round again.
    static let targets = [2, 3, 4, 3, 5, 6, 4, 7, 8, 10]
    static func target(round: Int) -> Int { targets[((round % targets.count) + targets.count) % targets.count] }
    static func thing(round: Int) -> (word: String, plural: String, cartoon: String) { things[((round % things.count) + things.count) % things.count] }
    static let maxItems = 10

    /// One round: which objects (0 ..< target) are counted, in counting order.
    struct Round: Equatable {
        let target: Int
        private(set) var counted: [Int] = []
        init(target: Int) { self.target = max(1, min(CountingAdventure.maxItems, target)) }
        var count: Int { counted.count }
        var isComplete: Bool { counted.count >= target }
        /// Counts object `id` and returns its number (1 …), or nil if it is not part of this round, was already
        /// counted, or the amount is already complete. Never double-counts.
        mutating func count(_ id: Int) -> Int? {
            guard !isComplete, (0..<target).contains(id), !counted.contains(id) else { return nil }
            counted.append(id)
            return counted.count
        }
        mutating func reset() { counted = [] }
        /// The exact recorded words for the count so far ("One", "Two", …), for "Count with me".
        var spokenCount: [String] { count == 0 ? [] : (1...count).map { CountingAdventure.words[$0] } }
    }

    // MARK: Layout (scene coordinates: origin at the centre, y up). Mirrors PlaygroundScene's play area
    // CGRect(−W/2, −H/2 + 20, W, H − 110): top edge H/2 − 90, floor −H/2 + 20.

    struct Layout: Equatable {
        let basket: CGRect
        let spots: [CGPoint]
        let itemSide: CGFloat
        let slots: [CGPoint]
        let slotSide: CGFloat
        let resetButton: CGPoint, repeatButton: CGPoint, buttonSide: CGFloat
        let number: CGPoint
        /// Font size of the big number label; the optional count_number tile is drawn at 1.4 x this (unchanged rule).
        let numberFont: CGFloat
        let narrow: Bool
    }

    static let buttonSide: CGFloat = 64
    /// The visible numeral (fallback label or tile) is at most 1 x the font size tall; the "pop" briefly scales it
    /// to 1.25 x (skipped under Reduce Motion). The layout always keeps room for the popped size.
    static let numberVisible: CGFloat = 1.0, numberPop: CGFloat = 1.25
    /// Gaps: below the window's safe top, and between the number and the objects' area.
    static let numberTopGap: CGFloat = 6, numberItemsGap: CGFloat = 8
    /// Smallest number font, and the least height the waiting objects keep (two rows of fingertip-sized objects).
    static let minNumberFont: CGFloat = 32, minItemsHeight: CGFloat = 120

    /// `safeTop`: the window's top safe-area inset (status bar, Dynamic Island, iPhone Duo hinge/camera). The game host
    /// draws the scene under it, so the number is placed below it and the objects' area ends below the number.
    static func layout(_ s: CGSize, items n: Int, safeTop: CGFloat = 0) -> Layout {
        let W = s.width, H = s.height
        let top = H / 2 - 90, floor = -H / 2 + 20
        let btn = buttonSide
        // Tall narrow windows (iPhone portrait, narrow Split View, Duo outer display): full-width basket, the two
        // buttons sit just above it. Otherwise the buttons flank the basket.
        let narrow = W < 500 && H >= 500
        let bw = narrow ? W - 48 : min(W - 2 * (btn + 28), 560)
        let bh = min(max(H * 0.2, 70), 200)
        let basket = CGRect(x: -bw / 2, y: floor + 12, width: bw, height: bh)
        let buttonsY = narrow ? basket.maxY + 8 + btn / 2 : basket.midY
        let reset = CGPoint(x: narrow ? -W / 2 + 24 + btn / 2 : basket.minX - 20 - btn / 2, y: buttonsY)
        let again = CGPoint(x: narrow ? W / 2 - 24 - btn / 2 : basket.maxX + 20 + btn / 2, y: buttonsY)
        // objects wait in the region above the basket (and above the buttons in narrow windows)
        let minY = basket.maxY + 16 + (narrow ? btn + 8 : 0)
        // the big number sits just below the safe top; it shrinks (never below minNumberFont) only when the objects
        // would otherwise get less than minItemsHeight
        let bandTop = H / 2 - max(0, safeTop) - numberTopGap
        let popHalf = numberVisible * numberPop / 2
        let room = (bandTop - numberItemsGap - minY - minItemsHeight) / (2 * popHalf)
        let numberFont = max(minNumberFont, min(96, H * 0.12, W * 0.22, room))   // W cap: clear of the 72 pt back button in narrow windows
        let number = CGPoint(x: 0, y: bandTop - numberFont * popHalf)
        let maxY = min(top - 8, number.y - numberFont * popHalf - numberItemsGap)
        let minX = -W / 2 + 24, maxX = W / 2 - 24
        let rw = max(1, maxX - minX), rh = max(1, maxY - minY)
        let count = max(1, min(maxItems, n))
        let cols = max(1, min(count, Int((Double(count) * Double(rw / rh)).squareRoot().rounded())))
        let rows = Int((Double(count) / Double(cols)).rounded(.up))
        let cw = rw / CGFloat(cols), ch = rh / CGFloat(rows)
        let side = min(130, max(44, min(cw, ch) * 0.78))
        var spots: [CGPoint] = []
        for k in 0..<count {
            let r = k / cols, c = k % cols
            let inRow = min(cols, count - r * cols)
            let x = minX + cw * (CGFloat(c) + 0.5) + CGFloat(cols - inRow) * cw / 2
            let y = maxY - ch * (CGFloat(r) + 0.5)
            spots.append(CGPoint(x: x, y: y))
        }
        // basket slots: two rows of five, so ten counted objects always fit inside the basket
        let sw = bw / 5, sh = bh / 2
        let slots = (0..<maxItems).map { k in CGPoint(x: basket.minX + sw * (CGFloat(k % 5) + 0.5), y: basket.maxY - sh * (CGFloat(k / 5) + 0.5)) }
        return Layout(basket: basket, spots: spots, itemSide: side, slots: slots, slotSide: min(sw, sh) * 0.85,
                      resetButton: reset, repeatButton: again, buttonSide: btn, number: number, numberFont: numberFont, narrow: narrow)
    }
}
