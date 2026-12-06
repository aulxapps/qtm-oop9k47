import SpriteKit
import UIKit

/// FUN · `musicalWaterPark` · Musical Water Park. Plans in Logic/WaterParkGame.swift; steps, tray, big button, pacing, progress
/// and VoiceOver come from StepsGameScene. Every splash plays a note: fountains, a water slide and a pool full of toys.
final class MusicalWaterParkScene: StepsGameScene {
    override var plans: [[MakeStep]] { WaterParkGame.plans }
    override var standIns: [String: String] { WaterParkGame.standIns }
    override var tripsKey: String { "musicalWaterPark.rounds" }
    override var backdropArt: String { "waterpark_bg" }
    override var welcomeLine: String { "Welcome to the musical water park!" }
    override var doneLine: String { "Splish, splash, what a song!" }
    override var heroArt: [(art: String, standIn: String)] { [("waterpark_fountain", "⛲"), ("waterpark_slide", "🛝"), ("waterpark_pool", "🏊")] }
    override func line(for step: MakeStep) -> String { WaterParkGame.lines[step.id] ?? "" }
    override func actionIcon(for step: MakeStep, side: CGFloat) -> SKNode {
        guard let key = WaterParkGame.tools[step.id] else { return super.actionIcon(for: step, side: side) }
        return PlayArt.sprite("waterpark_\(key)", standIn: WaterParkGame.toolStandIns[key] ?? "⭐", side: side)
    }
    /// Every press plays the next note of the water song and throws up droplets.
    private var note = 0
    private static let song = [72, 74, 76, 79, 76, 74, 72, 67]
    override func reacted(to step: MakeStep, item: String?) {
        super.reacted(to: step, item: item)
        guard item == nil else { return }
        Sfx.chime(Self.song[note % Self.song.count]); note += 1
        Burst.emit(.droplets, at: heroCentre, in: self, count: CalmMotion.enabled ? 3 : 10)
    }
}
