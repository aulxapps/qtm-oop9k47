import SpriteKit
import UIKit

/// LEARN · `animalOrchestra` · Animal Orchestra. Plans in Logic/OrchestraGame.swift; steps, tray, big button, pacing, progress
/// and VoiceOver come from StepsGameScene. Hand out the instruments, then conduct the animal band.
final class AnimalOrchestraScene: StepsGameScene {
    override var plans: [[MakeStep]] { OrchestraGame.plans }
    override var standIns: [String: String] { OrchestraGame.standIns }
    override var tripsKey: String { "animalOrchestra.rounds" }
    override var backdropArt: String { "orchestra_bg" }
    override var welcomeLine: String { "The animal orchestra is ready!" }
    override var doneLine: String { "Bravo! What lovely music!" }
    override var heroArt: [(art: String, standIn: String)] { [("orchestra_cats", "🐱"), ("orchestra_frogs", "🐸"), ("orchestra_bears", "🐻")] }
    override func line(for step: MakeStep) -> String { OrchestraGame.lines[step.id] ?? "" }
    override func actionIcon(for step: MakeStep, side: CGFloat) -> SKNode {
        guard let key = OrchestraGame.tools[step.id] else { return super.actionIcon(for: step, side: side) }
        return PlayArt.sprite("orchestra_\(key)", standIn: OrchestraGame.toolStandIns[key] ?? "⭐", side: side)
    }
    /// Every press of the baton plays the next note of a little tune.
    private var note = 0
    private static let tune = [72, 76, 79, 84, 79, 76, 72, 79]
    override func reacted(to step: MakeStep, item: String?) {
        super.reacted(to: step, item: item)
        guard item == nil else { return }
        Sfx.chime(Self.tune[note % Self.tune.count]); note += 1
        Burst.emit(.notes, at: heroCentre, in: self, count: 6)
    }
}
