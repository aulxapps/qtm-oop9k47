import SpriteKit
import UIKit

/// LEARN · `healthyHabits` · Happy Healthy Habits. Plans in Logic/HealthyHabitsGame.swift; steps, tray, big button, pacing, progress
/// and VoiceOver come from StepsGameScene. Brush teeth, wash hands and eat a healthy snack.
final class HealthyHabitsScene: StepsGameScene {
    override var routeSound: RouteSound { .sparkle }   // healthyHabits: its own sound for its main action
    override var plans: [[MakeStep]] { HealthyHabitsGame.plans }
    override var standIns: [String: String] { HealthyHabitsGame.standIns }
    override var tripsKey: String { "healthyHabits.rounds" }
    override var backdropArt: String { "habits_bg" }
    override var welcomeLine: String { "Let's do our healthy habits!" }
    override var doneLine: String { "Sparkling! Well done!" }
    override var heroArt: [(art: String, standIn: String)] { [("habits_teeth", "🦷"), ("habits_hands", "🙌"), ("habits_plate", "🍽️")] }
    override func line(for step: MakeStep) -> String { HealthyHabitsGame.lines[step.id] ?? "" }
    override func actionIcon(for step: MakeStep, side: CGFloat) -> SKNode {
        guard let key = HealthyHabitsGame.tools[step.id] else { return super.actionIcon(for: step, side: side) }
        return PlayArt.sprite("habits_\(key)", standIn: HealthyHabitsGame.toolStandIns[key] ?? "⭐", side: side)
    }
}
