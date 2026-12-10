import SpriteKit
import UIKit

/// Shared pieces for the premium game scenes: pictures with development stand-ins, things that glide back to their
/// place, header progress dots, and the base scene for "choose one" rounds.
enum PlayArt {
    static let ink = UIColor(red: 0.45, green: 0.33, blue: 0.70, alpha: 1)
    static let gold = UIColor(red: 1, green: 0.78, blue: 0.30, alpha: 1)
    static let rose = UIColor(red: 1, green: 0.62, blue: 0.72, alpha: 1)
    static let mint = UIColor(red: 0.35, green: 0.78, blue: 0.62, alpha: 1)

    static func fit(_ t: CGSize, in side: CGFloat) -> CGSize { let k = side / max(t.width, t.height, 1); return CGSize(width: t.width * k, height: t.height * k) }
    /// The picture of a word (`obj_<word>`), or its development stand-in.
    static func picture(_ word: String, standIn: String, side: CGFloat) -> SKSpriteNode {
        let n = SKSpriteNode(texture: PlayObject.texture(word: word, art: standIn)); n.size = fit(n.texture!.size(), in: side); n.name = word; return n
    }
    /// A named art file, or its development stand-in.
    static func sprite(_ art: String, standIn: String, side: CGFloat) -> SKSpriteNode {
        let tex = ArtLoader.texture(art) ?? FXTexture.cartoon(standIn)
        let n = SKSpriteNode(texture: tex); n.size = fit(tex.size(), in: side); return n
    }
    /// A system symbol tinted in one colour (drawn by the app, needs no art).
    static func symbol(_ name: String, side: CGFloat, color: UIColor = ink) -> SKSpriteNode {
        let n = SKSpriteNode(texture: FXTexture.symbol(name)); n.size = CGSize(width: side, height: side); n.color = color; n.colorBlendFactor = 1; return n
    }
    /// A white rounded plate (choice card, tray).
    static func plate(_ size: CGSize, corner: CGFloat = 0.22) -> SKShapeNode {
        let p = SKShapeNode(rectOf: size, cornerRadius: min(size.width, size.height) * corner)
        p.fillColor = UIColor(white: 1, alpha: 0.92); p.strokeColor = ink.withAlphaComponent(0.25); p.lineWidth = 3; p.name = "plate"; return p
    }
    /// A round white button with a picture on it.
    static func disc(radius r: CGFloat, icon: SKNode) -> SKNode {
        let node = SKNode(), d = SKShapeNode(circleOfRadius: r)
        d.fillColor = .white; d.strokeColor = ink; d.lineWidth = 5; d.name = "disc"; node.addChild(d); node.addChild(icon); return node
    }
    /// One dot per round of a trip (gold when done, white for the current one) and a star once any trip is finished.
    static func dots(into node: SKNode, count: Int, current: Int, star: Bool) {
        node.removeAllChildren()
        for k in 0..<count {
            let d = SKShapeNode(circleOfRadius: k == current ? 9 : 7)
            d.fillColor = k < current ? gold : (k == current ? .white : UIColor(white: 1, alpha: 0.5))
            d.strokeColor = ink.withAlphaComponent(0.5); d.lineWidth = 2
            d.position = CGPoint(x: (CGFloat(k) - CGFloat(count - 1) / 2) * 26, y: 0); node.addChild(d)
        }
        if star { let s = symbol("star.fill", side: 20, color: gold); s.position = CGPoint(x: 0, y: -24); node.addChild(s) }
    }
}

/// Things that wait at a home place: they do not fall or spin, can be carried, and glide home when let go anywhere
/// that does not accept them.
final class HomingItems {
    private(set) var all: [(object: PlayObject, home: CGPoint)] = []

    @discardableResult func put(_ word: String, standIn: String, size: CGFloat, tag: String, at home: CGPoint, in playground: Playground) -> PlayObject {
        let o = PlayObject(word: word, art: standIn, behaviour: .toy, size: size, tags: [tag])
        o.physicsBody?.affectedByGravity = false; o.physicsBody?.allowsRotation = false; o.physicsBody?.linearDamping = 5
        o.physicsBody?.collisionBitMask = 0
        all.append((o, home)); playground.add(o, at: home); return o
    }
    func take(_ o: PlayObject, from playground: Playground) { all.removeAll { $0.object === o }; playground.remove(o) }
    func clear(in playground: Playground?) {
        playground?.cancelAllTouches()
        for i in all where i.object.parent != nil { playground?.remove(i.object) }
        all = []
    }
    func object(_ word: String) -> PlayObject? { all.first { $0.object.word == word }?.object }
    func isNear(_ p: CGPoint, within d: CGFloat) -> Bool { all.contains { hypot($0.object.position.x - p.x, $0.object.position.y - p.y) < d } }
    /// Call every frame: anything not held glides back to its place.
    func glideHome() {
        for i in all where i.object.holder == nil && i.object.parent != nil {
            let d = CGVector(dx: i.home.x - i.object.position.x, dy: i.home.y - i.object.position.y)
            i.object.physicsBody?.velocity = hypot(d.dx, d.dy) > 1 ? CGVector(dx: d.dx * 10, dy: d.dy * 10) : .zero
        }
    }
}

/// Base scene for games made of "choose one" rounds: a prompt on top, a few large choices under it, calm pacing
/// (ChoicePacing), a hint after two wrong choices, progress dots, a star for finished trips, VoiceOver actions.
/// Subclasses supply the rounds and the pictures.
class ChoiceGameScene: PlaygroundScene {
    override var reactsOnQuietPlay: Bool { false }   // the kit speaks the game's reaction at a finished trip / make
    // What a subclass provides
    var choiceCount: Int { 3 }
    var promptShare: CGFloat { 0.5 }
    var roundsPerTrip: Int { 5 }
    var roundIndex: Int { 0 }
    var tripsKey: String { "" }
    var backdropArt: String { "" }
    var skyTop: UIColor { UIColor(red: 0.90, green: 0.95, blue: 1, alpha: 1) }
    var skyBottom: UIColor { UIColor(red: 0.90, green: 0.97, blue: 0.91, alpha: 1) }
    var promptLine: String { "" }
    var welcomeLine: String { "" }
    var tripLine: String { "Well done!" }
    func buildPrompt(_ node: SKNode, in rect: CGRect) {}
    func choiceNode(_ k: Int, side: CGFloat) -> SKNode { SKNode() }
    func choiceName(_ k: Int) -> String { "" }
    func isRight(_ k: Int) -> Bool { false }
    func praise(_ k: Int) -> String { "Yes!" }
    /// Extra effect for a right answer (the prompt may change to show the result).
    func celebrate(_ k: Int) {}
    /// Moves the rules on to the next round; true when that finished a trip.
    func advanceRound() -> Bool { false }
    /// Seconds before the choices appear (for games where the prompt is shown first, then hidden).
    var choicesDelay: TimeInterval { 0 }

    // MARK: The game's world (ChatGPT review, phase 1): every right answer visibly changes it
    /// Draws the world as it stands after `steps` right answers in this trip (also after a rotation or a new trip).
    /// Games without a world leave this empty and nothing is drawn.
    func buildWorld(_ node: SKNode, in w: WorldSides, steps: Int, of total: Int) {}
    /// Animates what the newest right answer changed (`steps` now done in this trip). Gentle; Reduce Motion swaps only.
    func advanceWorld(_ node: SKNode, in w: WorldSides, to steps: Int, of total: Int) {}
    /// Width of the centred prompt picture, so the world's columns sit beside it.
    var worldPicture: CGFloat { WorldSides.standardPicture(CL.prompt) }
    let worldNode = SKNode()
    private(set) var worldSteps = 0
    private(set) var worldSides = WorldSides()
    private var worldSize = CGSize.zero
    private func layoutWorld() {
        worldNode.removeAllActions(); worldNode.removeAllChildren(); worldNode.alpha = 1
        buildWorld(worldNode, in: worldSides, steps: worldSteps, of: roundsPerTrip); worldSize = size
    }

    private(set) var CL = ChoiceLayout()
    private(set) var pacing = ChoicePacing()
    let promptNode = SKNode()
    private let cards = SKNode(), dots = SKNode()
    private var moving = false
    private var lastLine: TimeInterval = -9
    private var prefix = ""
    private var celebration: String?            // FeedbackVoice line said before the next prompt (a finished trip)

    func say(_ line: String) {
        if LearningNarration.enabled { LearningNarrator.shared.say(line) } else { Phonics.shared.say(line) }
        lastLine = t
    }
    /// Words already taught in this session (developer learning narration): each is taught once, then just asked.
    static var taught: Set<String> = []
    private var rightAnswers = 0
    /// Teaches the round's new words, each with its card bouncing in time, then asks the question.
    private func teachThenAsk(_ question: String) {
        var lines: [(String, (() -> Void)?)] = []
        for k in 0..<choiceCount {
            let w = choiceName(k); guard !w.isEmpty, !Self.taught.contains(w) else { continue }
            Self.taught.insert(w)
            let parts = LearningLines.teach(w)
            lines.append((parts[0], { [weak self] in self?.bounce(k) })); lines += parts.dropFirst().map { ($0, nil) }
            if let fact = VocabularyFacts.fact(w) { lines.append((fact, nil)) }        // one brief, true fact after the word
        }
        lines.append((question, nil))
        LearningNarrator.shared.say(lines); lastLine = t
    }
    /// A gentle bounce on one card (a gold glow only, under Reduce Motion).
    private func bounce(_ k: Int) {
        for j in glowing where j != k { plate(j)?.strokeColor = PlayArt.ink.withAlphaComponent(0.25) }; glowing = glowing.filter { $0 == k }
        plate(k)?.strokeColor = PlayArt.gold
        if !CalmMotion.enabled { card(k)?.run(.sequence([.scale(to: 1.1, duration: 0.18), .scale(to: 1, duration: 0.22)])) }
        glowing.insert(k)
    }
    /// Cards outlined while their word is being taught; the outline goes when the narration ends (scene clock, step()).
    private var glowing: Set<Int> = []
    private var tripsDone: Int { tripsKey.isEmpty ? 0 : UserDefaults.standard.integer(forKey: tripsKey) }

    override func setUp() {
        backdrop(backdropArt, top: skyTop, bottom: skyBottom)
        playground.speaksWords = false; playground.respawnFood = false
        worldNode.zPosition = 3; addChild(worldNode)            // behind the prompt, in front of the backdrop
        promptNode.zPosition = 5; addChild(promptNode)
        cards.zPosition = 20; addChild(cards)
        dots.zPosition = 60; addChild(dots)
        prefix = welcomeLine
        showRound()
    }

    private func showRound() {
        pacing = ChoicePacing()
        // the number of choices may change from round to round, so the layout is worked out for each round
        CL = ChoiceLayout.compute(width: size.width, height: size.height,
                                  insets: .init(top: SafeArea.top, bottom: SafeArea.bottom, left: SafeArea.leading, right: SafeArea.trailing),
                                  count: choiceCount, promptShare: promptShare)
        dots.position = CL.frame.progress; dots.setScale(CL.frame.progressScale)
        worldSides = WorldSides.compute(prompt: CL.prompt, picture: worldPicture)
        if roundIndex == 0 && worldSteps > 0 {                      // a new trip: the finished world gently makes way for a fresh one
            worldSteps = 0
            if CalmMotion.enabled { layoutWorld() }
            else { worldNode.run(.fadeOut(withDuration: 0.3)) { [weak self] in self?.layoutWorld(); self?.worldNode.alpha = 0; self?.worldNode.run(.fadeIn(withDuration: 0.3)) } }
        } else if worldSize != size { layoutWorld() }
        promptNode.removeAllActions(); promptNode.removeAllChildren(); buildPrompt(promptNode, in: CL.prompt)
        cards.removeAllActions(); cards.removeAllChildren()
        for k in 0..<choiceCount {
            let card = SKNode(), s = CL.choiceSize
            card.position = CL.choices[k]; card.name = "card\(k)"
            card.addChild(PlayArt.plate(CGSize(width: s, height: s)))
            let content = choiceNode(k, side: s * 0.78); content.zPosition = 1; card.addChild(content)
            cards.addChild(card)
        }
        PlayArt.dots(into: dots, count: roundsPerTrip, current: roundIndex, star: tripsDone > 0)
        let ready: () -> Void = { [weak self] in
            guard let self else { return }
            self.moving = false
            let line = self.prefix.isEmpty ? self.promptLine : self.prefix + " " + self.promptLine; self.prefix = ""
            let cheer = self.celebration; self.celebration = nil
            if LearningNarration.enabled { self.teachThenAsk(line) }
            else if let cheer { Phonics.shared.play([.line(cheer), .line(line)]); self.lastLine = self.t }   // in order, never overlapping
            else { self.say(line) }
        }
        moving = true
        if choicesDelay > 0 {                                       // prompt first; the choices follow (a presentation delay, not pacing)
            cards.alpha = 0; promptNode.alpha = 1
            cards.run(.sequence([.wait(forDuration: choicesDelay), .fadeIn(withDuration: CalmMotion.enabled ? 0 : 0.25)]), completion: ready)
        } else if CalmMotion.enabled { cards.alpha = 1; promptNode.alpha = 1; ready() }
        else { cards.alpha = 0; promptNode.alpha = 0; promptNode.run(.fadeIn(withDuration: 0.25)); cards.run(.fadeIn(withDuration: 0.25), completion: ready) }
    }

    private func card(_ k: Int) -> SKNode? { cards.childNode(withName: "card\(k)") }
    private func plate(_ k: Int) -> SKShapeNode? { card(k)?.childNode(withName: "plate") as? SKShapeNode }

    func choose(_ k: Int) {
        guard !moving, k >= 0, k < choiceCount else { return }
        switch pacing.choose(isRight: isRight(k), at: t) {
        case .correct:
            plate(k)?.strokeColor = PlayArt.gold; plate(k)?.lineWidth = 8
            for j in 0..<choiceCount where j != k { card(j)?.removeAllActions(); card(j)?.setScale(1); card(j)?.alpha = 0.4 }
            card(k)?.removeAllActions(); card(k)?.setScale(1)
            if Phase5Polish.reactions[gameID ?? ""] != nil { card(k)?.phase5React(gameID) }   // phase 5: the game's own reaction
            else if !CalmMotion.enabled { card(k)?.run(.sequence([.scale(to: 1.12, duration: 0.14), .scale(to: 1, duration: 0.18)])) }
            Sfx.chime(79 + roundIndex * 2); Burst.emit(.sparkles, at: CL.choices[k], in: self, count: 10)
            routeSound.play()                                       // the game's own sound with the shared chime
            MascotEvent.correct.post()
            if LearningNarration.enabled {
                rightAnswers += 1
                // now and then (every third right answer) a supportive line with the child's name, if a grown-up set one
                let named = ChildName.forRemarks().flatMap { n in rightAnswers % 3 == 2 ? LearningLines.praise(rightAnswers, name: n) : nil }
                LearningNarrator.shared.say([(praise(k), nil)] + (named.map { [($0, nil)] } ?? [])); lastLine = t
            } else {
                rightAnswers += 1
                // the game's own specific feedback first; every second right answer adds a varied, de-duplicated
                // line from the praise bank (with the nickname now and then), spoken as ONE line so voices never overlap
                if rightAnswers % 2 == 0 {                           // the game's own words, then Oopsy's cheer, in order
                    Phonics.shared.play([.line(praise(k)), .line(FeedbackVoice.correctLine(name: ChildName.forRemarks()))]); lastLine = t
                } else { say(praise(k)) }
            }
            celebrate(k)
            worldSteps = min(roundIndex + 1, roundsPerTrip)          // the world changes with every right answer
            advanceWorld(worldNode, in: worldSides, to: worldSteps, of: roundsPerTrip)
        case .tryAgain(let hint):
            MascotEvent.retry.post()                                 // an encouraging wave, never a sad face
            Sfx.boing()                                              // calm: nothing is lost, just try another one
            if !CalmMotion.enabled, let c = card(k), c.action(forKey: "no") == nil {
                c.run(.sequence([.moveBy(x: -7, y: 0, duration: 0.05), .moveBy(x: 14, y: 0, duration: 0.1), .moveBy(x: -7, y: 0, duration: 0.05)]), withKey: "no")
            }
            if LearningNarration.enabled, let right = (0..<choiceCount).first(where: isRight) {
                // warmly show and say the right one, then the child tries again (no "wrong", no lost progress)
                LearningNarrator.shared.say(LearningLines.model(choiceName(right)).enumerated().map { ($0.element, $0.offset == 0 ? { [weak self] in self?.bounce(right) } : nil) })
                lastLine = t
            } else if t - lastLine > 2 { say(hint ? promptLine : FeedbackVoice.pick(FeedbackVoice.retry)) }   // kind, never "wrong"
            if hint { showHint() }
        case .ignored:
            break                                                    // still pausing after the last choice
        }
    }

    private func showHint() {
        for k in 0..<choiceCount where isRight(k) {
            plate(k)?.strokeColor = PlayArt.gold; plate(k)?.lineWidth = 7
            if !CalmMotion.enabled, let c = card(k), c.action(forKey: "hint") == nil {
                c.run(.repeatForever(.sequence([.scale(to: 1.07, duration: 0.5), .scale(to: 1, duration: 0.5)])), withKey: "hint")
            }
        }
    }

    override func handleTap(at p: CGPoint) -> Bool {
        if let k = CL.choiceIndex(at: p) { choose(k); return true }
        if CL.prompt.contains(p) {                                                                 // hear it again
            if !moving, t - lastLine > 0.8 { if LearningNarration.enabled { LearningNarrator.shared.replay(); lastLine = t } else { say(promptLine) } }
            return true
        }
        return false
    }

    override func step(_ dt: TimeInterval) {
        if !glowing.isEmpty, !moving, !LearningNarrator.shared.isNarrating {
            for j in glowing { plate(j)?.strokeColor = PlayArt.ink.withAlphaComponent(0.25) }; glowing = []
        }
        // a right answer is enjoyed for ChoicePacing.correctPause on the scene's clock, then the next round comes
        guard !moving, pacing.next(at: t) else { return }
        if advanceRound() {
            if !tripsKey.isEmpty { let d = UserDefaults.standard; d.set(d.integer(forKey: tripsKey) + 1, forKey: tripsKey) }
            Sfx.chime(91); Burst.emit(.stars, at: .zero, in: self, count: 16)
            prefix = tripLine; celebration = RouteAudio.shared.takeReaction() ?? FeedbackVoice.pick(FeedbackVoice.trip)   // the game's own reaction when it may speak one
            MascotEvent.tripComplete.post()                          // Oopsy celebrates the finished trip
        }
        moving = true
        if CalmMotion.enabled { showRound() }
        else { promptNode.run(.fadeOut(withDuration: 0.25)); cards.run(.fadeOut(withDuration: 0.25)) { [weak self] in self?.showRound() } }
    }

    // MARK: VoiceOver

    override var accessibilitySummary: String {
        promptLine + " Choices: " + (0..<choiceCount).map { choiceName($0) }.joined(separator: ", ") + ". Round \(roundIndex + 1) of \(roundsPerTrip)."
    }
    override var accessibilityActionNames: [String] { ["Hear it again"] + (0..<choiceCount).map { "Choose \(choiceName($0))" } }
    override func performAccessibilityAction(_ name: String) {
        if name == "Hear it again" { say(promptLine); return }
        if let k = (0..<choiceCount).first(where: { "Choose \(choiceName($0))" == name }) { choose(k) }
    }
}

/// Base scene for "make it / care for it" games (StepsGame): the stage shows what is being made, the tray holds the
/// things to carry (tap them or carry them up) or one big button to press. Subclasses supply the plans, the words
/// and how the stage looks after each step.
class StepsGameScene: PlaygroundScene {
    override var reactsOnQuietPlay: Bool { false }   // the kit speaks the game's reaction at a finished trip / make
    // What a subclass provides
    var plans: [[MakeStep]] { [] }
    var standIns: [String: String] { [:] }
    var tripsKey: String { "" }
    var backdropArt: String { "" }
    var skyTop: UIColor { UIColor(red: 0.93, green: 0.92, blue: 1, alpha: 1) }
    var skyBottom: UIColor { UIColor(red: 0.90, green: 0.97, blue: 0.93, alpha: 1) }
    var welcomeLine: String { "" }
    var doneLine: String { "All done!" }
    /// What is said when a step begins.
    func line(for step: MakeStep) -> String { "" }
    /// The picture on the big button for a press step.
    func actionIcon(for step: MakeStep, side: CGFloat) -> SKNode { PlayArt.symbol("hand.tap.fill", side: side) }
    /// One picture per plan for the default stage (art name, development stand-in).
    var heroArt: [(art: String, standIn: String)] { [] }
    /// Draws the stage for the game's present state (called after every change). By default: this plan's picture
    /// with everything carried so far laid out in front of it.
    func buildHero(_ node: SKNode, in rect: CGRect) {
        guard !heroArt.isEmpty else { return }
        let a = heroArt[game.round % heroArt.count], side = min(rect.height * 0.9, rect.width * 0.7, 420)
        let main = PlayArt.sprite(a.art, standIn: a.standIn, side: side); main.position = CGPoint(x: rect.midX, y: rect.midY); main.name = "main"; node.addChild(main)
        layOutPlaced(in: node, rect: rect, side: min(side * 0.32, SL.itemSize * 0.8))
    }
    /// Extra effect when something arrives on the stage or the button is pressed. By default a press makes the
    /// stage picture wobble (not under Reduce Motion).
    func reacted(to step: MakeStep, item: String?) {
        if item == nil { routeSound.play() }                    // the game's own sound for each press of the big button
        if Phase5Polish.reactions[gameID ?? ""] != nil {         // phase 5: the stage reacts with the game's own moment
            heroNode.childNode(withName: "main")?.phase5React(gameID); return
        }
        guard !CalmMotion.enabled, let main = heroNode.childNode(withName: "main") else { return }
        if item != nil {                                        // phase 2: a soft squash as something lands on the stage
            main.run(.sequence([.scaleY(to: 1 - arrivalSquash, duration: 0.08), .scaleY(to: 1, duration: 0.12)]), withKey: "arrive"); return
        }
        main.run(.sequence([.rotate(toAngle: 0.07, duration: 0.09), .rotate(toAngle: -0.07, duration: 0.16), .rotate(toAngle: 0, duration: 0.09)]))
    }

    // MARK: Phase 2 (ChatGPT flagship review): the finished make is shown off
    /// The effect that surrounds the finished make (each game picks its own).
    var wowEffect: WorldFX.Kind { .stars }
    /// How much the stage picture squashes when something lands on it (share of its height).
    var arrivalSquash: CGFloat { 0.04 }
    /// The wow beat at a finished make, inside the kit's finish pause: the creation swells a little and tilts left and
    /// right while the game's own effect plays round it. Reduce Motion: the effect's soft tint only.
    func showcase() {
        let r = SL.hero
        WorldFX.play(wowEffect, in: self, band: r.insetBy(dx: -r.width * 0.1, dy: 0), seconds: StepsGame.showcaseHold)
        guard !CalmMotion.enabled, let main = heroNode.childNode(withName: "main") else { return }
        main.run(.sequence([.group([.scale(to: 1.12, duration: 0.3), .rotate(toAngle: 0.06, duration: 0.3)]), .rotate(toAngle: -0.06, duration: 0.4),
                            .group([.rotate(toAngle: 0, duration: 0.3), .scale(to: 1, duration: 0.3)])]), withKey: "showcase")
    }

    private(set) var game = StepsGame(plans: [[.tap("wait", 1)]])
    private(set) var SL = StepsLayout()
    let heroNode = SKNode()
    private let items = HomingItems()
    private let actionNode = SKNode(), dots = SKNode()
    private var heroTarget: PlayTarget!
    private var lastLine: TimeInterval = -9
    private var prefix = ""
    private var celebration: String?            // FeedbackVoice line said before the next step

    /// Lays the things carried so far along the bottom of `rect` (a simple, readable default for the stage).
    func layOutPlaced(in node: SKNode, rect: CGRect, side: CGFloat) {
        let things = game.placed; guard !things.isEmpty else { return }
        let perRow = max(1, Int(rect.width / (side * 1.05))), rows = (things.count + perRow - 1) / perRow
        for (k, w) in things.enumerated() {
            let r = k / perRow, inRow = min(perRow, things.count - r * perRow)
            let pic = PlayArt.picture(w, standIn: standIns[w] ?? "🎁", side: side)
            pic.position = CGPoint(x: rect.midX + (CGFloat(k % perRow) - CGFloat(inRow - 1) / 2) * side * 1.05, y: rect.minY + side * 0.55 + CGFloat(rows - 1 - r) * side * 0.9)
            pic.zPosition = 2; node.addChild(pic)
        }
    }
    func say(_ line: String) {
        if LearningNarration.enabled { LearningNarrator.shared.say(line) } else { Phonics.shared.say(line) }
        lastLine = t
    }
    private var roundsSaved: Int { tripsKey.isEmpty ? 0 : UserDefaults.standard.integer(forKey: tripsKey) }
    var heroCentre: CGPoint { CGPoint(x: SL.hero.midX, y: SL.hero.midY) }

    override func setUp() {
        backdrop(backdropArt, top: skyTop, bottom: skyBottom)
        playground.speaksWords = false; playground.respawnFood = false
        physicsWorld.gravity = .zero
        game = StepsGame(plans: plans)
        SL = StepsLayout.compute(width: size.width, height: size.height,
                                 insets: .init(top: SafeArea.top, bottom: SafeArea.bottom, left: SafeArea.leading, right: SafeArea.trailing))
        heroNode.zPosition = 4; addChild(heroNode)
        heroTarget = PlayTarget(rect: SL.hero, capacity: 6) { $0.tags.contains("item") }
        playground.addTarget(heroTarget)
        actionNode.position = SL.action; actionNode.zPosition = 60; addChild(actionNode)
        dots.position = SL.frame.progress; dots.setScale(SL.frame.progressScale); dots.zPosition = 60; addChild(dots)
        prefix = welcomeLine
        showStep()
    }

    private func redraw() {
        heroNode.removeAllChildren(); buildHero(heroNode, in: SL.hero)
        PlayArt.dots(into: dots, count: game.plan.count, current: game.finished ? game.plan.count : game.step, star: roundsSaved > 0)
    }

    /// Brings the tray in line with the current step and says what to do.
    private func showStep() {
        items.clear(in: playground); heroTarget?.clear()
        actionNode.removeAllActions(); actionNode.removeAllChildren(); actionNode.setScale(1)
        redraw()
        guard let step = game.current else { return }
        switch step.kind {
        case .carry(let things):
            for (k, w) in things.enumerated() { items.put(w, standIn: standIns[w] ?? "🎁", size: SL.itemSize * 0.9, tag: "item", at: SL.places(things.count)[k], in: playground) }
        case .tap:
            actionNode.addChild(PlayArt.disc(radius: SL.actionRadius, icon: actionIcon(for: step, side: SL.actionRadius * 1.2)))
            if !CalmMotion.enabled { actionNode.run(.repeatForever(.sequence([.scale(to: 1.08, duration: 0.55), .scale(to: 1, duration: 0.55)]))) }
        }
        let l = line(for: step); let full = prefix.isEmpty ? l : prefix + " " + l; prefix = ""
        let cheer = celebration; celebration = nil
        if let cheer, !LearningNarration.enabled { Phonics.shared.play([.line(cheer), .line(full)]); lastLine = t } else { say(full) }
    }

    private func after(_ r: StepsGame.Result, step: MakeStep, item: String?) {
        switch r {
        case .more: redraw()
        case .stepDone: Sfx.chime(79 + game.step * 2); celebration = FeedbackVoice.pick(FeedbackVoice.stepDone); showStep(); MascotEvent.roundComplete.post()
        case .allDone:
            items.clear(in: playground); actionNode.removeAllActions(); actionNode.removeAllChildren(); redraw()
            Sfx.chime(91); Burst.emit(.stars, at: heroCentre, in: self, count: 14)
            showcase()
            if LearningNarration.enabled { say(doneLine) }
            else { Phonics.shared.play([.line(doneLine), .line(RouteAudio.shared.takeReaction() ?? FeedbackVoice.pick(FeedbackVoice.made))]); lastLine = t }   // the game's line, then the cheer
            MascotEvent.madeSomething.post()
        case .ignored: return
        }
        reacted(to: step, item: item)
    }

    /// Something was tapped in the tray or carried onto the stage: the same rule either way.
    private func give(_ o: PlayObject) {
        guard let step = game.current else { return }
        let word = o.word, from = o.position, r = game.carry(word, at: t)
        guard r != .ignored else { return }
        items.take(o, from: playground); Sfx.pop()
        let pic = PlayArt.picture(word, standIn: standIns[word] ?? "🎁", side: SL.itemSize * 0.9); pic.position = from; pic.zPosition = 20; addChild(pic)
        let go: SKAction = CalmMotion.enabled ? .fadeOut(withDuration: 0.2) : .group([.move(to: heroCentre, duration: 0.22), .fadeOut(withDuration: 0.22)])
        pic.run(.sequence([go, .removeFromParent()]))
        if r == .more, t - lastLine > 0.8 { say(word) }
        after(r, step: step, item: word)
    }

    private func press() {
        guard let step = game.current else { return }
        let r = game.tap(at: t)
        guard r != .ignored else { return }                            // still reacting to the last press
        Sfx.boing(); Burst.emit(.sparkles, at: heroCentre, in: self, count: 6)
        after(r, step: step, item: nil)
    }

    override func playgroundTapped(_ o: PlayObject) { give(o) }
    override func playgroundDropped(_ o: PlayObject, into target: PlayTarget) { target.clear(); if target === heroTarget { give(o) } }

    override func handleTap(at p: CGPoint) -> Bool {
        guard let step = game.current else { return SL.hero.contains(p) || SL.tray.contains(p) }
        if case .tap = step.kind, hypot(p.x - SL.action.x, p.y - SL.action.y) <= SL.actionRadius + 6 { press(); return true }
        if SL.hero.contains(p), !items.isNear(p, within: SL.itemSize * 0.6) {                               // hear it again
            if t - lastLine > 0.8 { say(line(for: step)) }
            return true
        }
        return false
    }

    override func step(_ dt: TimeInterval) {
        items.glideHome()
        // a finished round is enjoyed for StepsGame.finishPause on the scene's clock, then the next plan begins
        guard game.next(at: t) else { return }
        if !tripsKey.isEmpty { let d = UserDefaults.standard; d.set(d.integer(forKey: tripsKey) + 1, forKey: tripsKey) }
        showStep()
    }

    // MARK: VoiceOver

    override var accessibilitySummary: String {
        guard let step = game.current else { return doneLine }
        return line(for: step) + " Step \(game.step + 1) of \(game.plan.count)." + (game.remaining.isEmpty ? "" : " Still to bring: " + game.remaining.joined(separator: ", ") + ".")
    }
    override var accessibilityActionNames: [String] {
        guard let step = game.current else { return [] }
        if case .tap = step.kind { return ["Hear it again", "Press the button"] }
        return ["Hear it again"] + game.remaining.map { "Bring \($0)" }
    }
    override func performAccessibilityAction(_ name: String) {
        guard let step = game.current else { return }
        if name == "Hear it again" { say(line(for: step)) }
        else if name == "Press the button" { press() }
        else if let o = items.object(String(name.dropFirst("Bring ".count))) { give(o) }
    }
}

/// Base scene for table-driven question games (QuizGame on ChoiceGameScene). Subclasses supply the table, the words
/// and the pictures.
class QuizGameScene: ChoiceGameScene {
    var table: [QuizRound] { [] }
    var perTrip: Int { 5 }
    /// The spoken question for a prompt.
    func question(_ prompt: String) -> String { "" }
    /// How a choice is spoken (VoiceOver, praise).
    func spoken(_ choice: String) -> String { choice }
    func drawPrompt(_ prompt: String, in node: SKNode, rect: CGRect) {}
    func drawChoice(_ choice: String, side: CGFloat) -> SKNode { SKNode() }

    private(set) lazy var quiz: QuizGame = QuizGame(rounds: table, perTrip: perTrip)
    var shown: QuizGame.Shown { quiz.shown }

    override var choiceCount: Int { shown.choices.count }
    override var roundsPerTrip: Int { perTrip }
    override var roundIndex: Int { quiz.index }
    override var promptLine: String { question(shown.prompt) }
    override func buildPrompt(_ node: SKNode, in rect: CGRect) { drawPrompt(shown.prompt, in: node, rect: rect) }
    override func choiceNode(_ k: Int, side: CGFloat) -> SKNode { drawChoice(shown.choices[k], side: side) }
    override func choiceName(_ k: Int) -> String { spoken(shown.choices[k]) }
    override func isRight(_ k: Int) -> Bool { k == shown.answer }
    override func praise(_ k: Int) -> String { "Yes! " + spoken(shown.choices[k]) + "!" }
    override func advanceRound() -> Bool { quiz.advance() }
}
