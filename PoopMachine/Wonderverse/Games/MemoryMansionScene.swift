import SpriteKit
import UIKit

/// LEARN · `memoryMansion` · Memory Mansion. Table in Logic/MemoryGame.swift; rounds, pacing, layout, hint, progress and
/// VoiceOver come from QuizGameScene. A picture shows for a moment, then a door closes over it: what was behind the door?
final class MemoryMansionScene: QuizGameScene {
    override var routeSound: RouteSound { .sparkle }   // memoryMansion: its own sound for its main action
    override var table: [QuizRound] { MemoryGame.rounds }
    override var perTrip: Int { 5 }
    override var promptShare: CGFloat { 0.5 }
    override var tripsKey: String { "memoryMansion.trips" }
    override var backdropArt: String { "memory_bg" }
    override var welcomeLine: String { "Welcome to Memory Mansion!" }
    override var tripLine: String { "What a good memory!" }
    override func question(_ prompt: String) -> String { MemoryGame.questions[prompt] ?? "" }
    override func spoken(_ choice: String) -> String { MemoryGame.names[choice] ?? choice }

    /// A key's picture: this game's own art if it has one, otherwise the picture of the word.
    private func pic(_ key: String, side: CGFloat) -> SKSpriteNode {
        if let standIn = MemoryGame.arts[key] { return PlayArt.sprite("memory_\(key)", standIn: standIn, side: side) }
        return PlayArt.picture(key, standIn: MemoryGame.standIns[key] ?? "❓", side: side)
    }

    override func drawPrompt(_ prompt: String, in node: SKNode, rect: CGRect) {
        // the picture shows first; the door then closes over it and the choices appear (MemoryMansionScene.lookTime)
        let side = min(rect.height * 0.86, rect.width * 0.6, 320)
        let p = pic(prompt, side: side * 0.8); p.position = CGPoint(x: rect.midX, y: rect.midY); node.addChild(p)
        let door = PlayArt.sprite("memory_door", standIn: "🚪", side: side); door.position = p.position; door.zPosition = 2; door.name = "door"; door.alpha = 0; node.addChild(door)
        door.run(.sequence([.wait(forDuration: Self.lookTime - 0.4), .fadeIn(withDuration: CalmMotion.enabled ? 0 : 0.3)]))
    }

    override func drawChoice(_ choice: String, side: CGFloat) -> SKNode {
        pic(choice, side: side)
    }

    /// How long the picture can be looked at before the door closes and the choices appear.
    static let lookTime: TimeInterval = 2.6
    override var choicesDelay: TimeInterval { Self.lookTime }
    /// The door opens again on the right answer.
    override func celebrate(_ k: Int) { promptNode.childNode(withName: "door")?.run(.fadeOut(withDuration: CalmMotion.enabled ? 0 : 0.3)) }
}
