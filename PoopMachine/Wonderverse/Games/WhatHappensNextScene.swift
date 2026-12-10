import SpriteKit
import UIKit

/// LEARN · `whatHappensNext` · What Happens Next?. Table in Logic/NextGame.swift; rounds, pacing, layout, hint, progress and
/// VoiceOver come from QuizGameScene. Look at the picture and choose what happens next.
final class WhatHappensNextScene: QuizGameScene {
    override var routeSound: RouteSound { .pop }   // whatHappensNext: its own sound for its main action
    override var table: [QuizRound] { NextGame.rounds }
    override var perTrip: Int { 5 }
    override var promptShare: CGFloat { 0.5 }
    override var tripsKey: String { "whatHappensNext.trips" }
    override var backdropArt: String { "next_bg" }
    override var welcomeLine: String { "What happens next?" }
    override var tripLine: String { "You guessed what happens next!" }
    override func question(_ prompt: String) -> String { NextGame.questions[prompt] ?? "" }
    override func spoken(_ choice: String) -> String { NextGame.names[choice] ?? choice }

    /// A key's picture: this game's own art if it has one, otherwise the picture of the word.
    private func pic(_ key: String, side: CGFloat) -> SKSpriteNode {
        if let standIn = NextGame.arts[key] { return PlayArt.sprite("next_\(key)", standIn: standIn, side: side) }
        return PlayArt.picture(key, standIn: NextGame.standIns[key] ?? "❓", side: side)
    }

    override func drawPrompt(_ prompt: String, in node: SKNode, rect: CGRect) {
        let p = pic(prompt, side: min(rect.height * 0.86, rect.width * 0.6, 340)); p.position = CGPoint(x: rect.midX, y: rect.midY); node.addChild(p)
    }

    override func drawChoice(_ choice: String, side: CGFloat) -> SKNode {
        pic(choice, side: side)
    }

    // MARK: World (phase 1): cause and effect, shown. A right answer makes the "next" picture grow out of the question
    // with a sparkle, then the before → after pair joins the story strip beside it; the trip's story stays.
    private var story: [(before: String, after: String)] = []
    private func rows(_ w: WorldSides, _ total: Int) -> (left: [CGPoint], right: [CGPoint], side: CGFloat) {
        let n = NextGame.stripRows(total)
        return (WorldFX.shelfSlots(in: w.left, count: n), WorldFX.shelfSlots(in: w.right, count: n),
                min(WorldFX.shelfSide(in: w.left, count: n), WorldFX.shelfSide(in: w.right, count: n)))
    }
    private func arrow(_ from: CGPoint, _ to: CGPoint) -> SKShapeNode {
        let p = CGMutablePath(); p.move(to: from); p.addLine(to: to)
        let a = SKShapeNode(path: p); a.strokeColor = PlayArt.ink.withAlphaComponent(0.25); a.lineWidth = 3; a.lineCap = .round; return a
    }

    override func buildWorld(_ node: SKNode, in w: WorldSides, steps: Int, of total: Int) {
        if steps == 0 { story = [] }
        let r = rows(w, total); guard r.side >= 24 else { return }
        for (k, pair) in story.enumerated() where k < r.left.count {
            let b = pic(pair.before, side: r.side); b.position = r.left[k]; node.addChild(b)
            let a = pic(pair.after, side: r.side); a.position = r.right[k]; node.addChild(a)
        }
    }

    override func advanceWorld(_ node: SKNode, in w: WorldSides, to steps: Int, of total: Int) {
        let s = shown, after = s.choices[s.answer], k = story.count; story.append((s.prompt, after))
        let r = rows(w, total); guard r.side >= 24, k < r.left.count else { return }
        let b = pic(s.prompt, side: r.side), a = pic(after, side: r.side); node.addChild(b); node.addChild(a)
        if CalmMotion.enabled { b.position = r.left[k]; a.position = r.right[k]; return }
        let centre = CGPoint(x: CL.prompt.midX, y: CL.prompt.midY), big = WorldSides.standardPicture(CL.prompt)
        // the "next" grows out of the question, sparkles, then both settle into the strip
        a.position = centre; a.zPosition = 30; a.setScale(0.2); a.alpha = 0
        b.position = centre; b.zPosition = 29; b.alpha = 0
        a.run(.sequence([.wait(forDuration: 0.3), .group([.fadeIn(withDuration: 0.2), .scale(to: big / r.side * 0.8, duration: 0.45)]),
                         .run { Burst.emit(.sparkles, at: centre, in: self, count: 10) }, .wait(forDuration: 0.5),
                         .group([.move(to: r.right[k], duration: 0.5), .scale(to: 1, duration: 0.5)]), .run { a.zPosition = 0 }]))
        b.run(.sequence([.wait(forDuration: 1.45), .fadeIn(withDuration: 0.01), .group([.move(to: r.left[k], duration: 0.5)])]))
        let line = arrow(CGPoint(x: r.left[k].x + r.side * 0.55, y: r.left[k].y), CGPoint(x: r.right[k].x - r.side * 0.55, y: r.right[k].y))
        line.alpha = 0; node.addChild(line); line.run(.sequence([.wait(forDuration: 2), .fadeIn(withDuration: 0.3)]))
    }
}
