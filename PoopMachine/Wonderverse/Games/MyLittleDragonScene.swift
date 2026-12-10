import SpriteKit
import UIKit

private let ink = UIColor(red: 0.45, green: 0.33, blue: 0.70, alpha: 1)
private let gold = UIColor(red: 1, green: 0.78, blue: 0.30, alpha: 1)
private let rose = UIColor(red: 1, green: 0.62, blue: 0.72, alpha: 1)

/// FUN · `myLittleDragon` · My Little Dragon. Rules, pacing and layout live in Logic/DragonCare.swift.
/// The dragon shows a wish → tap that care button → feed (three foods), play (three games with the ball), tidy (three
/// toys into the box) or rest (a short nap) → a heart → next wish. After the nap a new day begins.
final class MyLittleDragonScene: PlaygroundScene {
    private var care = DragonCare()
    private var L = DragonLayout()
    private var dragon: CharacterNode?
    private var standIn: SKSpriteNode?
    private var shownWish: DragonCare.Care?                      // phase 2: a new wish pops into the bubble once
    private let bubble = SKNode(), hearts = SKNode(), boxNode = SKNode()
    private let dusk = SKShapeNode()
    private var buttonNodes: [SKNode] = []
    private var mouthTarget: PlayTarget!
    private var boxTarget: PlayTarget!
    private var items: [(object: PlayObject, home: CGPoint)] = []
    private var lastLine: TimeInterval = -9
    private static let daysKey = "myLittleDragon.days"

    override var ambience: AmbientLoop? { .birdsong }

    private static func fit(_ t: CGSize, in side: CGFloat) -> CGSize { let k = side / max(t.width, t.height, 1); return CGSize(width: t.width * k, height: t.height * k) }
    private func picture(_ word: String, side: CGFloat) -> SKSpriteNode {
        let n = SKSpriteNode(texture: PlayObject.texture(word: word, art: DragonCare.standIns[word] ?? "🎁"))
        n.size = Self.fit(n.texture!.size(), in: side); return n
    }
    /// The picture that stands for a care, on its button and in the wish bubble (no words anywhere).
    private func icon(_ c: DragonCare.Care, side: CGFloat) -> SKSpriteNode {
        switch c {
        case .feed: return picture("apple", side: side)
        case .play: return picture("ball", side: side)
        case .tidy:
            let tex = ArtLoader.texture("dragon_box") ?? FXTexture.cartoon("📦")
            let n = SKSpriteNode(texture: tex); n.size = Self.fit(tex.size(), in: side); return n
        case .rest:
            if let tex = ArtLoader.texture("dragon_moon") { let n = SKSpriteNode(texture: tex); n.size = Self.fit(tex.size(), in: side); return n }
            let n = SKSpriteNode(texture: FXTexture.symbol("moon.zzz.fill")); n.size = CGSize(width: side * 0.8, height: side * 0.8)
            n.color = ink; n.colorBlendFactor = 1; return n
        }
    }
    private func say(_ line: String) { Phonics.shared.say(line); lastLine = t }
    private var wishLine: String {
        switch care.wish {
        case .feed: return "Dragon is hungry."
        case .play: return "Dragon wants to play."
        case .tidy: return "Time to tidy up."
        case .rest: return "Dragon is sleepy."
        }
    }
    private var mouthPoint: CGPoint { CGPoint(x: L.dragonFeet.x, y: L.dragonFeet.y + L.dragonHeight * 0.62) }

    // MARK: Build

    override func setUp() {
        backdrop("dragon_bg", top: UIColor(red: 0.93, green: 0.90, blue: 1, alpha: 1), bottom: UIColor(red: 0.88, green: 0.97, blue: 0.92, alpha: 1))
        playground.speaksWords = false; playground.respawnFood = false
        physicsWorld.gravity = .zero                                  // food and toys wait where they are put
        L = DragonLayout.compute(width: size.width, height: size.height,
                                 insets: .init(top: SafeArea.top, bottom: SafeArea.bottom, left: SafeArea.leading, right: SafeArea.trailing))
        if CharacterNode.available("dragon") {
            let d = CharacterNode(character: "dragon", height: L.dragonHeight)
            d.position = L.dragonFeet; d.zPosition = 4; addChild(d); dragon = d
        } else {                                                      // development stand-in until the dragon is painted
            let s = SKSpriteNode(texture: FXTexture.cartoon("🐉", size: 320)); s.anchorPoint = CGPoint(x: 0.5, y: 0)
            s.size = CGSize(width: L.dragonHeight, height: L.dragonHeight); s.position = L.dragonFeet; s.zPosition = 4; addChild(s); standIn = s
        }
        // toy box (always in the room; toys go in during tidy)
        boxNode.position = CGPoint(x: L.box.midX, y: L.box.midY); boxNode.zPosition = 3
        if let art = ArtLoader.texture("dragon_box") { let b = SKSpriteNode(texture: art); b.size = Self.fit(art.size(), in: L.box.width); boxNode.addChild(b) }
        else {
            let b = SKShapeNode(rectOf: L.box.size, cornerRadius: L.box.height * 0.2)
            b.fillColor = UIColor(red: 0.62, green: 0.84, blue: 0.86, alpha: 1); b.strokeColor = .white; b.lineWidth = 5; boxNode.addChild(b)
        }
        addChild(boxNode)
        mouthTarget = PlayTarget(rect: L.mouth, capacity: 4) { $0.tags.contains("food") || $0.tags.contains("ball") }
        boxTarget = PlayTarget(rect: L.box.insetBy(dx: -18, dy: -18), capacity: 4) { $0.tags.contains("toy") }
        playground.addTarget(mouthTarget); playground.addTarget(boxTarget)
        bubble.position = L.bubble; bubble.zPosition = 6; addChild(bubble)
        // evening light for the nap: soft lavender, never dark
        dusk.path = CGPath(rect: CGRect(x: -size.width, y: -size.height, width: size.width * 2, height: size.height * 2), transform: nil)
        dusk.fillColor = UIColor(red: 0.58, green: 0.52, blue: 0.86, alpha: 0.42); dusk.strokeColor = .clear
        dusk.zPosition = 30; dusk.alpha = 0; addChild(dusk)
        buttonNodes = []
        for (k, c) in DragonCare.Care.allCases.enumerated() {
            let node = SKNode(), r = L.buttonRadius
            let disc = SKShapeNode(circleOfRadius: r); disc.fillColor = .white; disc.strokeColor = ink; disc.lineWidth = 5; disc.name = "disc"; node.addChild(disc)
            node.addChild(icon(c, side: r * 1.25))
            node.position = L.buttons[k]; node.zPosition = 60; addChild(node); buttonNodes.append(node)
        }
        hearts.position = L.hearts; hearts.setScale(L.heartsScale); hearts.zPosition = 60; addChild(hearts)
        refresh()
    }

    override func afterSetUp() { say("Hello, little Dragon! " + wishLine) }

    // MARK: Screen

    /// Brings buttons, wish bubble and hearts in line with the rules' state.
    private func refresh() {
        let idle = care.mode == .idle
        for (k, c) in DragonCare.Care.allCases.enumerated() {
            let node = buttonNodes[k], wished = idle && c == care.wish
            node.removeAllActions(); node.setScale(1); node.alpha = idle ? 1 : 0.45
            if let disc = node.childNode(withName: "disc") as? SKShapeNode { disc.strokeColor = wished ? gold : ink; disc.lineWidth = wished ? 8 : 5 }
            if wished && !CalmMotion.enabled { node.run(.repeatForever(.sequence([.scale(to: 1.08, duration: 0.55), .scale(to: 1, duration: 0.55)]))) }
        }
        bubble.removeAllChildren(); bubble.removeAllActions(); bubble.setScale(1)
        if idle {
            let s = L.bubbleSize
            let cloud = SKShapeNode(circleOfRadius: s / 2); cloud.fillColor = .white; cloud.strokeColor = ink.withAlphaComponent(0.3); cloud.lineWidth = 3
            bubble.addChild(cloud); bubble.addChild(icon(care.wish, side: s * 0.62))
            if shownWish != care.wish {                               // phase 2: the new wish pops in once (0.6 s)
                shownWish = care.wish
                if !CalmMotion.enabled { bubble.setScale(0.5); bubble.run(.sequence([.scale(to: 1.12, duration: 0.35), .scale(to: 1, duration: 0.25)])) }
            }
        } else { shownWish = nil }
        hearts.removeAllChildren()
        for k in 0..<3 {
            let h = SKSpriteNode(texture: FXTexture.symbol("heart.fill")); h.size = CGSize(width: 24, height: 24)
            h.color = k < care.step ? rose : UIColor(white: 1, alpha: 0.75); h.colorBlendFactor = 1
            h.position = CGPoint(x: (CGFloat(k) - 1) * 32, y: 0); hearts.addChild(h)
        }
        if UserDefaults.standard.integer(forKey: Self.daysKey) > 0 {
            let s = SKSpriteNode(texture: FXTexture.symbol("star.fill")); s.size = CGSize(width: 20, height: 20); s.color = gold; s.colorBlendFactor = 1
            s.position = CGPoint(x: 0, y: -24); hearts.addChild(s)
        }
    }

    private func clearItems() {
        playground?.cancelAllTouches(); mouthTarget?.clear(); boxTarget?.clear()
        for i in items where i.object.parent != nil { playground.remove(i.object) }
        items = []
    }
    private func put(_ word: String, at home: CGPoint, tag: String) {
        // an ordinary thing that does not fall or spin; let go anywhere else, it glides back to its place
        let o = PlayObject(word: word, art: DragonCare.standIns[word] ?? "🎁", behaviour: .toy, size: L.itemSize * 0.9, tags: [tag])
        o.physicsBody?.affectedByGravity = false; o.physicsBody?.allowsRotation = false; o.physicsBody?.linearDamping = 5
        o.physicsBody?.collisionBitMask = 0
        items.append((o, home)); playground.add(o, at: home)
    }
    private func take(_ o: PlayObject) { items.removeAll { $0.object === o }; playground.remove(o) }
    /// A thing leaves the floor: its picture travels to the dragon's mouth or into the box and is gone.
    private func send(_ word: String, from: CGPoint, to: CGPoint) {
        let pic = picture(word, side: L.itemSize * 0.9); pic.position = from; pic.zPosition = 20; addChild(pic)
        let go: SKAction = CalmMotion.enabled ? .fadeOut(withDuration: 0.2)
            : .group([.move(to: to, duration: 0.25), .scale(to: 0.3, duration: 0.25), .sequence([.wait(forDuration: 0.15), .fadeOut(withDuration: 0.1)])])
        pic.run(.sequence([go, .removeFromParent()]))
    }

    // MARK: Dragon

    private func dragonReact(_ pose: CharacterNode.Pose) {
        dragon?.react(pose)
        guard let s = standIn, !CalmMotion.enabled else { return }
        s.removeAction(forKey: "hop"); s.position = L.dragonFeet
        let h = L.dragonHeight * 0.07
        s.run(.sequence([.moveBy(x: 0, y: h, duration: 0.12), .moveBy(x: 0, y: -h, duration: 0.14)]), withKey: "hop")
    }
    /// Phase 2 (ChatGPT flagship review): the body moves the way the care feels, about 0.8 s: munching for food, a
    /// happy jump for play, a nod for tidying. Reduce Motion keeps the pose change only.
    private var body: SKNode? { dragon ?? standIn }
    private func careMotion(_ c: DragonCare.Care) {
        guard let b = body, !CalmMotion.enabled else { return }
        let h = L.dragonHeight
        let move: SKAction
        switch DragonCare.motion(c) {
        case .munch: move = .sequence([.scaleY(to: 0.93, duration: 0.12), .scaleY(to: 1, duration: 0.14), .scaleY(to: 0.95, duration: 0.12), .scaleY(to: 1, duration: 0.14)])
        case .jump: move = .sequence([.group([.moveBy(x: 0, y: h * 0.14, duration: 0.25), .rotate(byAngle: 0.12, duration: 0.25)]),
                                      .group([.moveBy(x: 0, y: -h * 0.14, duration: 0.25), .rotate(toAngle: 0, duration: 0.25)])])
        case .nod: move = .sequence([.rotate(toAngle: 0.08, duration: 0.2), .rotate(toAngle: -0.08, duration: 0.25), .rotate(toAngle: 0, duration: 0.2)])
        case .none: return
        }
        b.run(move, withKey: "care")
    }
    /// Slow breathing for the whole nap (2% bigger and back), stopped when the dragon wakes.
    private func breathe(_ on: Bool) {
        guard let b = body else { return }
        b.removeAction(forKey: "breathe"); b.setScale(1)
        if on && !CalmMotion.enabled {
            b.run(.repeatForever(.sequence([.scale(to: DragonCare.breath, duration: 1.1), .scale(to: 1, duration: 1.1)])), withKey: "breathe")
        }
    }
    /// The wow beat: the day's last care before the nap - an affectionate double bounce and three hearts that float up
    /// from the dragon and fade over two seconds.
    private func dayWow() {
        let base = mouthPoint
        for k in 0..<3 {
            let h = PlayArt.sprite("obj_heart", standIn: "💛", side: L.dragonHeight * 0.16); h.zPosition = 30
            h.position = CGPoint(x: base.x + CGFloat(k - 1) * L.dragonHeight * 0.18, y: base.y); addChild(h)
            if CalmMotion.enabled { h.run(.sequence([.fadeAlpha(to: 1, duration: DragonCare.wowHold), .fadeOut(withDuration: 0.3), .removeFromParent()])); continue }   // shown, then gone (no wait: the nap alone is timed by the rules)
            h.alpha = 0; h.setScale(0.4)
            h.run(.sequence([.wait(forDuration: Double(k) * 0.2), .group([.fadeIn(withDuration: 0.2), .scale(to: 1, duration: 0.3),
                             .moveBy(x: 0, y: L.dragonHeight * 0.45, duration: DragonCare.wowHold)]), .fadeOut(withDuration: 0.3), .removeFromParent()]))
        }
        guard let b = body, !CalmMotion.enabled else { return }
        let hop = SKAction.sequence([.moveBy(x: 0, y: L.dragonHeight * 0.08, duration: 0.15), .moveBy(x: 0, y: -L.dragonHeight * 0.08, duration: 0.15)])
        b.run(.sequence([hop, hop]), withKey: "care")
    }

    private func dragonSleep(_ asleep: Bool) {
        if asleep { dragon?.removeAction(forKey: "settle"); dragon?.set(.sleepy) } else { dragon?.react(.wave) }
        standIn?.removeAction(forKey: "hop"); standIn?.position = L.dragonFeet
        standIn?.yScale = asleep ? 0.82 : 1
        dusk.removeAllActions(); dusk.run(.fadeAlpha(to: asleep ? 1 : 0, duration: CalmMotion.enabled ? 0 : 0.6))
        breathe(asleep)
    }

    // MARK: Play

    private func begin(_ c: DragonCare.Care) {
        clearItems(); Sfx.click()
        switch c {
        case .feed:
            for (k, w) in DragonCare.foods.enumerated() { put(w, at: L.spots[k], tag: "food") }
            say("Yum! Give Dragon the food.")
        case .play:
            put("ball", at: L.spots[1], tag: "ball")
            say("Play ball with Dragon!")
        case .tidy:
            for (k, w) in DragonCare.toys.enumerated() { put(w, at: L.spots[k], tag: "toy") }
            say("Put the toys in the box.")
        case .rest:
            dragonSleep(true); say("Night night, Dragon.")
        }
        refresh()
    }

    /// A care is complete: a heart, a happy dragon, and the next wish.
    private func finished(_ praise: String) {
        let done = DragonCare.order(day: care.day)[max(0, care.step - 1)]   // the care that was just completed
        clearItems(); refresh()
        careMotion(done)
        if DragonCare.isDayWow(step: care.step) { dayWow() }
        Sfx.chime(84 + care.step * 2); Burst.emit(.hearts, at: mouthPoint, in: self, count: 10)
        dragonReact(.laugh)
        say(praise + " " + wishLine)
    }

    /// Something was tapped, or carried to the dragon or the box: the same rule either way.
    private func give(_ o: PlayObject) {
        let word = o.word, from = o.position
        switch care.mode {
        case .feeding:
            let r = care.feed(word, at: t); guard r != .ignored else { return }
            take(o); send(word, from: from, to: mouthPoint)
            Sfx.pop(); dragonReact(.surprised)                      // open mouth: munch
            if r == .finished { finished("All full!") } else { say("\(word)! Yum!") }
        case .playing:
            let r = care.play(at: t); guard r != .ignored else { return }
            Sfx.boing(); playground.react(o, .hop); dragonReact(.laugh)
            Burst.emit(.sparkles, at: mouthPoint, in: self, count: 8)       // a friendly puff of sparkles
            if r == .finished { finished("That was fun!") } else if t - lastLine > 1 { say("Wheee!") }
        case .tidying:
            let r = care.tidy(word); guard r != .ignored else { return }
            take(o); send(word, from: from, to: CGPoint(x: L.box.midX, y: L.box.midY))
            Sfx.pop()
            if r == .finished { finished("All tidy!") } else { say(word) }
        case .idle, .resting:
            break
        }
    }

    override func playgroundTapped(_ o: PlayObject) { give(o) }

    override func playgroundDropped(_ o: PlayObject, into target: PlayTarget) {
        target.clear()
        if target === mouthTarget, care.mode == .feeding || care.mode == .playing { give(o) }
        if target === boxTarget, care.mode == .tidying { give(o) }
    }

    override func handleTap(at p: CGPoint) -> Bool {
        if let k = L.button(at: p) {
            let c = DragonCare.Care.allCases[k]
            switch care.start(c, at: t) {
            case .started: begin(c)
            case .notNow:                                               // gentle: the dragon shows its wish again
                Sfx.squeak(); dragonReact(.shy)
                if !CalmMotion.enabled { bubble.run(.sequence([.scale(to: 1.25, duration: 0.15), .scale(to: 1, duration: 0.2)])) }
                if t - lastLine > 1.5 { say(wishLine) }
            case .busy:
                break
            }
            return true
        }
        // the dragon itself: a pat is always welcome; asleep, it stays asleep
        if L.mouth.contains(p), !items.contains(where: { hypot($0.object.position.x - p.x, $0.object.position.y - p.y) < L.itemSize * 0.6 }) {
            if care.mode == .resting { if t - lastLine > 2 { say("Shh. Dragon is sleeping.") } }
            else { Sfx.giggle(); dragonReact(.laugh); Burst.emit(.hearts, at: mouthPoint, in: self, count: 5) }
            return true
        }
        return false
    }

    override func step(_ dt: TimeInterval) {
        dragon?.update(dt)
        if care.mode != .resting { dragon?.noteAttention() }          // it only sleeps when it is put to bed
        for i in items where i.object.holder == nil && i.object.parent != nil {
            let d = CGVector(dx: i.home.x - i.object.position.x, dy: i.home.y - i.object.position.y)
            i.object.physicsBody?.velocity = hypot(d.dx, d.dy) > 1 ? CGVector(dx: d.dx * 10, dy: d.dy * 10) : .zero
        }
        // the nap lasts DragonCare.restTime on the scene's clock (which stops while the app is paused)
        if care.wake(at: t) {
            let d = UserDefaults.standard; d.set(d.integer(forKey: Self.daysKey) + 1, forKey: Self.daysKey)
            dragonSleep(false); refresh()
            Sfx.chime(91); Burst.emit(.stars, at: mouthPoint, in: self, count: 12)
            say("Good morning, Dragon! " + wishLine)
        }
    }

    // MARK: VoiceOver

    private static let actionNames: [DragonCare.Care: String] = [.feed: "Feed", .play: "Play", .tidy: "Tidy up", .rest: "Rest"]
    override var accessibilitySummary: String {
        switch care.mode {
        case .idle: return "My Little Dragon. \(wishLine) \(care.step) of 3 hearts today."
        case .feeding: return "Feeding the dragon. Still to give: \(care.remaining.joined(separator: ", "))."
        case .playing: return "Playing ball with the dragon. \(care.plays) of \(DragonCare.playsToHappy) games."
        case .tidying: return "Tidying up. Still out: \(care.remaining.joined(separator: ", "))."
        case .resting: return "The dragon is having a nap."
        }
    }
    override var accessibilityActionNames: [String] {
        switch care.mode {
        case .idle: return DragonCare.Care.allCases.compactMap { Self.actionNames[$0] } + ["Pat the dragon"]
        case .feeding: return care.remaining.map { "Give \($0)" }
        case .playing: return ["Play ball"]
        case .tidying: return care.remaining.map { "Tidy \($0)" }
        case .resting: return []
        }
    }
    override func performAccessibilityAction(_ name: String) {
        if name == "Pat the dragon" { _ = handleTap(at: mouthPoint); return }
        if let c = Self.actionNames.first(where: { $0.value == name })?.key, let k = DragonCare.Care.allCases.firstIndex(of: c) {
            _ = handleTap(at: L.buttons[k]); return
        }
        let word = name == "Play ball" ? "ball" : String(name.split(separator: " ").last ?? "")
        if let i = items.first(where: { $0.object.word == word }) { give(i.object) }
    }
}
