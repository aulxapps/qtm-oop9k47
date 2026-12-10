import SpriteKit
import UIKit

/// LEARN · `aroundTheWorld` · Around the World. Table in Logic/WorldGame.swift; rounds, pacing, layout, hint, progress and
/// VoiceOver come from QuizGameScene. Visit a place and find the animal that lives there.
final class AroundTheWorldScene: QuizGameScene {
    override var routeSound: RouteSound { .whoosh }   // aroundTheWorld: its own sound for its main action
    override var table: [QuizRound] { WorldGame.rounds }
    override var perTrip: Int { 5 }
    override var promptShare: CGFloat { 0.5 }
    override var tripsKey: String { "aroundTheWorld.trips" }
    override var backdropArt: String { "world_bg" }
    override var welcomeLine: String { "Let's travel around the world!" }
    override var tripLine: String { "You travelled all around the world!" }
    override func question(_ prompt: String) -> String { WorldGame.questions[prompt] ?? "" }
    override func spoken(_ choice: String) -> String { WorldGame.names[choice] ?? choice }

    /// A key's picture: this game's own art if it has one, otherwise the picture of the word.
    private func pic(_ key: String, side: CGFloat) -> SKSpriteNode {
        if let standIn = WorldGame.arts[key] { return PlayArt.sprite("world_\(key)", standIn: standIn, side: side) }
        return PlayArt.picture(key, standIn: WorldGame.standIns[key] ?? "❓", side: side)
    }

    override func drawPrompt(_ prompt: String, in node: SKNode, rect: CGRect) {
        let p = pic(prompt, side: min(rect.height * 0.86, rect.width * 0.6, 340)); p.position = CGPoint(x: rect.midX, y: rect.midY); node.addChild(p)
    }

    override func drawChoice(_ choice: String, side: CGFloat) -> SKNode {
        pic(choice, side: side)
    }

    // MARK: World (phase 1): a passport beside the question. Each right answer flies the little plane across the sky
    // and stamps the place (with the animal that lives there) into the passport; the trip's stamps stay.
    private var stamps: [(place: String, animal: String)] = []
    private func slots(_ w: WorldSides, _ total: Int) -> [CGPoint] {
        WorldFX.shelfSlots(in: w.left, count: (total + 1) / 2) + WorldFX.shelfSlots(in: w.right, count: total / 2)
    }
    private func slotSide(_ w: WorldSides, _ total: Int) -> CGFloat {
        min(WorldFX.shelfSide(in: w.left, count: (total + 1) / 2), WorldFX.shelfSide(in: w.right, count: max(1, total / 2)))
    }
    private func stamp(_ place: String, _ animal: String, side: CGFloat, tilt: CGFloat) -> SKNode {
        let n = SKNode(); n.zRotation = tilt
        let frame = SKShapeNode(rectOf: CGSize(width: side, height: side), cornerRadius: side * 0.16)
        frame.fillColor = UIColor(red: 1, green: 0.98, blue: 0.93, alpha: 0.95); frame.strokeColor = PlayArt.ink.withAlphaComponent(0.4); frame.lineWidth = 3
        n.addChild(frame)
        let p = pic(place, side: side * 0.82); p.zPosition = 1; n.addChild(p)
        let a = pic(animal, side: side * 0.5); a.position = CGPoint(x: side * 0.22, y: -side * 0.2); a.zPosition = 2; n.addChild(a)
        return n
    }

    override func buildWorld(_ node: SKNode, in w: WorldSides, steps: Int, of total: Int) {
        if steps == 0 { stamps = [] }
        let sl = slots(w, total), side = slotSide(w, total); guard side >= 26 else { return }
        for (k, p) in sl.enumerated() {
            let gap = SKShapeNode(rectOf: CGSize(width: side, height: side), cornerRadius: side * 0.16)
            gap.fillColor = UIColor.white.withAlphaComponent(0.3); gap.strokeColor = PlayArt.ink.withAlphaComponent(0.15); gap.lineWidth = 2
            gap.position = p; node.addChild(gap)
            if k < stamps.count { let s = stamp(stamps[k].place, stamps[k].animal, side: side, tilt: k % 2 == 0 ? 0.08 : -0.08); s.position = p; node.addChild(s) }
        }
    }

    override func advanceWorld(_ node: SKNode, in w: WorldSides, to steps: Int, of total: Int) {
        let s = shown, k = stamps.count; stamps.append((s.prompt, s.choices[s.answer]))
        let sl = slots(w, total), side = slotSide(w, total); guard side >= 26, k < sl.count else { return }
        let st = stamp(s.prompt, s.choices[s.answer], side: side, tilt: k % 2 == 0 ? 0.08 : -0.08); st.position = sl[k]; node.addChild(st)
        if CalmMotion.enabled { return }
        st.setScale(1.8); st.alpha = 0
        st.run(.sequence([.wait(forDuration: 0.5), .group([.fadeIn(withDuration: 0.1), .scale(to: 0.92, duration: 0.18)]), .scale(to: 1, duration: 0.12)]))   // stamp!
        let plane = PlayArt.sprite("obj_aeroplane", standIn: "✈️", side: min(90, w.band.height * 0.3)); plane.zPosition = 4
        plane.position = CGPoint(x: w.band.minX - 60, y: w.band.maxY - plane.size.height * 0.6); node.addChild(plane)
        plane.run(.sequence([.moveBy(x: w.band.width + 120, y: -10, duration: 1.3), .removeFromParent()]))
    }
}
