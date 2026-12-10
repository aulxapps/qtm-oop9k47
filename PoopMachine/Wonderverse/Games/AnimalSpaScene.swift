import SpriteKit
import UIKit

/// FUN · `animalSpa` · Animal Spa. Plans in Logic/AnimalSpaGame.swift; steps, tray, big button, pacing, progress
/// and VoiceOver come from StepsGameScene. Wash, dry and pamper a puppy, a kitten and a bunny.
final class AnimalSpaScene: StepsGameScene {
    // Phase 2 (ChatGPT flagship review): the clean, fluffy friend is shown off with soft bubbles round it.
    override var wowEffect: WorldFX.Kind { .bubbles }
    override var routeSound: RouteSound { .scrub }   // animalSpa: its own sound for its main action
    override var plans: [[MakeStep]] { AnimalSpaGame.plans }
    override var standIns: [String: String] { AnimalSpaGame.standIns }
    override var tripsKey: String { "animalSpa.rounds" }
    override var backdropArt: String { "spa_bg" }
    override var welcomeLine: String { "Welcome to the animal spa!" }
    override var doneLine: String { "So clean and fluffy! Lovely!" }
    override var heroArt: [(art: String, standIn: String)] { [("spa_puppy", "🐶"), ("spa_kitten", "🐱"), ("spa_bunny", "🐰")] }
    override func line(for step: MakeStep) -> String { AnimalSpaGame.lines[step.id] ?? "" }
    override func actionIcon(for step: MakeStep, side: CGFloat) -> SKNode {
        guard let key = AnimalSpaGame.tools[step.id] else { return super.actionIcon(for: step, side: side) }
        return PlayArt.sprite("spa_\(key)", standIn: AnimalSpaGame.toolStandIns[key] ?? "⭐", side: side)
    }
}
