import SpriteKit
import UIKit

/// FUN · `constructionParadise` · Construction Paradise. Plans in Logic/ConstructionGame.swift; steps, tray, big
/// button, pacing, progress and VoiceOver come from StepsGameScene. Build a house, a tower, a bridge.
final class ConstructionParadiseScene: StepsGameScene {
    override var routeSound: RouteSound { .build }   // constructionParadise: its own sound for its main action
    override var plans: [[MakeStep]] { ConstructionGame.plans }
    override var standIns: [String: String] { ConstructionGame.standIns }
    override var tripsKey: String { "constructionParadise.builds" }
    override var backdropArt: String { "construction_bg" }
    override var welcomeLine: String { "Welcome to the building site!" }
    override var doneLine: String { "We built it! Well done, builder!" }
    override var heroArt: [(art: String, standIn: String)] { [("construction_house", "🏠"), ("construction_tower", "🗼"), ("construction_bridge", "🌉")] }
    override func line(for step: MakeStep) -> String { ConstructionGame.lines[step.id] ?? "" }
    override func actionIcon(for step: MakeStep, side: CGFloat) -> SKNode {
        let tool = ConstructionGame.tools[step.id] ?? ("construction_crane", "🏗️")
        return PlayArt.sprite(tool.art, standIn: tool.standIn, side: side)
    }
    /// The building is faint until the round is finished, so it visibly "appears" as the work goes on.
    override func buildHero(_ node: SKNode, in rect: CGRect) {
        super.buildHero(node, in: rect)
        node.childNode(withName: "main")?.alpha = game.finished ? 1 : 0.25 + 0.6 * CGFloat(game.step) / CGFloat(max(1, game.plan.count))
    }
}
