import SpriteKit
import UIKit

/// FUN · `surpriseEggKingdom` · Surprise Egg Kingdom. Plans in Logic/SurpriseEggGame.swift; steps, tray, big button, pacing, progress
/// and VoiceOver come from StepsGameScene. Knock on a giant egg, crack it open and meet the surprise inside.
final class SurpriseEggKingdomScene: StepsGameScene {
    // Phase 2 (ChatGPT flagship review): the opened egg's surprise is shown off with stars (no rarity, no reward pressure).
    override var wowEffect: WorldFX.Kind { .stars }
    override var routeSound: RouteSound { .egg }   // surpriseEggKingdom: its own sound for its main action
    override var plans: [[MakeStep]] { SurpriseEggGame.plans }
    override var standIns: [String: String] { SurpriseEggGame.standIns }
    override var tripsKey: String { "surpriseEggKingdom.rounds" }
    override var backdropArt: String { "eggs_bg" }
    override var welcomeLine: String { "Welcome to Surprise Egg Kingdom!" }
    override var doneLine: String { "Surprise! Hello, little friend!" }
    override var heroArt: [(art: String, standIn: String)] { [("eggs_golden", "🥚"), ("eggs_spotted", "🥚"), ("eggs_striped", "🥚")] }
    override func line(for step: MakeStep) -> String { SurpriseEggGame.lines[step.id] ?? "" }
    override func actionIcon(for step: MakeStep, side: CGFloat) -> SKNode {
        guard let key = SurpriseEggGame.tools[step.id] else { return super.actionIcon(for: step, side: side) }
        return PlayArt.sprite("eggs_\(key)", standIn: SurpriseEggGame.toolStandIns[key] ?? "⭐", side: side)
    }
    /// When the egg is open, the surprise stands where the egg was.
    override func buildHero(_ node: SKNode, in rect: CGRect) {
        guard game.finished else { super.buildHero(node, in: rect); return }
        let key = "toy\(game.round % 3)", side = min(rect.height * 0.9, rect.width * 0.7, 420)
        let toy = PlayArt.sprite("eggs_\(key)", standIn: SurpriseEggGame.toolStandIns[key] ?? "🎁", side: side); toy.position = CGPoint(x: rect.midX, y: rect.midY); toy.name = "main"; node.addChild(toy)
    }
}
