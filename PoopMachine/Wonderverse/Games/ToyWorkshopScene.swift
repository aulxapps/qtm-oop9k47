import SpriteKit
import UIKit

/// FUN · `toyWorkshop` · Interactive Toy Workshop. Plans in Logic/ToyWorkshopGame.swift; steps, tray, big button, pacing, progress
/// and VoiceOver come from StepsGameScene. Make a toy car, a toy boat and a teddy bear, then wrap them up.
final class ToyWorkshopScene: StepsGameScene {
    override var routeSound: RouteSound { .click }   // toyWorkshop: its own sound for its main action
    override var plans: [[MakeStep]] { ToyWorkshopGame.plans }
    override var standIns: [String: String] { ToyWorkshopGame.standIns }
    override var tripsKey: String { "toyWorkshop.rounds" }
    override var backdropArt: String { "toyshop_bg" }
    override var welcomeLine: String { "Welcome to the toy workshop!" }
    override var doneLine: String { "A brand new toy! Ta-da!" }
    override var heroArt: [(art: String, standIn: String)] { [("toyshop_car", "🚗"), ("toyshop_boat", "⛵"), ("toyshop_bear", "🧸")] }
    override func line(for step: MakeStep) -> String { ToyWorkshopGame.lines[step.id] ?? "" }
    override func actionIcon(for step: MakeStep, side: CGFloat) -> SKNode {
        guard let key = ToyWorkshopGame.tools[step.id] else { return super.actionIcon(for: step, side: side) }
        return PlayArt.sprite("toyshop_\(key)", standIn: ToyWorkshopGame.toolStandIns[key] ?? "⭐", side: side)
    }
    /// The toy is a faint outline until it is finished.
    override func buildHero(_ node: SKNode, in rect: CGRect) {
        super.buildHero(node, in: rect)
        node.childNode(withName: "main")?.alpha = game.finished ? 1 : 0.25 + 0.6 * CGFloat(game.step) / CGFloat(max(1, game.plan.count))
    }
}
