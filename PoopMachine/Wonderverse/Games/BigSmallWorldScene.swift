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
}
