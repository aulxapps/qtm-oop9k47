import SpriteKit
import UIKit

// Developer-only PROTOTYPES: Dot-to-Dot, Finger Maze, Heavy and Light. Rules and layouts are in
// Logic/PrototypeGames.swift (mirrored by scripts/check_prototypes.py). Pictures fall back to the interim
// cartoon art until owner-approved artwork exists; no prototype is ever shown to children.

private let ink = UIColor(red: 0.45, green: 0.33, blue: 0.70, alpha: 1)
private let gold = UIColor(red: 1, green: 0.78, blue: 0.30, alpha: 1)
private let road = UIColor(red: 1, green: 0.98, blue: 0.94, alpha: 1)
private let beamColour = UIColor(red: 0.93, green: 0.58, blue: 0.36, alpha: 1)

private func safeInsets() -> ProtoCanvas.Insets {
    .init(top: SafeArea.top, bottom: SafeArea.bottom, left: SafeArea.leading, right: SafeArea.trailing)
}
private func fit(_ tex: SKTexture, in side: CGFloat) -> CGSize {
    let s = tex.size(), k = side / max(s.width, s.height, 1)
    return CGSize(width: s.width * k, height: s.height * k)
}
private func polyline(_ pts: [CGPoint], closed: Bool = false) -> CGPath {
    let path = CGMutablePath()
    guard let first = pts.first else { return path }
    path.move(to: first)
    for q in pts.dropFirst() { path.addLine(to: q) }
    if closed { path.closeSubpath() }
    return path
}

/// One dot per picture, maze or round of the set, beside the back button (gold once done).
final class ProtoSetDots: SKNode {
    func show(count: Int, done: Int, at p: CGPoint) {
        removeAllChildren(); position = p
        for k in 0..<count {
            let d = SKShapeNode(circleOfRadius: k == done ? 9 : 7)
            d.fillColor = k < done ? gold : (k == done ? .white : UIColor(white: 1, alpha: 0.5))
            d.strokeColor = ink.withAlphaComponent(0.5); d.lineWidth = 2
            d.position = CGPoint(x: (CGFloat(k) - CGFloat(count - 1) / 2) * 24, y: 0); addChild(d)
        }
    }
}

/// A soft white card behind the play area.
private func playCard(_ c: ProtoCanvas, in scene: SKScene) {
    let card = SKShapeNode(rectOf: CGSize(width: c.side + 28, height: c.side + 28), cornerRadius: 40)
    card.fillColor = UIColor(white: 1, alpha: 0.7); card.strokeColor = .clear
    card.position = c.center; card.zPosition = 1; scene.addChild(card)
}

// MARK: - Dot-to-Dot

/// LEARN prototype · join glowing dots in order; the picture appears and is named. No numerals: the next dot shines.
final class DotToDotScene: PlaygroundScene {
    private var game = DotToDotGame()
    private var L = DotLayout()
    private let board = SKNode(), setDots = ProtoSetDots()
    private let lines = SKShapeNode(), live = SKShapeNode()
    private var dotNodes: [SKShapeNode] = []
    private var finger: UITouch?
    private var lastLine: TimeInterval = -9
    private static let colours: [String: UIColor] = [
        "kite": UIColor(red: 0.93, green: 0.58, blue: 0.36, alpha: 1), "house": UIColor(red: 1, green: 0.71, blue: 0.55, alpha: 1),
        "star": gold, "boat": UIColor(red: 0.35, green: 0.78, blue: 0.75, alpha: 1),
        "fish": UIColor(red: 0.98, green: 0.63, blue: 0.26, alpha: 1), "heart": UIColor(red: 0.93, green: 0.47, blue: 0.43, alpha: 1),
    ]

    override var ambience: AmbientLoop? { .birdsong }
    private func say(_ s: String) { Phonics.shared.say(s); lastLine = t }

    override func setUp() {
        backdrop("proto_dots_bg", top: UIColor(red: 0.90, green: 0.92, blue: 1, alpha: 1), bottom: UIColor(red: 1, green: 0.97, blue: 0.92, alpha: 1))
        physicsWorld.gravity = .zero; playground.speaksWords = false; playground.respawnFood = false
        L = DotLayout.compute(width: size.width, height: size.height, insets: safeInsets())
        playCard(L.canvas, in: self)
        board.zPosition = 5; addChild(board)
        setDots.zPosition = 60; addChild(setDots)
        game.start(at: t)
        showPicture()
    }
    override func afterSetUp() { say("Tap the shiny dot!") }

    private func showPicture() {
        board.removeAllChildren(); dotNodes = []
        for line in [lines, live] {
            line.path = nil; line.strokeColor = ink; line.lineWidth = max(8, L.dotRadius * 0.5)
            line.lineCap = .round; line.lineJoin = .round; line.zPosition = 1; board.addChild(line)
        }
        live.strokeColor = ink.withAlphaComponent(0.35)
        for (k, q) in L.points(game.picture).enumerated() {
            let d = SKShapeNode(circleOfRadius: L.dotRadius)
            d.position = q; d.lineWidth = 4; d.zPosition = 3; d.name = "dot\(k)"
            board.addChild(d); dotNodes.append(d)
        }
        setDots.show(count: DotToDotGame.picturesPerSet, done: game.inSet, at: L.canvas.progress)
        refresh()
    }

    private func refresh() {
        let q = L.points(game.picture)
        lines.path = game.next > 1 ? polyline(Array(q.prefix(game.next)), closed: game.finished) : nil
        for (k, d) in dotNodes.enumerated() {
            d.removeAction(forKey: "pulse"); d.setScale(1)
            if k < game.next { d.fillColor = gold; d.strokeColor = ink.withAlphaComponent(0.6) }
            else if k == game.next && !game.finished {
                d.fillColor = .white; d.strokeColor = gold; d.lineWidth = 6
                if !CalmMotion.enabled { d.run(.repeatForever(.sequence([.scale(to: 1.22, duration: 0.45), .scale(to: 1, duration: 0.45)])), withKey: "pulse") }
            } else { d.fillColor = UIColor(white: 1, alpha: 0.85); d.strokeColor = ink.withAlphaComponent(0.3); d.lineWidth = 4 }
        }
    }

    private func handle(_ q: CGPoint, moving: Bool) {
        let k = L.dot(at: q, in: game.picture)
        switch game.touch(dot: k, at: t) {
        case .joined(let i):
            Sfx.chime(72 + i * 2); Haptics.tap(); refresh()
            if let d = dotNodes[safe: i] { Burst.emit(.sparkles, at: d.position, in: self, count: 6) }
        case .finished:
            refresh(); live.path = nil; finish()
        case .notYet:
            guard !moving else { return }
            Sfx.boing()
            if let d = dotNodes[safe: game.next], !CalmMotion.enabled { d.run(.sequence([.scale(to: 1.4, duration: 0.15), .scale(to: 1, duration: 0.2)])) }
            if t - lastLine > 2.5 { say("This shiny one first!") }
        case .none:
            if !moving, k == nil { Sfx.pop(); Burst.emit(.sparkles, at: q, in: self, count: 4) }
        }
    }

    private func finish() {
        let pic = game.picture
        let fill = SKShapeNode(path: polyline(pic.fill.map(L.canvas.point), closed: true))
        fill.fillColor = (Self.colours[pic.word] ?? gold).withAlphaComponent(0.85); fill.strokeColor = .clear
        fill.zPosition = 0; fill.alpha = 0; board.addChild(fill)
        fill.run(.fadeIn(withDuration: CalmMotion.enabled ? 0 : 0.5))
        Sfx.tada(); Haptics.success()
        Burst.emit(.stars, at: L.canvas.center, in: self, count: 18)
        say("A \(pic.word)!")
    }

    override func touchesBegan(_ touches: Set<UITouch>, with event: UIEvent?) {
        for touch in touches {
            if finger == nil { finger = touch }
            handle(touch.location(in: self), moving: false)
        }
    }
    override func touchesMoved(_ touches: Set<UITouch>, with event: UIEvent?) {
        guard let f = finger, touches.contains(f) else { return }
        let q = f.location(in: self)
        handle(q, moving: true)
        if game.next > 0, !game.finished, let from = L.points(game.picture)[safe: game.next - 1] { live.path = polyline([from, q]) }
        else { live.path = nil }
    }
    override func touchesEnded(_ touches: Set<UITouch>, with event: UIEvent?) {
        if let f = finger, touches.contains(f) { finger = nil; live.path = nil }
    }
    override func touchesCancelled(_ touches: Set<UITouch>, with event: UIEvent?) { touchesEnded(touches, with: event) }

    override func step(_ dt: TimeInterval) {
        if game.hintDue(at: t), t - lastLine > 6 {
            say("Tap the shiny dot!")
            if let d = dotNodes[safe: game.next] { Burst.emit(.sparkles, at: d.position, in: self, count: 8) }
        }
        switch game.advance(at: t) {
        case .wait: break
        case .next: Sfx.whoosh(); showPicture()
        case .setDone:
            Sfx.chime(91); Burst.emit(.stars, at: .zero, in: self, count: 20); say("Six pictures! Well done!"); showPicture()
        }
    }

    override var accessibilitySummary: String {
        "Dot to dot. Picture \(game.inSet + 1) of \(DotToDotGame.picturesPerSet). " + (game.finished ? "A \(game.picture.word)!" : "Dot \(game.next + 1) of \(game.picture.dots.count) is shining.")
    }
    override var accessibilityActionNames: [String] { ["Join the shining dot"] }
    override func performAccessibilityAction(_ name: String) {
        if let q = L.points(game.picture)[safe: game.next] { handle(q, moving: false) }
    }
}

// MARK: - Finger Maze

/// FUN prototype · hold the toy and slide it along a wide, soft path to its home. There are no walls to bump:
/// a finger off the path simply leaves the toy waiting, and nothing is ever lost.
final class FingerMazeScene: PlaygroundScene {
    private var game = FingerMazeGame()
    private var L = MazeLayout()
    private let board = SKNode(), setDots = ProtoSetDots()
    private let trail = SKShapeNode()
    private var toy = SKSpriteNode(), home = SKSpriteNode()
    private var pts: [CGPoint] = []
    private var finger: UITouch?
    private var lastLine: TimeInterval = -9, lastWait: TimeInterval = -9
    private static let standIns = ["bunny": "🐰", "carrot": "🥕", "teddy": "🧸", "blanket": "🛏️", "monkey": "🐵", "banana": "🍌",
                                   "duck": "🦆", "boat": "⛵", "panda": "🐼", "ball": "⚽"]

    override var ambience: AmbientLoop? { .birdsong }
    private func say(_ s: String) { Phonics.shared.say(s); lastLine = t }

    override func setUp() {
        backdrop("proto_maze_bg", top: UIColor(red: 0.86, green: 0.95, blue: 0.90, alpha: 1), bottom: UIColor(red: 1, green: 0.96, blue: 0.90, alpha: 1))
        physicsWorld.gravity = .zero; playground.speaksWords = false; playground.respawnFood = false
        L = MazeLayout.compute(width: size.width, height: size.height, insets: safeInsets())
        playCard(L.canvas, in: self)
        board.zPosition = 5; addChild(board)
        setDots.zPosition = 60; addChild(setDots)
        showMaze()
    }
    override func afterSetUp() { say("Take the \(game.maze.toy) to the \(game.maze.home)!") }

    private func sprite(_ word: String) -> SKSpriteNode {
        let tex = PlayObject.texture(word: word, art: Self.standIns[word] ?? "⭐")
        let n = SKSpriteNode(texture: tex); n.size = fit(tex, in: L.toySize); return n
    }

    private func showMaze() {
        board.removeAllChildren()
        pts = L.points(game.maze)
        let path = polyline(pts)
        let edge = SKShapeNode(path: path); edge.strokeColor = ink.withAlphaComponent(0.16); edge.lineWidth = L.corridor * 2 + 12
        let lane = SKShapeNode(path: path); lane.strokeColor = road; lane.lineWidth = L.corridor * 2
        for (k, n) in [edge, lane, trail].enumerated() { n.lineCap = .round; n.lineJoin = .round; n.zPosition = CGFloat(k); if n.parent == nil { board.addChild(n) } }
        trail.path = nil; trail.strokeColor = gold.withAlphaComponent(0.85); trail.lineWidth = L.corridor * 0.45
        let glow = SKShapeNode(circleOfRadius: L.toySize * 0.62); glow.fillColor = gold.withAlphaComponent(0.3); glow.strokeColor = .clear
        glow.position = pts.last ?? .zero; glow.zPosition = 3; board.addChild(glow)
        if !CalmMotion.enabled { glow.run(.repeatForever(.sequence([.scale(to: 1.1, duration: 0.8), .scale(to: 1, duration: 0.8)]))) }
        home = sprite(game.maze.home); home.position = pts.last ?? .zero; home.zPosition = 4; board.addChild(home)
        toy = sprite(game.maze.toy); toy.position = pts.first ?? .zero; toy.zPosition = 6; board.addChild(toy)
        setDots.show(count: FingerMazeGame.mazesPerSet, done: game.inSet, at: L.canvas.progress)
    }

    private func walked() -> [CGPoint] {
        var out: [CGPoint] = [pts[0]], left = game.progress
        for (a, b) in zip(pts, pts.dropFirst()) {
            let l = hypot(b.x - a.x, b.y - a.y)
            if left <= l { out.append(FingerMazeGame.point(at: game.progress, on: pts)); break }
            out.append(b); left -= l
        }
        return out
    }

    private func drive(_ q: CGPoint) {
        switch game.drag(to: q, along: pts, corridor: L.corridor, at: t) {
        case .moved:
            let to = FingerMazeGame.point(at: game.progress, on: pts)
            if abs(to.x - toy.position.x) > 1 { toy.xScale = abs(toy.xScale) * (to.x < toy.position.x ? -1 : 1) }
            toy.position = to; trail.path = polyline(walked())
        case .waiting:
            if t - lastWait > 1, !CalmMotion.enabled { toy.run(.sequence([.rotate(toAngle: 0.12, duration: 0.08), .rotate(toAngle: -0.12, duration: 0.12), .rotate(toAngle: 0, duration: 0.08)])); lastWait = t }
            if t - lastLine > 4 { say("Back to the path!") }
        case .home:
            toy.position = pts.last ?? toy.position; trail.path = polyline(pts)
            finger = nil; toy.setScale(1); arrive()
        case .none: break
        }
    }

    private func arrive() {
        Sfx.tada(); Haptics.success()
        Burst.emit(.hearts, at: home.position, in: self, count: 14)
        if !CalmMotion.enabled { toy.run(.sequence([.scale(to: 1.25, duration: 0.18), .scale(to: 1, duration: 0.18)])) }
        say("The \(game.maze.toy) found the \(game.maze.home)!")
    }

    override func touchesBegan(_ touches: Set<UITouch>, with event: UIEvent?) {
        for touch in touches where finger == nil && !game.finished {
            let q = touch.location(in: self)
            if hypot(q.x - toy.position.x, q.y - toy.position.y) <= L.toySize * 0.8 {
                finger = touch; Sfx.pop(); Haptics.tap(); toy.setScale(1.12); drive(q)
            } else {
                Sfx.pop()
                if !CalmMotion.enabled { toy.run(.sequence([.scale(to: 1.15, duration: 0.12), .scale(to: 1, duration: 0.12)])) }
                if t - lastLine > 3 { say("Hold the \(game.maze.toy) and slide!") }
            }
        }
    }
    override func touchesMoved(_ touches: Set<UITouch>, with event: UIEvent?) {
        guard let f = finger, touches.contains(f) else { return }
        drive(f.location(in: self))
    }
    override func touchesEnded(_ touches: Set<UITouch>, with event: UIEvent?) {
        if let f = finger, touches.contains(f) { finger = nil; toy.setScale(1) }
    }
    override func touchesCancelled(_ touches: Set<UITouch>, with event: UIEvent?) { touchesEnded(touches, with: event) }

    override func step(_ dt: TimeInterval) {
        switch game.advance(at: t) {
        case .wait: break
        case .next: Sfx.whoosh(); showMaze(); say("Take the \(game.maze.toy) to the \(game.maze.home)!")
        case .setDone:
            Sfx.chime(91); Burst.emit(.stars, at: .zero, in: self, count: 20); say("Five friends home! Well done!")
            showMaze()
        }
    }

    override var accessibilitySummary: String {
        let total = FingerMazeGame.length(pts), done = total > 0 ? Int(game.progress / total * 100) : 0
        return "Finger maze. Take the \(game.maze.toy) to the \(game.maze.home). \(done) percent of the way."
    }
    override var accessibilityActionNames: [String] { ["Move along the path"] }
    override func performAccessibilityAction(_ name: String) {
        guard !game.finished else { return }
        drive(FingerMazeGame.point(at: game.progress + L.corridor * 1.4, on: pts))
    }
}

// MARK: - Heavy and Light

/// LEARN prototype · put two things on a toy see-saw scale; the heavy side goes down. Then: "Tap the heavy one!"
final class BalanceScene: PlaygroundScene {
    private var game = BalanceGame()
    private var L = BalanceLayout()
    private let beam = SKShapeNode(), strings = SKShapeNode(), setDots = ProtoSetDots()
    private var pans: [SKShapeNode] = []                       // left, right
    private var loads: [SKSpriteNode?] = [nil, nil]
    private var targets: [PlayTarget] = []
    private var tray: [(object: PlayObject, home: CGPoint)] = []
    private var tilt: CGFloat = 0
    private var askedAt: TimeInterval?
    private var lastLine: TimeInterval = -9
    private static let standIns = ["feather": "🪶", "leaf": "🍃", "balloon": "🎈", "egg": "🥚", "ball": "⚽", "apple": "🍎",
                                   "teddy": "🧸", "block": "🧱", "rock": "🪨", "watermelon": "🍉"]

    override var ambience: AmbientLoop? { .birdsong }
    private func say(_ s: String) { Phonics.shared.say(s); lastLine = t }
    private static func side(_ k: Int) -> CGFloat { k == 0 ? -1 : 1 }

    override func setUp() {
        backdrop("proto_scale_bg", top: UIColor(red: 1, green: 0.94, blue: 0.86, alpha: 1), bottom: UIColor(red: 0.92, green: 0.96, blue: 0.90, alpha: 1))
        physicsWorld.gravity = .zero; playground.speaksWords = false; playground.respawnFood = false
        L = BalanceLayout.compute(width: size.width, height: size.height, insets: safeInsets())
        playCard(L.canvas, in: self)
        // the stand: a post and a wide foot, under the beam
        let footY = L.canvas.center.y - L.canvas.side * 0.22
        let post = SKShapeNode(rectOf: CGSize(width: 22, height: L.pivot.y - footY), cornerRadius: 10)
        post.fillColor = beamColour.withAlphaComponent(0.85); post.strokeColor = .clear
        post.position = CGPoint(x: L.pivot.x, y: (L.pivot.y + footY) / 2); post.zPosition = 2; addChild(post)
        let foot = SKShapeNode(rectOf: CGSize(width: L.arm * 0.9, height: 22), cornerRadius: 11)
        foot.fillColor = beamColour; foot.strokeColor = .clear; foot.position = CGPoint(x: L.pivot.x, y: footY); foot.zPosition = 2; addChild(foot)
        strings.strokeColor = ink.withAlphaComponent(0.45); strings.lineWidth = 3; strings.zPosition = 3; addChild(strings)
        beam.path = CGPath(roundedRect: CGRect(x: -L.arm - 12, y: -9, width: L.arm * 2 + 24, height: 18), cornerWidth: 8, cornerHeight: 8, transform: nil)
        beam.fillColor = beamColour; beam.strokeColor = .clear; beam.position = L.pivot; beam.zPosition = 4; addChild(beam)
        let hub = SKShapeNode(circleOfRadius: 16); hub.fillColor = gold; hub.strokeColor = .white; hub.lineWidth = 3
        hub.position = L.pivot; hub.zPosition = 5; addChild(hub)
        for _ in 0..<2 {
            let pan = SKShapeNode(path: CGPath(roundedRect: CGRect(x: -L.panWidth / 2, y: -L.panWidth * 0.11, width: L.panWidth, height: L.panWidth * 0.22),
                                               cornerWidth: L.panWidth * 0.1, cornerHeight: L.panWidth * 0.1, transform: nil))
            pan.fillColor = gold; pan.strokeColor = .white; pan.lineWidth = 3; pan.zPosition = 6
            addChild(pan); pans.append(pan)
        }
        for k in 0..<2 {
            let tg = PlayTarget(rect: L.panZone(Self.side(k)), capacity: 1) { $0.tags.contains("weigh") }
            playground.addTarget(tg); targets.append(tg)
        }
        setDots.zPosition = 60; addChild(setDots)
        newRound()
    }
    override func afterSetUp() { say("Put one on each side!") }

    private func newRound() {
        playground?.cancelAllTouches()
        for c in tray where c.object.parent != nil { playground.remove(c.object) }
        tray = []
        for (k, l) in loads.enumerated() { l?.removeFromParent(); loads[k] = nil }
        targets.forEach { $0.clear() }
        pans.forEach { $0.strokeColor = .white; $0.lineWidth = 3; $0.removeAction(forKey: "hint"); $0.setScale(1) }
        askedAt = nil
        for (k, w) in game.items.enumerated() {
            let o = PlayObject(word: w, art: Self.standIns[w] ?? "⭐", behaviour: .toy, size: L.itemSize, tags: ["weigh"])
            o.physicsBody?.affectedByGravity = false; o.physicsBody?.allowsRotation = false; o.physicsBody?.linearDamping = 5
            o.physicsBody?.collisionBitMask = 0
            tray.append((o, L.tray[k])); playground.add(o, at: L.tray[k])
        }
        setDots.show(count: BalanceGame.roundsPerSet, done: game.inSet, at: L.canvas.progress)
        layoutPans()
    }

    private func layoutPans() {
        beam.zRotation = -tilt
        let path = CGMutablePath()
        for k in 0..<2 {
            let sd = Self.side(k), q = L.pan(sd, tilt: tilt)
            pans[k].position = q
            loads[k]?.position = CGPoint(x: q.x, y: q.y + L.itemSize * 0.45)
            let end = CGPoint(x: L.pivot.x + sd * L.arm * cos(tilt), y: L.pivot.y - sd * L.arm * sin(tilt))
            path.move(to: end); path.addLine(to: CGPoint(x: q.x - L.panWidth * 0.42, y: q.y))
            path.move(to: end); path.addLine(to: CGPoint(x: q.x + L.panWidth * 0.42, y: q.y))
        }
        strings.path = path
    }

    override func playgroundTapped(_ o: PlayObject) { if t - lastLine > 0.6 { say(o.word.capitalized + "!") } }

    override func playgroundDropped(_ o: PlayObject, into target: PlayTarget) {
        guard let k = targets.firstIndex(where: { $0 === target }) else { return }
        target.clear()
        guard game.place(o.word, onLeft: k == 0) else { return }             // full pan: it glides back to the tray
        playground.remove(o); tray.removeAll { $0.object === o }
        let tex = PlayObject.texture(word: o.word, art: Self.standIns[o.word] ?? "⭐")
        let s = SKSpriteNode(texture: tex); s.size = fit(tex, in: L.itemSize); s.zPosition = 7; s.name = o.word
        addChild(s); loads[k] = s
        if (BalanceGame.weights[o.word] ?? 0) >= 4 { Sfx.drum() } else { Sfx.boing() }
        layoutPans()
        if game.bothPlaced { askedAt = t + 1.2 }
    }

    /// Tapping a thing on the scale answers "Which one is heavy?".
    override func handleTap(at p: CGPoint) -> Bool {
        guard game.bothPlaced, !game.solved else { return false }
        for l in loads {
            guard let l, hypot(p.x - l.position.x, p.y - l.position.y) <= L.itemSize * 0.75, let w = l.name else { continue }
            switch game.choose(w, at: t) {
            case .correct:
                Sfx.chime(88); Sfx.tada(); Haptics.success()
                Burst.emit(.stars, at: l.position, in: self, count: 16)
                pans.forEach { $0.removeAction(forKey: "hint"); $0.setScale(1) }
                say("Yes! The \(game.heavy) is heavy. The \(game.light) is light.")
            case .tryAgain(let hint):
                Sfx.boing()
                if !CalmMotion.enabled { l.run(.sequence([.moveBy(x: 0, y: 14, duration: 0.12), .moveBy(x: 0, y: -14, duration: 0.15)])) }
                if t - lastLine > 2 { say("The \(w) is light. See, it went up!") }
                if hint, let hk = loads.firstIndex(where: { $0?.name == game.heavy }) {
                    pans[hk].strokeColor = gold; pans[hk].lineWidth = 7
                    if !CalmMotion.enabled, pans[hk].action(forKey: "hint") == nil { pans[hk].run(.repeatForever(.sequence([.scale(to: 1.08, duration: 0.5), .scale(to: 1, duration: 0.5)])), withKey: "hint") }
                }
            case .ignored: break
            }
            return true
        }
        return false
    }

    override func step(_ dt: TimeInterval) {
        // the scale settles toward the weights; reduce motion snaps it
        let target = game.tilt
        tilt = CalmMotion.enabled ? target : tilt + (target - tilt) * min(1, CGFloat(dt) * 5)
        layoutPans()
        // a thing let go anywhere but a pan glides back to the tray
        for c in tray where c.object.holder == nil && c.object.parent != nil {
            let d = CGVector(dx: c.home.x - c.object.position.x, dy: c.home.y - c.object.position.y)
            c.object.physicsBody?.velocity = hypot(d.dx, d.dy) > 1 ? CGVector(dx: d.dx * 10, dy: d.dy * 10) : .zero
        }
        if let a = askedAt, t >= a { askedAt = nil; say("Which one is heavy? Tap it!") }
        switch game.advance(at: t) {
        case .wait: break
        case .next: Sfx.whoosh(); newRound(); say("Put one on each side!")
        case .setDone: Sfx.chime(91); Burst.emit(.stars, at: .zero, in: self, count: 20); say("Five! Well done!"); newRound()
        }
    }

    override var accessibilitySummary: String {
        if !game.bothPlaced { return "Heavy and light. Put the \(game.round.a) and the \(game.round.b) on the scale." }
        return "Heavy and light. The \(game.tilt > 0 ? (game.right ?? "") : (game.left ?? "")) side went down. Which one is heavy?"
    }
    override var accessibilityActionNames: [String] {
        game.bothPlaced ? game.items.map { "Choose \($0)" } : tray.map { "Put \($0.object.word) on the scale" }
    }
    override func performAccessibilityAction(_ name: String) {
        if name.hasPrefix("Choose "), let l = loads.compactMap({ $0 }).first(where: { $0.name == String(name.dropFirst(7)) }) { _ = handleTap(at: l.position); return }
        if name.hasPrefix("Put "), let c = tray.first(where: { name == "Put \($0.object.word) on the scale" }) {
            let k = game.left == nil ? 0 : 1
            targets[k].add(c.object); playgroundDropped(c.object, into: targets[k])
        }
    }
}

private extension Array {
    subscript(safe i: Int) -> Element? { indices.contains(i) ? self[i] : nil }
}
