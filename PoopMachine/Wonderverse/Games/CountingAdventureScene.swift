import SpriteKit
import UIKit

/// LEARN · `counting` · Counting Fun, premium flagship (rules + layout: Logic/CountingAdventure.swift).
/// Objects float in the open space; the child drags each one into the basket or simply taps it (it hops in by itself).
/// Every newly counted object says its recorded number once and keeps a number badge; objects in the basket cannot be
/// counted again. When the amount is complete the last number is followed by a cheer, then a new amount comes.
/// Buttons: "Start again" (same amount, objects back out) and "Count with me" (the basket is counted aloud again,
/// one bounce per object). VoiceOver: actions for both, plus "Count one more". Reduce Motion: no floating or flying,
/// objects simply appear in place. Visuals: original vector cartoons and drawn shapes only; count_* art loads only
/// through `candidate(_:)` (internal / DEBUG builds), never in an App Store build before approval.
final class CountingAdventureScene: PlaygroundScene {
    private var roundIndex = 0
    private var round = CountingAdventure.Round(target: CountingAdventure.target(round: 0))
    private var L: CountingAdventure.Layout!
    private var basket: PlayTarget!
    private var items: [Int: PlayObject] = [:]
    private var numberLabel: SKLabelNode!
    private var numberArt: SKSpriteNode?
    private var resetButton = SKNode(), repeatButton = SKNode()
    private var nextRoundPending = false

    /// The only way this scene loads count_* art: candidate art stays out of App Store builds until approved.
    private static func candidate(_ name: String) -> SKTexture? {
        GameCatalog.showsCandidateArt ? ArtLoader.texture(name) : nil
    }
    /// Owner-approved ClassicArt pictures only (abacus, counting bead): every build, never a candidate name.
    private static func approved(_ name: String) -> SKTexture? {
        ClassicArt.isApproved(name) ? ArtLoader.texture(name) : nil
    }

    private var thing: (word: String, plural: String, cartoon: String) { CountingAdventure.thing(round: roundIndex) }

    override var accessibilitySummary: String {
        "Counting Fun. \(round.count) of \(round.target) \(thing.plural) in the basket."
    }
    override var accessibilityActionNames: [String] { ["Count one more", "Count with me", "Start again"] }
    override func performAccessibilityAction(_ name: String) {
        switch name {
        case "Count one more": if let k = (0..<round.target).first(where: { !round.counted.contains($0) }), let o = items[k] { countItem(o) }
        case "Count with me": countWithMe()
        case "Start again": restartRound()
        default: break
        }
    }

    override func setUp() {
        physicsWorld.gravity = .zero                                   // objects wait where they are, nothing falls in by itself
        if let bg = Self.candidate("count_bg") {
            let n = SKSpriteNode(texture: bg); let k = max(size.width / bg.size().width, size.height / bg.size().height)
            n.size = CGSize(width: bg.size().width * k, height: bg.size().height * k); n.zPosition = -100; addChild(n)
        } else {
            backdrop("", top: UIColor(red: 0.84, green: 0.94, blue: 1, alpha: 1), bottom: UIColor(red: 0.90, green: 0.98, blue: 0.86, alpha: 1))
        }
        L = CountingAdventure.layout(size, items: CountingAdventure.maxItems)
        buildBasket()
        buildButtons()
        numberLabel = label("", size: min(96, size.height * 0.12), at: L.number, color: UIColor(red: 0.38, green: 0.28, blue: 0.76, alpha: 1))
        startRound(announce: false)
    }

    override func afterSetUp() { announce() }

    // MARK: Building

    private func buildBasket() {
        if let tex = Self.candidate("count_basket") {
            let s = SKSpriteNode(texture: tex); s.size = L.basket.size; s.position = CGPoint(x: L.basket.midX, y: L.basket.midY); s.zPosition = 3; addChild(s)
        } else {
            let b = SKShapeNode(rect: L.basket, cornerRadius: min(28, L.basket.height * 0.3))
            b.fillColor = UIColor(red: 0.97, green: 0.82, blue: 0.58, alpha: 1); b.strokeColor = .white; b.lineWidth = 6; b.zPosition = 3
            for k in 1..<4 {                                            // a simple woven look
                let y = L.basket.minY + L.basket.height * CGFloat(k) / 4
                let line = SKShapeNode(path: CGPath(rect: CGRect(x: L.basket.minX + 10, y: y - 1.5, width: L.basket.width - 20, height: 3), transform: nil))
                line.fillColor = UIColor(red: 0.90, green: 0.70, blue: 0.45, alpha: 1); line.strokeColor = .clear; b.addChild(line)
            }
            addChild(b)
            // ClassicArt: the plush abacus sits in the counting tray, the counting tool the things are counted onto
            if let ab = Self.approved(ClassicArt.countAbacus) {
                let side = min(L.basket.height * 1.15, L.basket.width * 0.45)
                let a = SKSpriteNode(texture: ab); a.size = CGSize(width: side * ab.size().width / max(1, ab.size().height), height: side)
                a.position = CGPoint(x: L.basket.midX, y: L.basket.midY); a.zPosition = 4; a.alpha = 0.95; addChild(a)
            }
        }
        basket = PlayTarget(rect: L.basket.insetBy(dx: -16, dy: -16), accepts: { $0.tags.contains("countable") })
        playground.addTarget(basket)
    }

    private func buildButtons() {
        for (node, symbol, at) in [(resetButton, "arrow.counterclockwise", L.resetButton), (repeatButton, "speaker.wave.2.fill", L.repeatButton)] {
            let disc = SKShapeNode(circleOfRadius: L.buttonSide / 2)
            disc.fillColor = UIColor(white: 1, alpha: 0.92); disc.strokeColor = PlayArt.ink.withAlphaComponent(0.3); disc.lineWidth = 3
            node.addChild(disc)
            node.addChild(PlayArt.symbol(symbol, side: L.buttonSide * 0.5))
            node.position = at; node.zPosition = 150; addChild(node)
        }
    }

    // MARK: Rounds

    private func startRound(announce shouldAnnounce: Bool = true) {
        nextRoundPending = false
        items.values.forEach { $0.removeFromParent(); playground.remove($0) }
        items = [:]
        round = CountingAdventure.Round(target: CountingAdventure.target(round: roundIndex))
        let here = CountingAdventure.layout(size, items: round.target)
        for k in 0..<round.target {
            let o = PlayObject(word: thing.word, texture: FXTexture.cartoon(thing.cartoon), behaviour: .toy, size: here.itemSide, tags: ["countable"])
            o.name = "count-\(k)"
            playground.add(o, at: here.spots[k])
            o.physicsBody?.linearDamping = 3; o.physicsBody?.angularDamping = 3       // they stay where they are put
            if !CalmMotion.enabled {
                o.run(.repeatForever(.sequence([.moveBy(x: 0, y: 4, duration: 0.9 + 0.1 * Double(k % 3)), .moveBy(x: 0, y: -4, duration: 0.9 + 0.1 * Double(k % 3))])), withKey: "float")
            }
            items[k] = o
        }
        showNumber(0)
        if shouldAnnounce { announce() }
    }

    private func restartRound() {
        Sfx.whoosh(); Haptics.tap()
        startRound()
    }

    private func announce() {
        // the instruction is the device voice (it names the amount and the things); the counting itself is recorded
        Phonics.shared.say("Put \(CountingAdventure.words[round.target].lowercased()) \(round.target == 1 ? thing.word : thing.plural) in the basket!")
    }

    // MARK: Counting (one-to-one: each object counts once)

    override func playgroundDropped(_ o: PlayObject, into target: PlayTarget) { if target === basket { countItem(o) } }
    override func playgroundTapped(_ o: PlayObject) { if o.tags.contains("countable") { countItem(o) } }

    private func countItem(_ o: PlayObject) {
        guard let id = o.name.flatMap({ Int($0.dropFirst("count-".count)) }) else { return }
        guard let n = round.count(id) else {                            // already counted, or the amount is complete
            basket.remove(o); return
        }
        basket.remove(o)
        playground.release(o)                                           // out of play: can never be dragged or counted again
        o.removeAction(forKey: "float")
        o.physicsBody = nil
        o.zPosition = 6
        let slot = L.slots[n - 1], scale = L.slotSide / max(1, max(o.size.width, o.size.height))
        if CalmMotion.enabled { o.position = slot; o.setScale(scale) }
        else { o.run(.group([.move(to: slot, duration: 0.3), .scale(to: scale, duration: 0.3)])) }
        addBadge(n, to: o)
        dominoWiggle(newest: id)
        showNumber(n)
        Haptics.tap(); Sfx.chime(72 + n)
        if round.isComplete { finishRound(last: n) }
        else { Phonics.shared.say(CountingAdventure.words[n]) }              // the recorded number, once for this object
    }

    /// ClassicArt: each new count nudges the ones already counted, a little domino wiggle of ±8° with a 45 ms stagger; the
    /// newest hops 12 pt and is back by 300 ms. Reduce Motion: nothing moves (the bead badge fades in instead).
    private func dominoWiggle(newest id: Int) {
        guard !CalmMotion.enabled else { return }
        let a = 8 * CGFloat.pi / 180
        for (k, other) in round.counted.dropLast().reversed().enumerated() {
            items[other]?.run(.sequence([.wait(forDuration: 0.045 * Double(k + 1)), .rotate(toAngle: a, duration: 0.05), .rotate(toAngle: -a, duration: 0.08), .rotate(toAngle: 0, duration: 0.05)]))
        }
        items[id]?.run(.sequence([.wait(forDuration: 0.3), .moveBy(x: 0, y: 12, duration: 0.15), .moveBy(x: 0, y: -12, duration: 0.15)]))
    }

    private func addBadge(_ n: Int, to o: PlayObject) {
        let r = max(14, o.size.width * 0.22)
        if let bead = Self.approved(ClassicArt.countBead) {          // one plush counting bead per number
            let b = SKSpriteNode(texture: bead); b.size = CGSize(width: r * 2.3, height: r * 2.3)
            b.position = CGPoint(x: o.size.width * 0.38, y: o.size.height * 0.38); b.zPosition = 1
            let t = SKLabelNode(fontNamed: "AvenirNext-Heavy"); t.text = "\(n)"; t.fontSize = r * 1.1; t.fontColor = PlayArt.ink
            t.verticalAlignmentMode = .center; t.position = CGPoint(x: 0, y: -r * 0.12); b.addChild(t)
            if CalmMotion.enabled { b.alpha = 0; b.run(.fadeIn(withDuration: 0.12)) }
            o.addChild(b)
            return
        }
        let badge = SKShapeNode(circleOfRadius: r)
        badge.fillColor = UIColor(red: 0.38, green: 0.28, blue: 0.76, alpha: 1); badge.strokeColor = .white; badge.lineWidth = 3
        badge.position = CGPoint(x: o.size.width * 0.38, y: o.size.height * 0.38); badge.zPosition = 1
        let t = SKLabelNode(fontNamed: "AvenirNext-Heavy"); t.text = "\(n)"; t.fontSize = r * 1.2; t.fontColor = .white
        t.verticalAlignmentMode = .center; badge.addChild(t)
        o.addChild(badge)
    }

    private func showNumber(_ n: Int) {
        numberArt?.removeFromParent(); numberArt = nil
        if n > 0, let tex = Self.candidate("count_number_\(n)") {
            let s = SKSpriteNode(texture: tex); s.size = CGSize(width: numberLabel.fontSize * 1.4, height: numberLabel.fontSize * 1.4)
            s.position = L.number; s.zPosition = 200; addChild(s); numberArt = s; numberLabel.text = ""
        } else {
            numberLabel.text = n > 0 ? "\(n)" : ""
        }
        guard n > 0, !CalmMotion.enabled else { return }
        let shown: SKNode = numberArt.map { $0 as SKNode } ?? numberLabel
        shown.run(.sequence([.scale(to: 1.25, duration: 0.1), .scale(to: 1, duration: 0.15)]))
    }

    private func finishRound(last n: Int) {
        nextRoundPending = true
        // the last number once, then a cheer: one ordered sequence, never overlapping
        Phonics.shared.play([.line(CountingAdventure.words[n]), .line(FeedbackVoice.pick(FeedbackVoice.trip))])
        Sfx.tada(); Burst.emit(.stars, at: CGPoint(x: L.basket.midX, y: L.basket.maxY), in: self, count: CalmMotion.enabled ? 0 : 20)
        MascotEvent.roundComplete.post()
        let d = UserDefaults.standard; d.set(d.integer(forKey: "counting.rounds") + 1, forKey: "counting.rounds")
        run(.wait(forDuration: 4.5)) { [weak self] in
            guard let self, self.nextRoundPending else { return }
            self.roundIndex += 1
            self.startRound()
        }
    }

    /// "Count with me": the basket is counted aloud again with the recorded numbers, one bounce per object.
    private func countWithMe() {
        Haptics.tap()
        guard round.count > 0 else { announce(); return }
        Phonics.shared.play(round.spokenCount.map { Phonics.Step.line($0) })
        guard !CalmMotion.enabled else { return }
        for (k, id) in round.counted.enumerated() {
            items[id]?.run(.sequence([.wait(forDuration: 0.75 * Double(k)), .scale(by: 1.25, duration: 0.12), .scale(by: 0.8, duration: 0.15)]))
        }
    }

    // MARK: Buttons

    override func handleTap(at p: CGPoint) -> Bool {
        let r = L.buttonSide * 0.6
        if hypot(p.x - L.resetButton.x, p.y - L.resetButton.y) < r { restartRound(); return true }
        if hypot(p.x - L.repeatButton.x, p.y - L.repeatButton.y) < r { countWithMe(); return true }
        return false
    }
}
