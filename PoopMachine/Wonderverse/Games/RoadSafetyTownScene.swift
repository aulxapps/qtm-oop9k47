import SpriteKit
import UIKit

/// LEARN · `roadSafetyTown` · Little Road Safety Town. Table in Logic/RoadSafetyGame.swift; rounds, pacing, layout, hint, progress and
/// VoiceOver come from QuizGameScene. Little moments near the road: choose the safe thing to do.
final class RoadSafetyTownScene: QuizGameScene {
    override var routeSound: RouteSound { .engine }   // roadSafetyTown: its own sound for its main action
    override var table: [QuizRound] { RoadSafetyGame.rounds }
    override var perTrip: Int { 5 }
    override var promptShare: CGFloat { 0.5 }
    override var tripsKey: String { "roadSafetyTown.trips" }
    override var backdropArt: String { "road_bg" }
    override var welcomeLine: String { "Welcome to Road Safety Town!" }
    override var tripLine: String { "You are a road safety star!" }
    override func question(_ prompt: String) -> String { RoadSafetyGame.questions[prompt] ?? "" }
    override func spoken(_ choice: String) -> String { RoadSafetyGame.names[choice] ?? choice }

    /// A key's picture: this game's own art if it has one, otherwise the picture of the word.
    private func pic(_ key: String, side: CGFloat) -> SKSpriteNode {
        if let standIn = RoadSafetyGame.arts[key] { return PlayArt.sprite("road_\(key)", standIn: standIn, side: side) }
        return PlayArt.picture(key, standIn: RoadSafetyGame.standIns[key] ?? "❓", side: side)
    }

    override func drawPrompt(_ prompt: String, in node: SKNode, rect: CGRect) {
        let p = pic(prompt, side: min(rect.height * 0.86, rect.width * 0.6, 340)); p.position = CGPoint(x: rect.midX, y: rect.midY); node.addChild(p)
    }

    override func drawChoice(_ choice: String, side: CGFloat) -> SKNode {
        pic(choice, side: side)
    }
}
