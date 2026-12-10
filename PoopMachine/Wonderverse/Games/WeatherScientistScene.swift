import SpriteKit
import UIKit

/// LEARN · `weatherScientist` · Little Weather Scientist. Table in Logic/WeatherGame.swift; rounds, pacing, layout, hint, progress and
/// VoiceOver come from QuizGameScene. Look at the weather, then choose what we need for it.
final class WeatherScientistScene: QuizGameScene {
    override var routeSound: RouteSound { .rain }   // weatherScientist: its own sound for its main action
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

    // MARK: World (phase 1): the right choice makes the weather really happen behind the question (rain falls, snow
    // drifts, the sun glows, the wind blows), and the chosen thing flies onto a shelf beside it, so the trip's gear stays.
    private var collected: [String] = []

    override func buildWorld(_ node: SKNode, in w: WorldSides, steps: Int, of total: Int) {
        if steps == 0 { collected = [] }
        let slots = WorldFX.shelfSlots(in: w.left, count: total), side = WorldFX.shelfSide(in: w.left, count: total)
        guard side >= 24 else { return }
        for (k, p) in slots.enumerated() {
            let mark = SKShapeNode(circleOfRadius: side * 0.42); mark.fillColor = UIColor.white.withAlphaComponent(0.35)
            mark.strokeColor = PlayArt.ink.withAlphaComponent(0.15); mark.lineWidth = 2; mark.position = p; node.addChild(mark)
            if k < collected.count { let it = pic(collected[k], side: side); it.position = p; it.name = "got\(k)"; node.addChild(it) }
        }
    }

    override func advanceWorld(_ node: SKNode, in w: WorldSides, to steps: Int, of total: Int) {
        let s = shown, item = s.choices[s.answer]
        if let fx = WeatherGame.effect[s.prompt].flatMap(WorldFX.Kind.init(rawValue:)) { WorldFX.play(fx, in: node, band: w.band) }
        let k = collected.count; collected.append(item)
        let slots = WorldFX.shelfSlots(in: w.left, count: total), side = WorldFX.shelfSide(in: w.left, count: total)
        guard k < slots.count, side >= 24 else { return }
        let it = pic(item, side: side); it.name = "got\(k)"; node.addChild(it)
        if CalmMotion.enabled { it.position = slots[k]; return }
        it.position = CL.choices.indices.contains(s.answer) ? CL.choices[s.answer] : slots[k]; it.setScale(1.6); it.zPosition = 30   // above the cards while it flies
        it.run(.sequence([.wait(forDuration: 0.35), .group([.move(to: slots[k], duration: 0.6), .scale(to: 1, duration: 0.6)]),
                          .scale(to: 1.12, duration: 0.1), .scale(to: 1, duration: 0.12), .run { it.zPosition = 0 }]))
    }
}
