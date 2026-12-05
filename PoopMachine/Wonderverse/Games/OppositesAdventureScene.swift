import SpriteKit
import UIKit

/// LEARN · `oppositesAdventure` · Opposites Adventure. Table in Logic/OppositesGame.swift; rounds, pacing, layout, hint, progress and
/// VoiceOver come from QuizGameScene. See one thing and find its opposite.
final class OppositesAdventureScene: QuizGameScene {
    override var routeSound: RouteSound { .boing }   // oppositesAdventure: its own sound for its main action
    override var table: [QuizRound] { OppositesGame.rounds }
    override var perTrip: Int { 5 }
    override var promptShare: CGFloat { 0.5 }
    override var tripsKey: String { "oppositesAdventure.trips" }
    override var backdropArt: String { "opposites_bg" }
    override var welcomeLine: String { "Let's find opposites!" }
    override var tripLine: String { "Big and small, up and down: you know opposites!" }
    override func question(_ prompt: String) -> String { OppositesGame.questions[prompt] ?? "" }
    override func spoken(_ choice: String) -> String { OppositesGame.names[choice] ?? choice }

    /// A key's picture: this game's own art if it has one, otherwise the picture of the word.
    private func pic(_ key: String, side: CGFloat) -> SKSpriteNode {
        if let standIn = OppositesGame.arts[key] { return PlayArt.sprite("opposites_\(key)", standIn: standIn, side: side) }
        return PlayArt.picture(key, standIn: OppositesGame.standIns[key] ?? "❓", side: side)
    }

    override func drawPrompt(_ prompt: String, in node: SKNode, rect: CGRect) {
        let p = pic(prompt, side: min(rect.height * 0.86, rect.width * 0.6, 340)); p.position = CGPoint(x: rect.midX, y: rect.midY); node.addChild(p)
    }

    override func drawChoice(_ choice: String, side: CGFloat) -> SKNode {
        pic(choice, side: side)
    }
}
