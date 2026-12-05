import SpriteKit
import UIKit

/// LEARN · `puzzleKingdom` · Puzzle Kingdom. Table in Logic/PuzzleGame.swift; rounds, pacing, layout, hint, progress
/// and VoiceOver come from QuizGameScene. One quarter of a picture is missing: tap the piece that fits.
final class PuzzleKingdomScene: QuizGameScene {
    override var routeSound: RouteSound { .click }   // puzzleKingdom: its own sound for its main action
    private var gap = CGPoint.zero, quarterSize = CGSize.zero
    private static let quarterNames = ["top left", "top right", "bottom left", "bottom right"]

    override var table: [QuizRound] { PuzzleGame.rounds }
    override var tripsKey: String { "puzzleKingdom.trips" }
    override var backdropArt: String { "puzzle_bg" }
    override var promptShare: CGFloat { 0.55 }
    override var welcomeLine: String { "Welcome to Puzzle Kingdom!" }
    override var tripLine: String { "All the puzzles are whole!" }
    override func question(_ prompt: String) -> String { "Which piece is missing from the \(PuzzleGame.parts(prompt).picture)?" }
    override func spoken(_ choice: String) -> String { let p = PuzzleGame.parts(choice); return "\(p.picture), \(Self.quarterNames[p.quarter % 4])" }
    override func praise(_ k: Int) -> String { "It fits! The \(PuzzleGame.parts(shown.choices[k]).picture) is whole!" }

    /// One quarter of a picture as its own sprite (cut from the same texture as the whole).
    private func quarter(_ key: String, whole side: CGFloat) -> SKSpriteNode {
        let p = PuzzleGame.parts(key), tex = PlayObject.texture(word: p.picture, art: PuzzleGame.standIns[p.picture] ?? "🧩")
        let col = CGFloat(p.quarter % 2), row = CGFloat(p.quarter / 2)
        let piece = SKSpriteNode(texture: SKTexture(rect: CGRect(x: col * 0.5, y: (1 - row) * 0.5, width: 0.5, height: 0.5), in: tex))
        let full = PlayArt.fit(tex.size(), in: side); piece.size = CGSize(width: full.width / 2, height: full.height / 2)
        return piece
    }
    private func offset(_ q: Int, _ s: CGSize) -> CGPoint { CGPoint(x: (CGFloat(q % 2) - 0.5) * s.width, y: (0.5 - CGFloat(q / 2)) * s.height) }

    /// The board: three quarters in place, a gold-edged gap where the fourth belongs.
    override func drawPrompt(_ prompt: String, in node: SKNode, rect: CGRect) {
        let p = PuzzleGame.parts(prompt), side = min(rect.height * 0.86, rect.width * 0.8, 380)
        let board = PlayArt.plate(CGSize(width: side * 1.1, height: side * 1.1), corner: 0.1); board.position = CGPoint(x: rect.midX, y: rect.midY); node.addChild(board)
        for q in 0..<4 where q != p.quarter {
            let piece = quarter("\(p.picture) \(q)", whole: side); let o = offset(q, piece.size)
            piece.position = CGPoint(x: rect.midX + o.x, y: rect.midY + o.y); piece.zPosition = 1; node.addChild(piece)
            quarterSize = piece.size
        }
        let o = offset(p.quarter, quarterSize); gap = CGPoint(x: rect.midX + o.x, y: rect.midY + o.y)
        let hole = SKShapeNode(rectOf: CGSize(width: quarterSize.width - 6, height: quarterSize.height - 6), cornerRadius: 10)
        hole.strokeColor = PlayArt.gold; hole.lineWidth = 4; hole.fillColor = UIColor(white: 1, alpha: 0.5); hole.position = gap; hole.zPosition = 1; hole.name = "hole"; node.addChild(hole)
    }

    /// A choice shows its piece at the size it has on the board's scale (a quarter of a picture fitted to the card).
    override func drawChoice(_ choice: String, side: CGFloat) -> SKNode { quarter(choice, whole: side * 1.7) }

    /// The right piece appears in the gap: the picture is whole.
    override func celebrate(_ k: Int) {
        promptNode.childNode(withName: "hole")?.removeFromParent()
        let piece = quarter(shown.choices[k], whole: quarterSize.width > quarterSize.height ? quarterSize.width * 2 : quarterSize.height * 2)
        piece.size = quarterSize; piece.position = gap; piece.zPosition = 2; promptNode.addChild(piece)
        if !CalmMotion.enabled { piece.setScale(0.6); piece.run(.scale(to: 1, duration: 0.2)) }
    }
}
