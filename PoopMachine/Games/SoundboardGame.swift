import SwiftUI

/// "Bouncy Band": big character balls that bounce, roll and crash around the screen. Tap one and it
/// squashes, leaps, and makes its sound (moo, quack, toot, honk...). When they bump each other they
/// sing a note. Fling them with a drag. Every finger works independently.
final class SoundboardGame: MiniGame {
    override var reactsOnQuietPlay: Bool { false }   // reacts at its own counted moments (react() below)
    // RouteAudio: counts real gameplay moments so a rare spoken reaction follows play, never every tap
    private var padsSinceLine = 0
    private var lastPadAt = -100.0
    private struct Pad {
        var center: CGPoint
        var v: CGVector
        var radius: CGFloat
        var emoji: String
        var sound: Sound
        var swatch: Int
        var pressedAt: Double = -10
        var heldBy: Int?
        var held: (p: CGPoint, t: Double) = (.zero, 0)
        var spin: Double = 0
        var lastSound: Double = -10
    }
    private var voices = SensoryPolish.Gate(perSecond: 6)          // Phase 4: a few voices at once, never a din

    private var pads: [Pad] = []
    private let count: Int
    private let gravity: CGFloat

    override init(config: GameConfig) {
        count = [5, 6, 4, 7][config.variant % 4]
        gravity = config.variant % 2 == 0 ? 0 : 900
        super.init(config: config)
    }

    override var wantsTapNotes: Bool { false }
    override var funnyWords: [String] { ["Moo!", "Again!", "Silly!", "Hee hee!", "Beep beep!", "Bouncy!"] }
    override var idleHintPoint: CGPoint { pads.first?.center ?? CGPoint(x: width / 2, y: height / 2) }

    override func layout(first: Bool) {
        let r = min(width, height) * 0.13
        pads = (0..<count).map { i in
            let emoji = character(i)
            let a = rng.range(0, 2 * .pi)
            return Pad(center: CGPoint(x: rng.cg(r + 10, width - r - 10), y: rng.cg(playRect.minY + r, playRect.maxY - r)),
                       v: CGVector(dx: CGFloat(cos(a)) * 160, dy: CGFloat(sin(a)) * 160),
                       radius: r * rng.cg(0.85, 1.15), emoji: emoji, sound: voice(for: emoji, salt: i), swatch: i)
        }
    }

    override func touchBegan(id: Int, at p: CGPoint) {
        guard let i = pads.lastIndex(where: { distance($0.center, p) < $0.radius * 1.2 && $0.heldBy == nil }) else {
            // Tap empty space: everyone jumps toward you a little.
            for k in pads.indices {
                let dx = p.x - pads[k].center.x, dy = p.y - pads[k].center.y
                let d = max(1, hypot(dx, dy))
                pads[k].v.dx += dx / d * 260
                pads[k].v.dy += dy / d * 260 - (gravity > 0 ? 300 : 0)
            }
            tapFeedback(at: p)
            return
        }
        pads[i].pressedAt = time
        pads[i].heldBy = id
        pads[i].held = (p, time)
        let pad = pads[i]
        if time - pads[i].lastSound >= 0.25, voices.allow(time) { pads[i].lastSound = time; play(pad.sound, minInterval: 0) }   // ≥ 250 ms per character
        padsSinceLine += 1; lastPadAt = time
        ring(at: pad.center, color: palette.swatch(pad.swatch).lighter(0.3), size: pad.radius)
        if !calm { sparkles(at: pad.center, count: 10, color: .white, spread: 260) }
        Haptics.tap()
    }

    override func touchMoved(id: Int, to p: CGPoint) {
        guard let i = pads.firstIndex(where: { $0.heldBy == id }) else { return }
        let dt = max(time - pads[i].held.t, 1.0 / 120)
        pads[i].v = CGVector(dx: (p.x - pads[i].held.p.x) / CGFloat(dt), dy: (p.y - pads[i].held.p.y) / CGFloat(dt))
        pads[i].center = p
        pads[i].held = (p, time)
    }

    override func touchEnded(id: Int, at p: CGPoint) { release(id) }
    override func touchCancelled(id: Int) { release(id) }

    private func release(_ id: Int) {
        guard let i = pads.firstIndex(where: { $0.heldBy == id }) else { return }
        pads[i].heldBy = nil
        if calm { pads[i].v = .zero; return }                        // calm: it stays where it was put
        if hypot(pads[i].v.dx, pads[i].v.dy) < 60 {
            // A plain tap = a big happy jump.
            pads[i].v = CGVector(dx: rng.cg(-260, 260), dy: -rng.cg(500, 750))
        }
        pads[i].v.dx = max(-1500, min(1500, pads[i].v.dx))
        pads[i].v.dy = max(-1500, min(1500, pads[i].v.dy))
    }

    override func update(_ dt: Double) {
        if padsSinceLine >= 20, time - lastPadAt > 3 { padsSinceLine = 0; RouteAudio.shared.react() }   // after a silly song, once it's quiet
        let fdt = CGFloat(dt)
        let top = playRect.minY, bottom = height - 40
        for i in pads.indices where pads[i].heldBy == nil {
            var p = pads[i]
            if calm { p.v = CGVector(dx: p.v.dx * 0.85, dy: p.v.dy * 0.85) }   // calm: no automatic bouncing or drifting
            p.v.dy += (calm ? 0 : gravity) * fdt
            p.v.dx *= 0.995
            p.v.dy *= 0.995
            // Keep a gentle minimum drift so the band never stops dancing.
            let speed = hypot(p.v.dx, p.v.dy)
            if gravity == 0, speed < 90, !calm { p.v.dx *= 1.02; p.v.dy *= 1.02; if speed < 5 { p.v = CGVector(dx: 60, dy: 40) } }
            p.center.x += p.v.dx * fdt
            p.center.y += p.v.dy * fdt
            p.spin += Double(p.v.dx) / Double(p.radius) * dt
            var hit = false
            if p.center.x < p.radius { p.center.x = p.radius; p.v.dx = abs(p.v.dx) * 0.85; hit = true }
            if p.center.x > width - p.radius { p.center.x = width - p.radius; p.v.dx = -abs(p.v.dx) * 0.85; hit = true }
            if p.center.y < top + p.radius { p.center.y = top + p.radius; p.v.dy = abs(p.v.dy) * 0.85; hit = true }
            if p.center.y > bottom - p.radius {
                p.center.y = bottom - p.radius
                if p.v.dy > 200 { hit = true }
                p.v.dy = -abs(p.v.dy) * (gravity > 0 ? 0.7 : 0.85)
            }
            if hit, speed > 260 {
                p.pressedAt = time - 0.05
                play(.boing, volume: Float(min(0.6, speed / 2000)), minInterval: 0.1)
            }
            pads[i] = p
        }
        // Bumping into each other plays a note.
        for i in pads.indices {
            for j in pads.indices where j > i {
                let dx = pads[j].center.x - pads[i].center.x, dy = pads[j].center.y - pads[i].center.y
                let d = max(0.001, hypot(dx, dy))
                let overlap = pads[i].radius + pads[j].radius - d
                guard overlap > 0 else { continue }
                let nx = dx / d, ny = dy / d
                if pads[i].heldBy == nil { pads[i].center.x -= nx * overlap * 0.5; pads[i].center.y -= ny * overlap * 0.5 }
                if pads[j].heldBy == nil { pads[j].center.x += nx * overlap * 0.5; pads[j].center.y += ny * overlap * 0.5 }
                let rel = (pads[j].v.dx - pads[i].v.dx) * nx + (pads[j].v.dy - pads[i].v.dy) * ny
                if rel < 0 {
                    pads[i].v.dx += nx * rel; pads[i].v.dy += ny * rel
                    pads[j].v.dx -= nx * rel; pads[j].v.dy -= ny * rel
                    if -rel > 150 {
                        play(.note(config.scale.midi((i + j) % 8), .xylophone), volume: Float(min(0.6, -rel / 1200)), minInterval: 0.06)
                        let mid = CGPoint(x: (pads[i].center.x + pads[j].center.x) / 2, y: (pads[i].center.y + pads[j].center.y) / 2)
                        sparkles(at: mid, count: 4, color: .white, spread: 120)
                    }
                }
            }
        }
    }

    override func draw(_ ctx: GraphicsContext) {
        for pad in pads {
            let t = time - pad.pressedAt
            // ChatGPT: 78 % × 118 % in 65 ms, rebound to 108 %, settled by 280 ms (calm: a 5 % pulse for 150 ms)
            let sq = calm ? CGSize(width: t < 0.15 ? 1.05 : 1, height: t < 0.15 ? 1.05 : 1) : SensoryPolish.soundboardSquash.scale(at: t)
            let r = pad.radius
            let sw = palette.swatch(pad.swatch)
            let center = pad.center
            let stretch = min(0.25, hypot(pad.v.dx, pad.v.dy) / 4000)
            let angle = atan2(Double(pad.v.dy), Double(pad.v.dx))

            ctx.fill(Path(ellipseIn: CGRect(x: center.x - r * 0.7, y: center.y + r * 0.92, width: r * 1.4, height: r * 0.24)),
                     with: .color(.black.opacity(0.12)))

            var c = ctx
            c.translateBy(x: center.x, y: center.y)
            c.rotate(by: .radians(angle))
            c.scaleBy(x: (1 + stretch) * sq.width, y: (1 - stretch) * sq.height)
            c.rotate(by: .radians(-angle))
            let disc = Paths.circle(.zero, r)
            c.fill(disc, with: .radialGradient(Gradient(colors: [sw.lighter(0.3), sw.color, sw.darker(0.1)]),
                                               center: CGPoint(x: -r * 0.3, y: -r * 0.3), startRadius: 0, endRadius: r * 1.4))
            c.stroke(disc, with: .color(.white.opacity(0.9)), lineWidth: 5)
            if pad.heldBy != nil { c.stroke(Paths.circle(.zero, r + 6), with: .color(sw.lighter(0.4)), lineWidth: 4) }   // 4 pt halo while touched
            c.fill(Path(ellipseIn: CGRect(x: -r * 0.55, y: -r * 0.7, width: r * 0.45, height: r * 0.25)), with: .color(.white.opacity(0.45)))
            let shake = t < 1.5 && !calm ? sin(time * 20) * 0.25 * exp(-t * 3) : 0
            c.emoji(pad.emoji, at: .zero, size: r * 1.1, rotation: shake + sin(pad.spin) * 0.25)
        }
    }
}
