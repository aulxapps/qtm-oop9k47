import SpriteKit
import UIKit

/// LEARN · `weatherScientist` · Little Weather Scientist. Table in Logic/WeatherGame.swift; rounds, pacing, layout, hint, progress and
/// VoiceOver come from QuizGameScene. Look at the weather, then choose what we need for it.
final class WeatherScientistScene: QuizGameScene {
    override var routeSound: RouteSound { .whoosh }   // weatherScientist: its own sound for its main action
    override var table: [QuizRound] { WeatherGame.rounds }
    override var perTrip: Int { 4 }
    override var promptShare: CGFloat { 0.5 }
    override var tripsKey: String { "weatherScientist.trips" }
    override var backdropArt: String { "weather_bg" }
    override var welcomeLine: String { "Let's look at the weather!" }
    override var tripLine: String { "You are a weather scientist!" }
    override func question(_ prompt: String) -> String { WeatherGame.questions[prompt] ?? "" }
    override func spoken(_ choice: String) -> String { WeatherGame.names[choice] ?? choice }

    /// A key's picture: this game's own art if it has one, otherwise the picture of the word.
    private func pic(_ key: String, side: CGFloat) -> SKSpriteNode {
        if let standIn = WeatherGame.arts[key] { return PlayArt.sprite("weather_\(key)", standIn: standIn, side: side) }
        return PlayArt.picture(key, standIn: WeatherGame.standIns[key] ?? "❓", side: side)
    }

    override func drawPrompt(_ prompt: String, in node: SKNode, rect: CGRect) {
        let p = pic(prompt, side: min(rect.height * 0.86, rect.width * 0.6, 340)); p.position = CGPoint(x: rect.midX, y: rect.midY); node.addChild(p)
    }

    override func drawChoice(_ choice: String, side: CGFloat) -> SKNode {
        pic(choice, side: side)
    }
}
