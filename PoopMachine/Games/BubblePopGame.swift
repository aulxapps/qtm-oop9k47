import SwiftUI

/// Tap (or smear a finger across) floating bubbles to pop them with confetti.
/// Variants: bubbles rise, drift & bounce, or gently sink like snow.
final class BubblePopGame: MiniGame {
    override var reactsOnQuietPlay: Bool { false }   // reacts at its own counted moments (react() below)
    // RouteAudio: counts real gameplay moments so a rare spoken reaction follows play, never every tap
    private var popsSinceLine = 0
    private struct Bubble {
        var p: CGPoint
        var v: CGVector
        var r: CGFloat
        var swatch: Int
        var emoji: String?
        var phase: Double
        var born: Double
        var poppedAt: Double?
    }

    private var bubbles: [Bubble] = []
    // Phase 4 (SensoryPolish): smears are swept so nothing is skipped; pops and haptics are rate-limited
    private var lastPoint: [Int: CGPoint] = [:]
    private var popSounds = SensoryPolish.Gate(perSecond: 6)
    private var popHaptics = SensoryPolish.Gate(perSecond: 7, minGap: 0.15)
    private let motion: Int
    private let targetCount: Int

    override init(config: GameConfig) {
        motion = config.variant % 3
        targetCount = 6 + config.variant % 4
        super.init(config: config)
    }

    override var funnyWords: [String] { ["Pop!", "Pop pop pop!", "Bubbles!", "Boop!", "Got it!"] }

    override func layout(first: Bool) {
        bubbles.removeAll()
        for _ in 0..<targetCount { spawn(initial: true) }
    }

    private func spawn(initial: Bool) {
        let r = rng.cg(46, 84)
        let x = rng.cg(r + 10, width - r - 10)
        let sp = CGFloat(config.speed)
        var p: CGPoint
        var v: CGVector
        switch motion {
        case 0:
            p = CGPoint(x: x, y: initial ? rng.cg(height * 0.3, height + r) : height + r + rng.cg(0, 120))
            v = CGVector(dx: 0, dy: -rng.cg(45, 85) * sp)
        case 1:
            p = CGPoint(x: x, y: rng.cg(playRect.minY + r, playRect.maxY - r))
            let a = rng.range(0, 2 * .pi)
            let s = rng.cg(40, 80) * sp
            v = CGVector(dx: CGFloat(cos(a)) * s, dy: CGFloat(sin(a)) * s)
        default:
            p = CGPoint(x: x, y: initial ? rng.cg(playRect.minY, height * 0.7) : -r - rng.cg(0, 120))
            v = CGVector(dx: 0, dy: rng.cg(35, 65) * sp)
        }
        if !initial, let t = lastTouchPoint, hypot(p.x - t.x, p.y - t.y) < r + 90 { p.x = t.x < width / 2 ? min(width - r - 10, t.x + r + 120) : max(r + 10, t.x - r - 120) }   // never under the finger
        if calm { v = CGVector(dx: v.dx * 0.35, dy: v.dy * 0.35) }                     // calm: slow, no sway
        let emoji: String? = rng.chance(0.55) ? randomCharacter() : nil
        bubbles.append(Bubble(p: p, v: v, r: r, swatch: rng.int(0..<8), emoji: emoji,
                              phase: rng.range(0, 6.28), born: time, poppedAt: nil))
    }

    override func update(_ dt: Double) {
        let fdt = CGFloat(dt)
        for i in bubbles.indices where bubbles[i].poppedAt == nil {
            var b = bubbles[i]
            b.p.x += b.v.dx * fdt + (calm ? 0 : CGFloat(sin(time * 1.6 + b.phase) * 18 * dt))
            b.p.y += b.v.dy * fdt
            if motion == 1 {
                if b.p.x < b.r { b.v.dx = abs(b.v.dx) }
                if b.p.x > width - b.r { b.v.dx = -abs(b.v.dx) }
                if b.p.y < playRect.minY + b.r { b.v.dy = abs(b.v.dy) }
                if b.p.y > height - b.r - 20 { b.v.dy = -abs(b.v.dy) }
            }
            bubbles[i] = b
        }
        bubbles.removeAll { b in
            if let t = b.poppedAt { return time - t > (calm ? SensoryPolish.bubbleCalmFade : SensoryPolish.bubbleBurst) }
            if motion == 0 { return b.p.y < -b.r - 10 }
            if motion == 2 { return b.p.y > height + b.r + 10 }
            return false
        }
        while bubbles.filter({ $0.poppedAt == nil }).count < targetCount { spawn(initial: false) }
    }

    override func touchBegan(id: Int, at p: CGPoint) {
        lastPoint[id] = p
        if !popBubble(at: p) { tapFeedback(at: p) }
    }

    override func touchMoved(id: Int, to p: CGPoint) {
        let from = lastPoint[id] ?? p
        lastPoint[id] = p
        for q in SensoryPolish.sweep(from: from, to: p, step: 20) { popBubble(at: q) }   // a fast smear never skips a bubble
    }
    override func touchEnded(id: Int, at p: CGPoint) { lastPoint[id] = nil }
    override func touchCancelled(id: Int) { lastPoint[id] = nil }

    @discardableResult
    private func popBubble(at p: CGPoint) -> Bool {
        guard let i = bubbles.lastIndex(where: { $0.poppedAt == nil && distance($0.p, p) < $0.r * 1.2 }) else { return false }
        bubbles[i].poppedAt = time
        let b = bubbles[i]
        if !calm { confetti(at: b.p, count: 7, colors: [palette.color(b.swatch), palette.color(b.swatch + 2), .white]) }   // 6–8 bits
        // pitch follows size: big bubbles pop low, small ones high (pop variants 0 = lowest … 4 = highest)
        if popSounds.allow(time) { play(.pop(min(4, max(0, Int((1 - (b.r - 46) / 38) * 4.99)))), minInterval: 0) }
        popsSinceLine += 1
        if popsSinceLine >= 20 { popsSinceLine = 0; RouteAudio.shared.react() }   // now and then a cheer for lots of pops
        if let e = b.emoji {
            floatEmoji(e, at: b.p, size: b.r * 1.1)
            play(voice(for: e, salt: rng.int(0..<4)))
        }
        if popHaptics.allow(time) { Haptics.tap() }
        return true
    }

    override func draw(_ ctx: GraphicsContext) {
        for b in bubbles {
            var scale = max(0, Anim.spring(time - b.born, freq: 10, damping: 5))
            var alpha = 1.0
            var squash = CGSize(width: 1, height: 1)
            if let t = b.poppedAt {
                let sq = SensoryPolish.bubblePopSquash
                if calm { scale = 1; alpha = max(0, 1 - (time - t) / SensoryPolish.bubbleCalmFade) }   // calm: a soft fade
                else if time - t < sq.down { squash = sq.scale(at: time - t) }                        // squash first …
                else { let u = (time - t - sq.down) / (SensoryPolish.bubbleBurst - sq.down); scale = 1 + 0.4 * u; alpha = max(0, 1 - u) }   // … then burst
            }
            let r = b.r * CGFloat(scale)
            guard r > 1 else { continue }
            let sw = palette.swatch(b.swatch)
            var c = ctx
            c.opacity = alpha
            let wob = calm ? 1 : CGFloat(1 + 0.04 * sin(time * 3 + b.phase))
            let rect = CGRect(x: b.p.x - r * wob * squash.width, y: b.p.y - r / wob * squash.height, width: 2 * r * wob * squash.width, height: 2 * r / wob * squash.height)
            let path = Path(ellipseIn: rect)
            c.fill(path, with: .radialGradient(Gradient(colors: [sw.color.opacity(0.12), sw.color.opacity(0.6)]),
                                                center: b.p, startRadius: 0, endRadius: r))
            c.stroke(path, with: .color(.white.opacity(0.8)), lineWidth: 3)
            c.fill(Path(ellipseIn: CGRect(x: b.p.x - r * 0.58, y: b.p.y - r * 0.62, width: r * 0.4, height: r * 0.24)),
                   with: .color(.white.opacity(0.7)))
            if let e = b.emoji, b.poppedAt == nil {
                c.emoji(e, at: b.p, size: r * 0.95, rotation: sin(time * 2 + b.phase) * 0.2)
            }
        }
    }
}
