import SpriteKit
import UIKit

/// LEARN · `pottyAdventure` · Potty Training Adventure. Plans in Logic/PottyGame.swift; steps, tray, big button, pacing, progress
/// and VoiceOver come from StepsGameScene. The potty routine, one calm step at a time: sit, try, wipe, flush, wash hands.
final class PottyAdventureScene: StepsGameScene {
    override var routeSound: RouteSound { .splash }   // pottyAdventure: its own sound for its main action
    override var plans: [[MakeStep]] { PottyGame.plans }
    override var standIns: [String: String] { PottyGame.standIns }
    override var tripsKey: String { "pottyAdventure.rounds" }
    override var backdropArt: String { "potty_bg" }
    override var welcomeLine: String { "Time for a potty adventure!" }
    override var doneLine: String { "You did it! Hooray for you!" }
    override var heroArt: [(art: String, standIn: String)] { [("potty_little", "🚽"), ("potty_big", "🚽")] }
    override func line(for step: MakeStep) -> String { PottyGame.lines[step.id] ?? "" }
    override func actionIcon(for step: MakeStep, side: CGFloat) -> SKNode {
        guard let key = PottyGame.tools[step.id] else { return super.actionIcon(for: step, side: side) }
        return PlayArt.sprite("potty_\(key)", standIn: PottyGame.toolStandIns[key] ?? "⭐", side: side)
    }
}
