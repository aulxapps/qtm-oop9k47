import SpriteKit
import UIKit

/// FUN · `robotWorkshop` · Robot Workshop. Plans in Logic/RobotWorkshopGame.swift; steps, tray, big button, pacing, progress
/// and VoiceOver come from StepsGameScene. Three robots need help: new power, a little oil, and a spring to dance.
final class RobotWorkshopScene: StepsGameScene {
    override var routeSound: RouteSound { .robot }   // robotWorkshop: its own sound for its main action
    override var plans: [[MakeStep]] { RobotWorkshopGame.plans }
    override var standIns: [String: String] { RobotWorkshopGame.standIns }
    override var tripsKey: String { "robotWorkshop.rounds" }
    override var backdropArt: String { "workshop_bg" }
    override var welcomeLine: String { "Welcome to the robot workshop!" }
    override var doneLine: String { "Beep beep! Thank you, mechanic!" }
    override var heroArt: [(art: String, standIn: String)] { [("workshop_sleepy", "🤖"), ("workshop_squeaky", "🤖"), ("workshop_dancer", "🤖")] }
    override func line(for step: MakeStep) -> String { RobotWorkshopGame.lines[step.id] ?? "" }
    override func actionIcon(for step: MakeStep, side: CGFloat) -> SKNode {
        guard let key = RobotWorkshopGame.tools[step.id] else { return super.actionIcon(for: step, side: side) }
        return PlayArt.sprite("workshop_\(key)", standIn: RobotWorkshopGame.toolStandIns[key] ?? "⭐", side: side)
    }
}
