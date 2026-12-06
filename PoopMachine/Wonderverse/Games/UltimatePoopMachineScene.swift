import SpriteKit
import UIKit

/// FUN · `ultimatePoopMachine` · Ultimate Poop Machine. Plans in Logic/PoopMachineGame.swift; steps, tray, big button, pacing, progress
/// and VoiceOver come from StepsGameScene. Feed the silly machine, turn the crank, plop, and flush it away.
final class UltimatePoopMachineScene: StepsGameScene {
    override var plans: [[MakeStep]] { PoopMachineGame.plans }
    override var standIns: [String: String] { PoopMachineGame.standIns }
    override var tripsKey: String { "ultimatePoopMachine.rounds" }
    override var backdropArt: String { "poopmachine_bg" }   // its own factory scene (machine_bg stays the Wonder Machine's)
    override var welcomeLine: String { "Welcome to the Ultimate Poop Machine!" }
    override var doneLine: String { "Plop! Whoosh! All gone! Again!" }
    override var heroArt: [(art: String, standIn: String)] { [("machine_classic", "🏭"), ("machine_turbo", "🎰"), ("machine_rainbow", "🌈")] }
    override func line(for step: MakeStep) -> String { PoopMachineGame.lines[step.id] ?? "" }
    override func actionIcon(for step: MakeStep, side: CGFloat) -> SKNode {
        guard let key = PoopMachineGame.tools[step.id] else { return super.actionIcon(for: step, side: side) }
        return PlayArt.sprite("machine_\(key)", standIn: PoopMachineGame.toolStandIns[key] ?? "⭐", side: side)
    }
    /// Plop gets a toot and a giggle; flushing whooshes.
    override func reacted(to step: MakeStep, item: String?) {
        super.reacted(to: step, item: item)
        guard item == nil, let tool = PoopMachineGame.tools[step.id] else { return }
        if tool == "plop" { Sfx.fx(.toot); Sfx.giggle() } else if tool == "flush" { Sfx.fx(.flush) }
    }
}
