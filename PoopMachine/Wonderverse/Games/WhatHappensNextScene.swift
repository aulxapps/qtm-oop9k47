import SpriteKit
import UIKit

/// LEARN · `whatHappensNext` · What Happens Next?. Table in Logic/NextGame.swift; rounds, pacing, layout, hint, progress and
/// VoiceOver come from QuizGameScene. Look at the picture and choose what happens next.
final class WhatHappensNextScene: QuizGameScene {
    override var routeSound: RouteSound { .pop }   // whatHappensNext: its own sound for its main action
    override var table: [QuizRound] { NextGame.rounds }
    override var perTrip: Int { 5 }
    override var promptShare: CGFloat { 0.5 }
    override var tripsKey: String { "whatHappensNext.trips" }
    override var backdropArt: String { "next_bg" }
    override var welcomeLine: String { "What happens next?" }
    override var tripLine: String { "You guessed what happens next!" }
    override func question(_ prompt: String) -> String { NextGame.questions[prompt] ?? "" }
    override func spoken(_ choice: String) -> String { NextGame.names[choice] ?? choice }

    /// A key's picture: this game's own art if it has one, otherwise the picture of the word.
    private func pic(_ key: String, side: CGFloat) -> SKSpriteNode {
        if let standIn = NextGame.arts[key] { return PlayArt.sprite("next_\(key)", standIn: standIn, side: side) }
        return PlayArt.picture(key, standIn: NextGame.standIns[key] ?? "❓", side: side)
    }

    override func drawPrompt(_ prompt: String, in node: SKNode, rect: CGRect) {
        let p = pic(prompt, side: min(rect.height * 0.86, rect.width * 0.6, 340)); p.position = CGPoint(x: rect.midX, y: rect.midY); node.addChild(p)
    }

    override func drawChoice(_ choice: String, side: CGFloat) -> SKNode {
        pic(choice, side: side)
    }
}
