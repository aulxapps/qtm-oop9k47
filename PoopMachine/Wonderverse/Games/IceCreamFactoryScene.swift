import SpriteKit
import UIKit

/// FUN · `iceCreamFactory` · Ice Cream Factory. Plans in Logic/IceCreamGame.swift; steps, tray, big button, pacing, progress
/// and VoiceOver come from StepsGameScene. Churn, scoop, decorate and serve a sundae, a cone and an ice lolly.
final class IceCreamFactoryScene: StepsGameScene {
    override var routeSound: RouteSound { .iceCream }   // iceCreamFactory: its own sound for its main action
    override var plans: [[MakeStep]] { IceCreamGame.plans }
    override var standIns: [String: String] { IceCreamGame.standIns }
    override var tripsKey: String { "iceCreamFactory.rounds" }
    override var backdropArt: String { "icecream_bg" }
    override var welcomeLine: String { "Welcome to the ice cream factory!" }
    override var doneLine: String { "Yummy! Here you are!" }
    override var heroArt: [(art: String, standIn: String)] { [("icecream_sundae", "🍨"), ("icecream_cone", "🍦"), ("icecream_lolly", "🍡")] }
    override func line(for step: MakeStep) -> String { IceCreamGame.lines[step.id] ?? "" }
    override func actionIcon(for step: MakeStep, side: CGFloat) -> SKNode {
        guard let key = IceCreamGame.tools[step.id] else { return super.actionIcon(for: step, side: side) }
        return PlayArt.sprite("icecream_\(key)", standIn: IceCreamGame.toolStandIns[key] ?? "⭐", side: side)
    }
}
