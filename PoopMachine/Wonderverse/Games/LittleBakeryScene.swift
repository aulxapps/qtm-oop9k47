import SpriteKit
import UIKit

private let ink = UIColor(red: 0.45, green: 0.33, blue: 0.70, alpha: 1)
private let gold = UIColor(red: 1, green: 0.78, blue: 0.30, alpha: 1)

/// FUN · `littleBakery` · Little Bakery. Rules and layout live in Logic/BakeryGame.swift.
/// Choose a recipe → ingredients into the bowl → stir → oven → decorate → serve to Panda.
final class LittleBakeryScene: PlaygroundScene {
    private var game = BakeryGame()
    private var L = BakeryLayout()
    private let bowl = SKSpriteNode(), treat = SKSpriteNode(), decorations = SKNode()
    private let track = SKSpriteNode(), fill = SKSpriteNode()
    private let cards = SKNode(), action = SKNode(), actionIcon = SKSpriteNode(), again = SKNode(), stars = SKNode()
    private let spoon = SKSpriteNode()
    private var customer: CharacterNode?
    private var bowlTarget: PlayTarget!
    private var things: [PlayObject] = []
    private var stirTouch: UITouch?
    private var lastLine: TimeInterval = -9
    private var lastSteam: TimeInterval = -9                  // phase 2: steam near the end of the bake

    override var ambience: AmbientLoop? { .garageTone }      // soft room tone (a kitchen hum)

    // MARK: Build

    override func setUp() {
        backdrop("bakery_bg", top: UIColor(red: 1, green: 0.96, blue: 0.90, alpha: 1), bottom: UIColor(red: 1, green: 0.86, blue: 0.74, alpha: 1))
        playground.speaksWords = false; playground.respawnFood = false
        L = BakeryLayout.compute(width: size.width, height: size.height,
                                 insets: .init(top: SafeArea.top, bottom: SafeArea.bottom, left: SafeArea.leading, right: SafeArea.trailing))
        bowl.position = CGPoint(x: L.bowl.midX, y: L.bowl.midY); bowl.zPosition = 2; addChild(bowl)
        treat.position = bowl.position; treat.zPosition = 3; addChild(treat)
        treat.addChild(decorations); decorations.zPosition = 1
        // progress bar above the bowl (stirring, baking)
        let bw = L.bowl.width * 0.7
        track.color = ink.withAlphaComponent(0.18); track.size = CGSize(width: bw, height: 10)
        fill.color = gold; fill.size = CGSize(width: bw, height: 10); fill.anchorPoint = CGPoint(x: 0, y: 0.5)
        track.position = CGPoint(x: L.bowl.midX, y: L.bowl.maxY + 6); fill.position = CGPoint(x: L.bowl.midX - bw / 2, y: L.bowl.maxY + 6)
        track.zPosition = 30; fill.zPosition = 31; addChild(track); addChild(fill)
        // everything dragged (ingredients, toppings) is dropped on the bowl
        bowlTarget = PlayTarget(rect: L.bowl.insetBy(dx: -14, dy: -14), capacity: 12) { $0.tags.contains("ingredient") || $0.tags.contains("topping") }
        playground.addTarget(bowlTarget)
        cards.zPosition = 20; addChild(cards)
        for (k, r) in BakeryGame.recipes.enumerated() {
            let card = SKNode(); card.position = L.spots[k]
            let s = L.itemSize
            let bg = SKShapeNode(rectOf: CGSize(width: s, height: s), cornerRadius: s * 0.22)
            bg.fillColor = .white; bg.strokeColor = ink.withAlphaComponent(0.25); bg.lineWidth = 3
            let pic = SKSpriteNode(texture: ArtLoader.texture(r.art) ?? FXTexture.cartoon(r.standIn, size: 220))
            pic.size = Self.fit(pic.texture!.size(), in: s * 0.72)
            card.addChild(bg); card.addChild(pic); cards.addChild(card)
        }
        // buttons
        func disc(_ node: SKNode, radius: CGFloat, at p: CGPoint) {
            let d = SKShapeNode(circleOfRadius: radius); d.fillColor = .white; d.strokeColor = ink; d.lineWidth = 5
            node.addChild(d); node.position = p; node.zPosition = 60; addChild(node)
        }
        disc(action, radius: BakeryLayout.buttonRadius, at: L.action)
        actionIcon.size = CGSize(width: 44, height: 44); actionIcon.color = ink; actionIcon.colorBlendFactor = 1; action.addChild(actionIcon)
        disc(again, radius: 36, at: L.again)
        let ai = SKSpriteNode(texture: FXTexture.symbol("square.grid.2x2.fill")); ai.size = CGSize(width: 32, height: 32); ai.color = ink; ai.colorBlendFactor = 1
        again.addChild(ai)
        stars.position = L.stars; stars.setScale(L.starsScale); stars.zPosition = 60; addChild(stars)
        spoon.texture = ArtLoader.texture("bakery_spoon") ?? FXTexture.symbol("fork.knife")
        spoon.size = CGSize(width: 70, height: 70); spoon.zPosition = 40; spoon.alpha = 0; addChild(spoon)
        if CharacterNode.available("panda") {
            let c = CharacterNode(character: "panda", height: L.customerHeight)
            c.position = CGPoint(x: L.shelf.midX, y: L.shelf.midY - L.customerHeight / 2); c.zPosition = 15; c.isHidden = true
            addChild(c); customer = c
        }
        enter()
    }

    override func afterSetUp() { say("What shall we bake?") }

    private static func fit(_ t: CGSize, in side: CGFloat) -> CGSize {
        let k = side / max(t.width, t.height, 1); return CGSize(width: t.width * k, height: t.height * k)
    }
    private func texture(_ art: String, standIn: String) -> SKTexture { ArtLoader.texture(art) ?? FXTexture.cartoon(standIn, size: 220) }
    private func say(_ line: String) { Phonics.shared.say(line); lastLine = t }

    // MARK: Stages

    /// Puts the screen in step with `game.stage` (called after every change of stage).
    private func enter() {
        clearThings()
        let stage = game.stage
        cards.isHidden = stage != .choose
        customer?.isHidden = stage != .serve
        track.isHidden = !(stage == .mix || stage == .bake); fill.isHidden = track.isHidden
        action.isHidden = !(stage == .bake || stage == .decorate)
        again.isHidden = stage == .choose
        actionIcon.texture = FXTexture.symbol(stage == .bake ? "flame.fill" : "hand.thumbsup.fill")
        action.removeAllActions(); action.setScale(1)
        if !action.isHidden && !CalmMotion.enabled {
            action.run(.repeatForever(.sequence([.scale(to: 1.08, duration: 0.6), .scale(to: 1, duration: 0.6)])))
        }
        let side = L.bowl.width
        switch stage {
        case .choose, .ingredients:
            setBowl("bakery_bowl", standIn: "🥣", side: side); treat.isHidden = true
        case .mix:
            setBowl("bakery_bowl_batter", standIn: "🥣", side: side); treat.isHidden = true
        case .bake:
            setBowl("bakery_oven", standIn: "♨️", side: side); treat.isHidden = true
        case .decorate, .serve:
            bowl.isHidden = true; treat.isHidden = false
            if let r = game.current { treat.texture = texture(r.art, standIn: r.standIn); treat.size = Self.fit(treat.texture!.size(), in: side * 0.82) }
        }
        if stage == .choose { treat.removeAllActions(); decorations.removeAllChildren(); treat.position = bowl.position; treat.setScale(1) }
        if stage == .ingredients { for (k, w) in game.remaining.enumerated() { spawn(w, tag: "ingredient", at: k) } }
        if stage == .decorate { for (k, w) in BakeryGame.toppings.enumerated() { spawn(w, tag: "topping", at: k) } }
        refreshStars()
    }

    private func setBowl(_ art: String, standIn: String, side: CGFloat) {
        bowl.isHidden = false
        bowl.texture = texture(art, standIn: standIn)
        bowl.size = Self.fit(bowl.texture!.size(), in: side * 0.9)
    }

    private func spawn(_ word: String, tag: String, at k: Int, delay: Double = 0.1) {
        let o = PlayObject(word: word, art: BakeryGame.standIns[word] ?? "🧁", behaviour: .toy, size: L.itemSize * 0.8, tags: [tag])
        if !ArtLoader.exists(PlayObject.slug(word)) {            // development stand-in: name it for the tester
            let label = SKLabelNode(fontNamed: "AvenirNext-Bold"); label.text = word; label.fontSize = 15; label.fontColor = ink
            label.position = CGPoint(x: 0, y: -L.itemSize * 0.5); label.zPosition = 1; o.addChild(label)
        }
        things.append(o)
        let p = L.spots[k % L.spots.count], stage = game.stage
        run(.wait(forDuration: delay + Double(k) * 0.1)) { [weak self] in
            guard let self, self.game.stage == stage, self.things.contains(where: { $0 === o }) else { return }
            self.playground.add(o, at: p); Sfx.pop()
        }
    }

    private func clearThings() {
        removeAllActions()
        playground?.cancelAllTouches()
        bowlTarget?.clear()
        for o in things where o.parent != nil { playground.remove(o) }
        things = []
        stopStirring()
    }

    private func refreshStars() {
        stars.removeAllChildren()
        let n = min(5, game.served)
        for k in 0..<5 {
            let s = SKSpriteNode(texture: FXTexture.symbol("star.fill")); s.size = CGSize(width: 26, height: 26)
            s.color = k < n ? gold : ink.withAlphaComponent(0.2); s.colorBlendFactor = 1
            s.position = CGPoint(x: CGFloat(k - 2) * 32, y: 0); stars.addChild(s)
        }
    }

    // MARK: Play

    override func playgroundTapped(_ o: PlayObject) {
        if t - lastLine > 1.5 { say(o.word) }
        playground.react(o, .hop)
    }

    override func playgroundDropped(_ o: PlayObject, into target: PlayTarget) {
        guard target === bowlTarget else { return }
        if o.tags.contains("ingredient"), game.add(o.word) {
            let from = convert(o.position, from: playground), word = o.word
            things.removeAll { $0 === o }; playground.remove(o)
            if !CalmMotion.enabled {                                     // phase 2: it glides into the bowl and sinks
                let g = SKSpriteNode(texture: texture(PlayObject.slug(word), standIn: BakeryGame.standIns[word] ?? "🥚"))
                g.size = Self.fit(g.texture!.size(), in: size.width * 0.08); g.position = from; g.zPosition = 30; addChild(g)
                g.run(.sequence([.group([.move(to: bowl.position, duration: BakeryGame.Polish.glide), .scale(to: 0.4, duration: BakeryGame.Polish.glide)]),
                                 .fadeOut(withDuration: 0.1), .removeFromParent()]))
            }
            Sfx.pop(); Burst.emit(.sparkles, at: bowl.position, in: self, count: 8)
            bowl.run(.sequence([.scale(to: 1.06, duration: 0.08), .scale(to: 1, duration: 0.14)]))
            if game.stage == .mix { enter(); say("All in! Now stir, stir, stir!") } else { say(o.word) }
        } else if o.tags.contains("topping") {
            let word = o.word, spot = BakeryGame.toppings.firstIndex(of: word) ?? 0
            let at = convert(o.position, from: playground)
            things.removeAll { $0 === o }; playground.remove(o)
            if game.addTopping() {
                let d = SKSpriteNode(texture: texture(PlayObject.slug(word), standIn: BakeryGame.standIns[word] ?? "🍓"))
                d.size = Self.fit(d.texture!.size(), in: L.itemSize * 0.42)
                // stays where it was dropped, kept on the treat
                let local = treat.convert(at, from: self), hw = treat.size.width * 0.36, hh = treat.size.height * 0.36
                d.position = CGPoint(x: min(max(local.x, -hw), hw), y: min(max(local.y, -hh), hh))
                decorations.addChild(d)
                Sfx.chime(78 + game.toppingCount); Burst.emit(.sparkles, at: at, in: self, count: 6)
            }
            if game.stage == .decorate { spawn(word, tag: "topping", at: spot, delay: 0.35) }     // there is always more
        }
    }

    override func handleTap(at p: CGPoint) -> Bool {
        if !again.isHidden, hypot(p.x - again.position.x, p.y - again.position.y) < 44 {
            Sfx.whoosh(); game.startAgain(); enter(); return true
        }
        if !action.isHidden, hypot(p.x - action.position.x, p.y - action.position.y) < BakeryLayout.buttonRadius + 6 { pressAction(); return true }
        switch game.stage {
        case .choose:
            if let i = L.spotIndex(at: p), game.choose(i) {
                Sfx.boing(); enter(); say(BakeryGame.recipes[i].title + "! Put everything in the bowl!")
            }
            return true
        case .serve:
            return true                                  // Panda is eating; nothing to grab
        default:
            return false
        }
    }

    private func pressAction() {
        if game.startOven() {
            Sfx.click(); say("Into the oven!")
            action.removeAllActions(); action.run(.scale(to: 0.85, duration: 0.15))
            if !CalmMotion.enabled { bowl.run(.repeatForever(.sequence([.scale(to: 1.03, duration: 0.5), .scale(to: 1, duration: 0.5)])), withKey: "bake") }
        } else if game.serve() {
            enter()
            Sfx.whoosh()
            let to = CGPoint(x: L.shelf.midX, y: L.shelf.midY - L.customerHeight * 0.35)
            // phase 2 wow: the finished treat first takes centre stage (~35% of the width), bounces and is admired for
            // two seconds with sparkles, then goes to Panda as before
            let stage = CGPoint.zero, k = size.width * BakeryGame.Polish.revealShare / max(1, treat.size.width)
            let show: SKAction = CalmMotion.enabled ? .wait(forDuration: BakeryGame.Polish.hold)
                : .sequence([.group([.move(to: stage, duration: 0.45), .scale(to: k, duration: 0.45)]),
                             .scale(to: k * 1.1, duration: BakeryGame.Polish.bounce / 2), .scale(to: k, duration: BakeryGame.Polish.bounce / 2),
                             .run { [weak self] in guard let self else { return }; Sfx.chime(86)
                                 WorldFX.play(.stars, in: self, band: CGRect(x: -self.size.width * 0.3, y: -self.size.height * 0.2, width: self.size.width * 0.6, height: self.size.height * 0.4), seconds: BakeryGame.Polish.hold) },
                             .wait(forDuration: BakeryGame.Polish.hold)])
            treat.run(.sequence([show, .group([.move(to: to, duration: CalmMotion.enabled ? 0.01 : 0.6), .scale(to: 0.45, duration: 0.6)]), .wait(forDuration: 0.5)])) { [weak self] in
                guard let self, self.game.stage == .serve else { return }
                self.customer?.poke(); Sfx.chime(88); self.say("Yum! Thank you!")
                Burst.emit(.hearts, at: to, in: self, count: 10)
                self.run(.wait(forDuration: 1.6)) { [weak self] in
                    guard let self, self.game.stage == .serve else { return }
                    self.game.finishServing(); self.enter()
                }
            }
        }
    }

    /// One soft steam puff drifting up from the oven (white, never dark).
    private func puffSteam() {
        let r = L.itemSize * 0.16
        let puff = SKShapeNode(circleOfRadius: r); puff.fillColor = UIColor(white: 1, alpha: 0.7); puff.strokeColor = .clear
        puff.position = CGPoint(x: bowl.position.x + .random(in: -r...r), y: bowl.position.y + bowl.size.height * 0.35); puff.zPosition = 25; addChild(puff)
        puff.run(.sequence([.group([.moveBy(x: .random(in: -10...10), y: r * 5, duration: 1.2), .scale(to: 1.8, duration: 1.2), .fadeOut(withDuration: 1.2)]), .removeFromParent()]))
    }

    // MARK: Stirring (a finger moving inside the bowl)

    override func touchesBegan(_ touches: Set<UITouch>, with event: UIEvent?) {
        if touches.contains(where: { L.bowl.insetBy(dx: -20, dy: -20).contains($0.location(in: self)) }) { notePlay() }   // stirring counts too
        if game.stage == .mix, stirTouch == nil, let touch = touches.first(where: { L.bowl.insetBy(dx: -20, dy: -20).contains($0.location(in: self)) }) {
            stirTouch = touch; spoon.position = touch.location(in: self); spoon.alpha = 1; Sfx.fx(.stir, minInterval: 1.5)
            SoundEngine.shared.startLoop(.scrub, volume: 0.6)
        }
        super.touchesBegan(touches.filter { $0 !== stirTouch }, with: event)
    }
    override func touchesMoved(_ touches: Set<UITouch>, with event: UIEvent?) {
        if let s = stirTouch, touches.contains(s) {
            let a = s.previousLocation(in: self), b = s.location(in: self)
            spoon.position = b
            if L.bowl.insetBy(dx: -30, dy: -30).contains(b), game.stir(by: hypot(b.x - a.x, b.y - a.y)) {
                stopStirring(); Sfx.chime(84); enter(); say("Lovely! Tap the oven!")
            }
        }
        super.touchesMoved(touches, with: event)
    }
    override func touchesEnded(_ touches: Set<UITouch>, with event: UIEvent?) {
        if let s = stirTouch, touches.contains(s) { stopStirring() }
        super.touchesEnded(touches, with: event)
    }
    /// Interrupted (call, notification, app switch): the spoon and its sound stop at once; the batter keeps its progress.
    override func touchesCancelled(_ touches: Set<UITouch>, with event: UIEvent?) {
        if let s = stirTouch, touches.contains(s) { stopStirring() }
        super.touchesCancelled(touches, with: event)
    }
    private func stopStirring() {
        stirTouch = nil; spoon.alpha = 0
        SoundEngine.shared.stopLoop(.scrub)
    }

    override func step(_ dt: TimeInterval) {
        switch game.stage {
        case .mix: fill.xScale = max(0.001, game.stirred)
        case .bake:
            fill.xScale = max(0.001, CGFloat(game.bake))
            if game.ovenOn, BakeryGame.Polish.steams(bake: game.bake), t - lastSteam > BakeryGame.Polish.steamEvery, !CalmMotion.enabled {
                lastSteam = t; puffSteam()                               // phase 2: gentle steam as the bake finishes
            }
            if game.tick(dt) {
                bowl.removeAction(forKey: "bake"); bowl.setScale(1)
                Sfx.chime(91); enter(); say("Ding! Time to decorate!")
            }
        default: break
        }
    }

    // MARK: VoiceOver

    override var accessibilitySummary: String {
        switch game.stage {
        case .choose: return "Little Bakery. Choose a recipe: " + BakeryGame.recipes.map(\.title).joined(separator: ", ") + "."
        case .ingredients: return "\(game.current?.title ?? ""). Still to add: \(game.remaining.joined(separator: ", "))."
        case .mix: return "Stir the bowl. \(Int(game.stirred * 100)) percent mixed."
        case .bake: return game.ovenOn ? "Baking. \(Int(game.bake * 100)) percent done." : "Ready for the oven."
        case .decorate: return "Decorate, then serve. \(game.toppingCount) toppings on."
        case .serve: return "Serving to Panda."
        }
    }
    override var accessibilityActionNames: [String] { ["Do the next step", "Choose another recipe"] }
    override func performAccessibilityAction(_ name: String) {
        guard name == "Do the next step" else { game.startAgain(); enter(); return }
        switch game.stage {
        case .choose: if game.choose(0) { enter(); say(BakeryGame.recipes[0].title) }
        case .ingredients:
            if let w = game.remaining.first, game.add(w) { say(w); enter() }
        case .mix:
            for _ in 0..<20 where game.stage == .mix { game.stir(by: 120) }     // one action finishes the stirring
            enter(); say("Tap the oven!")
        case .bake: if !game.ovenOn { pressAction() }
        case .decorate: if game.toppingCount == 0 { _ = game.addTopping(); say("A topping!") } else { pressAction() }
        case .serve: break
        }
    }
}
