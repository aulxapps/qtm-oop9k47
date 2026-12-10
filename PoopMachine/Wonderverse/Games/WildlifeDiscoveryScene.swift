import SpriteKit
import UIKit

/// LEARN · `wildlifeDiscovery` · Australian Wildlife Discovery. Table in Logic/WildlifeGame.swift; rounds, pacing, layout, hint, progress and
/// VoiceOver come from QuizGameScene. Meet an Australian animal and find where it lives.
final class WildlifeDiscoveryScene: QuizGameScene {
    override var routeSound: RouteSound { .squeak }   // wildlifeDiscovery: its own sound for its main action
    override var table: [QuizRound] { WildlifeGame.rounds }
    override var perTrip: Int { 5 }
    override var promptShare: CGFloat { 0.5 }
    override var tripsKey: String { "wildlifeDiscovery.trips" }
    override var backdropArt: String { "wildlife_bg" }
    override var welcomeLine: String { "Who lives in the Australian bush?" }
    override var tripLine: String { "You know where everyone lives!" }
    override func question(_ prompt: String) -> String { WildlifeGame.questions[prompt] ?? "" }
    override func spoken(_ choice: String) -> String { WildlifeGame.names[choice] ?? choice }

    /// A key's picture: this game's own art if it has one, otherwise the picture of the word.
    private func pic(_ key: String, side: CGFloat) -> SKSpriteNode {
        if let standIn = WildlifeGame.arts[key] { return PlayArt.sprite("wildlife_\(key)", standIn: standIn, side: side) }
        return PlayArt.picture(key, standIn: WildlifeGame.standIns[key] ?? "❓", side: side)
    }

    override func drawPrompt(_ prompt: String, in node: SKNode, rect: CGRect) {
        let p = pic(prompt, side: min(rect.height * 0.86, rect.width * 0.6, 340)); p.position = CGPoint(x: rect.midX, y: rect.midY); node.addChild(p)
    }

    override func drawChoice(_ choice: String, side: CGFloat) -> SKNode {
        pic(choice, side: side)
    }

    // MARK: World (phase 1): the bush map beside the question. A right answer sends the animal home in its own way
    // (kangaroos and frogs hop, birds fly, koalas and possums climb, wombats, echidnas and platypuses dig in); every
    // animal found this trip stays at home on the map.
    private var homes: [(animal: String, home: String)] = []

    private func pair(_ a: String, _ h: String, side: CGFloat) -> SKNode {
        let n = SKNode()
        let home = pic(h, side: side); n.addChild(home)
        let animal = pic(a, side: side * 0.62); animal.name = "animal"; animal.position = CGPoint(x: side * 0.18, y: side * 0.12); animal.zPosition = 1; n.addChild(animal)
        return n
    }

    override func buildWorld(_ node: SKNode, in w: WorldSides, steps: Int, of total: Int) {
        if steps == 0 { homes = [] }
        let both = w.left.union(w.right)
        let slots = WorldFX.shelfSlots(in: w.left, count: (total + 1) / 2) + WorldFX.shelfSlots(in: w.right, count: total / 2)
        let side = min(WorldFX.shelfSide(in: w.left, count: (total + 1) / 2), WorldFX.shelfSide(in: w.right, count: max(1, total / 2)))
        guard side >= 24, both.width > 0 else { return }
        for (k, p) in slots.enumerated() {
            let mark = SKShapeNode(ellipseOf: CGSize(width: side * 0.9, height: side * 0.35)); mark.fillColor = UIColor(red: 0.80, green: 0.92, blue: 0.75, alpha: 0.55)
            mark.strokeColor = .clear; mark.position = CGPoint(x: p.x, y: p.y - side * 0.38); node.addChild(mark)
            if k < homes.count { let n = pair(homes[k].animal, homes[k].home, side: side); n.position = p; node.addChild(n) }
        }
    }

    override func advanceWorld(_ node: SKNode, in w: WorldSides, to steps: Int, of total: Int) {
        let s = shown, k = homes.count; homes.append((s.prompt, s.choices[s.answer]))
        let slots = WorldFX.shelfSlots(in: w.left, count: (total + 1) / 2) + WorldFX.shelfSlots(in: w.right, count: total / 2)
        let side = min(WorldFX.shelfSide(in: w.left, count: (total + 1) / 2), WorldFX.shelfSide(in: w.right, count: max(1, total / 2)))
        guard side >= 24, k < slots.count else { return }
        let n = pair(s.prompt, s.choices[s.answer], side: side); n.position = slots[k]; node.addChild(n)
        guard !CalmMotion.enabled, let animal = n.childNode(withName: "animal") else { return }
        let rest = animal.position, start = CGPoint(x: CL.prompt.midX - slots[k].x, y: CL.prompt.midY - slots[k].y)
        animal.position = start; animal.zPosition = 30; animal.setScale(1.4)
        let travel: SKAction
        switch WildlifeGame.move[s.prompt] ?? .waddle {
        case .hop:   // three bounces along the way
            let d = CGPoint(x: (rest.x - start.x) / 3, y: (rest.y - start.y) / 3)
            let hop = SKAction.sequence([.moveBy(x: d.x / 2, y: d.y / 2 + side * 0.6, duration: 0.16), .moveBy(x: d.x / 2, y: d.y / 2 - side * 0.6, duration: 0.16)])
            travel = .sequence([hop, hop, hop])
        case .fly:   // a swoop up and down onto its perch
            let p = CGMutablePath(); p.move(to: start)
            p.addQuadCurve(to: rest, control: CGPoint(x: (start.x + rest.x) / 2, y: max(start.y, rest.y) + side * 1.5))
            travel = .follow(p, asOffset: false, orientToPath: false, duration: 0.8)
        case .climb: // to the foot of its home, then up
            travel = .sequence([.move(to: CGPoint(x: rest.x, y: rest.y - side * 0.4), duration: 0.5), .move(to: rest, duration: 0.35)])
        case .dig:   // in, a little wiggle, settled
            travel = .sequence([.move(to: rest, duration: 0.55), .sequence([.rotate(byAngle: 0.15, duration: 0.08), .rotate(byAngle: -0.3, duration: 0.12), .rotate(toAngle: 0, duration: 0.08)])])
        case .waddle:
            travel = .group([.move(to: rest, duration: 0.7), .sequence([.rotate(byAngle: 0.1, duration: 0.12), .rotate(byAngle: -0.2, duration: 0.18), .rotate(toAngle: 0, duration: 0.12)])])
        }
        animal.run(.sequence([.wait(forDuration: 0.3), .group([travel, .scale(to: 1, duration: 0.6)]), .run { animal.zPosition = 1 }]))
    }
}
