import SpriteKit
import UIKit

/// FUN · `ultimatePoopMachine` · Ultimate Poop Machine, the bespoke flagship (owner, 6 Dec 2026).
/// Drag real food into the hopper (the machine chomps and wobbles), turn the crank with a finger (gears spin, the
/// tummy light fills), a friendly poop plops out of the chute, drag it to the toilet and it swirls away. Three flushes
/// finish a round: a new machine skin rolls in. Rules and layout: Logic/PoopMachineGame.swift (unit-tested).
/// Art: today's bundled candidate art (machine skins, crank, plop, flush, foods); the 3D flagship set in
/// art/handoff/flagship_assets.csv drops in by name (upm_*); its clips play only when complete (playClip).
/// Sound: SampleFX (chomp, gear churn, plop, cartoon toot, toilet flush) with synthesised fallbacks; voice lines in
/// order through Phonics (recordable keys game.ultimatePoopMachine.*); FeedbackVoice celebrates each round.
final class UltimatePoopMachineScene: PlaygroundScene {
    /// Spoken lines (exact words, recordable).
    static let lines: [String: String] = [
        "welcome": "Welcome to the Ultimate Poop Machine! Feed it some yummy food!",
        "more": "Yum! More food, please!",
        "full": "It's full! Turn the crank! Round and round!",
        "tooFull": "I'm too full! Turn the crank first!",
        "plop": "Plop! Out it comes! Drag it to the toilet!",
        "flush": "Whoosh! Bye bye, poop!",
        "round": "Three poops flushed! What a busy machine!",
        "rattle": "Feed me first!",
    ]

    private var game = PoopMachineGame.State()
    private var L: PoopMachineGame.Layout!
    private let machine = SKNode()
    private var body: SKSpriteNode!
    private var crank: SKSpriteNode!
    private var gears: [SKSpriteNode] = []
    private var tummy: [SKShapeNode] = []
    private var toilet: SKSpriteNode!
    private var hopper: PlayTarget!
    private var bowl: PlayTarget!
    private var crankTouch: UITouch?
    private var crankAngle: Double = 0
    private var crankMoved: Double = 0
    private var churnSound: Double = 0
    private var lastSaid: TimeInterval = -10
    private var foodCount = 0
    private var revealUntil: TimeInterval = 0          // Polish.revealHold: the plop is enjoyed before the next churn
    // optional flagship art: present only when bundled under its exact name (art/handoff/flagship_assets.csv)
    private var X: PoopMachineGame.Extras!
    private var lid: SKSpriteNode?                 // upm_hopper_lid (or the chomp clip's first frame)
    private var lidFrames: [SKTexture] = []        // upm_hopper_chomp_00..07, only when all 8 are bundled
    private var handle: SKSpriteNode?              // upm_flush_handle
    private var handleTouch: UITouch?

    override var accessibilitySummary: String {
        "Ultimate Poop Machine. Food fed: \(game.fed) of \(PoopMachineGame.capacity). Poops waiting: \(game.waiting)."
    }
    override var accessibilityActionNames: [String] { ["Feed the machine", "Turn the crank", "Flush the toilet"] }
    override func performAccessibilityAction(_ name: String) {
        switch name {
        case "Feed the machine": if let f = playground.objects.first(where: { $0.tags.contains("food") }) { eat(f) }
        case "Turn the crank": turnCrank(by: .pi / 2, at: L.crank)
        case "Flush the toilet": if let p = playground.objects.first(where: { $0.tags.contains("poop") }) { flushAway(p) }
        default: break
        }
    }

    override func setUp() {
        backdrop(ArtLoader.exists("upm_bg") ? "upm_bg" : "poopmachine_bg",
                 top: UIColor(red: 0.86, green: 0.93, blue: 1, alpha: 1), bottom: UIColor(red: 0.98, green: 0.92, blue: 0.84, alpha: 1))
        L = PoopMachineGame.layout(size)
        buildMachine()
        buildToilet()
        buildOptionalArt()
        hopper = PlayTarget(rect: L.hopper, accepts: { $0.tags.contains("food") })
        playground.addTarget(hopper)
        bowl = PlayTarget(rect: CGRect(x: L.toilet.x - L.toiletSide * 0.55, y: L.toilet.y - L.toiletSide * 0.5, width: L.toiletSide * 1.1, height: L.toiletSide * 1.1),
                          accepts: { $0.tags.contains("poop") })
        playground.addTarget(bowl)
        for k in 0..<L.foodSpawn.count { spawnFood(at: L.foodSpawn[k]) }
    }

    override func afterSetUp() { say("welcome") }

    // MARK: Building

    private func buildMachine() {
        machine.position = L.machine; machine.zPosition = 5; addChild(machine)
        let skin = PoopMachineGame.skins[game.rounds % PoopMachineGame.skins.count]
        body = PlayArt.sprite(ArtLoader.exists("upm_machine_body") ? "upm_machine_body" : skin, standIn: "🏭", side: L.machineSide)
        machine.addChild(body)
        applyBodyTint()
        // gears: upm_gear_* when supplied, otherwise drawn gear symbols; they spin as the crank turns
        let gearSpecs: [(String, CGFloat)] = [("upm_gear_big", 0.30), ("upm_gear_small", 0.20)]
        for (k, g) in gearSpecs.enumerated() {
            let s: SKSpriteNode = ArtLoader.exists(g.0) ? PlayArt.sprite(g.0, standIn: "⚙️", side: L.machineSide * g.1)
                                                        : PlayArt.symbol("gearshape.fill", side: L.machineSide * g.1, color: k == 0 ? PlayArt.gold : PlayArt.mint)
            s.position = CGPoint(x: (k == 0 ? -0.18 : 0.12) * L.machineSide, y: (k == 0 ? -0.05 : -0.16) * L.machineSide)
            s.zPosition = 2; s.alpha = 0.95; machine.addChild(s); gears.append(s)
        }
        // tummy lights: one per food, glowing as the machine fills
        for k in 0..<PoopMachineGame.capacity {
            let d = SKShapeNode(circleOfRadius: L.machineSide * 0.035)
            d.position = CGPoint(x: (CGFloat(k) - 1) * L.machineSide * 0.1, y: -L.machineSide * 0.30)
            d.fillColor = UIColor(white: 1, alpha: 0.5); d.strokeColor = .white; d.lineWidth = 3; d.zPosition = 3
            machine.addChild(d); tummy.append(d)
        }
        crank = PlayArt.sprite(ArtLoader.exists("upm_crank") ? "upm_crank" : "machine_crank", standIn: "⚙️", side: L.crankSide)
        crank.position = L.crank; crank.zPosition = 6; addChild(crank)
        refreshLights()
    }

    private func buildToilet() {
        toilet = PlayArt.sprite(ArtLoader.exists("upm_toilet") ? "upm_toilet" : "machine_flush", standIn: "🚽", side: L.toiletSide)
        toilet.position = L.toilet; toilet.zPosition = 4; addChild(toilet)
    }

    /// Hopper lid, its chomp clip and the flush handle drop in by exact name; with none bundled the scene is unchanged.
    private func buildOptionalArt() {
        X = PoopMachineGame.extras(L, size)
        let clip = (0..<PoopMachineGame.lidChompFrames).map { String(format: "upm_hopper_chomp_%02d", $0) }
        if PoopMachineGame.completeClip(clip.count, has: { ArtLoader.exists(clip[$0]) }) {
            let f = clip.compactMap { ArtLoader.texture($0) }
            if f.count == clip.count { lidFrames = f }                  // a partial clip is never played
        }
        if let tex = ArtLoader.texture("upm_hopper_lid") ?? lidFrames.first {
            let n = SKSpriteNode(texture: tex, size: X.lidSize)
            n.anchorPoint = X.lidAnchor; n.position = X.lidHinge; n.zPosition = 5.5   // over the body, under the food
            addChild(n); lid = n                                      // visual only: touches pass through to the food
        }
        if let tex = ArtLoader.texture("upm_flush_handle") {
            let n = SKSpriteNode(texture: tex, size: CGSize(width: X.handleSide, height: X.handleSide))
            n.position = X.handle; n.zPosition = 5; addChild(n); handle = n
        }
    }

    private func chompLid() {
        guard let lid, !CalmMotion.enabled else { return }             // Reduce Motion: the lid stays still
        lid.removeAction(forKey: "chomp")
        if lidFrames.count == PoopMachineGame.lidChompFrames {
            lid.run(.animate(with: lidFrames, timePerFrame: 1.0 / 12, resize: false, restore: true), withKey: "chomp")
        } else if X.lidOpenAngle > 0.05 {
            let a = X.lidOpenAngle
            lid.run(.sequence([.rotate(toAngle: a, duration: 0.08), .rotate(toAngle: 0, duration: 0.10),
                               .rotate(toAngle: a * 0.5, duration: 0.07), .rotate(toAngle: 0, duration: 0.08)]), withKey: "chomp")
        }
    }

    private func pullHandle() {
        guard let handle, !CalmMotion.enabled else { return }
        handle.removeAction(forKey: "pull")
        handle.run(.sequence([.rotate(toAngle: -0.45, duration: 0.1), .rotate(toAngle: 0, duration: 0.25)]), withKey: "pull")
    }

    /// A tap on the handle flushes a waiting poop (the same as the "Flush the toilet" VoiceOver action); with
    /// nothing to flush it just clicks and jiggles.
    private func tapHandle() {
        if let p = playground.objects.first(where: { $0.tags.contains("poop") }) { flushAway(p); return }
        Sfx.click(); pullHandle()
    }

    /// Plays an optional 3D clip only when all its frames are bundled (PoopMachineGame.clipFrames). Under Reduce Motion
    /// nothing moves and the sprite keeps its own texture (a poop keeps its colour variant). Returns whether the clip
    /// exists, so callers skip their procedural fallback only when the real clip is there.
    private var clipCache: [String: [SKTexture]] = [:]
    @discardableResult
    private func playClip(_ clip: String, on sprite: SKSpriteNode) -> Bool {
        let frames: [SKTexture]
        if let f = clipCache[clip] { frames = f } else {
            let n = PoopMachineGame.clipFrames[clip] ?? 0
            let names = (0..<n).map { String(format: "%@_%02d", clip, $0) }
            let f = PoopMachineGame.completeClip(n, has: { ArtLoader.exists(names[$0]) }) ? names.compactMap { ArtLoader.texture($0) } : []
            frames = f.count == n ? f : []
            clipCache[clip] = frames
        }
        guard !frames.isEmpty else { return false }
        guard !CalmMotion.enabled else { return true }
        sprite.removeAction(forKey: "clip")
        sprite.run(.animate(with: frames, timePerFrame: 1.0 / 12, resize: false, restore: true), withKey: "clip")
        return true
    }

    /// The 3D body's per-round pastel tint (only when upm_machine_body is bundled; the 2D skins change instead).
    private func applyBodyTint() {
        guard ArtLoader.exists("upm_machine_body") else { return }
        if let c = PoopMachineGame.bodyTint(round: game.rounds) {
            body.color = UIColor(red: c.r, green: c.g, blue: c.b, alpha: 1); body.colorBlendFactor = PoopMachineGame.bodyTintBlend
        } else { body.colorBlendFactor = 0 }
    }

    /// Something to drag is under this point (the handle never steals a touch that starts on food or a poop).
    private func objectUnder(_ p: CGPoint) -> Bool {
        playground.objects.contains { hypot($0.position.x - p.x, $0.position.y - p.y) < max($0.size.width, $0.size.height) * 0.6 }
    }

    private func spawnFood(at p: CGPoint) {
        let word = PoopMachineGame.foods[foodCount % PoopMachineGame.foods.count]; foodCount += 1
        let o = PlayObject(word: word, art: PoopMachineGame.standIns[word] ?? "🍎", behaviour: .toy, size: L.foodSide, tags: ["food"])
        playground.add(o, at: p)
    }

    // MARK: Feeding

    override func playgroundDropped(_ o: PlayObject, into target: PlayTarget) {
        if target === hopper { eat(o) } else if target === bowl { flushAway(o) }
    }

    private func eat(_ o: PlayObject) {
        guard game.feed() else {                                   // full: the food hops back out, kindly
            hopper.remove(o); o.physicsBody?.isDynamic = true
            o.physicsBody?.applyImpulse(CGVector(dx: 40, dy: 30)); Sfx.boing(); say("tooFull"); return
        }
        let home = o.position
        o.physicsBody = nil
        playground.release(o)
        o.run(.sequence([.group([.move(to: CGPoint(x: L.machine.x, y: L.hopper.midY), duration: 0.18), .scale(to: 0.2, duration: 0.18)]), .removeFromParent()]))
        Sfx.fx(.machineChomp, minInterval: 1.0)   // the clip is a 1.15 s nom-nom-nom: never stacked
        chompLid()
        if !playClip("upm_machine_wobble", on: body) { wobble(strength: 1) }
        refreshLights()
        say(game.phase == .full ? "full" : "more")
        run(.wait(forDuration: 1.2)) { [weak self] in self?.spawnFood(at: CGPoint(x: home.x, y: self?.L.foodSpawn[0].y ?? home.y)) }
    }

    private func wobble(strength: CGFloat) {
        guard !CalmMotion.enabled else { return }
        body.removeAction(forKey: "wobble")
        let s = 0.06 * strength
        body.run(.sequence([.scaleX(to: 1 + s, y: 1 - s, duration: 0.08), .scaleX(to: 1 - s * 0.6, y: 1 + s * 0.6, duration: 0.1),
                            .scaleX(to: 1 + s * 0.3, y: 1 - s * 0.3, duration: 0.1), .scale(to: 1, duration: 0.12)]), withKey: "wobble")
    }

    private func refreshLights() {
        for (k, d) in tummy.enumerated() {
            let lit = k < game.fed
            d.fillColor = lit ? (game.phase == .full ? UIColor(red: 1, green: 0.55 + 0.4 * CGFloat(game.churnProgress), blue: 0.3, alpha: 1) : PlayArt.gold)
                              : UIColor(white: 1, alpha: 0.5)
        }
        // processing: one light at a time glows brighter as the crank turns (Reduce Motion: brighter outline only, no growing)
        let chase = game.phase == .full ? PoopMachineGame.Polish.chase(progress: game.churnProgress) : nil
        for (k, d) in tummy.enumerated() {
            d.strokeColor = k == chase ? PlayArt.gold : .white
            if !CalmMotion.enabled { d.setScale(k == chase ? PoopMachineGame.Polish.chaseScale : 1) }
        }
    }

    // MARK: Crank (turn with a finger, or tap for a quarter turn)

    override func touchesBegan(_ touches: Set<UITouch>, with event: UIEvent?) {
        var rest = Set<UITouch>()
        for t in touches {
            let p = t.location(in: self)
            if crankTouch == nil, hypot(p.x - L.crank.x, p.y - L.crank.y) < L.crankSide * 0.75 {
                crankTouch = t; crankAngle = Double(atan2(p.y - L.crank.y, p.x - L.crank.x)); crankMoved = 0; Haptics.tap()
            } else if handle != nil, handleTouch == nil, hypot(p.x - X.handle.x, p.y - X.handle.y) < X.handleHitRadius, !objectUnder(p) {
                handleTouch = t; Haptics.tap()
            } else { rest.insert(t) }
        }
        notePlay(touches.count - rest.count)                      // machine taps count towards the run of play (rest count in super)
        if !rest.isEmpty { super.touchesBegan(rest, with: event) }
    }

    override func touchesMoved(_ touches: Set<UITouch>, with event: UIEvent?) {
        if let c = crankTouch, touches.contains(c) {
            let p = c.location(in: self)
            let a = Double(atan2(p.y - L.crank.y, p.x - L.crank.x))
            let d = PoopMachineGame.angleDelta(crankAngle, a); crankAngle = a; crankMoved += abs(d)
            turnCrank(by: d, at: p)
        }
        let rest = touches.filter { $0 !== crankTouch && $0 !== handleTouch }
        if !rest.isEmpty { super.touchesMoved(rest, with: event) }
    }

    override func touchesEnded(_ touches: Set<UITouch>, with event: UIEvent?) {
        if let c = crankTouch, touches.contains(c) {
            if crankMoved < 0.2 { turnCrank(by: .pi / 2, at: L.crank) }      // a tap is a quarter turn (small hands, switch control)
            crankTouch = nil
        }
        if let h = handleTouch, touches.contains(h) {
            handleTouch = nil
            let p = h.location(in: self)
            if hypot(p.x - X.handle.x, p.y - X.handle.y) < X.handleHitRadius * 1.5 { tapHandle() }   // slid off: nothing
        }
        let rest = touches.filter { $0 !== crankTouch && $0 !== handleTouch }
        if !rest.isEmpty { super.touchesEnded(rest, with: event) }
    }

    override func touchesCancelled(_ touches: Set<UITouch>, with event: UIEvent?) {
        if let c = crankTouch, touches.contains(c) { crankTouch = nil }
        if let h = handleTouch, touches.contains(h) { handleTouch = nil }
        let rest = touches.filter { $0 !== crankTouch && $0 !== handleTouch }
        if !rest.isEmpty { super.touchesCancelled(rest, with: event) }
    }

    private func turnCrank(by angle: Double, at p: CGPoint) {
        crank.zRotation -= CGFloat(angle) * (CalmMotion.enabled ? 0.5 : 1)
        guard game.fed >= PoopMachineGame.capacity else {                  // empty machine: a little rattle
            if abs(angle) > 0.3 { Sfx.click(); wobble(strength: 0.3) }
            if t - lastSaid > 3 { say("rattle") }
            return
        }
        guard PoopMachineGame.Polish.churns(now: t, revealUntil: revealUntil) else { return }   // the plop is still being enjoyed
        for (k, g) in gears.enumerated() { g.zRotation += CGFloat(angle) * (k == 0 ? -1.2 : 1.8) }
        churnSound += abs(angle)
        if churnSound > .pi / 2 { churnSound = 0; Sfx.fx(.gearChurn, volume: 0.7, minInterval: 0.6); wobble(strength: 0.35) }
        let plopped = game.crank(angle)
        refreshLights()
        if plopped { plop() }
    }

    // MARK: Plop and flush

    private func plop() {
        let k = (game.rounds + game.waiting) % 4
        let art = ArtLoader.exists("upm_poop_\(k)") ? "upm_poop_\(k)" : "machine_plop"
        guard let tex = ArtLoader.texture(art) else { return }
        let o = PlayObject(word: "poop", texture: tex, behaviour: .toy, size: L.foodSide * 1.25, tags: ["poop"])
        playground.add(o, at: L.chute)
        o.physicsBody?.applyImpulse(CGVector(dx: -60, dy: 40))
        playClip("upm_poop_plop", on: o)
        wobble(strength: 1.4)
        Sfx.fx(.plopSquish); Sfx.fx(.toot); Sfx.giggle()
        Burst.emit(.stars, at: L.chute, in: self, count: CalmMotion.enabled ? 0 : 12)
        MascotEvent.funMoment.post()
        refreshLights()
        say("plop")
        landingWow(o)
    }

    /// Wow (ChatGPT review): the poop squashes as it lands, the machine gives one final bounce, and the reveal is held.
    /// Reduce Motion: no squash or hop, the machine glows softly instead.
    private func landingWow(_ o: PlayObject) {
        let P = PoopMachineGame.Polish.self
        revealUntil = t + P.revealHold
        guard !CalmMotion.enabled else {
            body.run(.sequence([.fadeAlpha(to: 0.8, duration: 0.25), .fadeAlpha(to: 1, duration: 0.35)]))
            return
        }
        let sq = P.landSquash
        o.run(.sequence([.wait(forDuration: P.landAfter), .scaleX(to: 1 + sq, y: 1 - sq, duration: 0.09), .scale(to: 1, duration: 0.2)]))
        let hop = L.machineSide * P.finalBounce
        machine.run(.sequence([.wait(forDuration: P.landAfter), .moveBy(x: 0, y: hop, duration: 0.12), .moveBy(x: 0, y: -hop, duration: 0.16)]))
    }

    private func flushAway(_ o: PlayObject) {
        playground.release(o)
        o.physicsBody = nil
        let spin: SKAction = CalmMotion.enabled ? .fadeOut(withDuration: 0.3)
            : .group([.rotate(byAngle: -.pi * 4, duration: 0.9), .scale(to: 0.05, duration: 0.9), .move(to: L.toilet, duration: 0.9)])
        o.run(.sequence([spin, .removeFromParent()]))
        if !playClip("upm_toilet_swirl", on: toilet) { toilet.run(.sequence([.scale(to: 1.06, duration: 0.12), .scale(to: 1, duration: 0.2)])) }
        Sfx.fx(.flush)
        pullHandle()
        Burst.emit(.bubbles, at: L.toilet, in: self, count: CalmMotion.enabled ? 0 : 16)
        let roundDone = game.flush()
        if roundDone { finishRound() } else { say("flush") }
    }

    private func finishRound() {
        let d = UserDefaults.standard; d.set(d.integer(forKey: "ultimatePoopMachine.rounds") + 1, forKey: "ultimatePoopMachine.rounds")
        Sfx.chime(91); Burst.emit(.stars, at: L.machine, in: self, count: CalmMotion.enabled ? 0 : 18)
        MascotEvent.madeSomething.post()
        lastSaid = t
        Phonics.shared.play([.line(Self.lines["round"]!), .line(FeedbackVoice.pick(FeedbackVoice.made))])   // in order, never overlapping
        // a new machine skin rolls in for the next round
        let next = PoopMachineGame.skins[game.rounds % PoopMachineGame.skins.count]
        if !ArtLoader.exists("upm_machine_body"), let tex = ArtLoader.texture(next) {
            body.run(.sequence([.scale(to: 0.01, duration: CalmMotion.enabled ? 0 : 0.25), .setTexture(tex, resize: false), .scale(to: 1, duration: CalmMotion.enabled ? 0 : 0.3)]))
        } else if ArtLoader.exists("upm_machine_body") {
            applyBodyTint()                                       // the 3D body keeps its art; a new pastel tint each round
            if !CalmMotion.enabled { body.run(.sequence([.scale(to: 1.06, duration: 0.15), .scale(to: 1, duration: 0.2)])) }
        }
    }

    private func say(_ key: String) {
        guard let line = Self.lines[key] else { return }
        lastSaid = t
        Phonics.shared.say(line)
    }
}
