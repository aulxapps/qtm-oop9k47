import SpriteKit
import UIKit

/// LEARN · `recyclingCentre` · Little Recycling Centre. Table in Logic/RecyclingGame.swift; rounds, pacing, layout, hint, progress and
/// VoiceOver come from QuizGameScene. Each thing goes in the right bin: paper, bottles and cans, or food.
final class RecyclingCentreScene: QuizGameScene {
    override var routeSound: RouteSound { .click }   // recyclingCentre: its own sound for its main action
    override var table: [QuizRound] { RecyclingGame.rounds }
    override var perTrip: Int { 5 }
    override var promptShare: CGFloat { 0.5 }
    override var tripsKey: String { "recyclingCentre.trips" }
    override var backdropArt: String { "recycling_bg" }
    override var welcomeLine: String { "Welcome to the recycling centre!" }
    override var tripLine: String { "Everything is sorted. Thank you!" }
    override func question(_ prompt: String) -> String { RecyclingGame.questions[prompt] ?? "" }
    override func spoken(_ choice: String) -> String { RecyclingGame.names[choice] ?? choice }

    /// A key's picture: this game's own art if it has one, otherwise the picture of the word.
    private func pic(_ key: String, side: CGFloat) -> SKSpriteNode {
        if let standIn = RecyclingGame.arts[key] { return PlayArt.sprite("recycling_\(key)", standIn: standIn, side: side) }
        return PlayArt.picture(key, standIn: RecyclingGame.standIns[key] ?? "❓", side: side)
    }

    override func drawPrompt(_ prompt: String, in node: SKNode, rect: CGRect) {
        let p = pic(prompt, side: min(rect.height * 0.86, rect.width * 0.6, 340)); p.position = CGPoint(x: rect.midX, y: rect.midY); node.addChild(p)
    }

    override func drawChoice(_ choice: String, side: CGFloat) -> SKNode {
        pic(choice, side: side)
    }
}
