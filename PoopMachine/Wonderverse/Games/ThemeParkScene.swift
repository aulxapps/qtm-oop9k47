import SpriteKit
import UIKit

/// FUN · `themePark` · Theme Park. Rides in Logic/ThemeParkGame.swift; steps, tray, big button, pacing, progress and
/// VoiceOver come from StepsGameScene. Toys get on the carousel, the train and the slide.
final class ThemeParkScene: StepsGameScene {
    // Phase 2 (ChatGPT flagship review): riders settle into their seats with a 4% squash; the ride ends in a sparkle of stars.
    override var arrivalSquash: CGFloat { 0.04 }
    override var wowEffect: WorldFX.Kind { .stars }
    override var plans: [[MakeStep]] { ThemeParkGame.plans }
    override var standIns: [String: String] { ThemeParkGame.standIns }
    override var tripsKey: String { "themePark.rides" }
    override var backdropArt: String { "themepark_bg" }
    override var welcomeLine: String { "Welcome to the theme park!" }
    override var doneLine: String { "What a ride! Again, again!" }
    override var heroArt: [(art: String, standIn: String)] { [("themepark_carousel", "🎠"), ("themepark_train", "🚂"), ("themepark_slide", "🛝")] }
    override func line(for step: MakeStep) -> String { ThemeParkGame.lines[step.id] ?? "" }
    override func actionIcon(for step: MakeStep, side: CGFloat) -> SKNode { PlayArt.sprite("themepark_go", standIn: "▶️", side: side) }
    /// A press moves the ride: the carousel and train sway, a toot or a whoosh goes with it.
    override func reacted(to step: MakeStep, item: String?) {
        super.reacted(to: step, item: item)
        guard item == nil else { return }
        if step.id == "ride" { Sfx.toot() } else if step.id == "whoosh" { Sfx.whoosh() }
    }
}
