import SpriteKit
import UIKit

private let ink = UIColor(red: 0.45, green: 0.33, blue: 0.70, alpha: 1)

// MARK: - The Wonder Machine
/// A physics marble machine. Press GO to release marbles from the hopper; they roll down ramps
/// (tap a ramp to flip it and change the route), spin the paddle wheel (which turns the gears),
/// ring the bell, and land in the bucket. Ten marbles in the bucket tips it for a confetti party.
final class WonderMachineScene: PlaygroundScene, SKPhysicsContactDelegate {
    private var ramps: [SKShapeNode] = []
    private var wheel = SKNode()
    private var gears: [SKSpriteNode] = []
    private var bell = SKShapeNode()
    private var goButton = SKNode()
    private var bucketRect = CGRect.zero
    private var bucketLabel = SKLabelNode()
    private var marbles: [SKShapeNode] = []
    private var inBucket = 0
    private var bucketNode = SKShapeNode()
    private var lights: [SKShapeNode] = []                                // phase 2: one light per marble caught (10 = party)
    private let marbleCat: UInt32 = 1, bellCat: UInt32 = 2

    override func setUp() {
        backdrop("machine_bg", top: UIColor(red: 0.9, green: 0.92, blue: 1, alpha: 1), bottom: UIColor(red: 0.98, green: 0.95, blue: 0.9, alpha: 1))
        physicsWorld.gravity = CGVector(dx: 0, dy: -9)
        physicsWorld.contactDelegate = self
        let W = size.width, H = size.height
        // hopper + GO button
        let hopper = SKShapeNode(path: { let p = UIBezierPath(); p.move(to: CGPoint(x: -60, y: 40)); p.addLine(to: CGPoint(x: -18, y: -30)); p.addLine(to: CGPoint(x: 18, y: -30)); p.addLine(to: CGPoint(x: 60, y: 40)); return p.cgPath }())
        hopper.strokeColor = ink; hopper.lineWidth = 8; hopper.fillColor = UIColor.white.withAlphaComponent(0.5)
        hopper.position = CGPoint(x: -W * 0.3, y: H * 0.36)
        addChild(hopper)
        goButton.position = CGPoint(x: W * 0.3, y: H * 0.38)
        let g = SKShapeNode(circleOfRadius: 46); g.fillColor = UIColor(red: 0.7, green: 0.92, blue: 0.76, alpha: 1); g.strokeColor = .white; g.lineWidth = 6
        goButton.addChild(g)
        let gl = SKLabelNode(fontNamed: "AvenirNext-Heavy"); gl.text = "GO"; gl.fontSize = 34; gl.fontColor = UIColor(red: 0.25, green: 0.45, blue: 0.35, alpha: 1); gl.verticalAlignmentMode = .center
        goButton.addChild(gl); goButton.zPosition = 50
        addChild(goButton)
        // zig-zag ramps (tap to flip)
        let rw = W * 0.55
        for i in 0..<4 {
            let r = SKShapeNode(rectOf: CGSize(width: rw, height: 16), cornerRadius: 8)
            r.fillColor = BlockArt.pastel[i]; r.strokeColor = .white; r.lineWidth = 4
            r.position = CGPoint(x: (i % 2 == 0 ? -1 : 1) * W * 0.12, y: H * 0.22 - CGFloat(i) * H * 0.13)
            r.zRotation = (i % 2 == 0 ? -1 : 1) * 0.22
            r.physicsBody = SKPhysicsBody(rectangleOf: CGSize(width: rw, height: 16)); r.physicsBody?.isDynamic = false; r.physicsBody?.friction = 0.2
            addChild(r); ramps.append(r)
        }
        // paddle wheel on a pin
        wheel.position = CGPoint(x: W * 0.3, y: -H * 0.2)
        var bodies: [SKPhysicsBody] = []
        for k in 0..<4 {
            let a = CGFloat(k) * .pi / 4
            let pad = SKShapeNode(rectOf: CGSize(width: 110, height: 12), cornerRadius: 6); pad.fillColor = BlockArt.pastel[k]; pad.strokeColor = .white; pad.zRotation = a
            wheel.addChild(pad)
            let b = SKPhysicsBody(rectangleOf: CGSize(width: 110, height: 12), center: .zero)
            bodies.append(b)
            _ = a
        }
        let hub = SKShapeNode(circleOfRadius: 14); hub.fillColor = .white; hub.strokeColor = ink; hub.lineWidth = 4; wheel.addChild(hub)
        wheel.physicsBody = SKPhysicsBody(circleOfRadius: 55)
        wheel.physicsBody?.mass = 0.4; wheel.physicsBody?.angularDamping = 0.6
        addChild(wheel)
        let pin = SKPhysicsJointPin.joint(withBodyA: wheel.physicsBody!, bodyB: physicsBody ?? { let e = SKPhysicsBody(edgeLoopFrom: CGRect(x: -1, y: -1, width: 2, height: 2)); physicsBody = e; return e }(), anchor: wheel.position)
        physicsWorld.add(pin)
        for (k, pos) in [CGPoint(x: W * 0.12, y: -H * 0.27), CGPoint(x: -W * 0.05, y: -H * 0.2)].enumerated() {
            let gear = SKSpriteNode(texture: FXTexture.symbol("gearshape.fill")); gear.size = CGSize(width: 90 - CGFloat(k) * 20, height: 90 - CGFloat(k) * 20)
            gear.color = BlockArt.pastel[k + 2]; gear.colorBlendFactor = 1; gear.position = pos; gear.zPosition = -5
            addChild(gear); gears.append(gear)
        }
        // bell
        bell = SKShapeNode(circleOfRadius: 30); bell.fillColor = UIColor(red: 1, green: 0.86, blue: 0.45, alpha: 1); bell.strokeColor = .white; bell.lineWidth = 5
        bell.position = CGPoint(x: -W * 0.36, y: -H * 0.12)
        bell.physicsBody = SKPhysicsBody(circleOfRadius: 30); bell.physicsBody?.isDynamic = false
        bell.physicsBody?.categoryBitMask = bellCat; bell.physicsBody?.contactTestBitMask = marbleCat
        addChild(bell)
        // bucket
        bucketRect = CGRect(x: -W * 0.2, y: -H * 0.47, width: W * 0.4, height: H * 0.1)
        // the bucket is drawn around its own centre so it can bounce and tip without moving off its rim
        let bucket = SKShapeNode(rect: CGRect(x: -bucketRect.width / 2, y: -bucketRect.height / 2, width: bucketRect.width, height: bucketRect.height), cornerRadius: 20)
        bucket.fillColor = UIColor.white.withAlphaComponent(0.6); bucket.strokeColor = ink; bucket.lineWidth = 6
        bucket.position = CGPoint(x: bucketRect.midX, y: bucketRect.midY); addChild(bucket); bucketNode = bucket
        // ten lights along the rim: each marble caught lights the next one
        let gap = min(bucketRect.width / 10, 34)
        for k in 0..<WonderMachineLogic.goal {
            let l = SKShapeNode(circleOfRadius: gap * 0.3); l.fillColor = UIColor.white.withAlphaComponent(0.7); l.strokeColor = ink.withAlphaComponent(0.35); l.lineWidth = 2
            l.position = CGPoint(x: bucketRect.midX + (CGFloat(k) - 4.5) * gap, y: bucketRect.maxY + gap * 0.55); l.zPosition = 6
            addChild(l); lights.append(l)
        }
        let floorBody = SKNode(); floorBody.physicsBody = SKPhysicsBody(edgeLoopFrom: CGRect(x: -W / 2, y: -H / 2 + 6, width: W, height: H * 2))
        addChild(floorBody)
        bucketLabel = label("0", size: 44, at: CGPoint(x: 0, y: bucketRect.midY))
    }

    override func afterSetUp() { Phonics.shared.say("Press go to start the wonder machine!") }

    override func handleTap(at p: CGPoint) -> Bool {
        if hypot(p.x - goButton.position.x, p.y - goButton.position.y) < 56 { release(); return true }
        if let r = ramps.first(where: { $0.contains(p) || hypot($0.position.x - p.x, $0.position.y - p.y) < 50 }) {
            r.run(.rotate(toAngle: -r.zRotation, duration: 0.25, shortestUnitArc: true)); Sfx.click(); return true
        }
        if bell.contains(p) { ring(); return true }
        return false
    }

    private func release() {
        Sfx.whoosh(); goButton.run(.sequence([.scale(to: 0.85, duration: 0.08), .scale(to: 1, duration: 0.12)]))
        for k in 0..<6 {
            run(.wait(forDuration: Double(k) * 0.25)) { [weak self] in
                guard let self else { return }
                let m = SKShapeNode(circleOfRadius: 14); m.fillColor = BlockArt.pastel[k % 5]; m.strokeColor = .white; m.lineWidth = 3
                m.position = CGPoint(x: -self.size.width * 0.3 + .random(in: -8...8), y: self.size.height * 0.34)
                m.physicsBody = SKPhysicsBody(circleOfRadius: 14); m.physicsBody?.restitution = 0.45; m.physicsBody?.mass = 0.05
                m.physicsBody?.categoryBitMask = self.marbleCat; m.physicsBody?.contactTestBitMask = self.bellCat
                m.zPosition = 5
                self.addChild(m); self.marbles.append(m)
                Sfx.pop()
            }
        }
    }

    func didBegin(_ contact: SKPhysicsContact) {
        if contact.bodyA.categoryBitMask == bellCat || contact.bodyB.categoryBitMask == bellCat { ring() }
    }

    private func ring() {
        guard bell.action(forKey: "ring") == nil else { return }
        Sfx.chime(Int.random(in: 80...88))
        Burst.emit(.sparkles, at: bell.position, in: self, count: 8)        // phase 2: the bell sparkles when it rings
        bell.run(.sequence([.rotate(toAngle: 0.3, duration: 0.06), .rotate(toAngle: -0.3, duration: 0.1), .rotate(toAngle: 0, duration: 0.06)]), withKey: "ring")
    }

    override func step(_ dt: TimeInterval) {
        let spin = wheel.zRotation
        for (k, g) in gears.enumerated() { g.zRotation = spin * (k == 0 ? -1.6 : 2.2) }
        for m in marbles where m.userData == nil && bucketRect.contains(m.position) {
            m.userData = NSMutableDictionary(dictionary: ["in": true])
            inBucket += 1
            bucketLabel.text = "\(inBucket)"
            Phonics.shared.count(min(10, inBucket))
            lightUp(WonderMachineLogic.lit(inBucket))
            if WonderMachineLogic.isParty(inBucket) { party() }
        }
        marbles.removeAll { m in if m.position.y < -size.height { m.removeFromParent(); return true }; return false }
    }

    /// Phase 2 (ChatGPT flagship review): the next rim light comes on and the bucket gives a little bounce for the marble.
    private func lightUp(_ n: Int) {
        for (k, l) in lights.enumerated() { l.fillColor = k < n ? PlayArt.gold : UIColor.white.withAlphaComponent(0.7) }
        guard !CalmMotion.enabled else { return }
        if n > 0, n <= lights.count { lights[n - 1].run(.sequence([.scale(to: 1.5, duration: 0.1), .scale(to: 1, duration: 0.15)])) }
        bucketNode.run(.sequence([.scale(to: 1.03, duration: 0.08), .scale(to: 1, duration: 0.12)]))
    }

    /// The wow beat: the bucket tips, a present rises out of it (80% -> 100%, about a fifth of the width) with sparkles
    /// drifting round it for two seconds, then everything resets for the next ten.
    private func reveal() {
        let side = min(size.width * WonderMachineLogic.prizeShare, size.height * 0.3)
        let gift = PlayArt.sprite("obj_present", standIn: "🎁", side: side); gift.zPosition = 40
        gift.position = CGPoint(x: bucketRect.midX, y: bucketRect.maxY + side * 0.55); addChild(gift)
        let band = CGRect(x: gift.position.x - side, y: gift.position.y - side * 0.6, width: side * 2, height: side * 1.2)
        if CalmMotion.enabled {
            gift.run(.sequence([.wait(forDuration: WonderMachineLogic.revealHold), .fadeOut(withDuration: 0.3), .removeFromParent()])); return
        }
        bucketNode.run(.sequence([.rotate(toAngle: 0.22, duration: 0.25), .wait(forDuration: 0.4), .rotate(toAngle: 0, duration: 0.3)]))
        gift.setScale(0.8); gift.alpha = 0
        gift.run(.sequence([.group([.fadeIn(withDuration: 0.2), .moveBy(x: 0, y: side * 0.25, duration: 0.5), .scale(to: 1, duration: 0.5)]),
                            .run { [weak self] in if let self { WorldFX.play(.stars, in: self, band: band, seconds: WonderMachineLogic.revealHold) } },
                            .wait(forDuration: WonderMachineLogic.revealHold), .fadeOut(withDuration: 0.4), .removeFromParent()]))
    }

    private func party() {
        inBucket = 0; bucketLabel.text = "0"; lightUp(0); reveal()
        Sfx.tada(); Phonics.shared.say("Ten marbles! Hooray!")
        for k in 0..<6 { run(.wait(forDuration: Double(k) * 0.2)) { [weak self] in
            guard let self else { return }
            Burst.emit(.stars, at: CGPoint(x: .random(in: -150...150), y: .random(in: -100...200)), in: self, count: 22) } }
        let old = marbles; marbles = []
        old.forEach { $0.run(.sequence([.fadeOut(withDuration: 0.6), .removeFromParent()])) }
    }
}

// MARK: - Enchanted Animal Kingdom
/// A jungle full of animals to pick up, feed and play with. Drop an animal into the waterfall pool for a
/// splash; tap the bushes for peekaboo surprises; tap the sun to make it night (fireflies!) and the moon
/// to wake everyone up again.
final class AnimalKingdomScene: PlaygroundScene {
    private var pool: PlayTarget!
    private var bushes: [SKSpriteNode] = []
    private var hiddenAnimals = ["🐯", "🐻", "🦊", "🐨"]
    private var sky = SKSpriteNode()
    private var night = false
    private var flies: [SKSpriteNode] = []

    override func setUp() {
        backdrop("kingdom_bg", top: UIColor(red: 0.8, green: 0.94, blue: 0.86, alpha: 1), bottom: UIColor(red: 0.9, green: 0.97, blue: 0.84, alpha: 1))
        let W = size.width, H = size.height
        let fall = SKSpriteNode(texture: FXTexture.beam); fall.size = CGSize(width: W * 0.22, height: H * 0.4)
        fall.color = UIColor(red: 0.7, green: 0.88, blue: 1, alpha: 1); fall.colorBlendFactor = 1; fall.zRotation = .pi
        fall.position = CGPoint(x: W * 0.28, y: -H * 0.02); fall.zPosition = -10
        addChild(fall)
        let poolRect = CGRect(x: W * 0.05, y: -H * 0.42, width: W * 0.44, height: H * 0.16)
        let water = SKShapeNode(rect: poolRect, cornerRadius: 50); water.fillColor = UIColor(red: 0.7, green: 0.88, blue: 1, alpha: 1); water.strokeColor = .white; water.lineWidth = 6
        water.zPosition = -5; addChild(water)
        pool = PlayTarget(rect: poolRect.insetBy(dx: 0, dy: -30), accepts: { $0.isCreature })
        playground.addTarget(pool)
        let foam = SKEmitterNode(); foam.particleTexture = FXTexture.bubble; foam.particleBirthRate = 6; foam.particleLifetime = 1.6
        foam.particleSpeed = 30; foam.emissionAngle = .pi / 2; foam.emissionAngleRange = 1; foam.particleScale = 0.3; foam.particleAlphaSpeed = -0.5
        foam.position = CGPoint(x: W * 0.28, y: -H * 0.27); foam.zPosition = -4
        addChild(foam)
        for (k, x) in [-0.38, -0.12].enumerated() {
            let b = SKSpriteNode(texture: FXTexture.cartoon("🌳", size: 260)); b.size = CGSize(width: W * 0.3, height: W * 0.3)
            b.position = CGPoint(x: W * x, y: H * 0.12 + CGFloat(k) * 20); b.zPosition = 30; b.name = "bush"
            addChild(b); bushes.append(b)
        }
        sky = SKSpriteNode(texture: FXTexture.cartoon("☀️", size: 200)); sky.size = CGSize(width: 90, height: 90)
        sky.position = CGPoint(x: W * 0.36, y: H * 0.36); sky.zPosition = 40
        addChild(sky)
        let sz = min(W, H) * 0.16
        let animals: [(String, String, PlayBehaviour)] = [("lion", "🦁", .eater), ("elephant", "🐘", .eater), ("giraffe", "🦒", .creature),
                                                         ("monkey", "🐵", .eater), ("zebra", "🦓", .creature), ("parrot", "🦜", .flyer)]
        for (k, a) in animals.enumerated() {
            playground.add(PlayObject(word: a.0, art: a.1, behaviour: a.2, size: sz), at: CGPoint(x: -W * 0.4 + CGFloat(k % 3) * sz * 1.2, y: -H * 0.2 + CGFloat(k / 3) * sz * 1.2))
        }
        for (k, f) in [("banana", "🍌"), ("apple", "🍎"), ("leaves", "🌿")].enumerated() {
            playground.add(PlayObject(word: f.0, art: f.1, behaviour: .food, size: sz * 0.7), at: CGPoint(x: -W * 0.1 + CGFloat(k) * sz * 0.8, y: H * 0.3))
        }
        playground.add(PlayObject(word: "ball", art: "⚽", behaviour: .ball, size: sz * 0.7), at: CGPoint(x: 0, y: 0))
    }

    override func afterSetUp() { Phonics.shared.say("Welcome to the animal kingdom!") }

    override func handleTap(at p: CGPoint) -> Bool {
        if sky.contains(p) {
            night.toggle()
            sky.texture = FXTexture.cartoon(night ? "🌙" : "☀️", size: 200)
            Sfx.chime(night ? 72 : 84)
            Phonics.shared.say(night ? "Goodnight, animals!" : "Good morning!")
            setNight(night)
            return true
        }
        if let b = bushes.first(where: { $0.contains(p) }) {
            if Phase5Polish.reactions[gameID ?? ""] != nil { b.phase5React(gameID) }   // phase 5: the bush peeks and tilts
            else { b.run(.sequence([.rotate(toAngle: 0.1, duration: 0.08), .rotate(toAngle: -0.1, duration: 0.1), .rotate(toAngle: 0, duration: 0.08)])) }
            Sfx.squeak()
            if let art = hiddenAnimals.popLast() {
                let names = ["🐯": "tiger", "🐻": "bear", "🦊": "fox", "🐨": "koala"]
                let o = PlayObject(word: names[art] ?? "friend", art: art, behaviour: .creature, size: min(size.width, size.height) * 0.15)
                playground.add(o, at: CGPoint(x: b.position.x, y: b.position.y - 40))
                o.physicsBody?.applyImpulse(CGVector(dx: 0, dy: 30))
                Phonics.shared.say("Peekaboo! A \(o.word)!")
                if PlayMilestone.allFound(hiddenLeft: hiddenAnimals.count) {      // last hidden friend found: one gentle celebration
                    run(.wait(forDuration: 1.4)) { [weak self] in
                        guard let self else { return }
                        Sfx.tada(); Burst.emit(.stars, at: b.position, in: self, count: PlayMilestone.burst(calm: CalmMotion.enabled))
                        Phonics.shared.say("You found everyone hiding! Hooray!")
                    }
                }
            }
            return true
        }
        return false
    }

    private func setNight(_ on: Bool) {
        let tint = childNode(withName: "nightTint") as? SKSpriteNode ?? {
            let n = SKSpriteNode(color: UIColor(red: 0.35, green: 0.35, blue: 0.6, alpha: 1), size: size); n.name = "nightTint"; n.zPosition = 35; n.alpha = 0; addChild(n); return n }()
        tint.run(.fadeAlpha(to: on ? 0.35 : 0, duration: 0.8))
        flies.forEach { $0.removeFromParent() }; flies = []
        guard on else { return }
        for _ in 0..<16 {
            let f = SKSpriteNode.glow(color: UIColor(red: 1, green: 0.95, blue: 0.6, alpha: 1), radius: 10)
            f.position = CGPoint(x: .random(in: -size.width / 2...size.width / 2), y: .random(in: -size.height / 3...size.height / 3)); f.zPosition = 36
            f.run(.repeatForever(.sequence([.moveBy(x: .random(in: -40...40), y: .random(in: -30...30), duration: 1.5), .fadeAlpha(to: 0.3, duration: 0.5), .fadeAlpha(to: 1, duration: 0.5)])))
            addChild(f); flies.append(f)
        }
    }

    override func playgroundDropped(_ o: PlayObject, into target: PlayTarget) {
        Sfx.splash(); Burst.emit(.bubbles, at: o.position, in: playground, count: 14)
        Phonics.shared.say("Splish splash! The \(o.word) is swimming!")
    }
    override func playgroundFed(_ food: PlayObject, to eater: PlayObject) { Phonics.shared.say("Yum! The \(eater.word) ate the \(food.word)!") }
}

// MARK: - Dinosaur Nursery
/// Three eggs in the nest: tap each a few times to hatch a baby dinosaur. Babies are hungry — drag leaves
/// and melon to their mouths. Drop a baby into the bubble bath for a wash; throw them the ball.
/// When every egg has hatched, Mummy Dino lays new eggs.
final class DinoNurseryScene: PlaygroundScene {
    private var bath: PlayTarget!
    private var hatched = 0
    private var eggsRestUntil: TimeInterval = 0                 // DinoNurseryPolish.hold: the hatch is enjoyed first

    // VoiceOver: every finger action has a named action (tap an egg, feed, bath, ball), and the summary says how far along.
    // SwiftUI reads the summary and action names when the host first draws, BEFORE didMove(to:) builds the playground,
    // so these must not unwrap it (native run 50228649828: Dino Nursery crashed on opening, in Release too).
    private var objects: [PlayObject] { playground?.objects ?? [] }
    private var eggs: [PlayObject] { objects.filter { if case .egg = $0.behaviour { return true }; return false } }
    private var babies: [PlayObject] { objects.filter { if case .eater = $0.behaviour { return true }; return false } }
    override var accessibilitySummary: String {
        let left = eggs.count
        return "Dinosaur Nursery. \(hatched) of 3 babies hatched" + (left > 0 ? ", \(left) \(left == 1 ? "egg" : "eggs") still to tap." : ". Feed them and give them a bath.")
    }
    override var accessibilityActionNames: [String] {
        var names: [String] = []
        if !eggs.isEmpty { names.append("Tap an egg") }
        if !babies.isEmpty {
            if objects.contains(where: \.isFood) { names.append("Feed a baby") }
            if babies.contains(where: { $0.inTarget !== bath }) { names.append("Bath time") }
        }
        names.append("Bounce the ball")
        return names
    }
    override func performAccessibilityAction(_ name: String) {
        switch name {
        case "Tap an egg": if let e = eggs.first { playground.tap(e) }
        case "Feed a baby":
            if let food = playground.objects.first(where: \.isFood), let baby = babies.first { playground.feed(food, to: baby) }
        case "Bath time": if let baby = babies.first(where: { $0.inTarget !== bath }) { playground.place(baby, into: bath) }
        case "Bounce the ball": if let ball = playground.objects.first(where: { $0.word == "ball" }) { playground.tap(ball) }
        default: break
        }
    }

    override func setUp() {
        backdrop("dinonursery_bg", top: UIColor(red: 1, green: 0.94, blue: 0.84, alpha: 1), bottom: UIColor(red: 0.88, green: 0.96, blue: 0.84, alpha: 1))
        let W = size.width, H = size.height
        let nest = SKShapeNode(ellipseOf: CGSize(width: W * 0.6, height: H * 0.1)); nest.fillColor = UIColor(red: 0.93, green: 0.82, blue: 0.62, alpha: 1); nest.strokeColor = .white; nest.lineWidth = 6
        nest.position = CGPoint(x: -W * 0.1, y: -H * 0.05); nest.zPosition = -5; addChild(nest)
        let tubRect = CGRect(x: W * 0.12, y: -H * 0.43, width: W * 0.36, height: H * 0.13)
        let tub = SKShapeNode(rect: tubRect, cornerRadius: 40); tub.fillColor = UIColor(red: 0.8, green: 0.92, blue: 1, alpha: 1); tub.strokeColor = .white; tub.lineWidth = 6; tub.zPosition = -5
        addChild(tub)
        bath = PlayTarget(rect: tubRect.insetBy(dx: 0, dy: -30), accepts: { $0.isCreature })
        playground.addTarget(bath)
        let sz = min(W, H) * 0.17
        for f in [("leaves", "🌿"), ("melon", "🍉"), ("leaves", "🌿")].enumerated() {
            playground.add(PlayObject(word: f.element.0, art: f.element.1, behaviour: .food, size: sz * 0.6), at: CGPoint(x: -W * 0.4 + CGFloat(f.offset) * sz * 0.7, y: -H * 0.3))
        }
        playground.add(PlayObject(word: "ball", art: "🏐", behaviour: .ball, size: sz * 0.6), at: CGPoint(x: W * 0.3, y: H * 0.2))
    }

    override func afterSetUp() { layEggs() }

    private func layEggs() {
        hatched = 0
        let sz = min(size.width, size.height) * 0.17
        for k in 0..<3 {
            // three different babies (bundled obj_baby_* art), each from its own egg (dino_egg_* when supplied,
            // otherwise the shared egg with its own gentle tint so the three eggs look different)
            let babies = ["baby_longneck", "baby_trex", "baby_triceratops"]
            let o = PlayObject(word: "egg", art: "🥚", behaviour: .egg(taps: 3, hatchInto: babies[k]), size: sz, tags: ["egg"])
            if let t = ArtLoader.texture(["dino_egg_spotty", "dino_egg_stripy", "dino_egg_dotty"][k]) { o.texture = t; o.baseTexture = t }
            else { o.color = [UIColor(red: 0.75, green: 0.95, blue: 0.80, alpha: 1), UIColor(red: 1.0, green: 0.85, blue: 0.70, alpha: 1), UIColor(red: 0.85, green: 0.80, blue: 1.0, alpha: 1)][k]; o.colorBlendFactor = 0.35 }
            playground.add(o, at: CGPoint(x: -size.width * 0.3 + CGFloat(k) * sz * 1.1, y: -size.height * 0.02))
        }
        Phonics.shared.say("Tap the eggs to help them hatch!")
    }

    /// While a new baby says hello, the other eggs rest: a tap only twinkles (DinoNurseryPolish.hold).
    override func handleTap(at p: CGPoint) -> Bool {
        guard DinoNurseryPolish.eggsRest(now: t, until: eggsRestUntil),
              let e = eggs.first(where: { hypot($0.position.x - p.x, $0.position.y - p.y) < $0.size.width * 0.6 }) else { return false }
        Burst.emit(.sparkles, at: e.position, in: self, count: CalmMotion.enabled ? 0 : 3)
        return true
    }

    override func playgroundHatched(_ o: PlayObject) {
        hatched += 1
        o.colorBlendFactor = 0                                                     // the baby keeps its own colours
        hatchWow(o)
        ArtLoader.play("\(o.art)_happy", on: o)
        Sfx.fx(.dinoRoar, volume: 0.7)                                            // a tiny baby-dinosaur roar (dinosaurs only)
        run(.wait(forDuration: 1.1)) { Phonics.shared.say("Hello, baby dinosaur!") }   // after the roar, never over it
        if PlayMilestone.allHatched(hatched, of: 3) {                              // every egg hatched: celebrate, then new eggs later
            run(.wait(forDuration: 1.4)) { [weak self] in
                guard let self else { return }
                Sfx.tada(); Burst.emit(.hearts, at: CGPoint(x: -self.size.width * 0.1, y: 0), in: self, count: PlayMilestone.burst(calm: CalmMotion.enabled))
                Phonics.shared.say("All the babies have hatched! Welcome, little dinosaurs!")
            }
            run(.wait(forDuration: 20)) { [weak self] in self?.layEggs() }
        }
    }

    /// Wow (ChatGPT review): the baby rises out of its shell and stretches as it says hello; the other eggs rest.
    /// Reduce Motion: no rise or stretch, the baby glows in softly instead.
    private func hatchWow(_ o: PlayObject) {
        let P = DinoNurseryPolish.self
        eggsRestUntil = t + P.hold
        guard !CalmMotion.enabled else {
            o.alpha = 0.6; o.run(.fadeAlpha(to: 1, duration: 0.4))
            return
        }
        let up = o.size.height * P.rise
        o.run(.sequence([.group([.moveBy(x: 0, y: up, duration: 0.3), .scaleX(to: 1 - P.stretch / 2, y: 1 + P.stretch, duration: 0.3)]),
                         .scale(to: 1, duration: 0.25), .moveBy(x: 0, y: -up, duration: 0.3)]))
    }
    override func playgroundFed(_ food: PlayObject, to eater: PlayObject) {
        Sfx.fx(.munch)
        if !ArtLoader.play("\(eater.art)_eat", on: eater) { eater.run(.sequence([.scaleX(to: 1.08, y: 0.94, duration: 0.1), .scale(to: 1, duration: 0.15)])) }
        Phonics.shared.say("Munch munch! Yummy \(food.word)!")
    }
    override func playgroundDropped(_ o: PlayObject, into target: PlayTarget) {
        Sfx.fx(.splash); Burst.emit(.foam, at: o.position, in: playground, count: 16)
        Burst.emit(.bubbles, at: o.position, in: playground, count: CalmMotion.enabled ? 0 : 10)
        ArtLoader.play("\(o.art)_happy", on: o)
        Phonics.shared.say("Bath time! Rub a dub dub!")
    }
}

// MARK: - Ocean Paradise
/// Zero-gravity underwater playground: fish, a dolphin, a turtle and an octopus swim around; drag them,
/// feed them, tap the treasure chest for sparkles, and tap the water anywhere for bubbles.
final class OceanParadiseScene: PlaygroundScene {
    override func setUp() {
        backdrop("ocean_bg", top: UIColor(red: 0.72, green: 0.9, blue: 1, alpha: 1), bottom: UIColor(red: 0.55, green: 0.8, blue: 0.95, alpha: 1))
        physicsWorld.gravity = .zero
        let W = size.width, H = size.height
        let sand = SKShapeNode(ellipseOf: CGSize(width: W * 1.4, height: H * 0.2)); sand.fillColor = UIColor(red: 1, green: 0.93, blue: 0.8, alpha: 1); sand.strokeColor = .clear
        sand.position = CGPoint(x: 0, y: -H * 0.5); sand.zPosition = -20; addChild(sand)
        for k in 0..<3 {
            let weed = SKSpriteNode(texture: FXTexture.cartoon("🌿", size: 200)); weed.size = CGSize(width: 90, height: 120)
            weed.position = CGPoint(x: -W * 0.4 + CGFloat(k) * W * 0.4, y: -H * 0.38); weed.zPosition = -15
            weed.run(.repeatForever(.sequence([.rotate(toAngle: 0.12, duration: 1.4), .rotate(toAngle: -0.12, duration: 1.4)])))
            addChild(weed)
        }
        let bubbles = SKEmitterNode(); bubbles.particleTexture = FXTexture.bubble; bubbles.particleBirthRate = 3; bubbles.particleLifetime = 6
        bubbles.particlePositionRange = CGVector(dx: W, dy: 0); bubbles.particleSpeed = 60; bubbles.emissionAngle = .pi / 2; bubbles.particleScale = 0.25; bubbles.particleScaleRange = 0.15
        bubbles.position = CGPoint(x: 0, y: -H / 2); bubbles.zPosition = -10
        addChild(bubbles)
        let sz = min(W, H) * 0.16
        let sea: [(String, String, PlayBehaviour)] = [("fish", "🐠", .swimmer), ("fish", "🐟", .swimmer), ("dolphin", "🐬", .eater), ("turtle", "🐢", .swimmer),
                                                     ("octopus", "🐙", .swimmer), ("crab", "🦀", .swimmer), ("treasure chest", "🎁", .tapper(.erupt))]
        for (k, a) in sea.enumerated() {
            playground.add(PlayObject(word: a.0, art: a.1, behaviour: a.2, size: a.0 == "treasure chest" ? sz * 1.1 : sz),
                           at: CGPoint(x: .random(in: -W * 0.35...W * 0.35), y: k == 6 ? -H * 0.32 : .random(in: -H * 0.2...H * 0.3)))
        }
        playground.add(PlayObject(word: "fish food", art: "🦐", behaviour: .food, size: sz * 0.6), at: CGPoint(x: W * 0.3, y: H * 0.3))
    }
    private var met: Set<String> = []
    private var celebrated = false
    override func afterSetUp() { Phonics.shared.say("Splash! Let's explore the ocean!") }
    override func emptyTap(at p: CGPoint) { Burst.emit(.bubbles, at: p, in: self, count: 12); Sfx.fx(.bubbles) }
    /// Saying hello (a tap) to every sea friend is the gentle milestone: one celebration, then free play carries on.
    override func playgroundTapped(_ o: PlayObject) {
        if PlayMilestone.seaFriends.contains(o.word) { o.phase5React(gameID) }   // phase 5: the sea friend wiggles and blows bubbles
        guard PlayMilestone.seaFriends.contains(o.word), met.insert(o.word).inserted, !celebrated,
              PlayMilestone.everyoneMet(met, of: PlayMilestone.seaFriends) else { return }
        celebrated = true
        run(.wait(forDuration: 1.2)) { [weak self] in
            guard let self else { return }
            Sfx.tada(); Burst.emit(.bubbles, at: .zero, in: self, count: PlayMilestone.burst(calm: CalmMotion.enabled))
            Phonics.shared.say("You said hello to every sea friend! Hooray!")
        }
    }
    override func playgroundFed(_ food: PlayObject, to eater: PlayObject) { Phonics.shared.say("Yum! The \(eater.word) loves fish food!") }
}

// MARK: - Magical Train Journey
/// Tap the engine to go or stop. The lever switches between the big loop and the little loop (the switch
/// happens at the station). Stop at the bottom station and tap the waiting animals to hop aboard; stop at
/// the top station (big loop) and tap the train to let them off at the farm. Through the tunnel we go!
final class TrainJourneyScene: PlaygroundScene {
    private var outer = (a: CGFloat(0), b: CGFloat(0), c: CGPoint.zero)
    private var inner = (a: CGFloat(0), b: CGFloat(0), c: CGPoint.zero)
    private var useInner = false, nextInner = false
    private var theta = -CGFloat.pi / 2
    private var trainSpeed: CGFloat = 0, running = false
    private var cars: [SKSpriteNode] = []
    private var riders: [[SKSpriteNode]] = [[], []]
    private var waiting: [SKSpriteNode] = []
    private var lever = SKNode()
    private var dropped = 0
    private var lastPuff: TimeInterval = 0                         // phase 2: steam while the train runs

    override func setUp() {
        backdrop("train_bg", top: UIColor(red: 0.82, green: 0.93, blue: 1, alpha: 1), bottom: UIColor(red: 0.84, green: 0.95, blue: 0.82, alpha: 1))
        physicsWorld.gravity = .zero
        let W = size.width, H = size.height
        outer = (W * 0.42, H * 0.3, CGPoint(x: 0, y: 0))
        inner = (W * 0.24, H * 0.16, CGPoint(x: 0, y: -H * 0.3 + H * 0.16))
        for (lp, col) in [(outer, UIColor(red: 0.9, green: 0.8, blue: 0.68, alpha: 1)), (inner, UIColor(red: 0.84, green: 0.76, blue: 0.95, alpha: 1))] {
            let tr = SKShapeNode(ellipseOf: CGSize(width: lp.a * 2, height: lp.b * 2)); tr.position = lp.c
            tr.strokeColor = col; tr.lineWidth = 16; tr.fillColor = .clear; tr.zPosition = -10
            addChild(tr)
        }
        // stations, tunnel, scenery
        _ = label("🏡", size: 50, at: CGPoint(x: 0, y: -outer.b - 50))
        _ = label("🌾", size: 50, at: CGPoint(x: 0, y: outer.b + 50))
        let tunnel = SKShapeNode(rect: CGRect(x: -outer.a - 40, y: -60, width: 80, height: 120), cornerRadius: 40)
        tunnel.fillColor = UIColor(red: 0.8, green: 0.9, blue: 0.82, alpha: 1); tunnel.strokeColor = .white; tunnel.lineWidth = 6; tunnel.zPosition = 30
        addChild(tunnel)
        for k in 0..<4 {
            let tree = SKSpriteNode(texture: FXTexture.cartoon("🌳", size: 200)); tree.size = CGSize(width: 70, height: 70)
            tree.position = CGPoint(x: CGFloat(k - 2) * 60 + 30, y: CGFloat(k % 2) * 40 + 20); tree.zPosition = -5
            addChild(tree)
        }
        for (k, art) in ["🚂", "🚃", "🚃"].enumerated() {
            let c = SKSpriteNode(texture: FXTexture.cartoon(art, size: 200)); c.size = CGSize(width: 76, height: 76); c.zPosition = 10 - CGFloat(k)
            addChild(c); cars.append(c)
        }
        for (k, a) in ["🐰", "🐷", "🐮", "🐔"].enumerated() {
            let n = SKSpriteNode(texture: FXTexture.cartoon(a, size: 160)); n.size = CGSize(width: 56, height: 56)
            n.position = CGPoint(x: -90 + CGFloat(k) * 50, y: -outer.b - 110); n.zPosition = 20
            n.run(.repeatForever(.sequence([.moveBy(x: 0, y: 8, duration: 0.4 + Double(k) * 0.05), .moveBy(x: 0, y: -8, duration: 0.4)])))
            addChild(n); waiting.append(n)
        }
        lever.position = CGPoint(x: W * 0.38, y: -H * 0.38)
        let base = SKShapeNode(circleOfRadius: 40); base.fillColor = .white; base.strokeColor = ink; base.lineWidth = 5; lever.addChild(base)
        let arm = SKShapeNode(rectOf: CGSize(width: 12, height: 60), cornerRadius: 6); arm.fillColor = ink; arm.position = CGPoint(x: 0, y: 20); arm.name = "arm"; arm.zRotation = 0.5
        lever.addChild(arm); lever.zPosition = 40
        addChild(lever)
    }

    override func afterSetUp() { Phonics.shared.say("All aboard! Tap the engine to go.") }

    private func point(_ th: CGFloat) -> CGPoint {
        let lp = useInner ? inner : outer
        return CGPoint(x: lp.c.x + cos(th) * lp.a, y: lp.c.y + sin(th) * lp.b)
    }

    override func step(_ dt: TimeInterval) {
        trainSpeed += ((running ? 1.1 : 0) - trainSpeed) * 0.04
        let before = theta
        theta += trainSpeed * CGFloat(dt) * (useInner ? 1.4 : 1)
        // switch loops when passing the station at the bottom (θ = -π/2 + 2πk)
        let crossed = floor((before + .pi / 2) / (2 * .pi)) != floor((theta + .pi / 2) / (2 * .pi))
        if crossed, useInner != nextInner { useInner = nextInner; theta = -.pi / 2 + 0.001 }
        for (k, c) in cars.enumerated() {
            let th = theta - CGFloat(k) * (useInner ? 0.42 : 0.26)
            let p = point(th), q = point(th + 0.01)
            c.position = p
            c.zRotation = atan2(q.y - p.y, q.x - p.x)
            c.xScale = 1; c.yScale = cos(c.zRotation) < 0 ? -1 : 1
        }
        for (w, list) in riders.enumerated() { for (j, r) in list.enumerated() { r.position = CGPoint(x: cars[w + 1].position.x + CGFloat(j) * 12 - 6, y: cars[w + 1].position.y + 30) } }
        // phase 2: the engine chuffs steam while it runs, more often the faster it goes
        let now = CACurrentMediaTime()
        if let every = TrainPolish.puffInterval(speed: trainSpeed), now - lastPuff > every, !CalmMotion.enabled { lastPuff = now; puff(delay: 0) }
    }

    /// One soft steam puff from the engine's chimney (white, about 4% of the width), fading over 0.8 s.
    private func puff(delay: TimeInterval) {
        guard let engine = cars.first else { return }
        let r = size.width * TrainPolish.puffShare / 2
        let p = SKShapeNode(circleOfRadius: r); p.fillColor = UIColor(white: 1, alpha: 0.85); p.strokeColor = .clear; p.zPosition = 30
        p.position = CGPoint(x: engine.position.x, y: engine.position.y + engine.size.height * 0.55); p.alpha = 0; addChild(p)
        p.run(.sequence([.wait(forDuration: delay), .fadeAlpha(to: 0.85, duration: 0.05),
                         .group([.moveBy(x: .random(in: -8...8), y: r * 4, duration: TrainPolish.puffFade), .scale(to: 1.6, duration: TrainPolish.puffFade),
                                 .fadeOut(withDuration: TrainPolish.puffFade)]), .removeFromParent()]))
    }

    private var atBottom: Bool { !running && trainSpeed < 0.15 && abs(sin(theta) + 1) < 0.08 }
    private var atTop: Bool { !running && trainSpeed < 0.15 && !useInner && abs(sin(theta) - 1) < 0.08 }

    override func handleTap(at p: CGPoint) -> Bool {
        if cars[0].contains(p) {
            running.toggle(); Sfx.fx(.trainWhistle)
            if !CalmMotion.enabled { for k in 0..<TrainPolish.tapPuffs { puff(delay: Double(k) * 0.15) } }   // phase 2: three puffs with the whistle
            Phonics.shared.say(running ? "Choo choo! Off we go!" : "Stop!")
            return true
        }
        if hypot(p.x - lever.position.x, p.y - lever.position.y) < 50 {
            nextInner.toggle(); Sfx.click()
            (lever.childNode(withName: "arm"))?.run(.rotate(toAngle: nextInner ? -0.5 : 0.5, duration: 0.2))
            Phonics.shared.say(nextInner ? "Little loop next!" : "Big loop next!")
            return true
        }
        if let a = waiting.first(where: { $0.contains(p) }) {
            guard atBottom, let w = riders.indices.first(where: { riders[$0].count < 2 }) else { a.run(.sequence([.scale(to: 1.2, duration: 0.1), .scale(to: 1, duration: 0.1)])); Sfx.squeak(); return true }
            waiting.removeAll { $0 === a }; a.removeAllActions(); a.zPosition = 15
            riders[w].append(a); Sfx.boing()
            Phonics.shared.say("Hop on!")
            return true
        }
        if cars.dropFirst().contains(where: { $0.contains(p) }), atTop, riders.contains(where: { !$0.isEmpty }) {
            let off = riders.flatMap { $0 }; riders = [[], []]
            for (k, r) in off.enumerated() { r.run(.move(to: CGPoint(x: -60 + CGFloat(dropped % 6 + k) * 44, y: outer.b + 110), duration: 0.4)) }
            dropped += off.count
            Sfx.tada(); Phonics.shared.say("Welcome to the farm!")
            // phase 2 wow: the passengers bounce one after another and a sparkle arc is held over the farm for 2 s
            let farm = CGRect(x: -120, y: outer.b + 60, width: 300, height: 140)
            WorldFX.play(.stars, in: self, band: farm, seconds: TrainPolish.arrivalHold)
            if !CalmMotion.enabled {
                for (k, r) in off.enumerated() {
                    r.run(.sequence([.wait(forDuration: 0.4 + Double(k) * TrainPolish.bounceStagger), .moveBy(x: 0, y: 18, duration: 0.15), .moveBy(x: 0, y: -18, duration: 0.15)]))
                }
            }
            if waiting.isEmpty { run(.wait(forDuration: 3)) { [weak self] in self?.resetAnimals(off) } }
            return true
        }
        return false
    }

    private func resetAnimals(_ list: [SKSpriteNode]) {
        for (k, a) in list.enumerated() { a.run(.move(to: CGPoint(x: -90 + CGFloat(k) * 50, y: -outer.b - 110), duration: 0.6)); waiting.append(a) }
    }
}
