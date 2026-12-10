import SpriteKit
import UIKit

/// LEARN · `oppositesAdventure` · Opposites Adventure. Table in Logic/OppositesGame.swift; rounds, pacing, layout, hint, progress and
/// VoiceOver come from QuizGameScene. See one thing and find its opposite.
final class OppositesAdventureScene: QuizGameScene {
    override var routeSound: RouteSound { .boing }   // oppositesAdventure: its own sound for its main action
    override var table: [QuizRound] { OppositesGame.rounds }
    override var perTrip: Int { 5 }
    override var promptShare: CGFloat { 0.5 }
    override var tripsKey: String { "oppositesAdventure.trips" }
    override var backdropArt: String { "opposites_bg" }
    override var welcomeLine: String { "Let's find opposites!" }
    override var tripLine: String { "Big and small, up and down: you know opposites!" }
    override func question(_ prompt: String) -> String { OppositesGame.questions[prompt] ?? "" }
    override func spoken(_ choice: String) -> String { OppositesGame.names[choice] ?? choice }

    /// A key's picture: this game's own art if it has one, otherwise the picture of the word.
    private func pic(_ key: String, side: CGFloat) -> SKSpriteNode {
        if let standIn = OppositesGame.arts[key] { return PlayArt.sprite("opposites_\(key)", standIn: standIn, side: side) }
        return PlayArt.picture(key, standIn: OppositesGame.standIns[key] ?? "❓", side: side)
    }

    override func drawPrompt(_ prompt: String, in node: SKNode, rect: CGRect) {
        let p = pic(prompt, side: min(rect.height * 0.86, rect.width * 0.6, 340)); p.position = CGPoint(x: rect.midX, y: rect.midY); node.addChild(p)
    }

    override func drawChoice(_ choice: String, side: CGFloat) -> SKNode {
        pic(choice, side: side)
    }

    // MARK: World (phase 1): opposites, acted out. A right answer brings the pair side by side into the strip beside the
    // question and each word acts itself out: up floats, down sinks, fast zips, slow creeps, big grows, small shrinks,
    // day glows, night twinkles, cold snows, wet rains. The trip's pairs stay.
    private var pairs: [(a: String, b: String)] = []
    private func rows(_ w: WorldSides, _ total: Int) -> ([CGPoint], [CGPoint], CGFloat) {
        (WorldFX.shelfSlots(in: w.left, count: total), WorldFX.shelfSlots(in: w.right, count: total),
         min(WorldFX.shelfSide(in: w.left, count: total), WorldFX.shelfSide(in: w.right, count: total)))
    }
    private func perform(_ act: OppositesGame.Act, _ n: SKNode, in node: SKNode, band: CGRect, side: CGFloat) {
        let back = n.position
        switch act {
        case .rise: n.run(.sequence([.moveBy(x: 0, y: side * 0.5, duration: 0.5), .move(to: back, duration: 0.5)]))
        case .sink: n.run(.sequence([.moveBy(x: 0, y: -side * 0.4, duration: 0.6), .move(to: back, duration: 0.5)]))
        case .zip: n.run(.sequence([.moveBy(x: side * 0.35, y: 0, duration: 0.08), .moveBy(x: -side * 0.7, y: 0, duration: 0.12), .move(to: back, duration: 0.08)]))
        case .creep: n.run(.sequence([.moveBy(x: side * 0.15, y: 0, duration: 1.0), .move(to: back, duration: 0.6)]))
        case .grow: n.run(.sequence([.scale(to: 1.35, duration: 0.35), .scale(to: 1, duration: 0.3)]))
        case .shrink: n.run(.sequence([.scale(to: 0.6, duration: 0.35), .scale(to: 1, duration: 0.3)]))
        case .glow: WorldFX.play(.sun, in: node, band: CGRect(x: back.x - side, y: back.y - side, width: side * 2, height: side * 2), seconds: 1.2)
        case .twinkle: WorldFX.play(.stars, in: node, band: CGRect(x: back.x - side, y: back.y - side * 0.6, width: side * 2, height: side * 1.2), seconds: 1.2)
        case .snow: WorldFX.play(.snow, in: node, band: CGRect(x: back.x - side * 0.8, y: back.y - side, width: side * 1.6, height: side * 2), seconds: 1.2)
        case .rain: WorldFX.play(.rain, in: node, band: CGRect(x: back.x - side * 0.8, y: back.y - side, width: side * 1.6, height: side * 2), seconds: 1.2)
        case .pop: n.run(.sequence([.scale(to: 1.15, duration: 0.12), .scale(to: 1, duration: 0.15)]))
        }
    }

    override func buildWorld(_ node: SKNode, in w: WorldSides, steps: Int, of total: Int) {
        if steps == 0 { pairs = [] }
        let (l, r, side) = rows(w, total); guard side >= 24 else { return }
        for (k, p) in pairs.enumerated() where k < l.count {
            let a = pic(p.a, side: side); a.position = l[k]; node.addChild(a)
            let b = pic(p.b, side: side); b.position = r[k]; node.addChild(b)
        }
    }

    override func advanceWorld(_ node: SKNode, in w: WorldSides, to steps: Int, of total: Int) {
        let s = shown, other = s.choices[s.answer], k = pairs.count; pairs.append((s.prompt, other))
        let (l, r, side) = rows(w, total); guard side >= 24, k < l.count else { return }
        let a = pic(s.prompt, side: side), b = pic(other, side: side); node.addChild(a); node.addChild(b)
        a.position = l[k]; b.position = r[k]
        if CalmMotion.enabled { return }
        let (actA, actB) = OppositesGame.acts(s.prompt, other)
        let from = { (n: SKNode, p: CGPoint) in n.position = p; n.zPosition = 30; n.setScale(1.4) }
        from(a, CGPoint(x: CL.prompt.midX, y: CL.prompt.midY)); from(b, CL.choices.indices.contains(s.answer) ? CL.choices[s.answer] : r[k])
        a.run(.sequence([.wait(forDuration: 0.3), .group([.move(to: l[k], duration: 0.5), .scale(to: 1, duration: 0.5)]), .run { [weak self] in
            a.zPosition = 0; self?.perform(actA, a, in: node, band: w.band, side: side) }]))
        b.run(.sequence([.wait(forDuration: 0.3), .group([.move(to: r[k], duration: 0.5), .scale(to: 1, duration: 0.5)]), .wait(forDuration: 0.9), .run { [weak self] in
            b.zPosition = 0; self?.perform(actB, b, in: node, band: w.band, side: side) }]))
    }
}
