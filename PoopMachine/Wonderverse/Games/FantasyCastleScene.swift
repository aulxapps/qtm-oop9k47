import SpriteKit
import UIKit

/// FUN · `fantasyCastle` · Fantasy Castle. Plans in Logic/CastleGame.swift; steps, tray, big button, pacing, progress
/// and VoiceOver come from StepsGameScene. Open the castle gate, dress for the royal ball and grow the castle garden.
final class FantasyCastleScene: StepsGameScene {
    override var routeSound: RouteSound { .sparkle }   // fantasyCastle: its own sound for its main action
    override var plans: [[MakeStep]] { CastleGame.plans }
    override var standIns: [String: String] { CastleGame.standIns }
    override var tripsKey: String { "fantasyCastle.rounds" }
    override var backdropArt: String { "castle_bg" }
    override var welcomeLine: String { "Welcome to the fantasy castle!" }
    override var doneLine: String { "Hooray! A royal day!" }
    override var heroArt: [(art: String, standIn: String)] { [("castle_gatehouse", "🏰"), ("castle_hall", "👑"), ("castle_garden", "🌷")] }
    override func line(for step: MakeStep) -> String { CastleGame.lines[step.id] ?? "" }
    override func actionIcon(for step: MakeStep, side: CGFloat) -> SKNode {
        guard let key = CastleGame.tools[step.id] else { return super.actionIcon(for: step, side: side) }
        return PlayArt.sprite("castle_\(key)", standIn: CastleGame.toolStandIns[key] ?? "⭐", side: side)
    }
}
