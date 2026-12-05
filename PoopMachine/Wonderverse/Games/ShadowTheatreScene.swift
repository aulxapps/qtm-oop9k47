import SpriteKit
import UIKit

/// LEARN · `shadowTheatre` · Shadow Theatre. Table in Logic/ShadowGame.swift; rounds, pacing, layout, hint, progress and
/// VoiceOver come from QuizGameScene. A shadow appears on the little stage: whose shadow is it?
final class ShadowTheatreScene: QuizGameScene {
    override var routeSound: RouteSound { .whoosh }   // shadowTheatre: its own sound for its main action
    override var table: [QuizRound] { ShadowGame.rounds }
    override var perTrip: Int { 5 }
    override var promptShare: CGFloat { 0.5 }
    override var tripsKey: String { "shadowTheatre.trips" }
    override var backdropArt: String { "shadow_bg" }
    override var welcomeLine: String { "Welcome to the shadow theatre!" }
    override var tripLine: String { "You matched every shadow!" }
    override func question(_ prompt: String) -> String { ShadowGame.questions[prompt] ?? "" }
    override func spoken(_ choice: String) -> String { ShadowGame.names[choice] ?? choice }

    /// A key's picture: this game's own art if it has one, otherwise the picture of the word.
    private func pic(_ key: String, side: CGFloat) -> SKSpriteNode {
        if let standIn = ShadowGame.arts[key] { return PlayArt.sprite("shadow_\(key)", standIn: standIn, side: side) }
        return PlayArt.picture(key, standIn: ShadowGame.standIns[key] ?? "❓", side: side)
    }

    override func drawPrompt(_ prompt: String, in node: SKNode, rect: CGRect) {
        // a lit screen with the shadow of the answer on it (second trip: the shadow faces the other way)
        let flipped = prompt.hasSuffix("flip"), word = flipped ? String(prompt.dropLast(4)) : prompt
        let side = min(rect.height * 0.8, rect.width * 0.6, 320)
        let screen = SKShapeNode(rectOf: CGSize(width: side * 1.5, height: side * 1.08), cornerRadius: 18)
        screen.fillColor = UIColor(red: 1, green: 0.96, blue: 0.84, alpha: 1); screen.strokeColor = PlayArt.ink.withAlphaComponent(0.4); screen.lineWidth = 5
        screen.position = CGPoint(x: rect.midX, y: rect.midY); node.addChild(screen)
        let shadow = pic(word, side: side * 0.86); shadow.color = UIColor(red: 0.36, green: 0.30, blue: 0.55, alpha: 1); shadow.colorBlendFactor = 1
        shadow.position = screen.position; shadow.zPosition = 1; if flipped { shadow.xScale = -shadow.xScale }
        node.addChild(shadow)
    }

    override func drawChoice(_ choice: String, side: CGFloat) -> SKNode {
        pic(choice, side: side)
    }
}
