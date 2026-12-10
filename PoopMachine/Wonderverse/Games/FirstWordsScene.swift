import SpriteKit
import UIKit

private let ink = UIColor(red: 0.45, green: 0.33, blue: 0.70, alpha: 1)
private let cream = UIColor(red: 1, green: 0.97, blue: 0.93, alpha: 1)

/// LEARN · `first500Words` · My First 500 Words. Rules and layout live in Logic/WordBook.swift.
/// Shelf of 25 picture groups → four big things per page (tap to hear, drag into the basket) → star for the group.
final class FirstWordsScene: PlaygroundScene {
    private var progress = WordProgress.load()
    private var L = WordBookLayout()
    private let shelf = SKNode(), pageLayer = SKNode()
    private var fills: [SKSpriteNode] = [], stars: [SKSpriteNode] = []
    private let basket = SKNode()
    private var basketTarget: PlayTarget!
    private let shelfButton = SKNode(), nextButton = SKNode(), dots = SKNode()
    private let counter = SKLabelNode(fontNamed: "AvenirNext-Heavy")
    private var category: Int?                       // nil = the shelf is showing
    private var page = 0
    private var pageObjects: [PlayObject] = []
    private var lastSpoken: [ObjectIdentifier: TimeInterval] = [:]
    private var advancing = false
    private var cursor = 0                           // VoiceOver: which group "Open this group" means

    override var ambience: AmbientLoop? { .birdsong }

    // MARK: Build

    override func setUp() {
        backdrop("words_bg", top: cream, bottom: UIColor(red: 1, green: 0.90, blue: 0.80, alpha: 1))
        playground.speaksWords = false               // this scene speaks (with a rest between repeats)
        playground.respawnFood = false
        L = WordBookLayout.compute(width: size.width, height: size.height,
                                   insets: .init(top: SafeArea.top, bottom: SafeArea.bottom, left: SafeArea.leading, right: SafeArea.trailing),
                                   categories: WordBook.categories.count)
        // progress counter (a star and "37 / 500") beside the back button
        let star = SKSpriteNode(texture: FXTexture.symbol("star.fill")); star.size = CGSize(width: 30, height: 30)
        star.color = UIColor(red: 1, green: 0.78, blue: 0.30, alpha: 1); star.colorBlendFactor = 1; star.position = CGPoint(x: -58, y: 0)
        counter.fontSize = 26; counter.fontColor = ink; counter.verticalAlignmentMode = .center; counter.horizontalAlignmentMode = .left
        counter.position = CGPoint(x: -36, y: 0)
        let head = SKNode(); head.addChild(star); head.addChild(counter)
        head.position = L.counter; head.setScale(L.counterScale); head.zPosition = 60; head.name = "counter"
        addChild(head)

        // shelf: one tile per group, showing the group's first thing and how much has been heard
        shelf.zPosition = 20; addChild(shelf)
        let side = L.cell * 0.88
        for (i, c) in WordBook.categories.enumerated() {
            let tile = SKNode(); tile.position = L.tiles[i]
            let bg = SKShapeNode(rectOf: CGSize(width: side, height: side), cornerRadius: side * 0.22)
            bg.fillColor = .white; bg.strokeColor = ink.withAlphaComponent(0.25); bg.lineWidth = 3
            tile.addChild(bg)
            let icon = SKSpriteNode(texture: PlayObject.texture(word: c.words[0].word, art: c.icon))
            let k = side * 0.62 / max(icon.texture!.size().width, icon.texture!.size().height)
            icon.size = CGSize(width: icon.texture!.size().width * k, height: icon.texture!.size().height * k)
            icon.position = CGPoint(x: 0, y: side * 0.07)
            tile.addChild(icon)
            let track = SKSpriteNode(color: ink.withAlphaComponent(0.15), size: CGSize(width: side * 0.7, height: 6))
            track.position = CGPoint(x: 0, y: -side * 0.36); tile.addChild(track)
            let fill = SKSpriteNode(color: UIColor(red: 0.35, green: 0.78, blue: 0.75, alpha: 1), size: CGSize(width: side * 0.7, height: 6))
            fill.anchorPoint = CGPoint(x: 0, y: 0.5); fill.position = CGPoint(x: -side * 0.35, y: -side * 0.36); tile.addChild(fill)
            let done = SKSpriteNode(texture: FXTexture.symbol("star.fill")); done.size = CGSize(width: side * 0.26, height: side * 0.26)
            done.color = UIColor(red: 1, green: 0.78, blue: 0.30, alpha: 1); done.colorBlendFactor = 1
            done.position = CGPoint(x: side * 0.34, y: side * 0.34); tile.addChild(done)
            shelf.addChild(tile); fills.append(fill); stars.append(done)
        }

        // page: basket (drop zone), group dots, shelf and next buttons
        pageLayer.zPosition = 20; addChild(pageLayer)
        basket.position = CGPoint(x: L.basket.midX, y: L.basket.midY)
        if let art = ArtLoader.texture("words_basket") {
            let b = SKSpriteNode(texture: art); b.size = L.basket.size; basket.addChild(b)
        } else {                                      // development stand-in
            let b = SKShapeNode(rectOf: L.basket.size, cornerRadius: L.basket.height * 0.3)
            b.fillColor = UIColor(red: 0.79, green: 0.58, blue: 0.41, alpha: 1); b.strokeColor = .white; b.lineWidth = 5
            basket.addChild(b)
        }
        basket.zPosition = -1; pageLayer.addChild(basket)
        // the playground sits at the scene origin, so scene and playground coordinates are the same
        basketTarget = PlayTarget(rect: L.basket.insetBy(dx: -18, dy: -18), capacity: WordBook.pageSize) { $0.tags.contains("word") }
        playground.addTarget(basketTarget)
        dots.position = L.dots; pageLayer.addChild(dots)
        for (node, symbol, at) in [(shelfButton, "square.grid.2x2.fill", L.shelfButton), (nextButton, "arrow.right", L.nextButton)] {
            let disc = SKShapeNode(circleOfRadius: WordBookLayout.buttonRadius); disc.fillColor = .white; disc.strokeColor = ink; disc.lineWidth = 5
            let ic = SKSpriteNode(texture: FXTexture.symbol(symbol)); ic.size = CGSize(width: 34, height: 34); ic.color = ink; ic.colorBlendFactor = 1
            node.addChild(disc); node.addChild(ic); node.position = at; node.zPosition = 60
            pageLayer.addChild(node)
        }
        refreshProgress()
        showShelf()
    }

    override func afterSetUp() {
        if let id = LaunchOptions.openGroup, let i = WordBook.categories.firstIndex(where: { $0.id == id }) { open(i) }   // UI tests
        else { Phonics.shared.say("My first words! Pick a picture!") }
    }

    private func refreshProgress() {
        counter.text = "\(progress.total) / \(WordBook.totalWords)"
        for i in fills.indices {
            fills[i].xScale = max(0.001, progress.fraction(category: i))
            stars[i].isHidden = !progress.isComplete(category: i)
        }
    }

    // MARK: Shelf ⇄ pages

    private func showShelf() {
        clearObjects()
        category = nil; advancing = false
        shelf.isHidden = false; pageLayer.isHidden = true
        childNode(withName: "counter")?.isHidden = false
        refreshProgress()
    }

    private func open(_ i: Int, page p: Int = 0) {
        clearObjects()
        category = i; page = p; advancing = false; cursor = i
        shelf.isHidden = true; pageLayer.isHidden = false
        childNode(withName: "counter")?.isHidden = true          // the page dots use the same spot
        for (k, w) in WordBook.page(category: i, page: p).enumerated() {
            let o = PlayObject(word: w.word, art: w.art, behaviour: .toy, size: L.objectSize, tags: ["word"])
            if !ArtLoader.exists(WordBook.slug(w.word)) {        // development stand-in: name the picture for the tester
                let tag = SKLabelNode(fontNamed: "AvenirNext-Bold"); tag.text = w.word; tag.fontSize = 15; tag.fontColor = ink
                tag.position = CGPoint(x: 0, y: -L.objectSize * 0.62); tag.zPosition = 1; o.addChild(tag)
            }
            pageObjects.append(o)
            let at = L.spawn[k % L.spawn.count]
            run(.wait(forDuration: 0.15 + Double(k) * 0.12)) { [weak self] in
                guard let self, self.category == i, self.page == p, self.pageObjects.contains(where: { $0 === o }) else { return }
                self.playground.add(o, at: at); Sfx.pop()
            }
        }
        dots.removeAllChildren()
        let n = WordBook.pageCount(category: i)
        for d in 0..<n {
            let dot = SKShapeNode(circleOfRadius: d == p ? 9 : 6)
            dot.fillColor = d <= p ? ink : ink.withAlphaComponent(0.25); dot.strokeColor = .clear
            dot.position = CGPoint(x: (CGFloat(d) - CGFloat(n - 1) / 2) * 24 * L.counterScale, y: 0)
            dots.addChild(dot)
        }
        if p == 0 { Phonics.shared.say(WordBook.categories[i].title) }
    }

    private func clearObjects() {
        if LearningNarration.enabled { LearningNarrator.shared.stop() }
        removeAllActions()
        playground?.cancelAllTouches()
        basketTarget?.clear()
        for o in pageObjects where o.parent != nil { playground.remove(o) }
        pageObjects = []; lastSpoken = [:]
    }

    /// Next four things, or the group's star and back to the shelf.
    private func advance() {
        guard let c = category else { return }
        switch WordBook.next(category: c, after: page) {
        case .page(let p):
            Sfx.whoosh(); self.open(c, page: p)
        case .groupDone:
            Sfx.chime(88); Burst.emit(.sparkles, at: .zero, in: self, count: 24)
            if progress.isComplete(category: c) { Phonics.shared.say("You know them all! A star for you!") }
            showShelf()
        }
    }

    // MARK: Play

    /// A deliberate tap teaches the word and its short fact; a basket drop says
    /// just the word so automatic page advance never needs to wait for a fact.
    /// The existing developer narration gate preserves the shipped behaviour.
    private func vocabularyLines(_ word: String, includeFact: Bool) -> [(String, (() -> Void)?)] {
        var lines: [(String, (() -> Void)?)] = [(word, nil)]
        if includeFact, let fact = VocabularyFacts.fact(word) { lines.append((fact, nil)) }
        return lines
    }

    private func hear(_ o: PlayObject, includeFact: Bool = true) {
        let id = ObjectIdentifier(o)
        if AlphabetLoop.shouldSpeak(now: t, lastSpoken: lastSpoken[id]) {
            if LearningNarration.enabled { LearningNarrator.shared.say(vocabularyLines(o.word, includeFact: includeFact)) }
            else { Phonics.shared.say(o.word, ipa: WordBook.pronunciation[o.word]) }
            lastSpoken[id] = t
        }
        if progress.hear(o.word) { progress.save(); refreshProgress() }
    }

    override func playgroundTapped(_ o: PlayObject) {
        hear(o)
        playground.react(o, .hop)
    }

    override func playgroundDropped(_ o: PlayObject, into target: PlayTarget) {
        guard target === basketTarget, let c = category, !advancing else { return }
        hear(o, includeFact: false)
        Sfx.chime(76 + basketTarget.contents.count * 2)
        Burst.emit(.sparkles, at: basket.position, in: self, count: 8)
        guard WordBook.pageComplete(category: c, page: page, inBasket: basketTarget.contents.map(\.word)) else { return }
        advancing = true
        if !CalmMotion.enabled { basket.run(.sequence([.scale(to: 1.12, duration: 0.12), .scale(to: 1, duration: 0.18)])) }   // Reduce Motion: still
        run(.wait(forDuration: 1.3)) { [weak self] in self?.advance() }
    }

    override func handleTap(at p: CGPoint) -> Bool {
        if category == nil {
            if let i = L.tileIndex(at: p) {
                Sfx.boing()
                if !CalmMotion.enabled { shelf.children[i].run(.sequence([.scale(to: 1.12, duration: 0.08), .scale(to: 1, duration: 0.12)])) }
                open(i)
            }
            return true                              // nothing else to touch on the shelf
        }
        if hypot(p.x - shelfButton.position.x, p.y - shelfButton.position.y) < WordBookLayout.buttonHit { Sfx.whoosh(); showShelf(); return true }
        if hypot(p.x - nextButton.position.x, p.y - nextButton.position.y) < WordBookLayout.buttonHit { if !advancing { advance() }; return true }
        return false
    }

    // MARK: VoiceOver

    override var accessibilitySummary: String {
        if let c = category {
            let words = WordBook.page(category: c, page: page).map(\.word).joined(separator: ", ")
            return "\(WordBook.categories[c].title), page \(page + 1) of \(WordBook.pageCount(category: c)): \(words)."
        }
        return "My First 500 Words. \(progress.total) of \(WordBook.totalWords) words heard. Group: \(WordBook.categories[cursor].title)."
    }
    override var accessibilityActionNames: [String] {
        category == nil ? ["Next group", "Previous group", "Open this group"] : ["Say the words", "Next page", "Back to the groups"]
    }
    override func performAccessibilityAction(_ name: String) {
        let n = WordBook.categories.count
        switch name {
        case "Next group": cursor = (cursor + 1) % n; Phonics.shared.say(WordBook.categories[cursor].title)
        case "Previous group": cursor = (cursor + n - 1) % n; Phonics.shared.say(WordBook.categories[cursor].title)
        case "Open this group": open(cursor)
        case "Say the words":
            for o in pageObjects { if progress.hear(o.word) { progress.save() } }
            if LearningNarration.enabled {
                let lines = pageObjects.flatMap { vocabularyLines($0.word, includeFact: true) }
                LearningNarrator.shared.say(lines)
            } else { Phonics.shared.say(pageObjects.map(\.word).joined(separator: ". ")) }
        case "Next page": if !advancing { advance() }
        default: showShelf()
        }
    }
}
