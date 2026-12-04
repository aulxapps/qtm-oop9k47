import SpriteKit
import UIKit

/// FUN · `puppetTheatre` · Puppet Theatre. Plans in Logic/PuppetGame.swift; steps, tray, big button, pacing, progress
/// and VoiceOver come from StepsGameScene. Bring the puppets on stage, open the curtain, and make them dance, sing and bow.
final class PuppetTheatreScene: StepsGameScene {
    override var plans: [[MakeStep]] { PuppetGame.plans }
    override var standIns: [String: String] { PuppetGame.standIns }
    override var tripsKey: String { "puppetTheatre.rounds" }
    override var backdropArt: String { "puppet_bg" }
    override var welcomeLine: String { "Welcome to the puppet theatre!" }
    override var doneLine: String { "Bravo! Clap, clap, clap!" }
    override var heroArt: [(art: String, standIn: String)] { [("puppet_stage", "🎭"), ("puppet_woods", "🌲"), ("puppet_night", "🌙")] }
    override func line(for step: MakeStep) -> String { PuppetGame.lines[step.id] ?? "" }
    override func actionIcon(for step: MakeStep, side: CGFloat) -> SKNode {
        guard let key = PuppetGame.tools[step.id] else { return super.actionIcon(for: step, side: side) }
        return PlayArt.sprite("puppet_\(key)", standIn: PuppetGame.toolStandIns[key] ?? "⭐", side: side)
    }
    /// Singing and dancing play a note per press.
    private var note = 0
    override func reacted(to step: MakeStep, item: String?) {
        super.reacted(to: step, item: item)
        if item == nil, step.id == "sing" || step.id == "dance" { Sfx.chime([72, 76, 79, 76][note % 4]); note += 1 }
    }
}
