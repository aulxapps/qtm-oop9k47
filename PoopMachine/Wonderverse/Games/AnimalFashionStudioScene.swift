import SpriteKit
import UIKit

/// FUN · `animalFashionStudio` · Animal Fashion Studio. Plans in Logic/FashionGame.swift; steps, tray, big button, pacing, progress
/// and VoiceOver come from StepsGameScene. Dress three animal models, twirl them and take their photo.
final class AnimalFashionStudioScene: StepsGameScene {
    override var routeSound: RouteSound { .sparkle }   // animalFashionStudio: its own sound for its main action
    override var plans: [[MakeStep]] { FashionGame.plans }
    override var standIns: [String: String] { FashionGame.standIns }
    override var tripsKey: String { "animalFashionStudio.rounds" }
    override var backdropArt: String { "fashion_bg" }
    override var welcomeLine: String { "Welcome to the animal fashion studio!" }
    override var doneLine: String { "Fabulous! Say cheese!" }
    override var heroArt: [(art: String, standIn: String)] { [("fashion_cat", "🐱"), ("fashion_puppy", "🐶"), ("fashion_bunny", "🐰")] }
    override func line(for step: MakeStep) -> String { FashionGame.lines[step.id] ?? "" }
    override func actionIcon(for step: MakeStep, side: CGFloat) -> SKNode {
        guard let key = FashionGame.tools[step.id] else { return super.actionIcon(for: step, side: side) }
        return PlayArt.sprite("fashion_\(key)", standIn: FashionGame.toolStandIns[key] ?? "⭐", side: side)
    }
}
