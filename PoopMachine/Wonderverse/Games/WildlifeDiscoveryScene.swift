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
}
