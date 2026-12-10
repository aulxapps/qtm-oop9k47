import SpriteKit
import UIKit
import CoreText

private let ink = UIColor(red: 0.45, green: 0.33, blue: 0.70, alpha: 1)

// MARK: - Number Adventure Island
/// Animals and fruit on the beach. The boat's flag shows a number (with dots). Drag passengers in —
/// every one is counted aloud. When the boat holds the right number it sails around the island and
/// comes back with a new number. Animals can also be fed fruit. Counting happens for any drop (free play).
final class NumberIslandScene: PlaygroundScene {
    private var boat = SKNode()
    private var boatTarget: PlayTarget!
    private var flag = SKLabelNode()
    private var dots = SKNode()
    private var goal = 2
    private var sailing = false
    private var lastReplayAt: TimeInterval = -9

    override func setUp() {
        backdrop("island_bg", top: UIColor(red: 0.78, green: 0.92, blue: 1, alpha: 1), bottom: UIColor(red: 0.62, green: 0.86, blue: 0.95, alpha: 1))
        let W = size.width, H = size.height
        let sand = SKShapeNode(ellipseOf: CGSize(width: W * 1.3, height: H * 0.55))
        sand.fillColor = UIColor(red: 1, green: 0.93, blue: 0.78, alpha: 1); sand.strokeColor = .white; sand.lineWidth = 8
        sand.position = CGPoint(x: -W * 0.25, y: -H * 0.42); sand.zPosition = -50
        addChild(sand)
        // boat on the right (a drop zone with five seats)
        let bw = W * 0.5, bh = H * 0.11
        boat.position = CGPoint(x: W * 0.22, y: -H * 0.05); boat.zPosition = 5
        let hull = SKShapeNode(path: { let p = UIBezierPath(); p.move(to: CGPoint(x: -bw / 2, y: bh / 2)); p.addLine(to: CGPoint(x: bw / 2, y: bh / 2))
            p.addQuadCurve(to: CGPoint(x: bw * 0.35, y: -bh / 2), controlPoint: CGPoint(x: bw * 0.48, y: -bh * 0.2))
            p.addLine(to: CGPoint(x: -bw * 0.35, y: -bh / 2)); p.addQuadCurve(to: CGPoint(x: -bw / 2, y: bh / 2), controlPoint: CGPoint(x: -bw * 0.48, y: -bh * 0.2)); return p.cgPath }())
        hull.fillColor = UIColor(red: 0.98, green: 0.9, blue: 0.75, alpha: 1); hull.strokeColor = .white; hull.lineWidth = 6
        boat.addChild(hull)
        let mast = SKSpriteNode(color: .white, size: CGSize(width: 8, height: H * 0.2)); mast.position = CGPoint(x: 0, y: bh / 2 + H * 0.1)
        boat.addChild(mast)
        let sail = SKShapeNode(circleOfRadius: 46); sail.fillColor = .white; sail.strokeColor = ink; sail.lineWidth = 5
        sail.position = CGPoint(x: 0, y: bh / 2 + H * 0.17)
        boat.addChild(sail)
        flag = SKLabelNode(fontNamed: "AvenirNext-Heavy"); flag.fontSize = 58; flag.fontColor = ink; flag.verticalAlignmentMode = .center
        flag.position = sail.position; flag.zPosition = 1
        boat.addChild(flag)
        dots.position = CGPoint(x: 0, y: bh / 2 + H * 0.06); boat.addChild(dots)
        addChild(boat)
        let pr = CGRect(x: boat.position.x - bw / 2, y: boat.position.y - bh, width: bw, height: bh * 3)
        boatTarget = PlayTarget(rect: pr, capacity: 5) { $0.tags.contains("passenger") }
        boatTarget.snapPoints = (0..<5).map { i in playground.convert(CGPoint(x: boat.position.x - bw * 0.36 + CGFloat(i) * bw * 0.18, y: boat.position.y + bh * 0.55), from: self) }
        playground.addTarget(boatTarget)

        let animals = [("frog", "🐸"), ("rabbit", "🐰"), ("duck", "🦆"), ("pig", "🐷"), ("cat", "🐱"), ("koala", "🐨")]
        let sz = min(W, H) * 0.15
        for (k, a) in animals.enumerated() {
            let o = PlayObject(word: a.0, art: a.1, behaviour: .eater, size: sz, tags: ["passenger", "animal"])
            playground.add(o, at: CGPoint(x: -W * 0.42 + CGFloat(k % 3) * sz * 1.2, y: -H * 0.25 + CGFloat(k / 3) * sz * 1.3))
        }
        for (k, f) in [("banana", "🍌"), ("strawberry", "🍓"), ("watermelon", "🍉")].enumerated() {
            playground.add(PlayObject(word: f.0, art: f.1, behaviour: .food, size: sz * 0.75, tags: ["fruit"]), at: CGPoint(x: -W * 0.35 + CGFloat(k) * sz, y: H * 0.15))
        }
    }

    override func afterSetUp() { newGoal() }

    private func newGoal() {
        goal = Int.random(in: 1...5)
        flag.text = "\(goal)"
        dots.removeAllChildren()
        for i in 0..<goal {
            let d = SKShapeNode(circleOfRadius: 9); d.fillColor = BlockArt.pastel[i % 5]; d.strokeColor = .white; d.lineWidth = 3
            d.position = CGPoint(x: (CGFloat(i) - CGFloat(goal - 1) / 2) * 24, y: 0); dots.addChild(d)
        }
        Phonics.shared.say("Can you put \(goal) \(goal == 1 ? "friend" : "friends") in the boat?"); lastReplayAt = t
    }

    private func replayPrompt() {
        guard !sailing, t - lastReplayAt >= 0.8 else { return }
        lastReplayAt = t
        let line = "Can you put \(goal) \(goal == 1 ? "friend" : "friends") in the boat?"
        if LearningNarration.enabled { LearningNarrator.shared.say(line) } else { Phonics.shared.say(line) }
    }

    // Tap the flag to hear the current counting instruction again, without changing the boat.
    override func handleTap(at p: CGPoint) -> Bool {
        let local = boat.convert(p, from: self)
        guard hypot(local.x - flag.position.x, local.y - flag.position.y) <= 46 else { return false }
        replayPrompt(); return true
    }

    override var accessibilitySummary: String { "Number Island. Put \(goal) \(goal == 1 ? "friend" : "friends") in the boat." }
    override var accessibilityActionNames: [String] { sailing ? [] : ["Hear it again"] }
    override func performAccessibilityAction(_ name: String) {
        if name == "Hear it again" { replayPrompt() }
    }

    override func playgroundDropped(_ o: PlayObject, into target: PlayTarget) {
        let n = target.contents.count
        Phonics.shared.count(n); lastReplayAt = t
        Sfx.chime(70 + n * 2)
        Burst.emit(.stars, at: o.position, in: playground, count: 8)
        if n != goal || sailing { boat.phase5React(gameID) }       // phase 5: the boat hiccup-hops for each number aboard
        if n == goal, !sailing { sail() } else if n > goal { Phonics.shared.say("\(n)! That's more than \(goal)!") }
    }
    override func playgroundRemoved(_ o: PlayObject, from target: PlayTarget) { Phonics.shared.count(target.contents.count); lastReplayAt = t }
    override func playgroundFed(_ food: PlayObject, to eater: PlayObject) { Phonics.shared.say("Yum! The \(eater.word) loves \(food.word)!"); lastReplayAt = t }

    private func sail() {
        sailing = true
        Sfx.tada(); Phonics.shared.say("\(goal)! Hooray, all aboard!"); lastReplayAt = t
        let riders = boatTarget.contents
        riders.forEach { $0.physicsBody?.isDynamic = false }
        // Reduce Motion: the boat and its passengers fade out and back in where they are instead of sailing across
        let trip: SKAction = CalmMotion.enabled
            ? .sequence([.fadeOut(withDuration: 0.4), .wait(forDuration: 2.4), .fadeIn(withDuration: 0.4)])
            : .sequence([.moveBy(x: size.width, y: 0, duration: 1.6), .moveBy(x: -size.width * 2, y: 0, duration: 0.01), .moveBy(x: size.width, y: 0, duration: 1.6)])
        trip.timingMode = .easeInEaseOut
        boat.run(trip)
        for r in riders { r.run(trip) }
        run(.wait(forDuration: 3.4)) { [weak self] in
            guard let self else { return }
            for (k, r) in riders.enumerated() {          // passengers hop back onto the beach
                self.boatTarget.remove(r)
                r.physicsBody?.isDynamic = true
                r.run(.move(to: CGPoint(x: -self.size.width * 0.35 + CGFloat(k) * 40, y: -self.size.height * 0.1), duration: 0.5))
            }
            self.sailing = false
            self.newGoal()
        }
    }
}

// MARK: - Magical Colour Laboratory
/// Tap the flasks to pour red, yellow, blue or white into the big bubbling bowl. The bowl shows the mix
/// and names it ("Blue and yellow make green!"). Then tap the picture to paint it with the new colour.
/// The drain button empties the bowl for a new experiment.
final class ColourLabScene: PlaygroundScene {
    private struct Paint { let name: String; let color: UIColor }
    private let paints = [Paint(name: "red", color: UIColor(red: 0.95, green: 0.38, blue: 0.42, alpha: 1)),
                          Paint(name: "yellow", color: UIColor(red: 1, green: 0.86, blue: 0.3, alpha: 1)),
                          Paint(name: "blue", color: UIColor(red: 0.36, green: 0.6, blue: 0.95, alpha: 1)),
                          Paint(name: "white", color: .white)]
    private var flasks: [SKNode] = []
    private var bowl = SKShapeNode()
    private var liquid = SKShapeNode()
    private var picture = SKSpriteNode()
    private var drain = SKNode()
    private var poured: [String] = []
    private var current: UIColor?
    private var mixed: Set<String> = []          // colours made by mixing this visit (gentle milestone, never a fail state)
    private var celebrated = false
    private var lastReplayAt: TimeInterval = -9

    override func setUp() {
        backdrop("colourlab_bg", top: UIColor(red: 0.93, green: 0.9, blue: 1, alpha: 1), bottom: UIColor(red: 1, green: 0.97, blue: 0.93, alpha: 1))
        let W = size.width, H = size.height
        for (i, p) in paints.enumerated() {
            let f = SKNode()
            f.position = CGPoint(x: (CGFloat(i) - 1.5) * W * 0.22, y: H * 0.26)
            let glass = SKShapeNode(rect: CGRect(x: -34, y: -60, width: 68, height: 110), cornerRadius: 30)
            glass.fillColor = UIColor.white.withAlphaComponent(0.5); glass.strokeColor = .white; glass.lineWidth = 6
            f.addChild(glass)
            let liq = SKShapeNode(rect: CGRect(x: -28, y: -54, width: 56, height: 62), cornerRadius: 24)
            liq.fillColor = p.color; liq.strokeColor = p.name == "white" ? UIColor(white: 0.85, alpha: 1) : .clear
            f.addChild(liq)
            f.run(.repeatForever(.sequence([.moveBy(x: 0, y: 6, duration: 0.8 + Double(i) * 0.1), .moveBy(x: 0, y: -6, duration: 0.8 + Double(i) * 0.1)])))
            addChild(f); flasks.append(f)
        }
        bowl = SKShapeNode(ellipseOf: CGSize(width: W * 0.62, height: H * 0.16))
        bowl.fillColor = UIColor.white.withAlphaComponent(0.7); bowl.strokeColor = .white; bowl.lineWidth = 8
        bowl.position = CGPoint(x: 0, y: H * 0.02); bowl.zPosition = 2
        addChild(bowl)
        liquid = SKShapeNode(ellipseOf: CGSize(width: W * 0.52, height: H * 0.11))
        liquid.fillColor = UIColor.clear; liquid.strokeColor = .clear
        liquid.position = bowl.position; liquid.zPosition = 3
        addChild(liquid)
        picture = SKSpriteNode(texture: FXTexture.cartoon(["🦋", "🐸", "🐱", "🦁"].randomElement()!, size: 300))
        picture.size = CGSize(width: min(W, H) * 0.36, height: min(W, H) * 0.36)
        picture.position = CGPoint(x: -W * 0.18, y: -H * 0.25); picture.zPosition = 4
        addChild(picture)
        drain = SKNode(); drain.position = CGPoint(x: W * 0.3, y: -H * 0.25)
        let d = SKShapeNode(circleOfRadius: 44); d.fillColor = .white; d.strokeColor = ink; d.lineWidth = 5; drain.addChild(d)
        let ic = SKSpriteNode(texture: FXTexture.symbol("arrow.counterclockwise")); ic.size = CGSize(width: 40, height: 40); ic.color = ink; ic.colorBlendFactor = 1
        drain.addChild(ic); drain.zPosition = 5
        addChild(drain)
    }

    override func afterSetUp() { Phonics.shared.say("Tap the colours to mix them in the bowl!"); lastReplayAt = t }

    private var mixInstruction: String {
        let colours = Set(poured)
        if colours.isEmpty { return "Tap the colours to mix them in the bowl!" }
        if colours.count == 1 { return colours.first! + "!" }
        return "\(colours.sorted().joined(separator: " and ")) make \(mixName())!"
    }

    private func replayPrompt() {
        guard t - lastReplayAt >= 0.8 else { return }
        lastReplayAt = t
        if LearningNarration.enabled { LearningNarrator.shared.say(mixInstruction) } else { Phonics.shared.say(mixInstruction) }
    }
    override var accessibilitySummary: String { "Colour Lab. " + mixInstruction }
    override var accessibilityActionNames: [String] { ["Hear it again"] }
    override func performAccessibilityAction(_ name: String) {
        if name == "Hear it again" { replayPrompt() }
    }

    override func handleTap(at p: CGPoint) -> Bool {
        if let i = flasks.firstIndex(where: { hypot($0.position.x - p.x, $0.position.y - p.y) < 70 }) { pour(i); return true }
        if hypot(drain.position.x - p.x, drain.position.y - p.y) < 50 { empty(); return true }
        if picture.contains(p), let c = current {
            picture.color = c; picture.colorBlendFactor = 0.65
            picture.run(.sequence([.scale(to: 1.15, duration: 0.12), .scale(to: 1, duration: 0.12)]))
            Sfx.sparkle(); Burst.emit(.sparkles, at: p, in: self, count: 14)
            Phonics.shared.say("A \(mixName()) one!"); lastReplayAt = t
            return true
        }
        if bowl.contains(p) { replayPrompt(); return true }
        return false
    }

    private func pour(_ i: Int) {
        let p = paints[i]
        let f = flasks[i]
        f.run(.sequence([.rotate(toAngle: i < 2 ? -0.7 : 0.7, duration: 0.15), .wait(forDuration: 0.3), .rotate(toAngle: 0, duration: 0.15)]))
        let drop = SKShapeNode(circleOfRadius: 16); drop.fillColor = p.color; drop.strokeColor = .white; drop.lineWidth = 2
        drop.position = f.position; drop.zPosition = 6
        addChild(drop)
        Sfx.splash()
        drop.run(.sequence([.move(to: bowl.position, duration: 0.35), .removeFromParent()])) { [weak self] in
            guard let self else { return }
            self.poured.append(p.name)
            if self.poured.count > 3 { self.poured.removeFirst() }
            self.current = self.mixColor()
            self.liquid.fillColor = self.current ?? .clear
            self.bowl.phase5React(self.gameID)                 // phase 5: a round belly + 3 bubbles (calm: a 250 ms glow)
            Burst.emit(.bubbles, at: self.bowl.position, in: self, count: 10)
            let set = Set(self.poured)
            if set.count >= 2 {
                let parts = set.sorted().joined(separator: " and ")
                Phonics.shared.say("\(parts) make \(self.mixName())!")
                self.noteMix(self.mixName())
            } else { Phonics.shared.say(p.name) }
            self.lastReplayAt = self.t
        }
    }

    private func mixName() -> String {
        let s = Set(poured)
        if s.isEmpty { return "no colour" }
        let base: String
        switch s.subtracting(["white"]) {
        case ["red", "yellow"]: base = "orange"
        case ["yellow", "blue"]: base = "green"
        case ["red", "blue"]: base = "purple"
        case ["red", "yellow", "blue"]: base = "brown"
        case let x where x.count == 1: base = x.first!
        default: base = "white"
        }
        if s.contains("white"), base != "white" { return base == "red" ? "pink" : "light " + base }
        return base
    }

    private func mixColor() -> UIColor {
        let named: [String: UIColor] = ["orange": UIColor(red: 1, green: 0.62, blue: 0.3, alpha: 1), "green": UIColor(red: 0.45, green: 0.8, blue: 0.45, alpha: 1),
                                        "purple": UIColor(red: 0.66, green: 0.45, blue: 0.9, alpha: 1), "brown": UIColor(red: 0.72, green: 0.55, blue: 0.4, alpha: 1),
                                        "pink": UIColor(red: 1, green: 0.72, blue: 0.82, alpha: 1)]
        let n = mixName().replacingOccurrences(of: "light ", with: "")
        let c = named[n] ?? paints.first(where: { $0.name == n })?.color ?? .white
        return mixName().hasPrefix("light ") ? c.withAlphaComponent(0.55) : c
    }

    /// Making orange, green AND purple is the lab's milestone: one celebration, then the play just carries on.
    private func noteMix(_ name: String) {
        guard PlayMilestone.mixedColours.contains(name), mixed.insert(name).inserted else { return }
        Sfx.chime(88)
        guard !celebrated, PlayMilestone.allColoursMixed(mixed) else { return }
        celebrated = true
        run(.wait(forDuration: 1.6)) { [weak self] in
            guard let self else { return }
            Sfx.tada(); Burst.emit(.stars, at: self.bowl.position, in: self, count: PlayMilestone.burst(calm: CalmMotion.enabled))
            if !CalmMotion.enabled { self.bowl.run(.sequence([.scale(to: 1.08, duration: 0.15), .scale(to: 1, duration: 0.15)])) }
            Phonics.shared.say("You made orange, green and purple! What a colour scientist!")
        }
    }

    private func empty() {
        poured = []; current = nil; liquid.fillColor = .clear
        Sfx.whoosh(); Phonics.shared.say("All clean! Try a new mix."); lastReplayAt = t
    }
}

// MARK: - Phonics Express
/// The train brings a picture (cat). Drag letter blocks into the carriages; each block says its sound.
/// Tap a carriage to hear its sound; when the word is right the train blends it ("k-æ-t … cat!") and
/// chugs off to fetch the next word. Wrong letters just pop back out, saying their own sound.
final class PhonicsExpressScene: PlaygroundScene {
    private let words: [(String, String)] = [("cat", "🐱"), ("dog", "🐶"), ("sun", "☀️"), ("pig", "🐷"), ("bus", "🚌"), ("hat", "👒"),
                                             ("fox", "🦊"), ("hen", "🐔"), ("bed", "🛏️"), ("cup", "🥤"), ("bug", "🐞"), ("log", "🪵")]
    private var wordIndex = 0
    private var train = SKNode()
    private var picture = SKSpriteNode()
    private var cars: [PlayTarget] = []
    private var carRects: [CGRect] = []
    private var lastReplayAt: TimeInterval = -9

    override func setUp() {
        backdrop("phonics_bg", top: UIColor(red: 0.85, green: 0.94, blue: 1, alpha: 1), bottom: UIColor(red: 0.9, green: 0.97, blue: 0.88, alpha: 1))
        physicsWorld.gravity = CGVector(dx: 0, dy: -6)
        let W = size.width, H = size.height
        let track = SKSpriteNode(color: UIColor(red: 0.85, green: 0.78, blue: 0.7, alpha: 1), size: CGSize(width: W * 2, height: 10))
        track.position = CGPoint(x: 0, y: H * 0.02); track.zPosition = -10
        addChild(track)
        train.position = .zero
        let cw = min(W * 0.24, 150)
        let engine = SKSpriteNode(texture: FXTexture.cartoon("🚂", size: 260)); engine.size = CGSize(width: cw * 1.3, height: cw * 1.3)
        engine.position = CGPoint(x: -cw * 1.9, y: H * 0.02 + cw * 0.6)
        train.addChild(engine)
        picture.size = CGSize(width: cw * 1.1, height: cw * 1.1)
        picture.position = CGPoint(x: engine.position.x, y: engine.position.y + cw * 1.1)
        train.addChild(picture)
        for i in 0..<3 {
            let r = CGRect(x: -cw * 1.05 + CGFloat(i) * cw * 1.1, y: H * 0.02, width: cw, height: cw * 0.9)
            let c = SKShapeNode(rect: r, cornerRadius: 20); c.fillColor = BlockArt.pastel[i]; c.strokeColor = .white; c.lineWidth = 6
            train.addChild(c); carRects.append(r)
            for wx in [r.minX + cw * 0.22, r.maxX - cw * 0.22] {
                let wheel = SKShapeNode(circleOfRadius: cw * 0.13); wheel.fillColor = .white; wheel.strokeColor = ink; wheel.lineWidth = 4
                wheel.position = CGPoint(x: wx, y: r.minY); train.addChild(wheel)
            }
        }
        train.zPosition = 1
        addChild(train)
        for r in carRects {
            let tg = PlayTarget(rect: r.insetBy(dx: -20, dy: -30), capacity: 1) { $0.tags.contains("letter") }
            tg.snapPoints = [playground.convert(CGPoint(x: r.midX, y: r.midY + cw * 0.15), from: self)]
            playground.addTarget(tg); cars.append(tg)
        }
    }

    override func afterSetUp() { nextWord() }

    private func nextWord() {
        let (w, art) = words[wordIndex % words.count]
        picture.texture = FXTexture.cartoon(art, size: 260)
        // letters for this word + two others
        let extra = "abdefghilmnoprstu".filter { !w.contains($0) }.shuffled().prefix(2)
        let letters = (Array(w) + extra).shuffled()
        let sz = min(size.width, size.height) * 0.17
        for (k, ch) in letters.enumerated() {
            let o = PlayObject(word: String(ch), texture: BlockArt.block(String(ch), color: BlockArt.pastel[k % 5]), behaviour: .toy, size: sz, tags: ["letter"])
            playground.add(o, at: CGPoint(x: (CGFloat(k) - 2) * sz * 1.15, y: -size.height * 0.28))
        }
        run(.wait(forDuration: 0.4)) { [weak self] in
            guard let self else { return }
            Phonics.shared.say("Let's spell \(w)!"); self.lastReplayAt = self.t
        }
    }

    override func playgroundTapped(_ o: PlayObject) { if let c = o.word.first { Phonics.shared.sound(c); lastReplayAt = t } }

    private var currentWord: String { words[wordIndex % words.count].0 }
    private var canReplayPrompt: Bool { !cars.isEmpty && !train.hasActions() && !cars.allSatisfy({ $0.isFull }) }
    private func replayPrompt() {
        guard canReplayPrompt, t - lastReplayAt >= 0.8 else { return }
        lastReplayAt = t
        if LearningNarration.enabled { LearningNarrator.shared.say(currentWord) } else { Phonics.shared.say(currentWord) }
    }
    override var accessibilitySummary: String { "Phonics Express. Spell \(currentWord)." }
    override var accessibilityActionNames: [String] { canReplayPrompt ? ["Hear it again"] : [] }
    override func performAccessibilityAction(_ name: String) {
        if name == "Hear it again" { replayPrompt() }
    }

    override func handleTap(at p: CGPoint) -> Bool {
        let lp = train.convert(p, from: self)
        if let i = carRects.firstIndex(where: { $0.contains(lp) }), let o = cars[i].contents.first, let c = o.word.first {
            Phonics.shared.sound(c); lastReplayAt = t; o.run(.sequence([.scale(to: 1.2, duration: 0.1), .scale(to: 1, duration: 0.1)])); return true
        }
        if picture.contains(lp) { replayPrompt(); return true }
        return false
    }

    override func playgroundDropped(_ o: PlayObject, into target: PlayTarget) {
        guard let c = o.word.first else { return }
        Phonics.shared.sound(c); lastReplayAt = t
        Sfx.click()
        let word = Array(words[wordIndex % words.count].0)
        let filled = cars.map { $0.contents.first?.word.first }
        if filled.allSatisfy({ $0 != nil }) {
            if filled.compactMap({ $0 }) == word { celebrate(word) }
            else {
                // pop the wrong letters back out
                for (i, tg) in cars.enumerated() where tg.contents.first?.word.first != word[i] {
                    if let w = tg.contents.first { tg.remove(w); w.physicsBody?.isDynamic = true; w.physicsBody?.applyImpulse(CGVector(dx: 0, dy: 60)) }
                }
                Sfx.boing()
            }
        }
    }

    private func celebrate(_ word: [Character]) {
        Phonics.shared.blend(word, word: String(word)); lastReplayAt = t
        Sfx.tada()
        let calm = CalmMotion.enabled
        Burst.emit(.stars, at: CGPoint(x: 0, y: size.height * 0.15), in: self, count: calm ? 6 : 24)
        run(.wait(forDuration: 2.2)) { [weak self] in
            guard let self else { return }
            Sfx.fx(.trainWhistle)
            let riders = self.cars.compactMap { $0.contents.first }
            for o in self.playground.objects where !riders.contains(o) { self.playground.remove(o) }
            // Reduce Motion: the train fades away and back instead of racing across the whole screen twice
            let away: SKAction = calm ? .fadeOut(withDuration: 0.8) : .moveBy(x: self.size.width * 1.4, y: 0, duration: 1.4)
            riders.forEach { $0.run(away) }
            self.train.run(calm ? .sequence([.fadeOut(withDuration: 0.8), .fadeIn(withDuration: 0.8)])
                                : .sequence([.moveBy(x: self.size.width * 1.4, y: 0, duration: 1.4), .moveBy(x: -self.size.width * 2.8, y: 0, duration: 0.01),
                                             .moveBy(x: self.size.width * 1.4, y: 0, duration: 1.4)])) {
                riders.forEach { self.playground.remove($0) }
                self.cars.forEach { $0.clear() }
                self.wordIndex += 1
                self.nextWord()
            }
        }
    }
}

// MARK: - Shape Engineering Factory
/// A blueprint (house, car or rocket) has dashed shape slots. Drag the matching pieces from the conveyor
/// onto it — each shape is named as it clicks in. When the build is complete it comes alive:
/// the house lights up and puffs smoke, the car drives away, the rocket blasts off.
final class ShapeFactoryScene: PlaygroundScene {
    private typealias Slot = (shape: BlockArt.Shape, at: CGPoint, size: CGFloat)
    private let builds: [(name: String, slots: [Slot])] = [
        ("house", [(.square, CGPoint(x: 0, y: 0), 1.0), (.triangle, CGPoint(x: 0, y: 0.95), 1.0), (.circle, CGPoint(x: 0.75, y: 1.2), 0.4)]),
        ("car", [(.rectangle, CGPoint(x: 0, y: 0.1), 1.3), (.circle, CGPoint(x: -0.45, y: -0.35), 0.45), (.circle, CGPoint(x: 0.45, y: -0.35), 0.45), (.square, CGPoint(x: 0.1, y: 0.55), 0.55)]),
        ("rocket", [(.rectangle, CGPoint(x: 0, y: 0.2), 1.1), (.triangle, CGPoint(x: 0, y: 1.0), 0.7), (.triangle, CGPoint(x: -0.45, y: -0.45), 0.45), (.triangle, CGPoint(x: 0.45, y: -0.45), 0.45), (.circle, CGPoint(x: 0, y: 0.25), 0.35)]),
    ]
    private var buildIndex = 0
    private var slotNodes: [SKSpriteNode] = []
    private var slots: [PlayTarget] = []
    private let blueprint = SKNode()
    private var lastReplayAt: TimeInterval = -9

    override func setUp() {
        backdrop("factory_bg", top: UIColor(red: 0.86, green: 0.93, blue: 1, alpha: 1), bottom: UIColor(red: 0.95, green: 0.96, blue: 0.98, alpha: 1))
        let W = size.width, H = size.height
        let belt = SKSpriteNode(color: UIColor(red: 0.8, green: 0.85, blue: 0.93, alpha: 1), size: CGSize(width: W, height: H * 0.18))
        belt.position = CGPoint(x: 0, y: -H * 0.33); belt.zPosition = -20
        addChild(belt)
        let paper = SKShapeNode(rect: CGRect(x: -W * 0.44, y: -H * 0.12, width: W * 0.88, height: H * 0.5), cornerRadius: 30)
        paper.fillColor = UIColor(red: 0.85, green: 0.93, blue: 1, alpha: 1); paper.strokeColor = .white; paper.lineWidth = 8; paper.zPosition = -15
        addChild(paper)
        blueprint.position = CGPoint(x: 0, y: H * 0.05)
        addChild(blueprint)
    }

    override func afterSetUp() { newBuild() }

    private func newBuild() {
        slotNodes.forEach { $0.removeFromParent() }; slotNodes = []
        slots = []
        blueprint.removeAllActions(); blueprint.position = CGPoint(x: 0, y: size.height * 0.05); blueprint.alpha = 1
        let b = builds[buildIndex % builds.count]
        let unit = min(size.width, size.height) * 0.22
        for (i, s) in b.slots.enumerated() {
            let n = SKSpriteNode(texture: BlockArt.shape(s.shape, color: ink, outline: true))
            n.size = CGSize(width: unit * s.size, height: unit * s.size)
            n.position = CGPoint(x: s.at.x * unit, y: s.at.y * unit); n.zPosition = 1
            blueprint.addChild(n); slotNodes.append(n)
            let wp = playground.convert(n.position, from: blueprint)
            let tg = PlayTarget(rect: CGRect(x: wp.x - n.size.width / 2, y: wp.y - n.size.height / 2, width: n.size.width, height: n.size.height), capacity: 1) {
                $0.tags.contains("shape:\(s.shape.rawValue)") && $0.tags.contains("size:\(i)")
            }
            tg.snapPoints = [wp]
            playground.addTarget(tg); slots.append(tg)
            let piece = PlayObject(word: s.shape.rawValue, texture: BlockArt.shape(s.shape, color: BlockArt.pastel[i % 5]), behaviour: .toy,
                                   size: unit * s.size, tags: ["shape:\(s.shape.rawValue)", "size:\(i)"])
            run(.wait(forDuration: Double(i) * 0.2)) { [weak self] in
                guard let self else { return }
                self.playground.add(piece, at: CGPoint(x: -self.size.width * 0.38 + CGFloat(i) * self.size.width * 0.19, y: -self.size.height * 0.3))
            }
        }
        Phonics.shared.say("Let's build a \(b.name)!"); lastReplayAt = t
    }

    private var buildPrompt: String { "Let's build a \(builds[buildIndex % builds.count].name)!" }
    private var canReplayPrompt: Bool { !slots.isEmpty && !slots.allSatisfy({ $0.isFull }) }
    private func replayPrompt() {
        guard canReplayPrompt, t - lastReplayAt >= 0.8 else { return }
        lastReplayAt = t
        if LearningNarration.enabled { LearningNarrator.shared.say(buildPrompt) } else { Phonics.shared.say(buildPrompt) }
    }
    override func handleTap(at p: CGPoint) -> Bool {
        guard canReplayPrompt, blueprint.calculateAccumulatedFrame().contains(p) else { return false }
        let local = playground.convert(p, from: self)
        // Let normal draggable pieces keep their touches, even on the blueprint.
        guard !playground.objects.contains(where: { $0.contains(local) }) else { return false }
        replayPrompt(); return true
    }
    override var accessibilitySummary: String { "Shape Factory. " + buildPrompt }
    override var accessibilityActionNames: [String] { canReplayPrompt ? ["Hear it again"] : [] }
    override func performAccessibilityAction(_ name: String) {
        if name == "Hear it again" { replayPrompt() }
    }

    override func playgroundDropped(_ o: PlayObject, into target: PlayTarget) {
        Phonics.shared.say(o.word + "!"); lastReplayAt = t
        Sfx.click(); Burst.emit(.sparkles, at: o.position, in: playground, count: 8)
        o.physicsBody = nil
        o.phase5React(gameID)                                  // phase 5: the shape hops into its mould
        if slots.allSatisfy({ $0.isFull }) { comeAlive() }
    }

    private func comeAlive() {
        let b = builds[buildIndex % builds.count]
        let parts = slots.flatMap(\.contents)
        Sfx.tada()
        run(.wait(forDuration: 0.6)) { [weak self] in
            guard let self else { return }
            var move: SKAction
            switch b.name {
            case "car": Phonics.shared.say("Vroom! The car is alive!"); Sfx.fx(.engine); move = .moveBy(x: self.size.width * 1.3, y: 0, duration: 1.5)
            case "rocket": Phonics.shared.say("Three, two, one, blast off!"); Sfx.whoosh(); move = .moveBy(x: 0, y: self.size.height * 1.2, duration: 1.6)
            default: Phonics.shared.say("A house! Hello, little house!"); Sfx.chime(); move = .sequence([.scale(to: 1.08, duration: 0.3), .scale(to: 1, duration: 0.3)])
            }
            self.lastReplayAt = self.t
            move.timingMode = .easeIn
            if CalmMotion.enabled { move = .sequence([.fadeAlpha(to: 0.4, duration: 0.3), .fadeAlpha(to: 1, duration: 0.3)]) }   // Reduce Motion: a soft glow, nothing flies off
            for p in parts { p.run(move) }
            for n in self.slotNodes { n.run(move) }
            Burst.emit(.stars, at: CGPoint(x: 0, y: 0), in: self, count: 26)
            self.run(.wait(forDuration: 2.4)) {
                parts.forEach { self.playground.remove($0) }
                self.buildIndex += 1
                self.playground.targets.forEach { $0.removeFromParent() }
                self.rebuildTargets()
            }
        }
    }

    private func rebuildTargets() {
        // fresh playground targets for the next blueprint
        let fresh = Playground(area: playground.area)
        fresh.delegate = self; fresh.zPosition = playground.zPosition
        playground.removeFromParent(); playground = fresh; addChild(fresh)
        newBuild()
    }
}

// MARK: - Magic Writing Garden
/// Trace the big letter with your finger: flowers grow wherever you trace inside it and butterflies
/// gather. When most of the letter is covered it blooms, says its name and sound, and the next letter
/// appears. Drawing outside the letter grows grass, so it is never "wrong".
final class WritingGardenScene: PlaygroundScene {
    private var letters: [Character] = Array("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
    private var index = 0
    private var glyph = CGPath(rect: .zero, transform: nil)
    private var glyphNode = SKShapeNode()
    private var samples: [CGPoint] = []
    private var covered: Set<Int> = []
    private var traceTouch: UITouch?
    private var lastBloom = CGPoint(x: 9999, y: 9999)
    private let garden = SKNode()
    private let replayBadge = SKShapeNode(circleOfRadius: 32)
    private var lastReplayAt: TimeInterval = -9

    override func setUp() {
        backdrop("garden_bg", top: UIColor(red: 0.86, green: 0.95, blue: 1, alpha: 1), bottom: UIColor(red: 0.82, green: 0.95, blue: 0.82, alpha: 1))
        garden.zPosition = 5
        addChild(garden)
        replayBadge.fillColor = .white; replayBadge.strokeColor = ink; replayBadge.lineWidth = 4
        replayBadge.position = CGPoint(x: -size.width / 2 + SafeArea.leading + 48, y: -size.height / 2 + SafeArea.bottom + 48)
        replayBadge.zPosition = 60; replayBadge.name = "Hear it again"
        let speaker = SKSpriteNode(texture: FXTexture.symbol("speaker.wave.2.fill"))
        speaker.size = CGSize(width: 34, height: 34); speaker.color = ink; speaker.colorBlendFactor = 1
        replayBadge.addChild(speaker); addChild(replayBadge)
    }
    override func afterSetUp() { showLetter() }

    private func showLetter() {
        garden.removeAllChildren(); glyphNode.removeFromParent(); covered = []
        let ch = letters[index % letters.count]
        let font = CTFontCreateWithName("AvenirNext-Heavy" as CFString, min(size.width, size.height) * 0.85, nil)
        var uni = Array(String(ch).utf16), g = [CGGlyph](repeating: 0, count: uni.count)
        CTFontGetGlyphsForCharacters(font, &uni, &g, uni.count)
        guard let raw = CTFontCreatePathForGlyph(font, g[0], nil) else { return }
        let bb = raw.boundingBoxOfPath
        var tr = CGAffineTransform(translationX: -bb.midX, y: -bb.midY + size.height * 0.03)
        glyph = raw.copy(using: &tr) ?? raw
        glyphNode = SKShapeNode(path: glyph)
        glyphNode.fillColor = UIColor.white.withAlphaComponent(0.6); glyphNode.strokeColor = ink.withAlphaComponent(0.5); glyphNode.lineWidth = 6
        glyphNode.zPosition = 2
        addChild(glyphNode)
        samples = []
        let box = glyph.boundingBoxOfPath
        var y = box.minY
        while y < box.maxY { var x = box.minX; while x < box.maxX { if glyph.contains(CGPoint(x: x, y: y)) { samples.append(CGPoint(x: x, y: y)) }; x += 22 }; y += 22 }
        showStart(for: ch, in: box)
        Phonics.shared.letterWord(ch, word: "Trace the letter \(ch)!"); lastReplayAt = t
    }

    /// Phase 3 accuracy: a green start dot and an arrow for the first stroke (WritingFormation), the same way the letter
    /// is formed in Trace Letters. It pulses gently (still under Reduce Motion) and dims once tracing begins.
    private func showStart(for ch: Character, in box: CGRect) {
        guard let st = WritingFormation.start(for: ch) else { return }
        let want = WritingFormation.point(st, in: box)
        let p = samples.min { hypot($0.x - want.x, $0.y - want.y) < hypot($1.x - want.x, $1.y - want.y) } ?? want   // always on the letter
        let marker = SKNode(); marker.position = p; marker.zPosition = 30; marker.name = "formationStart"
        let dot = SKShapeNode(circleOfRadius: 20)
        dot.fillColor = UIColor(red: 0.62, green: 0.88, blue: 0.66, alpha: 1); dot.strokeColor = .white; dot.lineWidth = 5
        marker.addChild(dot)
        let a = WritingFormation.angle(st)
        let tri = CGMutablePath(); tri.move(to: CGPoint(x: 14, y: 0)); tri.addLine(to: CGPoint(x: -8, y: 10)); tri.addLine(to: CGPoint(x: -8, y: -10)); tri.closeSubpath()
        let arrow = SKShapeNode(path: tri)
        arrow.fillColor = UIColor(red: 0.62, green: 0.88, blue: 0.66, alpha: 1); arrow.strokeColor = .white; arrow.lineWidth = 3
        arrow.position = CGPoint(x: cos(a) * 40, y: sin(a) * 40); arrow.zRotation = a
        marker.addChild(arrow)
        if !CalmMotion.enabled { dot.run(.repeatForever(.sequence([.scale(to: 1.15, duration: 0.6), .scale(to: 1, duration: 0.6)]))) }
        garden.addChild(marker)
    }

    private func replayPrompt() {
        guard traceTouch == nil, !samples.isEmpty, t - lastReplayAt >= 0.8 else { return }
        lastReplayAt = t
        let ch = letters[index % letters.count]
        let instruction = "Trace the letter \(ch)!"
        if LearningNarration.enabled { LearningNarrator.shared.replayLetterInstruction(ch, instruction: instruction) }
        else { Phonics.shared.letterWord(ch, word: instruction) }
    }
    override var accessibilitySummary: String { "Writing Garden. Trace the letter \(letters[index % letters.count])." }
    override var accessibilityActionNames: [String] { samples.isEmpty ? [] : ["Hear it again"] }
    override func performAccessibilityAction(_ name: String) {
        if name == "Hear it again" { replayPrompt() }
    }

    override func handleTap(at p: CGPoint) -> Bool { false }

    override func touchesBegan(_ touches: Set<UITouch>, with event: UIEvent?) {
        notePlay()                                                // tracing counts towards the run of play
        guard traceTouch == nil, let t0 = touches.first else { return }
        let p = t0.location(in: self)
        if replayBadge.contains(p) { replayPrompt(); return }
        garden.childNode(withName: "formationStart")?.run(.fadeAlpha(to: 0.35, duration: 0.3))   // started: the dot steps back
        traceTouch = t0; grow(at: p)
    }
    override func touchesMoved(_ touches: Set<UITouch>, with event: UIEvent?) {
        guard let tt = traceTouch, touches.contains(tt) else { return }
        for c in event?.coalescedTouches(for: tt) ?? [tt] { grow(at: c.location(in: self)) }
    }
    override func touchesEnded(_ touches: Set<UITouch>, with event: UIEvent?) { if let tt = traceTouch, touches.contains(tt) { traceTouch = nil } }
    override func touchesCancelled(_ touches: Set<UITouch>, with event: UIEvent?) { traceTouch = nil }

    private func grow(at p: CGPoint) {
        guard hypot(p.x - lastBloom.x, p.y - lastBloom.y) > 16 else { return }
        lastBloom = p
        let inside = glyph.contains(p)
        let f = SKSpriteNode(texture: FXTexture.cartoon(inside ? ["🌸", "🌼", "🌷", "🌻"].randomElement()! : "🌱", size: 120))
        f.size = CGSize(width: inside ? 40 : 26, height: inside ? 40 : 26)
        f.position = p; f.setScale(0.1); f.zRotation = .random(in: -0.4...0.4)
        f.run(.scale(to: 1, duration: 0.2))
        garden.addChild(f)
        guard inside else { return }
        if Int.random(in: 0..<5) == 0 { Sfx.chime(Int.random(in: 76...90)) }
        for (i, s) in samples.enumerated() where hypot(s.x - p.x, s.y - p.y) < 34 { covered.insert(i) }
        if Double(covered.count) / Double(max(1, samples.count)) > 0.72 { bloom() }
    }

    private func bloom() {
        traceTouch = nil
        let ch = letters[index % letters.count]
        Sfx.tada()
        Phonics.shared.letterWord(ch, word: "Beautiful!"); lastReplayAt = t
        glyphNode.run(.sequence([.scale(to: 1.08, duration: 0.2), .scale(to: 1, duration: 0.2)]))
        for _ in 0..<5 {
            let b = SKSpriteNode(texture: FXTexture.cartoon("🦋", size: 120)); b.size = CGSize(width: 54, height: 54)
            b.position = CGPoint(x: .random(in: -size.width / 2...size.width / 2), y: -size.height / 2); b.zPosition = 20
            b.run(.sequence([.move(to: samples.randomElement() ?? .zero, duration: 1.2), .wait(forDuration: 1), .fadeOut(withDuration: 0.4), .removeFromParent()]))
            addChild(b)
        }
        samples = []
        run(.wait(forDuration: 3)) { [weak self] in self?.index += 1; self?.showLetter() }
    }
}
