import SpriteKit
import UIKit

/// LEARN · `musicalRainbow` · Musical Rainbow. Table in Logic/RainbowGame.swift; rounds, pacing, layout, hint, progress and
/// VoiceOver come from QuizGameScene. One colour is missing from the rainbow: choose it, and the rainbow plays its tune.
final class MusicalRainbowScene: QuizGameScene {
    override var table: [QuizRound] { RainbowGame.rounds }
    override var perTrip: Int { 5 }
    override var promptShare: CGFloat { 0.5 }
    override var tripsKey: String { "musicalRainbow.trips" }
    override var backdropArt: String { "rainbow_bg" }
    override var welcomeLine: String { "Let's finish the rainbow!" }
    override var tripLine: String { "The rainbow is singing!" }
    override func question(_ prompt: String) -> String { RainbowGame.questions[prompt] ?? "" }
    override func spoken(_ choice: String) -> String { RainbowGame.names[choice] ?? choice }

    /// A key's picture: this game's own art if it has one, otherwise the picture of the word.
    private func pic(_ key: String, side: CGFloat) -> SKSpriteNode {
        if let standIn = RainbowGame.arts[key] { return PlayArt.sprite("rainbow_\(key)", standIn: standIn, side: side) }
        return PlayArt.picture(key, standIn: RainbowGame.standIns[key] ?? "❓", side: side)
    }

    override func drawPrompt(_ prompt: String, in node: SKNode, rect: CGRect) {
        // six arcs, outermost first; the missing one is a pale dashed-looking band until it is found
        let R = min(rect.width * 0.46, rect.height * 0.92), w = R / 7.5, c = CGPoint(x: rect.midX, y: rect.minY + rect.height * 0.04)
        for (i, name) in Self.order.enumerated() {
            let path = CGMutablePath(); path.addArc(center: c, radius: R - (CGFloat(i) + 0.5) * w, startAngle: 0, endAngle: .pi, clockwise: false)
            let arc = SKShapeNode(path: path); arc.lineWidth = w * 0.92; arc.lineCap = .butt; arc.fillColor = .clear
            arc.strokeColor = name == prompt ? UIColor(white: 1, alpha: 0.55) : (Self.colours[name] ?? .white); arc.name = name == prompt ? "gap" : name; node.addChild(arc)
        }
    }

    override func drawChoice(_ choice: String, side: CGFloat) -> SKNode {
        let dot = SKShapeNode(circleOfRadius: side * 0.42); dot.fillColor = Self.colours[choice] ?? .white; dot.strokeColor = .white; dot.lineWidth = 4
        return dot
    }

    static let order = ["red", "orange", "yellow", "green", "blue", "purple"]
    /// The colours themselves (the same values as RainbowGame.drawn).
    static let colours: [String: UIColor] = [
        "red": UIColor(red: 0.95, green: 0.44, blue: 0.48, alpha: 1), "orange": UIColor(red: 1, green: 0.66, blue: 0.36, alpha: 1), "yellow": UIColor(red: 1, green: 0.85, blue: 0.35, alpha: 1),
        "green": UIColor(red: 0.44, green: 0.81, blue: 0.59, alpha: 1), "blue": UIColor(red: 0.43, green: 0.71, blue: 0.95, alpha: 1), "purple": UIColor(red: 0.66, green: 0.55, blue: 0.88, alpha: 1),
    ]
    /// The missing band takes its colour and the whole rainbow plays, one note per colour from the outside in.
    override func celebrate(_ k: Int) {
        (promptNode.childNode(withName: "gap") as? SKShapeNode)?.strokeColor = Self.colours[shown.choices[k]] ?? .white
        let notes = [72, 74, 76, 77, 79, 81]
        var tune: [SKAction] = []
        for (i, n) in notes.enumerated() { tune += [SKAction.wait(forDuration: i == 0 ? 0.25 : 0.16), SKAction.run { Sfx.chime(n) }] }
        promptNode.run(SKAction.sequence(tune))
    }
}
