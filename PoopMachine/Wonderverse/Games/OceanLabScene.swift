import SpriteKit
import UIKit

/// LEARN · `oceanLab` · Ocean Discovery Laboratory. Table in Logic/OceanLabGame.swift; rounds, pacing, layout, hint, progress and
/// VoiceOver come from QuizGameScene. Drop a thing in the water tank: will it float or sink?
final class OceanLabScene: QuizGameScene {
    override var routeSound: RouteSound { .bubbles }   // oceanLab: its own sound for its main action
    override var table: [QuizRound] { OceanLabGame.rounds }
    override var perTrip: Int { 5 }
    override var promptShare: CGFloat { 0.5 }
    override var tripsKey: String { "oceanLab.trips" }
    override var backdropArt: String { "oceanlab_bg" }
    override var welcomeLine: String { "Welcome to the ocean lab!" }
    override var tripLine: String { "Splash! You are a water scientist!" }
    override func question(_ prompt: String) -> String { OceanLabGame.questions[prompt] ?? "" }
    override func spoken(_ choice: String) -> String { OceanLabGame.names[choice] ?? choice }

    /// A key's picture: this game's own art if it has one, otherwise the picture of the word.
    private func pic(_ key: String, side: CGFloat) -> SKSpriteNode {
        if let standIn = OceanLabGame.arts[key] { return PlayArt.sprite("oceanlab_\(key)", standIn: standIn, side: side) }
        return PlayArt.picture(key, standIn: OceanLabGame.standIns[key] ?? "❓", side: side)
    }

    override func drawPrompt(_ prompt: String, in node: SKNode, rect: CGRect) {
        let p = pic(prompt, side: min(rect.height * 0.86, rect.width * 0.6, 340)); p.position = CGPoint(x: rect.midX, y: rect.midY); node.addChild(p)
    }

    override func drawChoice(_ choice: String, side: CGFloat) -> SKNode {
        pic(choice, side: side)
    }

    // MARK: World (phase 1): a water tank beside the question. A right answer drops the thing in: floaters bob on the
    // surface, sinkers drift to the bottom with bubbles, and everything tested this trip stays in the tank.
    private var tested: [(key: String, floats: Bool)] = []

    private func spot(_ k: Int, floats: Bool, in tank: CGRect, side: CGFloat) -> CGPoint {
        let row = tested.prefix(k).filter { $0.floats == floats }.count       // place along its own row
        let x = tank.minX + side * 0.6 + CGFloat(row % 3) * min(side * 0.9, (tank.width - side) / 2)
        let y = floats ? tank.minY + tank.height * OceanLabGame.surface + side * 0.15 - CGFloat(row / 3) * 4
                       : tank.minY + side * 0.55 + CGFloat(row / 3) * side * 0.5
        return CGPoint(x: x, y: y)
    }
    private func tankRect(_ w: WorldSides) -> CGRect { w.left.insetBy(dx: 2, dy: w.left.height * 0.12) }

    override func buildWorld(_ node: SKNode, in w: WorldSides, steps: Int, of total: Int) {
        if steps == 0 { tested = [] }
        let tank = tankRect(w), side = min(tank.width * 0.38, 70); guard side >= 18 else { return }
        let water = SKShapeNode(rect: CGRect(x: tank.minX, y: tank.minY, width: tank.width, height: tank.height * OceanLabGame.surface), cornerRadius: 10)
        water.fillColor = UIColor(red: 0.70, green: 0.88, blue: 1, alpha: 0.6); water.strokeColor = .clear; node.addChild(water)
        let glass = SKShapeNode(rect: tank, cornerRadius: 12); glass.fillColor = .clear; glass.strokeColor = PlayArt.ink.withAlphaComponent(0.35); glass.lineWidth = 3
        glass.zPosition = 2; node.addChild(glass)
        for (k, t) in tested.enumerated() { let it = pic(t.key, side: side); it.position = spot(k, floats: t.floats, in: tank, side: side); it.zPosition = 1; node.addChild(it) }
    }

    override func advanceWorld(_ node: SKNode, in w: WorldSides, to steps: Int, of total: Int) {
        let s = shown, floats = s.choices[s.answer] == "float"
        let k = tested.count; tested.append((s.prompt, floats))
        let tank = tankRect(w), side = min(tank.width * 0.38, 70); guard side >= 18 else { return }
        let end = spot(k, floats: floats, in: tank, side: side)
        let it = pic(s.prompt, side: side); it.zPosition = 1; node.addChild(it)
        if CalmMotion.enabled { it.position = end; return }
        let surface = CGPoint(x: end.x, y: tank.minY + tank.height * OceanLabGame.surface + side * 0.15)
        it.position = CGPoint(x: end.x, y: tank.maxY + side * 0.3); it.alpha = 0
        var seq: [SKAction] = [.wait(forDuration: 0.25), .fadeIn(withDuration: 0.1), .move(to: surface, duration: 0.35)]
        if floats { seq += [.moveBy(x: 0, y: -6, duration: 0.15), .repeat(.sequence([.moveBy(x: 0, y: 8, duration: 0.4), .moveBy(x: 0, y: -8, duration: 0.4)]), count: 2)] }
        else {
            seq += [.move(to: end, duration: 1.0)]
            let bubbles = CGRect(x: end.x - side / 2, y: end.y, width: side, height: surface.y - end.y)
            node.run(.sequence([.wait(forDuration: 0.7), .run { WorldFX.play(.bubbles, in: node, band: bubbles, seconds: 1) }]))
        }
        it.run(.sequence(seq))
    }
}
