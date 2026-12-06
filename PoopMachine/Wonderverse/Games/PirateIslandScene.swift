import SpriteKit
import UIKit

/// FUN · `pirateIsland` · Pirate Discovery Island. Plans in Logic/PirateGame.swift; steps, tray, big button, pacing, progress
/// and VoiceOver come from StepsGameScene. Read the map, sail to the island, dig, and fill the treasure chest.
final class PirateIslandScene: StepsGameScene {
    override var routeSound: RouteSound { .treasure }   // pirateIsland: its own sound for its main action
    override var plans: [[MakeStep]] { PirateGame.plans }
    override var standIns: [String: String] { PirateGame.standIns }
    override var tripsKey: String { "pirateIsland.rounds" }
    override var backdropArt: String { "pirate_bg" }
    override var welcomeLine: String { "Ahoy! Welcome to Discovery Island!" }
    override var doneLine: String { "Treasure! Yo ho ho, well done!" }
    override var heroArt: [(art: String, standIn: String)] { [("pirate_ship", "⛵"), ("pirate_island", "🏝️"), ("pirate_chest", "🧰")] }
    override func line(for step: MakeStep) -> String { PirateGame.lines[step.id] ?? "" }
    override func actionIcon(for step: MakeStep, side: CGFloat) -> SKNode {
        guard let key = PirateGame.tools[step.id] else { return super.actionIcon(for: step, side: side) }
        return PlayArt.sprite("pirate_\(key)", standIn: PirateGame.toolStandIns[key] ?? "⭐", side: side)
    }
}
