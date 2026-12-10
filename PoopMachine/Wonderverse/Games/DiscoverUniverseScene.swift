import SpriteKit
import UIKit

/// LEARN · `discoverUniverse` · Discover the Universe. Table in Logic/UniverseGame.swift; rounds, pacing, layout, hint, progress and
/// VoiceOver come from QuizGameScene. The telescope shows a shape: find what it is in the sky.
final class DiscoverUniverseScene: QuizGameScene {
    override var routeSound: RouteSound { .rocket }   // discoverUniverse: its own sound for its main action
    override var table: [QuizRound] { UniverseGame.rounds }
    override var perTrip: Int { 5 }
    override var promptShare: CGFloat { 0.5 }
    override var tripsKey: String { "discoverUniverse.trips" }
    override var backdropArt: String { "universe_bg" }
    override var welcomeLine: String { "Look through the telescope!" }
    override var tripLine: String { "You found them all, space explorer!" }
    override func question(_ prompt: String) -> String { UniverseGame.questions[prompt] ?? "" }
    override func spoken(_ choice: String) -> String { UniverseGame.names[choice] ?? choice }

    /// A key's picture: this game's own art if it has one, otherwise the picture of the word.
    private func pic(_ key: String, side: CGFloat) -> SKSpriteNode {
        if let standIn = UniverseGame.arts[key] { return PlayArt.sprite("universe_\(key)", standIn: standIn, side: side) }
        return PlayArt.picture(key, standIn: UniverseGame.standIns[key] ?? "❓", side: side)
    }

    override func drawPrompt(_ prompt: String, in node: SKNode, rect: CGRect) {
        // the telescope, and in its lens the shape of what to find (so the question can be read without sound)
        let side = min(rect.height * 0.8, rect.width * 0.36, 260)
        let scope = PlayArt.sprite("universe_telescope", standIn: "🔭", side: side); scope.position = CGPoint(x: rect.midX - side * 0.6, y: rect.midY); node.addChild(scope)
        let lens = SKShapeNode(circleOfRadius: side * 0.48); lens.fillColor = UIColor(white: 1, alpha: 0.85); lens.strokeColor = PlayArt.ink; lens.lineWidth = 5
        lens.position = CGPoint(x: rect.midX + side * 0.55, y: rect.midY); node.addChild(lens)
        let shape = pic(prompt, side: side * 0.62); shape.color = PlayArt.ink; shape.colorBlendFactor = 1; shape.position = lens.position; shape.zPosition = 1; node.addChild(shape)
    }

    override func drawChoice(_ choice: String, side: CGFloat) -> SKNode {
        pic(choice, side: side)
    }

    // MARK: World (phase 1): a rocket climbs one stop of its journey up the dotted path for every right answer, each
    // find joins the shelf on the other side, and a finished trip fills the sky with stars.
    private var found: [String] = []
    override var worldPicture: CGFloat { min(CL.prompt.height * 0.8, CL.prompt.width * 0.36, 260) * 2.3 }   // telescope + lens

    private func stops(_ w: WorldSides, _ total: Int) -> [CGPoint] { WorldFX.shelfSlots(in: w.left, count: total + 1) }

    override func buildWorld(_ node: SKNode, in w: WorldSides, steps: Int, of total: Int) {
        if steps == 0 { found = [] }
        let side = WorldFX.shelfSide(in: w.left, count: total + 1); guard side >= 22 else { return }
        let path = stops(w, total)
        for (k, p) in path.enumerated() {
            let dot = SKShapeNode(circleOfRadius: k == path.count - 1 ? 7 : 5)
            dot.fillColor = k <= steps ? PlayArt.gold : UIColor.white.withAlphaComponent(0.6); dot.strokeColor = .clear
            dot.position = p; dot.name = "stop\(k)"; node.addChild(dot)
        }
        let rocket = PlayArt.sprite("universe_rocket", standIn: "🚀", side: side); rocket.name = "rocket"; rocket.zPosition = 2
        rocket.position = path[min(steps, path.count - 1)]; node.addChild(rocket)
        let shelf = WorldFX.shelfSlots(in: w.right, count: total), shelfSide = WorldFX.shelfSide(in: w.right, count: total)
        if shelfSide >= 22 { for (k, key) in found.enumerated() where k < shelf.count { let it = pic(key, side: shelfSide); it.position = shelf[k]; node.addChild(it) } }
    }

    override func advanceWorld(_ node: SKNode, in w: WorldSides, to steps: Int, of total: Int) {
        let s = shown, key = s.choices[s.answer]
        let path = stops(w, total), shelf = WorldFX.shelfSlots(in: w.right, count: total), shelfSide = WorldFX.shelfSide(in: w.right, count: total)
        let k = found.count; found.append(key)
        (node.childNode(withName: "stop\(min(steps, path.count - 1))") as? SKShapeNode)?.fillColor = PlayArt.gold
        if let rocket = node.childNode(withName: "rocket"), steps < path.count {
            if CalmMotion.enabled { rocket.position = path[steps] }
            else { rocket.run(.sequence([.moveBy(x: 0, y: -4, duration: 0.1), .move(to: path[steps], duration: 0.55), .scale(to: 1.1, duration: 0.1), .scale(to: 1, duration: 0.12)])) }
        }
        if shelfSide >= 22, k < shelf.count {
            let it = pic(key, side: shelfSide); node.addChild(it)
            if CalmMotion.enabled { it.position = shelf[k] }
            else {
                it.position = CL.choices.indices.contains(s.answer) ? CL.choices[s.answer] : shelf[k]; it.zPosition = 30; it.setScale(1.5)
                it.run(.sequence([.wait(forDuration: 0.3), .group([.move(to: shelf[k], duration: 0.6), .scale(to: 1, duration: 0.6)]), .run { it.zPosition = 0 }]))
            }
        }
        if steps >= total { WorldFX.play(.stars, in: node, band: w.band, seconds: 2) }   // the whole sky lights up for a finished trip
    }
}
