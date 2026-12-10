import SpriteKit
import UIKit

private let ink = UIColor(red: 0.45, green: 0.33, blue: 0.70, alpha: 1)
private let gold = UIColor(red: 1, green: 0.78, blue: 0.30, alpha: 1)

/// LEARN · `patternRailway` · Pattern Railway. Rules, pacing and layout live in Logic/PatternGame.swift.
/// A train pulls in with four loaded wagons and one empty one → tap the thing that comes next, or carry it to the
/// empty wagon → the train toots and leaves → next train. Five trains make a trip; then a new trip begins.
final class PatternRailwayScene: PlaygroundScene {
    private var game = PatternGame()
    private var L = PatternLayout()
    private let train = SKNode(), plates = SKNode(), dots = SKNode(), tripStar = SKNode()
    private let slotRing = SKShapeNode()
    private var slotTarget: PlayTarget!
    private var choices: [(object: PlayObject, home: CGPoint)] = []
    private var moving = false                 // a train is arriving or leaving: nothing to choose yet
    private var lastLine: TimeInterval = -9
    private static let tripsKey = "patternRailway.trips"

    override var ambience: AmbientLoop? { .birdsong }

    private static func fit(_ t: CGSize, in side: CGFloat) -> CGSize { let k = side / max(t.width, t.height, 1); return CGSize(width: t.width * k, height: t.height * k) }
    private func picture(_ word: String, side: CGFloat) -> SKSpriteNode {
        let n = SKSpriteNode(texture: PlayObject.texture(word: word, art: PatternGame.standIns[word] ?? "📦"))
        n.size = Self.fit(n.texture!.size(), in: side); n.name = word; return n
    }
    private func say(_ line: String) { Phonics.shared.say(line); lastLine = t }
    private var patternLine: String { game.train.shown.joined(separator: ", ") + ". What comes next?" }
    private func cargoSpot(_ k: Int) -> CGPoint { CGPoint(x: L.wagons[k].x, y: L.wagons[k].y + L.unit * 0.40) }

    // MARK: Build

    override func setUp() {
        backdrop("railway_bg", top: UIColor(red: 0.84, green: 0.94, blue: 1, alpha: 1), bottom: UIColor(red: 0.87, green: 0.96, blue: 0.88, alpha: 1))
        playground.speaksWords = false; playground.respawnFood = false
        physicsWorld.gravity = .zero                                  // nothing falls here: choices wait on their plates
        L = PatternLayout.compute(width: size.width, height: size.height,
                                  insets: .init(top: SafeArea.top, bottom: SafeArea.bottom, left: SafeArea.leading, right: SafeArea.trailing))
        // the rail, when there is no painted background to carry it
        if !ArtLoader.exists("railway_bg") {
            let rail = SKShapeNode(rectOf: CGSize(width: size.width * 2, height: max(6, L.unit * 0.07)), cornerRadius: 3)
            rail.fillColor = ink.withAlphaComponent(0.35); rail.strokeColor = .clear
            rail.position = CGPoint(x: 0, y: L.engine.y - L.unit * 0.46); rail.zPosition = 1; addChild(rail)
        }
        train.zPosition = 5; addChild(train)
        // the empty wagon's "something goes here" ring, and the drop zone around it
        slotRing.path = CGPath(ellipseIn: CGRect(x: -L.unit * 0.36, y: -L.unit * 0.36, width: L.unit * 0.72, height: L.unit * 0.72), transform: nil)
        slotRing.strokeColor = gold; slotRing.lineWidth = 5; slotRing.fillColor = UIColor(white: 1, alpha: 0.55)
        slotRing.position = cargoSpot(4); slotRing.zPosition = 6; addChild(slotRing)
        slotTarget = PlayTarget(rect: L.slot, capacity: 1) { $0.tags.contains("cargo") }
        playground.addTarget(slotTarget)
        plates.zPosition = 3; addChild(plates)
        dots.position = L.progress; dots.setScale(L.progressScale); dots.zPosition = 60; addChild(dots)
        tripStar.zPosition = 60; addChild(tripStar)
        arrive(first: true)
    }

    override func afterSetUp() { say("All aboard! " + patternLine) }

    // MARK: Trains

    private func buildTrain() {
        train.removeAllActions(); train.removeAllChildren(); train.alpha = 1
        func part(_ art: String, _ standIn: String, at p: CGPoint) {
            let tex = ArtLoader.texture(art) ?? FXTexture.cartoon(standIn)
            let n = SKSpriteNode(texture: tex); n.size = Self.fit(tex.size(), in: L.unit * 0.96); n.position = p
            train.addChild(n)
        }
        part("railway_engine", "🚂", at: L.engine)
        for k in 0..<5 { part("railway_carriage", "🚃", at: L.wagons[k]) }
        for (k, w) in game.train.shown.enumerated() {
            let pic = picture(w, side: L.unit * 0.66); pic.position = cargoSpot(k); pic.zPosition = 1; train.addChild(pic)
        }
    }

    private func clearChoices() {
        playground?.cancelAllTouches(); slotTarget?.clear()
        for c in choices where c.object.parent != nil { playground.remove(c.object) }
        choices = []; plates.removeAllChildren()
    }

    private func setChoices() {
        clearChoices()
        for (k, w) in game.train.choices.enumerated() {
            let home = L.choices[k], s = L.choiceSize
            let plate = SKShapeNode(rectOf: CGSize(width: s, height: s), cornerRadius: s * 0.22)
            plate.fillColor = UIColor(white: 1, alpha: 0.92); plate.strokeColor = ink.withAlphaComponent(0.25); plate.lineWidth = 3
            plate.position = home; plate.name = w; plates.addChild(plate)
            // an ordinary thing that does not fall or spin; it goes back to its plate when let go anywhere else
            let o = PlayObject(word: w, art: PatternGame.standIns[w] ?? "📦", behaviour: .toy, size: s * 0.78, tags: ["cargo"])
            o.physicsBody?.affectedByGravity = false; o.physicsBody?.allowsRotation = false; o.physicsBody?.linearDamping = 5
            o.physicsBody?.collisionBitMask = 0
            choices.append((o, home)); playground.add(o, at: home)
        }
    }

    private func arrive(first: Bool = false) {
        buildTrain(); refreshDots()
        slotRing.isHidden = true; slotRing.removeAllActions(); slotRing.alpha = 1
        moving = true
        let ready: () -> Void = { [weak self] in
            guard let self else { return }
            self.moving = false; self.slotRing.isHidden = false; self.setChoices()
            if !CalmMotion.enabled { self.slotRing.run(.repeatForever(.sequence([.fadeAlpha(to: 0.55, duration: 0.7), .fadeAlpha(to: 1, duration: 0.7)]))) }
            if !first { self.say(self.patternLine) }
        }
        if CalmMotion.enabled { train.position = .zero; train.alpha = 0; train.run(.fadeIn(withDuration: 0.3), completion: ready) }
        else {
            train.position = CGPoint(x: size.width, y: 0)
            let move = SKAction.move(to: .zero, duration: 0.9); move.timingMode = .easeOut
            train.run(move, completion: ready)
        }
    }

    private func leave(then next: @escaping () -> Void) {
        moving = true; clearChoices(); slotRing.isHidden = true
        if CalmMotion.enabled { train.run(.fadeOut(withDuration: 0.3), completion: next) }
        else {
            let move = SKAction.move(to: CGPoint(x: -size.width, y: 0), duration: 0.8); move.timingMode = .easeIn
            train.run(move, completion: next)
        }
    }

    // MARK: Play

    private func choose(_ o: PlayObject) {
        guard !moving else { return }
        switch game.choose(o.word, at: t) {
        case .correct:
            let from = o.position
            clearChoices(); slotRing.isHidden = true
            let pic = picture(o.word, side: L.unit * 0.66); pic.position = from; pic.zPosition = 1; train.addChild(pic)
            let gid = gameID
            pic.run(.sequence([.move(to: cargoSpot(4), duration: CalmMotion.enabled ? 0 : 0.25),
                               .run { pic.phase5React(gid) }]))    // phase 5: the new carriage wiggles and nudges along
            Sfx.chime(79 + game.index * 2); Sfx.fx(.trainWhistle)
            Burst.emit(.sparkles, at: cargoSpot(4), in: self, count: 10)
            say("\(o.word)! Toot toot!")
        case .tryAgain(let hint):
            Sfx.boing(); playground.react(o, .shake)                  // calm: it simply goes back to its plate
            if t - lastLine > 2 { say(hint ? "Look at the train. " + patternLine : "Hmm, try another one.") }
            if hint { showHint() }
        case .ignored:
            break                                                     // still pausing after the last choice
        }
    }

    private func showHint() {
        guard let plate = plates.childNode(withName: game.train.answer) as? SKShapeNode else { return }
        plate.strokeColor = gold; plate.lineWidth = 7
        if !CalmMotion.enabled, plate.action(forKey: "hint") == nil {
            plate.run(.repeatForever(.sequence([.scale(to: 1.07, duration: 0.5), .scale(to: 1, duration: 0.5)])), withKey: "hint")
        }
    }

    override func playgroundTapped(_ o: PlayObject) { choose(o) }

    override func playgroundDropped(_ o: PlayObject, into target: PlayTarget) {
        guard target === slotTarget else { return }
        slotTarget.clear()
        choose(o)
    }

    private func replayPrompt() {
        guard !moving, !game.solved, t - lastLine >= 0.8 else { return }
        if LearningNarration.enabled { LearningNarrator.shared.say(patternLine); lastLine = t } else { say(patternLine) }
    }

    /// Tapping the train: a wagon says what it carries, the engine toots.
    /// Tapping the empty wagon repeats the whole pattern without choosing anything.
    override func handleTap(at p: CGPoint) -> Bool {
        guard !moving else { return false }
        if hypot(p.x - L.engine.x, p.y - L.engine.y) < L.unit * 0.55 { Sfx.fx(.trainWhistle); return true }
        if !slotRing.isHidden, slotRing.contains(p) { replayPrompt(); return true }
        for (k, w) in game.train.shown.enumerated() where abs(p.x - L.wagons[k].x) < L.unit * 0.5 && abs(p.y - cargoSpot(k).y) < L.unit * 0.6 {
            if t - lastLine > 0.6 { say(w) }
            return true
        }
        return false
    }

    override func step(_ dt: TimeInterval) {
        // a choice let go anywhere but the empty wagon glides back to its plate
        for c in choices where c.object.holder == nil && c.object.parent != nil {
            let d = CGVector(dx: c.home.x - c.object.position.x, dy: c.home.y - c.object.position.y)
            c.object.physicsBody?.velocity = hypot(d.dx, d.dy) > 1 ? CGVector(dx: d.dx * 10, dy: d.dy * 10) : .zero
        }
        // a finished train is enjoyed for PatternGame.correctPause on the scene's clock, then it leaves
        guard game.solved, !moving else { return }
        switch game.advance(at: t) {
        case .wait: break
        case .nextTrain: leave { [weak self] in self?.arrive() }
        case .tripDone:
            let d = UserDefaults.standard; d.set(d.integer(forKey: Self.tripsKey) + 1, forKey: Self.tripsKey)
            Sfx.chime(91); Burst.emit(.stars, at: .zero, in: self, count: 16)
            say("Five trains! Well done!")
            leave { [weak self] in self?.arrive() }
        }
    }

    /// One dot per train of the trip (gold once it has left), and a star once any trip has been finished.
    private func refreshDots() {
        dots.removeAllChildren(); tripStar.removeAllChildren()
        for k in 0..<PatternGame.trainsPerTrip {
            let d = SKShapeNode(circleOfRadius: k == game.index ? 9 : 7)
            d.fillColor = k < game.index ? gold : (k == game.index ? .white : UIColor(white: 1, alpha: 0.5))
            d.strokeColor = ink.withAlphaComponent(0.5); d.lineWidth = 2
            d.position = CGPoint(x: (CGFloat(k) - 2) * 26, y: 0); dots.addChild(d)
        }
        guard UserDefaults.standard.integer(forKey: Self.tripsKey) > 0 else { return }
        let s = SKSpriteNode(texture: FXTexture.symbol("star.fill")); s.size = CGSize(width: 22, height: 22); s.color = gold; s.colorBlendFactor = 1
        s.position = CGPoint(x: L.progress.x, y: L.progress.y - 26 * L.progressScale); tripStar.addChild(s)
    }

    // MARK: VoiceOver

    override var accessibilitySummary: String {
        let tr = game.train
        if game.solved || moving { return "Pattern Railway. Train \(game.index + 1) of \(PatternGame.trainsPerTrip). The train is moving." }
        return "Pattern Railway. Train \(game.index + 1) of \(PatternGame.trainsPerTrip). The wagons carry \(tr.shown.joined(separator: ", ")). What comes next? "
            + "Choices: \(tr.choices.joined(separator: ", "))."
    }
    override var accessibilityActionNames: [String] {
        moving || game.solved ? [] : ["Hear the pattern"] + game.train.choices.map { "Choose \($0)" }
    }
    override func performAccessibilityAction(_ name: String) {
        if name == "Hear the pattern" { replayPrompt(); return }
        guard name.hasPrefix("Choose "), !moving, !game.solved else { return }
        let word = String(name.dropFirst("Choose ".count))
        if let c = choices.first(where: { $0.object.word == word }) { choose(c.object) }
    }
}
