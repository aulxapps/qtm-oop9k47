import CoreGraphics
import Foundation

/// Living Storybooks (`livingStorybooks`): stories, page rules and layout, free of SpriteKit/UIKit (unit-tested).
///
/// A story is a few pages. Each page reads one or two short sentences aloud (tap the words to hear them again) and
/// asks for ONE playful action with the characters on the page: tap someone, carry something to the glowing spot,
/// or feed someone. Doing it brings the "next" arrow. Nothing can go wrong and nobody gets stuck: the arrow also
/// arrives by itself after a while. The first story uses only artwork that is already approved.
enum StoryBook {
    enum Slot: String { case left, centre, right, sky }
    enum Kind: String { case food, creature, eater, flyer }
    struct Actor: Equatable {
        let word: String; let slot: Slot; let kind: Kind; let standIn: String
        init(_ word: String, _ slot: Slot, _ kind: Kind, _ standIn: String) { self.word = word; self.slot = slot; self.kind = kind; self.standIn = standIn }
    }
    enum Goal: Equatable {
        case tap(String)                 // tap this character
        case bring(String)               // carry this to the glowing spot
        case feed(String, to: String)    // drop the food at the eater's mouth
        case theEnd                      // last page: nothing to do
    }
    struct Page: Equatable { let text: String; let cast: [Actor]; let goal: Goal; let hint: String }
    struct Story: Equatable { let id: String; let title: String; let background: String; let pages: [Page] }

    private static let ant = Actor("ant", .left, .creature, "🐜")
    private static let apple = Actor("apple", .centre, .food, "🍎")
    private static let plane = Actor("aeroplane", .sky, .flyer, "✈️")
    private static let gator = Actor("alligator", .right, .eater, "🐊")

    static let stories: [Story] = [
        Story(id: "antApple", title: "Ant and the Big Red Apple", background: "village_interior", pages: [
            Page(text: "One sunny day, Ant found a big red apple.", cast: [ant, apple], goal: .tap("apple"), hint: "Tap the apple!"),
            Page(text: "It was too heavy for little Ant! Can you carry it to the glowing spot?", cast: [ant, apple], goal: .bring("apple"), hint: "Carry the apple to the glowing spot!"),
            Page(text: "Whoosh! An aeroplane flew by to say hello.", cast: [ant, apple, plane], goal: .tap("aeroplane"), hint: "Tap the aeroplane!"),
            Page(text: "Then along came Alligator. Alligator was very hungry.", cast: [ant, apple, gator], goal: .tap("alligator"), hint: "Tap Alligator!"),
            Page(text: "Ant had a kind idea. Let's share! Give the apple to Alligator.", cast: [ant, apple, gator], goal: .feed("apple", to: "alligator"), hint: "Feed the apple to Alligator!"),
            Page(text: "Yum! said Alligator. Thank you, Ant! Now they are best friends. The end.", cast: [ant, gator, plane], goal: .theEnd, hint: ""),
        ]),
    ]

    /// Seconds after which the next arrow arrives even if the action was not done (nobody gets stuck).
    static let patience: Double = 14
    /// Seconds of quiet before the hint is spoken and the right character wiggles.
    static let hintAfter: Double = 7
}

struct StoryState: Equatable {
    let story: StoryBook.Story
    private(set) var page = 0
    private(set) var done: [Bool]
    private(set) var hinted = false
    private(set) var waited: Double = 0

    init(_ story: StoryBook.Story) { self.story = story; done = story.pages.map { $0.goal == .theEnd } }

    var current: StoryBook.Page { story.pages[page] }
    var isLastPage: Bool { page == story.pages.count - 1 }
    var pageDone: Bool { done[page] }
    var canAdvance: Bool { !isLastPage && (pageDone || waited >= StoryBook.patience) }
    var canGoBack: Bool { page > 0 }

    private mutating func complete(_ met: Bool) -> Bool {
        guard met, !done[page] else { return false }
        done[page] = true; return true
    }
    /// Each returns true at the moment the page's action is done (once).
    @discardableResult mutating func tapped(_ word: String) -> Bool { complete(current.goal == .tap(word)) }
    @discardableResult mutating func brought(_ word: String) -> Bool { complete(current.goal == .bring(word)) }
    @discardableResult mutating func fed(_ food: String, to eater: String) -> Bool { complete(current.goal == .feed(food, to: eater)) }
    /// VoiceOver "do it for me".
    @discardableResult mutating func completeForMe() -> Bool { complete(current.goal != .theEnd) }

    /// Time passing on a page (paused scenes pass none). Returns true once, when the hint is due.
    @discardableResult mutating func wait(_ dt: Double) -> Bool {
        guard dt > 0, !pageDone else { return false }
        waited += min(dt, 0.1)
        if !hinted, waited >= StoryBook.hintAfter { hinted = true; return true }
        return false
    }
    @discardableResult mutating func next() -> Bool {
        guard canAdvance else { return false }
        page += 1; hinted = false; waited = 0; return true
    }
    @discardableResult mutating func previous() -> Bool {
        guard canGoBack else { return false }
        page -= 1; hinted = false; waited = 0; return true
    }
    mutating func restart() { self = StoryState(story) }
}

/// Screen layout from the window size and safe-area insets only (origin at the window centre, y up).
struct StoryLayout {
    struct Insets { var top: CGFloat, bottom: CGFloat, left: CGFloat, right: CGFloat }
    static let buttonRadius: CGFloat = 40

    var wide = false
    var backButton = CGRect.zero
    var caption = CGRect.zero                 // the words (tap to hear again)
    var fontSize: CGFloat = 26
    var stage = CGRect.zero                   // where the characters live (walled, with its own floor)
    var previous = CGPoint.zero, next = CGPoint.zero
    var dots = CGPoint.zero
    var actorSize: CGFloat = 100
    var spot = CGRect.zero                    // the glowing drop spot

    func position(_ slot: StoryBook.Slot) -> CGPoint {
        switch slot {
        case .left: return CGPoint(x: stage.minX + stage.width * 0.2, y: stage.minY + actorSize * 0.6)
        case .centre: return CGPoint(x: stage.midX, y: stage.minY + actorSize * 0.6)
        case .right: return CGPoint(x: stage.minX + stage.width * 0.8, y: stage.minY + actorSize * 0.6)
        case .sky: return CGPoint(x: stage.midX, y: stage.maxY - actorSize * 0.75)
        }
    }

    /// Largest font (20…34 pt) at which `text` fits the caption box (average glyph ≈ 0.56 em, line ≈ 1.25 em).
    static func fontSize(for text: String, width: CGFloat, height: CGFloat) -> CGFloat {
        var f: CGFloat = 34
        while f > 20 {
            let perLine = max(1, floor(width / (f * 0.56)))
            let lines = ceil(CGFloat(text.count) / perLine) + 0.4          // word wrap wastes a little
            if lines * f * 1.25 <= height { break }
            f -= 1
        }
        return f
    }

    static func compute(width W: CGFloat, height H: CGFloat, insets ins: Insets, longestText: String) -> StoryLayout {
        var L = StoryLayout()
        let safe = CGRect(x: -W / 2 + ins.left, y: -H / 2 + ins.bottom, width: W - ins.left - ins.right, height: H - ins.top - ins.bottom)
        L.backButton = CGRect(x: safe.minX + 14, y: safe.maxY - 10 - 72, width: 72, height: 72)
        L.wide = safe.width > safe.height * 1.25
        let r = buttonRadius
        L.previous = CGPoint(x: safe.minX + 14 + r, y: safe.minY + 14 + r)
        L.next = CGPoint(x: safe.maxX - 14 - r, y: safe.minY + 14 + r)
        if L.wide {
            // words beside the back button; characters between the two corner arrows, on the bottom edge
            L.caption = CGRect(x: L.backButton.maxX + 12, y: L.backButton.minY - 10, width: safe.maxX - 12 - L.backButton.maxX - 12, height: 82)
            L.stage = CGRect(x: safe.minX + 2 * r + 26, y: safe.minY + 12, width: safe.width - 2 * (2 * r + 26), height: L.caption.minY - 10 - safe.minY - 12)
        } else {
            let ch = min(max(safe.height * 0.17, 96), 160)
            L.caption = CGRect(x: safe.minX + 10, y: L.backButton.minY - 8 - ch, width: safe.width - 20, height: ch)
            let bottom = safe.minY + 14 + 2 * r + 12
            L.stage = CGRect(x: safe.minX + 6, y: bottom, width: safe.width - 12, height: L.caption.minY - 10 - bottom)
        }
        L.fontSize = fontSize(for: longestText, width: L.caption.width - 28, height: L.caption.height - 16)
        L.dots = CGPoint(x: L.stage.midX, y: L.stage.maxY - 10)
        L.actorSize = min(min(W, H) * 0.26, L.stage.width * 0.27, L.stage.height * 0.4)
        let s = L.actorSize * 1.25
        L.spot = CGRect(x: L.stage.minX + L.stage.width * 0.8 - s / 2, y: L.stage.minY, width: s, height: s)
        return L
    }
}

extension StoryBook {
    /// Phase 2 (ChatGPT flagship review): the hero who reacts when a page's action is done, and the end-page wow.
    static let hero = "ant"
    /// The hero's happy reaction after a page action (hop, then a wiggle), and the hint's pulses on the needed object.
    static let heroReaction: [AlphabetLoop.Motion] = [.hop, .wiggle]
    static let hintPulses = 2
    /// The End: hearts round the friends, the hero bouncing twice.
    static let endHearts = 5
    static let endBounces = 2
}
