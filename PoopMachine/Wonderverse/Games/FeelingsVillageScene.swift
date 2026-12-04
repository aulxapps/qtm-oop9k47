import SpriteKit
import UIKit

/// LEARN · `feelingsVillage` · Feelings Village. Table in Logic/FeelingsGame.swift; rounds, pacing, layout, hint, progress and
/// VoiceOver come from QuizGameScene. Something happens to a villager: how do they feel?
final class FeelingsVillageScene: QuizGameScene {
    override var table: [QuizRound] { FeelingsGame.rounds }
    override var perTrip: Int { 5 }
    override var promptShare: CGFloat { 0.5 }
    override var tripsKey: String { "feelingsVillage.trips" }
    override var backdropArt: String { "feelings_bg" }
    override var welcomeLine: String { "Welcome to Feelings Village!" }
    override var tripLine: String { "You understand feelings!" }
    override func question(_ prompt: String) -> String { FeelingsGame.questions[prompt] ?? "" }
    override func spoken(_ choice: String) -> String { FeelingsGame.names[choice] ?? choice }

    /// A key's picture: this game's own art if it has one, otherwise the picture of the word.
    private func pic(_ key: String, side: CGFloat) -> SKSpriteNode {
        if let standIn = FeelingsGame.arts[key] { return PlayArt.sprite("feelings_\(key)", standIn: standIn, side: side) }
        return PlayArt.picture(key, standIn: FeelingsGame.standIns[key] ?? "❓", side: side)
    }

    override func drawPrompt(_ prompt: String, in node: SKNode, rect: CGRect) {
        let p = pic(prompt, side: min(rect.height * 0.86, rect.width * 0.6, 340)); p.position = CGPoint(x: rect.midX, y: rect.midY); node.addChild(p)
    }

    override func drawChoice(_ choice: String, side: CGFloat) -> SKNode {
        pic(choice, side: side)
    }
}
