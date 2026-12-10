import SpriteKit
import UIKit

private let ink = UIColor(red: 0.45, green: 0.33, blue: 0.70, alpha: 1)
private let gold = UIColor(red: 1, green: 0.78, blue: 0.30, alpha: 1)
private let mint = UIColor(red: 0.35, green: 0.78, blue: 0.62, alpha: 1)

/// LEARN · `littleSupermarket` · Little Supermarket. Rules and layout live in Logic/SupermarketGame.swift.
/// Choose a picture list → find the four things on the shelf → basket → till → Panda scans them.
final class LittleSupermarketScene: PlaygroundScene {
    private var game = SupermarketGame()
    private var L = SupermarketLayout()
    private let cards = SKNode(), strip = SKNode(), basket = SKNode(), inBasket = SKNode()
    private let action = SKNode(), listsButton = SKNode(), stars = SKNode()
    private var cashier: CharacterNode?
    private var basketTarget: PlayTarget!
    private var things: [PlayObject] = []
    private var lastLine: TimeInterval = -9

    override var ambience: AmbientLoop? { .garageTone }      // soft shop hum

    private static func fit(_ t: CGSize, in side: CGFloat) -> CGSize { let k = side / max(t.width, t.height, 1); return CGSize(width: t.width * k, height: t.height * k) }
    private func picture(_ word: String, side: CGFloat) -> SKSpriteNode {
        let n = SKSpriteNode(texture: PlayObject.texture(word: word, art: SupermarketGame.standIns[word] ?? "🛒"))
        n.size = Self.fit(n.texture!.size(), in: side); return n
    }
    private func say(_ line: String) { Phonics.shared.say(line); lastLine = t }

    // MARK: Build

    override func setUp() {
        backdrop("market_bg", top: UIColor(red: 1, green: 0.97, blue: 0.92, alpha: 1), bottom: UIColor(red: 0.86, green: 0.95, blue: 0.90, alpha: 1))
        playground.speaksWords = false; playground.respawnFood = false
        L = SupermarketLayout.compute(width: size.width, height: size.height,
                                      insets: .init(top: SafeArea.top, bottom: SafeArea.bottom, left: SafeArea.leading, right: SafeArea.trailing))
        // list cards: each shows its four pictures (no extra art needed)
        cards.zPosition = 20; addChild(cards)
        for (k, list) in SupermarketGame.lists.enumerated() {
            let card = SKNode(); card.position = L.cards[k]
            let s = L.cardSize
            let bg = SKShapeNode(rectOf: CGSize(width: s, height: s), cornerRadius: s * 0.18)
            bg.fillColor = .white; bg.strokeColor = ink.withAlphaComponent(0.25); bg.lineWidth = 3; card.addChild(bg)
            for (j, w) in list.items.enumerated() {
                let pic = picture(w, side: s * 0.36)
                pic.position = CGPoint(x: (CGFloat(j % 2) - 0.5) * s * 0.44, y: (0.5 - CGFloat(j / 2)) * s * 0.44); card.addChild(pic)
            }
            cards.addChild(card)
        }
        strip.zPosition = 50; addChild(strip)
        // basket: drop zone, with what has been collected shown inside it
        basket.position = CGPoint(x: L.basket.midX, y: L.basket.midY); basket.zPosition = 2
        if let art = ArtLoader.texture("market_basket") { let b = SKSpriteNode(texture: art); b.size = L.basket.size; basket.addChild(b) }
        else {
            let b = SKShapeNode(rectOf: L.basket.size, cornerRadius: L.basket.height * 0.28)
            b.fillColor = UIColor(red: 0.79, green: 0.58, blue: 0.41, alpha: 1); b.strokeColor = .white; b.lineWidth = 5; basket.addChild(b)
        }
        inBasket.zPosition = 1; basket.addChild(inBasket); addChild(basket)
        basketTarget = PlayTarget(rect: L.basket.insetBy(dx: -16, dy: -16), capacity: 8) { $0.tags.contains("grocery") }
        playground.addTarget(basketTarget)
        func disc(_ node: SKNode, radius: CGFloat, at p: CGPoint, symbol: String, art: String? = nil) {
            let d = SKShapeNode(circleOfRadius: radius); d.fillColor = .white; d.strokeColor = ink; d.lineWidth = 5; node.addChild(d)
            let tex = art.flatMap { ArtLoader.texture($0) }
            let ic = SKSpriteNode(texture: tex ?? FXTexture.symbol(symbol)); ic.size = CGSize(width: radius, height: radius)
            if tex == nil { ic.color = ink; ic.colorBlendFactor = 1 } else { ic.size = Self.fit(tex!.size(), in: radius * 1.5) }
            node.addChild(ic); node.position = p; node.zPosition = 60; addChild(node)
        }
        disc(action, radius: SupermarketLayout.actionRadius, at: L.action, symbol: "cart.fill", art: "market_till")
        disc(listsButton, radius: 36, at: L.listsButton, symbol: "square.grid.2x2.fill")
        stars.zPosition = 61; listsButton.addChild(stars)
        if CharacterNode.available("panda") {
            let h = min(L.shelf.height * 0.8, 200)
            let c = CharacterNode(character: "panda", height: h)
            c.position = CGPoint(x: L.shelf.midX, y: L.shelf.midY - h / 2); c.zPosition = 15; c.isHidden = true
            addChild(c); cashier = c
        }
        enter()
    }

    override func afterSetUp() { say("Let's go shopping! Pick a list.") }

    // MARK: Stages

    private func enter() {
        removeAllActions()
        playground?.cancelAllTouches()
        basketTarget?.clear()
        for o in things where o.parent != nil { playground.remove(o) }
        things = []
        let stage = game.stage
        cards.isHidden = stage != .choose
        strip.isHidden = stage == .choose
        listsButton.isHidden = stage == .choose
        cashier?.isHidden = stage != .scanning
        action.isHidden = stage != .till
        action.removeAllActions(); action.setScale(1)
        if stage == .till && !CalmMotion.enabled { action.run(.repeatForever(.sequence([.scale(to: 1.1, duration: 0.5), .scale(to: 1, duration: 0.5)]))) }
        if stage == .choose { inBasket.removeAllChildren() }
        if stage == .shop { for (k, w) in game.shelf.enumerated() where !game.basket.contains(w) { stock(w, at: k) } }
        refreshStrip()
    }

    /// The picture list: each wanted thing, ticked once it is in the basket.
    private func refreshStrip() {
        strip.removeAllChildren()
        guard let list = game.current else { return }
        let panel = SKShapeNode(rect: L.strip, cornerRadius: 18)
        panel.fillColor = UIColor(white: 1, alpha: 0.9); panel.strokeColor = ink.withAlphaComponent(0.2); panel.lineWidth = 2; strip.addChild(panel)
        for (k, w) in list.items.enumerated() {
            let p = L.stripSlot(k, of: list.items.count), got = game.basket.contains(w)
            let pic = picture(w, side: L.slot * 0.84); pic.position = p; pic.alpha = got ? 0.45 : 1; pic.zPosition = 1; strip.addChild(pic)
            if got {
                let tick = SKSpriteNode(texture: FXTexture.symbol("checkmark.circle.fill")); tick.size = CGSize(width: L.slot * 0.5, height: L.slot * 0.5)
                tick.color = mint; tick.colorBlendFactor = 1; tick.position = CGPoint(x: p.x + L.slot * 0.26, y: p.y - L.slot * 0.22); tick.zPosition = 2; strip.addChild(tick)
            }
        }
    }

    private func stock(_ word: String, at k: Int, delay: Double = 0.1) {
        // ordinary things with gravity off: they stay on the shelf, and wherever a finger leaves them
        let o = PlayObject(word: word, art: SupermarketGame.standIns[word] ?? "🛒", behaviour: .toy, size: L.itemSize * 0.84, tags: ["grocery"])
        o.physicsBody?.affectedByGravity = false; o.physicsBody?.allowsRotation = false; o.physicsBody?.linearDamping = 5
        if !ArtLoader.exists(PlayObject.slug(word)) {            // development stand-in: name it for the tester
            let label = SKLabelNode(fontNamed: "AvenirNext-Bold"); label.text = word; label.fontSize = 15; label.fontColor = ink
            label.position = CGPoint(x: 0, y: -L.itemSize * 0.52); label.zPosition = 1; o.addChild(label)
        }
        things.append(o)
        let p = L.spots[k % L.spots.count], listNow = game.list
        run(.wait(forDuration: delay + Double(k) * 0.08)) { [weak self] in
            guard let self, self.game.stage == .shop, self.game.list == listNow, self.things.contains(where: { $0 === o }) else { return }
            self.playground.add(o, at: p); Sfx.pop()
        }
    }

    // MARK: Play

    override func playgroundTapped(_ o: PlayObject) {
        if t - lastLine > 1.2 { say(o.word) }
        playground.react(o, .hop)
    }

    override func playgroundDropped(_ o: PlayObject, into target: PlayTarget) {
        guard target === basketTarget else { return }
        let word = o.word, spot = game.shelf.firstIndex(of: word) ?? 0
        things.removeAll { $0 === o }; playground.remove(o)
        switch game.drop(word) {
        case .added:
            let n = game.basket.count
            let pic = picture(word, side: L.basket.height * 0.5)
            pic.position = CGPoint(x: (CGFloat(n) - 2.5) * L.basket.width * 0.2, y: L.basket.height * 0.12); inBasket.addChild(pic)
            Sfx.chime(74 + n * 3); Burst.emit(.sparkles, at: basket.position, in: self, count: 8)
            basket.phase5React(gameID)                        // phase 5: the basket gives a happy little bounce
            refreshStrip()
            if game.stage == .till { enter(); say("\(word)! That's everything. Tap the till!") } else { say(word) }
        case .notOnList:
            Sfx.boing()                                       // calm: it just goes back on the shelf
            if t - lastLine > 2.5 { say("\(word) is not on our list today.") }
            stock(word, at: spot, delay: 0.3)
        case .alreadyIn, .ignored:
            break
        }
    }

    private func replayPrompt() {
        guard t - lastLine >= 0.8 else { return }
        let line: String
        switch game.stage {
        case .choose: line = "Let's go shopping! Pick a list."
        case .shop: line = "We still need " + game.stillNeeded.joined(separator: ", ") + "."
        case .till: line = "That's everything. Tap the till!"
        case .scanning: return
        }
        if LearningNarration.enabled { LearningNarrator.shared.say(line); lastLine = t } else { say(line) }
    }

    override func handleTap(at p: CGPoint) -> Bool {
        if !listsButton.isHidden, hypot(p.x - listsButton.position.x, p.y - listsButton.position.y) < 44 { Sfx.whoosh(); game.startAgain(); enter(); return true }
        if !action.isHidden, hypot(p.x - action.position.x, p.y - action.position.y) < SupermarketLayout.actionRadius + 6 { startTill(); return true }
        if !strip.isHidden, L.strip.contains(p), game.stage != .scanning { replayPrompt(); return true }
        switch game.stage {
        case .choose:
            if let i = L.cardIndex(at: p), game.choose(i) {
                Sfx.boing(); enter()
                say("We need " + SupermarketGame.lists[i].items.joined(separator: ", ") + ".")
            }
            return true
        case .scanning: return true
        default: return false
        }
    }

    private func startTill() {
        guard game.startTill() else { return }
        enter(); Sfx.click(); scanOne()
    }
    /// One thing over the scanner at a time: beep, it leaves the basket, then the next.
    private func scanOne() {
        guard game.stage == .scanning else { return }
        if game.scanNext() != nil {
            Sfx.chime(86)
            inBasket.children.first?.run(.sequence([.group([.moveBy(x: 0, y: 40, duration: 0.25), .fadeOut(withDuration: 0.25)]), .removeFromParent()]))
            run(.wait(forDuration: 0.55)) { [weak self] in self?.scanOne() }
        } else {
            cashier?.poke(); Sfx.chime(91); say("Thank you! See you next time!")
            Burst.emit(.hearts, at: CGPoint(x: L.shelf.midX, y: L.shelf.midY), in: self, count: 10)
            run(.wait(forDuration: 1.8)) { [weak self] in
                guard let self, self.game.allScanned else { return }
                self.game.finish(); self.enter(); self.refreshStars()
            }
        }
    }

    private func refreshStars() {
        stars.removeAllChildren()
        guard game.trips > 0 else { return }
        let s = SKSpriteNode(texture: FXTexture.symbol("star.fill")); s.size = CGSize(width: 22, height: 22); s.color = gold; s.colorBlendFactor = 1
        s.position = CGPoint(x: 24, y: 24); stars.addChild(s)
    }

    // MARK: VoiceOver

    override var accessibilitySummary: String {
        switch game.stage {
        case .choose: return "Little Supermarket. Choose a shopping list: " + SupermarketGame.lists.map(\.title).joined(separator: ", ") + "."
        case .shop: return "\(game.current?.title ?? "") list. Still to find: \(game.stillNeeded.joined(separator: ", "))."
        case .till: return "Everything is in the basket. Ready for the till."
        case .scanning: return "Panda is scanning the shopping."
        }
    }
    override var accessibilityActionNames: [String] {
        game.stage == .scanning ? ["Do the next step", "Choose another list"] : ["Hear it again", "Do the next step", "Choose another list"]
    }
    override func performAccessibilityAction(_ name: String) {
        if name == "Hear it again" { replayPrompt(); return }
        if name == "Choose another list" { game.startAgain(); enter(); return }
        guard name == "Do the next step" else { return }
        switch game.stage {
        case .choose: if game.choose(0) { enter(); say("We need " + SupermarketGame.lists[0].items.joined(separator: ", ") + ".") }
        case .shop:
            if let w = game.stillNeeded.first, game.drop(w) == .added {
                let pic = picture(w, side: L.basket.height * 0.5)
                pic.position = CGPoint(x: (CGFloat(game.basket.count) - 2.5) * L.basket.width * 0.2, y: L.basket.height * 0.12); inBasket.addChild(pic)
                say(w); enter()
            }
        case .till: startTill()
        case .scanning: break
        }
    }
}
