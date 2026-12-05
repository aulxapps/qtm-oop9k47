import SpriteKit
import UIKit

/// FUN · `magicalBeach` · Magical Beach. Plans in Logic/BeachGame.swift; steps, tray, big button, pacing, progress
/// and VoiceOver come from StepsGameScene. Build a sandcastle, sail the toys and dig up shells.
final class MagicalBeachScene: StepsGameScene {
    override var routeSound: RouteSound { .splash }   // magicalBeach: its own sound for its main action
    override var plans: [[MakeStep]] { BeachGame.plans }
    override var standIns: [String: String] { BeachGame.standIns }
    override var tripsKey: String { "magicalBeach.rounds" }
    override var backdropArt: String { "beach_bg" }
    override var welcomeLine: String { "Welcome to the magical beach!" }
    override var doneLine: String { "What a sunny beach day!" }
    override var heroArt: [(art: String, standIn: String)] { [("beach_castle", "🏰"), ("beach_bay", "🌊"), ("beach_hole", "🕳️")] }
    override func line(for step: MakeStep) -> String { BeachGame.lines[step.id] ?? "" }
    override func actionIcon(for step: MakeStep, side: CGFloat) -> SKNode {
        guard let key = BeachGame.tools[step.id] else { return super.actionIcon(for: step, side: side) }
        return PlayArt.sprite("beach_\(key)", standIn: BeachGame.toolStandIns[key] ?? "⭐", side: side)
    }
}
