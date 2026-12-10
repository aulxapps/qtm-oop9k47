import SpriteKit
import UIKit

private let ink = UIColor(red: 0.45, green: 0.33, blue: 0.70, alpha: 1)

/// LEARN · `livingStorybooks` · Living Storybooks. Stories, rules and layout live in Logic/StoryBook.swift.
/// One page at a time: the words are read aloud, the characters are alive, and one playful action turns the page.
final class LivingStorybooksScene: PlaygroundScene {
    private var state = StoryState(StoryBook.stories[0])
    private var L = StoryLayout()
    private let caption = SKLabelNode(fontNamed: "AvenirNext-DemiBold")
    private let previous = SKNode(), nextButton = SKNode(), dots = SKNode()
    private let spotGlow = SKSpriteNode.glow(color: UIColor(red: 1, green: 0.85, blue: 0.45, alpha: 1), radius: 80)
    private var spotTarget: PlayTarget!
    private var cast: [PlayObject] = []
    private var lastRead: TimeInterval = -9

    override var ambience: AmbientLoop? { .birdsong }

    // MARK: Build

    override func setUp() {
        backdrop(state.story.background, top: UIColor(red: 1, green: 0.97, blue: 0.92, alpha: 1), bottom: UIColor(red: 1, green: 0.90, blue: 0.80, alpha: 1))
        playground.speaksWords = false; playground.respawnFood = false
        let longest = state.story.pages.map(\.text).max { $0.count < $1.count } ?? ""
        L = StoryLayout.compute(width: size.width, height: size.height,
                                insets: .init(top: SafeArea.top, bottom: SafeArea.bottom, left: SafeArea.leading, right: SafeArea.trailing), longestText: longest)
        // the characters' own floor and walls, above the page arrows
        let pen = SKNode()
        pen.physicsBody = SKPhysicsBody(edgeLoopFrom: CGRect(x: L.stage.minX, y: L.stage.minY, width: L.stage.width, height: size.height))
        pen.physicsBody?.friction = 0.6
        addChild(pen)
        // words on a soft panel
        let panel = SKShapeNode(rect: L.caption, cornerRadius: 22)
        panel.fillColor = UIColor(white: 1, alpha: 0.88); panel.strokeColor = ink.withAlphaComponent(0.2); panel.lineWidth = 2; panel.zPosition = 50
        addChild(panel)
        caption.fontSize = L.fontSize; caption.fontColor = ink
        caption.numberOfLines = 0; caption.preferredMaxLayoutWidth = L.caption.width - 28
        caption.verticalAlignmentMode = .center; caption.horizontalAlignmentMode = .center
        caption.position = CGPoint(x: L.caption.midX, y: L.caption.midY); caption.zPosition = 51
        addChild(caption)
        // glowing drop spot
        spotGlow.size = CGSize(width: L.spot.width * 1.3, height: L.spot.height * 0.7)
        spotGlow.position = CGPoint(x: L.spot.midX, y: L.spot.minY + L.spot.height * 0.2); spotGlow.zPosition = 1; spotGlow.blendMode = .add
        addChild(spotGlow)
        spotTarget = PlayTarget(rect: L.spot, capacity: 3) { _ in true }
        playground.addTarget(spotTarget)
        for (node, symbol, at) in [(previous, "arrow.left", L.previous), (nextButton, "arrow.right", L.next)] {
            let disc = SKShapeNode(circleOfRadius: StoryLayout.buttonRadius); disc.fillColor = .white; disc.strokeColor = ink; disc.lineWidth = 5
            let ic = SKSpriteNode(texture: FXTexture.symbol(symbol)); ic.size = CGSize(width: 36, height: 36); ic.color = ink; ic.colorBlendFactor = 1; ic.name = "icon"
            node.addChild(disc); node.addChild(ic); node.position = at; node.zPosition = 60; addChild(node)
        }
        dots.position = L.dots; dots.zPosition = 55; addChild(dots)
    }

    override func afterSetUp() { showPage() }

    // MARK: Pages

    private func showPage() {
        removeAllActions()
        playground.cancelAllTouches()
        spotTarget.clear()
        for o in cast where o.parent != nil { playground.remove(o) }
        cast = []
        let page = state.current
        caption.text = page.text
        var bringing = false
        if case .bring = page.goal { bringing = true }
        spotGlow.isHidden = !bringing
        spotGlow.removeAllActions(); spotGlow.alpha = 0.8
        if bringing && !CalmMotion.enabled { spotGlow.run(.repeatForever(.sequence([.fadeAlpha(to: 0.45, duration: 0.8), .fadeAlpha(to: 0.9, duration: 0.8)]))) }
        for (k, a) in page.cast.enumerated() {
            let behaviour: PlayBehaviour
            switch a.kind { case .food: behaviour = .food; case .creature: behaviour = .creature; case .eater: behaviour = .eater; case .flyer: behaviour = .flyer }
            let o = PlayObject(word: a.word, art: a.standIn, behaviour: behaviour, size: L.actorSize, tags: ["actor"])
            cast.append(o)
            let p = L.position(a.slot), index = state.page
            run(.wait(forDuration: 0.1 + Double(k) * 0.12)) { [weak self] in
                guard let self, self.state.page == index, self.cast.contains(where: { $0 === o }) else { return }
                self.playground.add(o, at: p)
            }
        }
        refreshControls()
        read()
        if page.goal == .theEnd { theEndWow() }
    }

    private func read() { Phonics.shared.say(state.current.text); lastRead = t }

    private func refreshControls() {
        previous.isHidden = !state.canGoBack
        // on the last page the right-hand button starts the story again
        (nextButton.childNode(withName: "icon") as? SKSpriteNode)?.texture = FXTexture.symbol(state.isLastPage ? "arrow.counterclockwise" : "arrow.right")
        let show = state.canAdvance || state.isLastPage
        if show && nextButton.isHidden && !CalmMotion.enabled {
            nextButton.removeAllActions(); nextButton.setScale(1)
            nextButton.run(.repeatForever(.sequence([.scale(to: 1.1, duration: 0.5), .scale(to: 1, duration: 0.5)])))
        }
        nextButton.isHidden = !show
        dots.removeAllChildren()
        let n = state.story.pages.count
        for d in 0..<n {
            let dot = SKShapeNode(circleOfRadius: d == state.page ? 8 : 5)
            dot.fillColor = d <= state.page ? ink : ink.withAlphaComponent(0.3); dot.strokeColor = UIColor(white: 1, alpha: 0.8); dot.lineWidth = 1.5
            dot.position = CGPoint(x: (CGFloat(d) - CGFloat(n - 1) / 2) * 20, y: 0)
            dots.addChild(dot)
        }
    }

    private func goalMet(at p: CGPoint) {
        Sfx.chime(84); Burst.emit(.sparkles, at: p, in: self, count: 14)
        refreshControls()
        heroCheers()
    }

    /// Phase 2 (ChatGPT flagship review): the story's hero reacts when the page's action is done (a hop, then a wiggle).
    /// Reduce Motion: the playground's own calm reaction.
    private func heroCheers() {
        guard let hero = cast.first(where: { $0.word == StoryBook.hero && $0.parent != nil }) else { return }
        for (k, m) in StoryBook.heroReaction.enumerated() {
            if k == 0 || CalmMotion.enabled { playground.react(hero, m) } else { hero.run(.wait(forDuration: 0.3)) { [weak self] in self?.playground.react(hero, m) } }
        }
    }

    /// The End: the friends are together; hearts drift round them and the hero bounces twice. The page stays until the
    /// child chooses to start again or leave.
    private func theEndWow() {
        let index = state.page
        run(.wait(forDuration: 0.6)) { [weak self] in
            guard let self, self.state.page == index, self.state.current.goal == .theEnd else { return }
            let band = CGRect(x: self.L.stage.minX + self.L.stage.width * 0.275, y: self.L.stage.minY, width: self.L.stage.width * 0.45, height: self.L.stage.height)
            WorldFX.play(.hearts, in: self, band: band, seconds: 2.4)
            guard !CalmMotion.enabled, let hero = self.cast.first(where: { $0.word == StoryBook.hero && $0.parent != nil }) else { return }
            let hop = SKAction.sequence([.moveBy(x: 0, y: self.L.actorSize * 0.25, duration: 0.2), .moveBy(x: 0, y: -self.L.actorSize * 0.25, duration: 0.2)])
            hero.run(.repeat(hop, count: StoryBook.endBounces))
        }
    }

    private func turn(forward: Bool) {
        if forward && state.isLastPage {
            StoryProgress.recordFinished(state.story.id)
            Sfx.chime(88); state.restart(); showPage(); return
        }
        guard forward ? state.next() : state.previous() else { return }
        Sfx.whoosh(); showPage()
    }

    // MARK: Play

    override func playgroundTapped(_ o: PlayObject) {
        playground.react(o, AlphabetLoop.reaction(for: o.word).motion)
        if state.tapped(o.word) { goalMet(at: convert(o.position, from: playground)) }
        else if t - lastRead > 2 { Phonics.shared.say(o.word); lastRead = t }
    }
    override func playgroundDropped(_ o: PlayObject, into target: PlayTarget) {
        guard target === spotTarget else { return }
        if state.brought(o.word) { spotGlow.removeAllActions(); spotGlow.alpha = 1; goalMet(at: spotGlow.position) }
    }
    override func playgroundFed(_ food: PlayObject, to eater: PlayObject) {
        cast.removeAll { $0 === food }
        if state.fed(food.word, to: eater.word) { goalMet(at: convert(eater.position, from: playground)) }
    }

    override func handleTap(at p: CGPoint) -> Bool {
        if !nextButton.isHidden, hypot(p.x - nextButton.position.x, p.y - nextButton.position.y) < StoryLayout.buttonRadius + 6 { turn(forward: true); return true }
        if !previous.isHidden, hypot(p.x - previous.position.x, p.y - previous.position.y) < StoryLayout.buttonRadius + 6 { turn(forward: false); return true }
        if L.caption.contains(p) { read(); return true }              // tap the words to hear them again
        return false
    }

    override func step(_ dt: TimeInterval) {
        let couldAdvance = state.canAdvance
        if state.wait(dt) {                                            // a gentle hint, once
            Phonics.shared.say(state.current.hint); lastRead = t
            if let o = hintObject {
                playground.react(o, .hop)
                if !CalmMotion.enabled {                               // phase 2: the needed object pulses twice
                    o.run(.repeat(.sequence([.scale(to: 1.15, duration: 0.25), .scale(to: 1, duration: 0.25)]), count: StoryBook.hintPulses))
                }
            }
        }
        if state.canAdvance != couldAdvance { refreshControls() }      // patience ran out: the arrow arrives anyway
    }

    private var hintObject: PlayObject? {
        switch state.current.goal {
        case .tap(let w), .bring(let w), .feed(let w, _): return cast.first { $0.word == w && $0.parent != nil }
        case .theEnd: return nil
        }
    }

    // MARK: VoiceOver

    override var accessibilitySummary: String {
        "\(state.story.title), page \(state.page + 1) of \(state.story.pages.count). \(state.current.text) \(state.pageDone ? "" : state.current.hint)"
    }
    override var accessibilityActionNames: [String] { ["Read the page again", "Do it for me", "Next page", "Previous page"] }
    override func performAccessibilityAction(_ name: String) {
        switch name {
        case "Read the page again": read()
        case "Do it for me": if state.completeForMe() { goalMet(at: CGPoint(x: L.stage.midX, y: L.stage.midY)) }
        case "Next page": turn(forward: true)
        default: turn(forward: false)
        }
    }
}

/// How many times each story has been finished. Saved on the device only.
enum StoryProgress {
    static func key(_ id: String) -> String { "livingStorybooks.finished." + id }
    static func finished(_ id: String, in d: UserDefaults = .standard) -> Int { d.integer(forKey: key(id)) }
    static func recordFinished(_ id: String, in d: UserDefaults = .standard) { d.set(finished(id, in: d) + 1, forKey: key(id)) }
}
