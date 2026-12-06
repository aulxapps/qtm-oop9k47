import SpriteKit
import UIKit

/// FUN · `snowWonderland` · Snow Wonderland. Plans in Logic/SnowGame.swift; steps, tray, big button, pacing, progress
/// and VoiceOver come from StepsGameScene. Build a snowman, push the sledge and make an igloo cosy.
final class SnowWonderlandScene: StepsGameScene {
    override var routeSound: RouteSound { .whoosh }   // snowWonderland: its own sound for its main action
    override var plans: [[MakeStep]] { SnowGame.plans }
    override var standIns: [String: String] { SnowGame.standIns }
    override var tripsKey: String { "snowWonderland.rounds" }
    override var backdropArt: String { "snow_bg" }
    override var welcomeLine: String { "Welcome to Snow Wonderland!" }
    override var doneLine: String { "Brrr-illiant! What a snowy day!" }
    override var heroArt: [(art: String, standIn: String)] { [("snow_snowman", "⛄"), ("snow_sledge", "🛷"), ("snow_igloo", "🧊")] }
    override func line(for step: MakeStep) -> String { SnowGame.lines[step.id] ?? "" }
    override func actionIcon(for step: MakeStep, side: CGFloat) -> SKNode {
        guard let key = SnowGame.tools[step.id] else { return super.actionIcon(for: step, side: side) }
        return PlayArt.sprite("snow_\(key)", standIn: SnowGame.toolStandIns[key] ?? "⭐", side: side)
    }
}
