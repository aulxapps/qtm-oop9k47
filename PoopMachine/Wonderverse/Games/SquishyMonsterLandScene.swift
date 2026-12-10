import SpriteKit
import UIKit

/// FUN · `squishyMonsterLand` · Squishy Monster Land. Plans in Logic/SquishyMonsterGame.swift; steps, tray, big button, pacing, progress
/// and VoiceOver come from StepsGameScene. Squish, feed, dress up and hug three soft friendly monsters.
final class SquishyMonsterLandScene: StepsGameScene {
    // Phase 2 (ChatGPT flagship review): squishier landings (12%) and floating hearts when the monster is finished.
    override var arrivalSquash: CGFloat { 0.12 }
    override var wowEffect: WorldFX.Kind { .hearts }
    override var plans: [[MakeStep]] { SquishyMonsterGame.plans }
    override var standIns: [String: String] { SquishyMonsterGame.standIns }
    override var tripsKey: String { "squishyMonsterLand.rounds" }
    override var backdropArt: String { "monster_bg" }
    override var welcomeLine: String { "Welcome to Squishy Monster Land!" }
    override var doneLine: String { "Squish! The monster loves you!" }
    override var heroArt: [(art: String, standIn: String)] { [("monster_blob", "🟣"), ("monster_jelly", "🟢"), ("monster_fluff", "🟡")] }
    override func line(for step: MakeStep) -> String { SquishyMonsterGame.lines[step.id] ?? "" }
    override func actionIcon(for step: MakeStep, side: CGFloat) -> SKNode {
        guard let key = SquishyMonsterGame.tools[step.id] else { return super.actionIcon(for: step, side: side) }
        return PlayArt.sprite("monster_\(key)", standIn: SquishyMonsterGame.toolStandIns[key] ?? "⭐", side: side)
    }
    /// A press really squashes the monster (not under Reduce Motion) and it squeaks.
    override func reacted(to step: MakeStep, item: String?) {
        if item != nil {                                         // phase 2: the monster squishes as a gift lands on it
            guard !CalmMotion.enabled, let main = heroNode.childNode(withName: "main") else { return }
            main.run(.sequence([.scaleY(to: 1 - arrivalSquash, duration: 0.1), .scaleY(to: 1, duration: 0.3)]), withKey: "arrive"); return
        }
        Sfx.squeak()
        guard !CalmMotion.enabled, let main = heroNode.childNode(withName: "main") else { return }
        main.run(.sequence([.scaleX(to: 1.18, y: 0.8, duration: 0.1), .scaleX(to: 0.94, y: 1.08, duration: 0.12), .scale(to: 1, duration: 0.1)]))
    }
}
