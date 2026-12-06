import CoreGraphics
import Foundation

/// Portable interaction rules shared by every Playground room (Alphabet Village, Number Island, …).
/// No SpriteKit/UIKit, so they are exercised locally (scripts/check_play_rules.py) and natively (PlayRulesTests).
enum PlayRules {
    /// Gentle idle "breathing" for resting creatures: under 2% height, about one breath every 2 s, each creature on
    /// its own phase so a group never pulses in step. Not used under Reduce Motion / Calm motion.
    static let breathDepth: CGFloat = 0.018
    static let breathPeriod: Double = 2.1
    static func breath(t: Double, seed: Int) -> CGFloat {
        1 + breathDepth * CGFloat(sin(2 * .pi * t / breathPeriod + Double(abs(seed) % 628) / 100))
    }

    /// A touch counts as a tap when the finger barely moved and lifted quickly.
    static let tapMaxMoves: CGFloat = 4
    static let tapMaxDuration: TimeInterval = 0.45
    static func isTap(moves: CGFloat, heldFor: TimeInterval) -> Bool { moves < tapMaxMoves && heldFor < tapMaxDuration }

    /// Mouth position of an eater. `anchor` is in unit coordinates of the art (top-left origin) for the art facing
    /// right; facing left mirrors it.
    static func mouth(position: CGPoint, size: CGSize, anchor: CGPoint?, facing: CGFloat) -> CGPoint {
        let a = anchor ?? CGPoint(x: 0.82, y: 0.42)
        let w = abs(size.width), h = abs(size.height)
        return CGPoint(x: position.x + (facing >= 0 ? 1 : -1) * (a.x - 0.5) * w, y: position.y + (0.5 - a.y) * h)
    }
    static func canFeed(food: CGPoint, mouth: CGPoint, feedDistance: CGFloat) -> Bool {
        hypot(food.x - mouth.x, food.y - mouth.y) < feedDistance
    }
    /// The mouth opens while food is HELD this close (a hint, before the drop).
    static let openMouthFactor: CGFloat = 2.2

    /// Anything flung out of the room (physics tunnelling on a hard fling) is brought back inside, so a toddler
    /// never loses a toy. Returns the corrected position, or nil when the object is fine.
    static func rescue(position p: CGPoint, area: CGRect, halfSize: CGFloat) -> CGPoint? {
        let inner = area.insetBy(dx: min(halfSize, area.width / 2 - 1), dy: min(halfSize, area.height / 2 - 1))
        guard !area.insetBy(dx: -halfSize * 0.5, dy: -halfSize * 0.5).contains(p) else { return nil }
        return CGPoint(x: min(max(p.x, inner.minX), inner.maxX), y: min(max(p.y, inner.minY), inner.maxY))
    }

    /// Rotation a reaction returns to. Re-tapping during a rotating reaction keeps the ORIGINAL rest angle, so
    /// rapid taps never leave an object tilted.
    static func restRotation(activeMotion: AlphabetLoop.Motion, motionActive: Bool, currentRotation: CGFloat, previousRest: CGFloat) -> CGFloat {
        let rotating: Set<AlphabetLoop.Motion> = [.wiggle, .shake, .spin]
        return (motionActive && rotating.contains(activeMotion)) ? previousRest : currentRotation
    }

    /// Feeding is delightful the first time and quiet after: a short spoken line at most every few seconds,
    /// with variety; the chomp sound and hearts always play.
    static let feedSpeechInterval: TimeInterval = 4
    static func feedLine(eater: String, food: String, count: Int, now: TimeInterval, lastSpoken: TimeInterval?) -> String? {
        if let last = lastSpoken, now - last < feedSpeechInterval { return nil }
        let lines = ["Yum! The \(eater) ate the \(food)!", "Munch munch!", "More \(food), please!", "Yummy!"]
        return lines[count % lines.count]
    }
}
