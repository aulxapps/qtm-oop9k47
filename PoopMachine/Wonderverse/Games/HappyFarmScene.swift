import SpriteKit
import UIKit

/// FUN · `happyFarm` · Happy Little Farm. Plans in Logic/FarmGame.swift; steps, tray, big button, pacing, progress
/// and VoiceOver come from StepsGameScene. Feed and milk the cow, collect the eggs and grow carrots.
final class HappyFarmScene: StepsGameScene {
    override var routeSound: RouteSound { .squeak }   // happyFarm: its own sound for its main action
    override var plans: [[MakeStep]] { FarmGame.plans }
    override var standIns: [String: String] { FarmGame.standIns }
    override var tripsKey: String { "happyFarm.rounds" }
    override var backdropArt: String { "farm_bg" }
    override var welcomeLine: String { "Welcome to the happy little farm!" }
    override var doneLine: String { "Good job, little farmer!" }
    override var heroArt: [(art: String, standIn: String)] { [("farm_cow", "🐄"), ("farm_hens", "🐔"), ("farm_field", "🌾")] }
    override func line(for step: MakeStep) -> String { FarmGame.lines[step.id] ?? "" }
    override func actionIcon(for step: MakeStep, side: CGFloat) -> SKNode {
        guard let key = FarmGame.tools[step.id] else { return super.actionIcon(for: step, side: side) }
        return PlayArt.sprite("farm_\(key)", standIn: FarmGame.toolStandIns[key] ?? "⭐", side: side)
    }
}
