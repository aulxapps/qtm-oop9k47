import SpriteKit
import UIKit

/// FUN · `miniatureAirport` · Miniature Airport. Plans in Logic/AirportGame.swift; steps, tray, big button, pacing, progress
/// and VoiceOver come from StepsGameScene. Load the bags, board the passengers, take off and land.
final class MiniatureAirportScene: StepsGameScene {
    override var plans: [[MakeStep]] { AirportGame.plans }
    override var standIns: [String: String] { AirportGame.standIns }
    override var tripsKey: String { "miniatureAirport.rounds" }
    override var backdropArt: String { "airport_bg" }
    override var welcomeLine: String { "Welcome to the little airport!" }
    override var doneLine: String { "Up, up and away! Safe travels!" }
    override var heroArt: [(art: String, standIn: String)] { [("obj_aeroplane", "✈️"), ("airport_gate", "🚌"), ("airport_runway", "🛬")] }
    override func line(for step: MakeStep) -> String { AirportGame.lines[step.id] ?? "" }
    override func actionIcon(for step: MakeStep, side: CGFloat) -> SKNode {
        guard let key = AirportGame.tools[step.id] else { return super.actionIcon(for: step, side: side) }
        return PlayArt.sprite("airport_\(key)", standIn: AirportGame.toolStandIns[key] ?? "⭐", side: side)
    }
    /// Taking off and landing whoosh.
    override func reacted(to step: MakeStep, item: String?) {
        super.reacted(to: step, item: item)
        if item == nil, step.id == "takeoff" || step.id == "land" { Sfx.whoosh() }
    }
}
