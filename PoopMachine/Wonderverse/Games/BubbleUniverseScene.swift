import SpriteKit
import UIKit

/// FUN · `bubbleUniverse` · Bubble Universe. Plans in Logic/BubbleUniverseGame.swift; steps, tray, big button, pacing, progress
/// and VoiceOver come from StepsGameScene. Mix the bubble water, blow bubbles big and small, and pop them.
final class BubbleUniverseScene: StepsGameScene {
    override var plans: [[MakeStep]] { BubbleUniverseGame.plans }
    override var standIns: [String: String] { BubbleUniverseGame.standIns }
    override var tripsKey: String { "bubbleUniverse.rounds" }
    override var backdropArt: String { "bubbles_bg" }
    override var welcomeLine: String { "Welcome to the bubble universe!" }
    override var doneLine: String { "Pop, pop, pop! More bubbles!" }
    override var heroArt: [(art: String, standIn: String)] { [("bubbles_bowl", "🫧"), ("bubbles_giant", "🔮"), ("bubbles_machine", "🌈")] }
    override func line(for step: MakeStep) -> String { BubbleUniverseGame.lines[step.id] ?? "" }
    override func actionIcon(for step: MakeStep, side: CGFloat) -> SKNode {
        guard let key = BubbleUniverseGame.tools[step.id] else { return super.actionIcon(for: step, side: side) }
        return PlayArt.sprite("bubbles_\(key)", standIn: BubbleUniverseGame.toolStandIns[key] ?? "⭐", side: side)
    }
    /// Blowing sends real bubbles up; popping pops.
    override func reacted(to step: MakeStep, item: String?) {
        super.reacted(to: step, item: item)
        guard item == nil else { return }
        if BubbleUniverseGame.tools[step.id] == "blow" { Burst.emit(.bubbles, at: heroCentre, in: self, count: 12) } else { Sfx.pop() }
    }
}
