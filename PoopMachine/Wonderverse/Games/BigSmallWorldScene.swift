import SpriteKit
import UIKit

/// LEARN · `bigSmallWorld` · Big and Small World. Rounds live in Logic/BigSmallGame.swift; pacing, layout, hint,
/// progress and VoiceOver come from ChoiceGameScene. Panda asks; a row of circles shows which size is wanted, so the
/// question can be read without sound.
final class BigSmallWorldScene: ChoiceGameScene {
    override var routeSound: RouteSound { .boing }   // bigSmallWorld: its own sound for its main action
    private var game = BigSmallGame()
    private var s: BigSmallGame.Scene { game.scene }

    override var choiceCount: Int { s.ranks.count }
    override var promptShare: CGFloat { 0.42 }
    override var roundsPerTrip: Int { BigSmallGame.rounds.count }
    override var roundIndex: Int { game.index }
    override var tripsKey: String { "bigSmallWorld.trips" }
    override var backdropArt: String { "bigsmall_bg" }
    override var welcomeLine: String { "Big and small!" }
    override var tripLine: String { "You know big and small!" }
    override var promptLine: String {
        switch s.ask {
        case .big: return "Which \(s.thing) is big?"
        case .small: return "Which \(s.thing) is small?"
        case .biggest: return "Which \(s.thing) is the biggest?"
        case .smallest: return "Which \(s.thing) is the smallest?"
        }
    }
    private func sizeWord(_ rank: Int) -> String {
        if s.ranks.count == 2 { return rank == 0 ? "big" : "small" }
        return ["biggest", "middle", "smallest"][rank]
    }
    override func choiceName(_ k: Int) -> String { "the \(sizeWord(s.ranks[k])) \(s.thing)" }
    override func isRight(_ k: Int) -> Bool { k == s.answer }
    override func praise(_ k: Int) -> String { "Yes! The \(sizeWord(s.ranks[k])) \(s.thing)!" }
    override func advanceRound() -> Bool { game.advance() }

    override func choiceNode(_ k: Int, side: CGFloat) -> SKNode {
        PlayArt.picture(s.thing, standIn: BigSmallGame.standIns[s.thing] ?? "🎁", side: side * BigSmallGame.scale(count: s.ranks.count, rank: s.ranks[k]))
    }

    /// Panda (approved art) beside a size cue: circles from small to large, the wanted size filled gold.
    override func buildPrompt(_ node: SKNode, in rect: CGRect) {
        let n = s.ranks.count, wanted = s.ranks[s.answer], unit = min(rect.height * 0.5, rect.width * 0.16, 90)
        let cue = SKNode(); var x: CGFloat = 0
        for rank in (0..<n).reversed() {                                        // smallest first
            let r = unit / 2 * BigSmallGame.scale(count: n, rank: rank)
            let c = SKShapeNode(circleOfRadius: r)
            c.fillColor = rank == wanted ? PlayArt.gold : UIColor(white: 1, alpha: 0.7); c.strokeColor = PlayArt.ink.withAlphaComponent(0.5); c.lineWidth = 3
            c.position = CGPoint(x: x + r, y: r - unit / 2); cue.addChild(c); x += 2 * r + unit * 0.18
        }
        let cueW = x - unit * 0.18
        var cueX = rect.midX - cueW / 2
        if CharacterNode.available("panda") {
            let h = min(rect.height * 0.92, rect.width * 0.42, 220)
            let panda = CharacterNode(character: "panda", height: h)
            panda.position = CGPoint(x: rect.midX - cueW / 2 - h * 0.12, y: rect.midY - h / 2); node.addChild(panda)
            cueX = rect.midX + h * 0.32
        }
        cue.position = CGPoint(x: min(cueX, rect.maxX - cueW - 4), y: rect.midY); node.addChild(cue)
    }

    // MARK: World (phase 1): a size demonstration and a size ladder. The chosen thing grows big (or shrinks small) beside
    // the question, then joins the ladder at its size, so the trip's big and small things stay side by side.
    private var ladder: [(thing: String, ask: BigSmallGame.Ask)] = []
    /// Panda and the size circles together are wider than a plain picture.
    override var worldPicture: CGFloat {
        let r = CL.prompt, h = min(r.height * 0.92, r.width * 0.42, 220), unit = min(r.height * 0.5, r.width * 0.16, 90)
        let cueW = unit * 2.9
        return min(r.width - 16, 2 * max(cueW / 2 + h * 0.55, h * 0.32 + cueW) + 8)
    }
    private func rungs(_ w: WorldSides, _ total: Int) -> ([CGPoint], CGFloat) {
        let a = (total + 1) / 2, b = total / 2
        return (WorldFX.shelfSlots(in: w.left, count: a) + WorldFX.shelfSlots(in: w.right, count: b),
                min(WorldFX.shelfSide(in: w.left, count: a), WorldFX.shelfSide(in: w.right, count: max(1, b))))
    }

    override func buildWorld(_ node: SKNode, in w: WorldSides, steps: Int, of total: Int) {
        if steps == 0 { ladder = [] }
        let (slots, side) = rungs(w, total); guard side >= 24 else { return }
        for (k, it) in ladder.enumerated() where k < slots.count {
            let p = PlayArt.picture(it.thing, standIn: BigSmallGame.standIns[it.thing] ?? "🎁", side: side * BigSmallGame.ladderScale(it.ask))
            p.position = slots[k]; node.addChild(p)
        }
    }

    override func advanceWorld(_ node: SKNode, in w: WorldSides, to steps: Int, of total: Int) {
        let sc = s, k = ladder.count; ladder.append((sc.thing, sc.ask))
        let (slots, side) = rungs(w, total); guard side >= 24, k < slots.count else { return }
        let keep = BigSmallGame.ladderScale(sc.ask)
        let p = PlayArt.picture(sc.thing, standIn: BigSmallGame.standIns[sc.thing] ?? "🎁", side: side * keep); node.addChild(p)
        if CalmMotion.enabled { p.position = slots[k]; return }
        p.position = CL.choices.indices.contains(sc.answer) ? CL.choices[sc.answer] : slots[k]; p.zPosition = 30
        let peak = BigSmallGame.demo(sc.ask) / keep * (CL.choiceSize * 0.78 / side)   // from card size to the demo size
        p.setScale(CL.choiceSize * 0.78 / side / keep * BigSmallGame.scale(count: sc.ranks.count, rank: sc.ranks[sc.answer]))
        p.run(.sequence([.wait(forDuration: 0.3), .scale(to: peak, duration: 0.45), .wait(forDuration: 0.35),
                         .group([.move(to: slots[k], duration: 0.55), .scale(to: 1, duration: 0.55)]), .run { p.zPosition = 0 }]))
    }
}
