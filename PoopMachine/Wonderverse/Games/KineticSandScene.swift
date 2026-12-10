import SpriteKit
import UIKit

/// FUN · `kineticSand` · Kinetic Sand Playground. Plans in Logic/KineticSandGame.swift; steps, tray, big button, pacing, progress
/// and VoiceOver come from StepsGameScene. Press, mould, smooth and slice soft play sand.
final class KineticSandScene: StepsGameScene {
    // Phase 2 (ChatGPT flagship review): the finished shape is shown off with a satisfying pop and stars.
    override func showcase() { super.showcase(); Sfx.pop() }
    override var routeSound: RouteSound { .sand }   // kineticSand: its own sound for its main action
    override var plans: [[MakeStep]] { KineticSandGame.plans }
    override var standIns: [String: String] { KineticSandGame.standIns }
    override var tripsKey: String { "kineticSand.rounds" }
    override var backdropArt: String { "sand_bg" }
    override var welcomeLine: String { "Welcome to the sand playground!" }
    override var doneLine: String { "So soft and squishy! Lovely shapes!" }
    override var heroArt: [(art: String, standIn: String)] { [("sand_tray", "🟫"), ("sand_block", "🟪"), ("sand_heap", "⏳")] }
    override func line(for step: MakeStep) -> String { KineticSandGame.lines[step.id] ?? "" }
    override func actionIcon(for step: MakeStep, side: CGFloat) -> SKNode {
        guard let key = KineticSandGame.tools[step.id] else { return super.actionIcon(for: step, side: side) }
        return PlayArt.sprite("sand_\(key)", standIn: KineticSandGame.toolStandIns[key] ?? "⭐", side: side)
    }
}
