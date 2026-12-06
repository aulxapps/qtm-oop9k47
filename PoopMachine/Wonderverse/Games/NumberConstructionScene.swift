import SpriteKit
import UIKit

/// LEARN · `numberConstruction` · Number Construction Site. Table in Logic/NumberConstructionGame.swift; rounds, pacing,
/// layout, hint, progress and VoiceOver come from QuizGameScene. Count the blocks, tap the number.
final class NumberConstructionScene: QuizGameScene {
    override var routeSound: RouteSound { .build }   // numberConstruction: its own sound for its main action
    override var table: [QuizRound] { NumberConstructionGame.rounds }
    override var tripsKey: String { "numberConstruction.trips" }
    override var backdropArt: String { "numcon_bg" }
    override var welcomeLine: String { "Let's count the blocks!" }
    override var tripLine: String { "Great counting!" }
    override func question(_ prompt: String) -> String { "How many blocks?" }
    override func spoken(_ choice: String) -> String { NumberConstructionGame.words[choice] ?? choice }
    override func praise(_ k: Int) -> String { let n = shown.choices[k]; return "Yes! \(spoken(n)) block\(n == "1" ? "" : "s")!" }

    /// The digger and its row of blocks.
    override func drawPrompt(_ prompt: String, in node: SKNode, rect: CGRect) {
        let n = Int(prompt) ?? 1, side = min(rect.height * 0.46, rect.width / 8.2, 110)
        let digger = PlayArt.sprite("numcon_digger", standIn: "🚜", side: side * 1.5)
        digger.position = CGPoint(x: rect.minX + side * 0.95, y: rect.midY); node.addChild(digger)
        let x0 = rect.minX + side * 2.2
        for k in 0..<n {
            let b = PlayArt.sprite("numcon_block", standIn: "🧱", side: side * 0.92)
            b.position = CGPoint(x: x0 + CGFloat(k) * side, y: rect.midY - side * 0.25); node.addChild(b)
        }
    }

    /// A number with its dots (so it can be matched by counting, not only by reading).
    override func drawChoice(_ choice: String, side: CGFloat) -> SKNode {
        let node = SKNode(), n = Int(choice) ?? 1
        let label = SKLabelNode(fontNamed: "AvenirNext-Heavy"); label.text = choice; label.fontSize = side * 0.6; label.fontColor = PlayArt.ink
        label.verticalAlignmentMode = .center; label.position = CGPoint(x: 0, y: side * 0.12); node.addChild(label)
        let r = side * 0.045
        for k in 0..<n {
            let d = SKShapeNode(circleOfRadius: r); d.fillColor = PlayArt.gold; d.strokeColor = .clear
            d.position = CGPoint(x: (CGFloat(k) - CGFloat(n - 1) / 2) * r * 3, y: -side * 0.36); node.addChild(d)
        }
        return node
    }
}
