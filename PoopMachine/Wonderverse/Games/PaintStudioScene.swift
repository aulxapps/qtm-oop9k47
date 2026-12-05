import SpriteKit
import UIKit

/// FUN · `paintStudio` · Magical Paint Studio. Plans in Logic/PaintStudioGame.swift; steps, tray, big button, pacing, progress
/// and VoiceOver come from StepsGameScene. Bring the paints, brush the picture to life and add a sparkle.
final class PaintStudioScene: StepsGameScene {
    override var routeSound: RouteSound { .splash }   // paintStudio: its own sound for its main action
    override var plans: [[MakeStep]] { PaintStudioGame.plans }
    override var standIns: [String: String] { PaintStudioGame.standIns }
    override var tripsKey: String { "paintStudio.rounds" }
    override var backdropArt: String { "paint_bg" }
    override var welcomeLine: String { "Welcome to the magical paint studio!" }
    override var doneLine: String { "What a beautiful painting!" }
    override var heroArt: [(art: String, standIn: String)] { [("paint_butterfly", "🦋"), ("paint_flower", "🌼"), ("paint_fish", "🐠")] }
    override func line(for step: MakeStep) -> String { PaintStudioGame.lines[step.id] ?? "" }
    override func actionIcon(for step: MakeStep, side: CGFloat) -> SKNode {
        guard let key = PaintStudioGame.tools[step.id] else { return super.actionIcon(for: step, side: side) }
        return PlayArt.sprite("paint_\(key)", standIn: PaintStudioGame.toolStandIns[key] ?? "⭐", side: side)
    }
    /// The painting appears little by little as the work goes on.
    override func buildHero(_ node: SKNode, in rect: CGRect) {
        super.buildHero(node, in: rect)
        node.childNode(withName: "main")?.alpha = game.finished ? 1 : 0.15 + 0.7 * CGFloat(game.step) / CGFloat(max(1, game.plan.count))
    }
}
