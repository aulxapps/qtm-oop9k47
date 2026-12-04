import SpriteKit
import UIKit

/// FUN · `interactiveDollhouse` · Interactive Dollhouse. Plans in Logic/DollhouseGame.swift; steps, tray, big button, pacing, progress
/// and VoiceOver come from StepsGameScene. Bedtime in the bedroom, dinner in the kitchen, bath time in the bathroom.
final class InteractiveDollhouseScene: StepsGameScene {
    override var plans: [[MakeStep]] { DollhouseGame.plans }
    override var standIns: [String: String] { DollhouseGame.standIns }
    override var tripsKey: String { "interactiveDollhouse.rounds" }
    override var backdropArt: String { "dollhouse_bg" }
    override var welcomeLine: String { "Welcome to the dollhouse!" }
    override var doneLine: String { "What a lovely home!" }
    override var heroArt: [(art: String, standIn: String)] { [("dollhouse_bedroom", "🛏️"), ("dollhouse_kitchen", "🍳"), ("dollhouse_bathroom", "🛁")] }
    override func line(for step: MakeStep) -> String { DollhouseGame.lines[step.id] ?? "" }
    override func actionIcon(for step: MakeStep, side: CGFloat) -> SKNode {
        guard let key = DollhouseGame.tools[step.id] else { return super.actionIcon(for: step, side: side) }
        return PlayArt.sprite("dollhouse_\(key)", standIn: DollhouseGame.toolStandIns[key] ?? "⭐", side: side)
    }
    /// The lullaby plays one soft note per press.
    private var note = 0
    override func reacted(to step: MakeStep, item: String?) {
        super.reacted(to: step, item: item)
        if item == nil, step.id == "lullaby" { Sfx.chime([76, 72, 67][note % 3]); note += 1 }
    }
}
