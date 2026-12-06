import SpriteKit
import UIKit

/// FUN · `spaceStation` · Space Station. Plans in Logic/SpaceStationGame.swift; steps, tray, big button, pacing, progress
/// and VoiceOver come from StepsGameScene. Suit up, launch the rocket, dock at the station and hop on the moon.
final class SpaceStationScene: StepsGameScene {
    override var plans: [[MakeStep]] { SpaceStationGame.plans }
    override var standIns: [String: String] { SpaceStationGame.standIns }
    override var tripsKey: String { "spaceStation.rounds" }
    override var backdropArt: String { "station_bg" }
    override var welcomeLine: String { "Welcome to the space station!" }
    override var doneLine: String { "Mission complete, astronaut!" }
    override var heroArt: [(art: String, standIn: String)] { [("station_rocket", "🚀"), ("station_orbit", "🛰️"), ("station_moon", "🌙")] }
    override func line(for step: MakeStep) -> String { SpaceStationGame.lines[step.id] ?? "" }
    override func actionIcon(for step: MakeStep, side: CGFloat) -> SKNode {
        guard let key = SpaceStationGame.tools[step.id] else { return super.actionIcon(for: step, side: side) }
        return PlayArt.sprite("station_\(key)", standIn: SpaceStationGame.toolStandIns[key] ?? "⭐", side: side)
    }
    /// Blast-off whooshes.
    override func reacted(to step: MakeStep, item: String?) {
        super.reacted(to: step, item: item)
        if item == nil, step.id == "launch" { Sfx.fx(.rocket) }
    }
}
