import SpriteKit
import UIKit

/// LEARN · `seedToFlower` · From Seed to Flower. Table in Logic/SeedGame.swift; rounds, pacing, layout, hint, progress and
/// VoiceOver come from QuizGameScene. How a plant grows: what comes next, and what does it need?
final class SeedToFlowerScene: QuizGameScene {
    override var routeSound: RouteSound { .pop }   // seedToFlower: its own sound for its main action
    override var table: [QuizRound] { SeedGame.rounds }
    override var perTrip: Int { 5 }
    override var promptShare: CGFloat { 0.5 }
    override var tripsKey: String { "seedToFlower.trips" }
    override var backdropArt: String { "seed_bg" }
    override var welcomeLine: String { "Let's grow a flower!" }
    override var tripLine: String { "Your garden is growing!" }
    override func question(_ prompt: String) -> String { SeedGame.questions[prompt] ?? "" }
    override func spoken(_ choice: String) -> String { SeedGame.names[choice] ?? choice }

    /// A key's picture: this game's own art if it has one, otherwise the picture of the word.
    private func pic(_ key: String, side: CGFloat) -> SKSpriteNode {
        if let standIn = SeedGame.arts[key] { return PlayArt.sprite("seed_\(key)", standIn: standIn, side: side) }
        return PlayArt.picture(key, standIn: SeedGame.standIns[key] ?? "❓", side: side)
    }

    override func drawPrompt(_ prompt: String, in node: SKNode, rect: CGRect) {
        let p = pic(prompt, side: min(rect.height * 0.86, rect.width * 0.6, 340)); p.position = CGPoint(x: rect.midX, y: rect.midY); node.addChild(p)
    }

    override func drawChoice(_ choice: String, side: CGFloat) -> SKNode {
        pic(choice, side: side)
    }

    // MARK: World (phase 1): a pot beside the question grows with every right answer; water falls, the sun warms it,
    // and a bee visits the finished flower.
    private func plant(_ steps: Int, of total: Int, side: CGFloat) -> SKSpriteNode {
        let g = SeedGame.growth(steps, of: total)
        let p = PlayArt.sprite("seed_\(g.art)", standIn: SeedGame.arts[g.art] ?? "🌱", side: side * g.scale)
        p.name = "plant"; p.anchorPoint = CGPoint(x: 0.5, y: 0); return p
    }

    override func buildWorld(_ node: SKNode, in w: WorldSides, steps: Int, of total: Int) {
        let side = WorldSides.item(in: w.left); guard side >= 28 else { return }
        let base = CGPoint(x: w.left.midX, y: w.left.minY + side * 0.1)
        let pot = PlayArt.sprite("seed_pot", standIn: "🪴", side: side * 0.8); pot.name = "pot"
        pot.position = CGPoint(x: base.x, y: base.y + side * 0.4); node.addChild(pot)
        let p = plant(steps, of: total, side: side); p.position = CGPoint(x: base.x, y: base.y + side * 0.72); p.zPosition = -1; node.addChild(p)
        let sunSide = WorldSides.item(in: w.right, share: 0.75, maxSide: 110)
        if sunSide >= 28 {
            let sun = PlayArt.sprite("seed_sun", standIn: "☀️", side: sunSide); sun.name = "sun"
            sun.position = CGPoint(x: w.right.midX, y: w.right.minY + w.right.height * (0.45 + 0.4 * CGFloat(steps) / CGFloat(max(1, total))))
            node.addChild(sun)
        }
        if SeedGame.beeVisits(steps, of: total) { addBee(node, near: p.position, side: side, animated: false) }
    }

    override func advanceWorld(_ node: SKNode, in w: WorldSides, to steps: Int, of total: Int) {
        guard let old = node.childNode(withName: "plant") as? SKSpriteNode else { return }
        let side = WorldSides.item(in: w.left)
        let grow = { [weak self, weak node] in
            guard let self, let node else { return }
            let p = self.plant(steps, of: total, side: side); p.position = old.position; p.zPosition = -1
            old.removeFromParent(); node.addChild(p)
            if !CalmMotion.enabled { p.setScale(0.7); p.run(.sequence([.scale(to: 1.08, duration: 0.22), .scale(to: 1, duration: 0.16)])) }
            if SeedGame.beeVisits(steps, of: total) { self.addBee(node, near: p.position, side: side, animated: !CalmMotion.enabled) }
        }
        if let sun = node.childNode(withName: "sun") {                 // the sun climbs a little higher each time
            let y = w.right.minY + w.right.height * (0.45 + 0.4 * CGFloat(steps) / CGFloat(max(1, total)))
            if CalmMotion.enabled { sun.position.y = y } else { sun.run(.moveTo(y: y, duration: 0.6)) }
        }
        if CalmMotion.enabled { grow(); return }
        let drop = PlayArt.sprite("seed_water", standIn: "💧", side: side * 0.32)
        drop.position = CGPoint(x: old.position.x, y: w.left.maxY - side * 0.3); drop.alpha = 0; node.addChild(drop)
        drop.run(.sequence([.fadeIn(withDuration: 0.12), .moveTo(y: old.position.y + side * 0.2, duration: 0.45), .fadeOut(withDuration: 0.1), .removeFromParent()]))
        node.run(.sequence([.wait(forDuration: 0.55), .run(grow)]))
    }

    private func addBee(_ node: SKNode, near p: CGPoint, side: CGFloat, animated: Bool) {
        guard node.childNode(withName: "bee") == nil else { return }
        let bee = PlayArt.sprite("seed_bee", standIn: "🐝", side: side * 0.38); bee.name = "bee"; bee.zPosition = 2
        let spot = CGPoint(x: p.x + side * 0.28, y: p.y + side * 0.95)
        if animated {
            bee.position = CGPoint(x: spot.x + side, y: spot.y + side * 0.5); bee.alpha = 0; node.addChild(bee)
            bee.run(.sequence([.group([.fadeIn(withDuration: 0.3), .move(to: spot, duration: 0.8)]),
                               .repeatForever(.sequence([.moveBy(x: 0, y: 6, duration: 0.5), .moveBy(x: 0, y: -6, duration: 0.5)]))]))
        } else { bee.position = spot; node.addChild(bee) }
    }
}
