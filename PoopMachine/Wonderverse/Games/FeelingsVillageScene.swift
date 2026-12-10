import SpriteKit
import UIKit

/// LEARN · `feelingsVillage` · Feelings Village. Table in Logic/FeelingsVillageGame.swift; rounds, pacing, layout, hint, progress and
/// VoiceOver come from QuizGameScene. Something happens to a villager: how do they feel?
final class FeelingsVillageScene: QuizGameScene {
    override var routeSound: RouteSound { .giggle }   // feelingsVillage: its own sound for its main action
    override var table: [QuizRound] { FeelingsVillageGame.rounds }
    override var perTrip: Int { 5 }
    override var promptShare: CGFloat { 0.5 }
    override var tripsKey: String { "feelingsVillage.trips" }
    override var backdropArt: String { "feelings_bg" }
    override var welcomeLine: String { "Welcome to Feelings Village!" }
    override var tripLine: String { "You understand feelings!" }
    override func question(_ prompt: String) -> String { FeelingsVillageGame.questions[prompt] ?? "" }
    override func spoken(_ choice: String) -> String { FeelingsVillageGame.names[choice] ?? choice }

    /// A key's picture: this game's own art if it has one, otherwise the picture of the word.
    private func pic(_ key: String, side: CGFloat) -> SKSpriteNode {
        if let standIn = FeelingsVillageGame.arts[key] { return PlayArt.sprite("feelings_\(key)", standIn: standIn, side: side) }
        return PlayArt.picture(key, standIn: FeelingsVillageGame.standIns[key] ?? "❓", side: side)
    }

    override func drawPrompt(_ prompt: String, in node: SKNode, rect: CGRect) {
        let p = pic(prompt, side: min(rect.height * 0.86, rect.width * 0.6, 340)); p.position = CGPoint(x: rect.midX, y: rect.midY); node.addChild(p)
    }

    override func drawChoice(_ choice: String, side: CGFloat) -> SKNode {
        pic(choice, side: side)
    }

    // MARK: World (phase 1): naming a feeling makes something kind happen. Sad gets a hug and floating hearts, happy and
    // surprised get stars, sleepy gets a soft glow and a drifting Zzz; and every feeling named adds a heart to the
    // kindness jar beside the question.
    private var named: [String] = []
    private func jarRect(_ w: WorldSides) -> CGRect { w.left.insetBy(dx: 2, dy: w.left.height * 0.14) }
    private func heartSpot(_ k: Int, in jar: CGRect, side: CGFloat) -> CGPoint {
        CGPoint(x: jar.midX + (k % 2 == 0 ? -1 : 1) * side * 0.25, y: jar.minY + side * 0.5 + CGFloat(k) * side * 0.55)
    }

    override func buildWorld(_ node: SKNode, in w: WorldSides, steps: Int, of total: Int) {
        if steps == 0 { named = [] }
        let jar = jarRect(w), side = min(jar.width * 0.45, jar.height / CGFloat(total + 1)); guard side >= 16 else { return }
        let glass = PlayArt.sprite("obj_jar", standIn: "🫙", side: min(jar.width, jar.height)); glass.position = CGPoint(x: jar.midX, y: jar.midY); glass.alpha = 0.55; node.addChild(glass)
        for k in named.indices { let h = PlayArt.sprite("obj_heart", standIn: "💛", side: side); h.position = heartSpot(k, in: jar, side: side); h.zPosition = 1; node.addChild(h) }
        if let last = named.last {                                   // the latest feeling's friend stays on the right
            let f = pic(last, side: WorldSides.item(in: w.right)); f.name = "friend"; f.position = CGPoint(x: w.right.midX, y: w.right.midY); node.addChild(f)
        }
    }

    override func advanceWorld(_ node: SKNode, in w: WorldSides, to steps: Int, of total: Int) {
        let s = shown, face = s.choices[s.answer], k = named.count; named.append(face)
        let jar = jarRect(w), side = min(jar.width * 0.45, jar.height / CGFloat(total + 1))
        if side >= 16 {
            let h = PlayArt.sprite("obj_heart", standIn: "💛", side: side); h.position = heartSpot(k, in: jar, side: side); h.zPosition = 1; node.addChild(h)
            if !CalmMotion.enabled { h.setScale(0.1); h.run(.sequence([.wait(forDuration: 0.4), .scale(to: 1.2, duration: 0.2), .scale(to: 1, duration: 0.12)])) }
        }
        node.childNode(withName: "friend")?.removeFromParent()
        let fs = WorldSides.item(in: w.right); guard fs >= 24 else { return }
        let f = pic(face, side: fs); f.name = "friend"; f.position = CGPoint(x: w.right.midX, y: w.right.midY); node.addChild(f)
        if FeelingsVillageGame.comforted.contains(face) {               // a hug for a sad friend
            let hug = PlayArt.sprite("feelings_hug", standIn: "🤗", side: fs * 0.6); hug.position = CGPoint(x: fs * 0.3, y: -fs * 0.3); hug.zPosition = 1; f.addChild(hug)
        }
        if face == "sleepy" {
            let z = PlayArt.sprite("obj_sleeping_symbol", standIn: "💤", side: fs * 0.45); z.position = CGPoint(x: fs * 0.35, y: fs * 0.4); z.zPosition = 1; f.addChild(z)
            if !CalmMotion.enabled { z.run(.repeatForever(.sequence([.moveBy(x: 4, y: 8, duration: 0.9), .moveBy(x: -4, y: -8, duration: 0.9)]))) }
        }
        if let fx = FeelingsVillageGame.response[face].flatMap(WorldFX.Kind.init(rawValue:)) { WorldFX.play(fx, in: node, band: w.band) }
        if CalmMotion.enabled { return }
        switch face {
        case "happy": f.run(.sequence([.moveBy(x: 0, y: 14, duration: 0.15), .moveBy(x: 0, y: -14, duration: 0.15), .moveBy(x: 0, y: 8, duration: 0.12), .moveBy(x: 0, y: -8, duration: 0.12)]))
        case "surprised": f.setScale(0.6); f.run(.sequence([.scale(to: 1.25, duration: 0.15), .scale(to: 1, duration: 0.2)]))
        case "sleepy": f.run(.sequence([.rotate(byAngle: 0.12, duration: 0.6), .rotate(toAngle: 0, duration: 0.6)]))
        default: f.alpha = 0; f.run(.fadeIn(withDuration: 0.5))       // a gentle arrival for a sad friend, then the hug
        }
    }
}
