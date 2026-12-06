import SpriteKit
import UIKit

/// LEARN · `animalDoctor` · Little Animal Doctor. Plans in Logic/AnimalDoctorGame.swift; steps, tray, big button, pacing, progress
/// and VoiceOver come from StepsGameScene. A gentle check-up for a puppy, a kitten and a bunny.
final class AnimalDoctorScene: StepsGameScene {
    override var routeSound: RouteSound { .heartbeat }   // animalDoctor: its own sound for its main action
    override var plans: [[MakeStep]] { AnimalDoctorGame.plans }
    override var standIns: [String: String] { AnimalDoctorGame.standIns }
    override var tripsKey: String { "animalDoctor.rounds" }
    override var backdropArt: String { "doctor_bg" }
    override var welcomeLine: String { "The little animal doctor is here!" }
    override var doneLine: String { "All better! Thank you, doctor!" }
    override var heroArt: [(art: String, standIn: String)] { [("doctor_puppy", "🐶"), ("doctor_kitten", "🐱"), ("doctor_bunny", "🐰")] }
    override func line(for step: MakeStep) -> String { AnimalDoctorGame.lines[step.id] ?? "" }
    override func actionIcon(for step: MakeStep, side: CGFloat) -> SKNode {
        guard let key = AnimalDoctorGame.tools[step.id] else { return super.actionIcon(for: step, side: side) }
        return PlayArt.sprite("doctor_\(key)", standIn: AnimalDoctorGame.toolStandIns[key] ?? "⭐", side: side)
    }
}
