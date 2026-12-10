import SwiftUI

/// Tap anywhere to pump up a silly balloon with squeaky sounds. When it's full it either zooms
/// around the screen deflating with a raspberry toot and a trail of 💨, or bursts into confetti.
final class BalloonGame: MiniGame {
    override var reactsOnQuietPlay: Bool { false }   // reacts at its own counted moments (react() below)
    private enum Phase { case inflating, flying(since: Double), popped(since: Double) }

    private var phase: Phase = .inflating
    private var pumps = 0
    private let pumpsNeeded: Int
    private let popEnding: Bool
    private var radius: CGFloat = 0
    private var radiusVel: CGFloat = 0
    private var targetRadius: CGFloat = 0
    private var pos: CGPoint = .zero
    private var vel: CGVector = .zero
    private var heading: Double = -.pi / 2
    private var swatch = 0
    private var face = EmojiArt.poo
    private var lastPuff = 0.0
    private var bornAt = 0.0
    private var pumpAt = -10.0                                    // Phase 4: stretch-and-settle on every pump

    override init(config: GameConfig) {
        pumpsNeeded = 5 + config.variant % 5
        popEnding = config.variant % 3 == 2
        super.init(config: config)
    }

    override var funnyWords: [String] { ["Bigger!", "Puff puff!", "Squeak!", "Uh-oh!"] }
    override var idleHintPoint: CGPoint { anchor }

    private var anchor: CGPoint { CGPoint(x: width / 2, y: height * 0.55) }
    private var minR: CGFloat { min(width, height) * 0.09 }
    private var maxR: CGFloat { min(width * 0.36, height * 0.26) }

    override func layout(first: Bool) {
        newBalloon(sound: false)
        if LaunchOptions.demo {
            pumps = min(3, pumpsNeeded - 1)
            targetRadius = minR + (maxR - minR) * CGFloat(pumps) / CGFloat(pumpsNeeded)
        }
    }

    private func newBalloon(sound: Bool = true) {
        pumps = 0
        swatch = rng.int(0..<8)
        face = randomCharacter()
        targetRadius = minR
        radius = 0
        radiusVel = 0
        pos = anchor
        heading = -.pi / 2
        phase = .inflating
        bornAt = time
        if sound { play(.boing) }
    }

    override func update(_ dt: Double) {
        let fdt = CGFloat(dt)
        radiusVel += ((targetRadius - radius) * 180 - radiusVel * 9) * fdt
        radius = max(0, radius + radiusVel * fdt)

        switch phase {
        case .inflating:
            pos = calm ? anchor : CGPoint(x: anchor.x + CGFloat(sin(time * 1.3)) * 6, y: anchor.y + CGFloat(sin(time * 2.1)) * 5)
        case .flying(let since) where calm:                       // calm: shrinks where it is over 600 ms, no zooming
            targetRadius = max(0, maxR * CGFloat(1 - (time - since) / 0.6))
            if time - since > 0.6 + 0.35 { newBalloon() }
        case .flying(let since):
            let t = time - since
            heading += sin(time * 7) * 4 * dt + (rng.double() - 0.5) * 6 * dt
            let speed = CGFloat((520 + 200 * sin(time * 5)) * config.speed)
            vel = CGVector(dx: CGFloat(cos(heading)) * speed, dy: CGFloat(sin(heading)) * speed)
            pos.x += vel.dx * fdt
            pos.y += vel.dy * fdt
            let m = radius
            if pos.x < m { pos.x = m; heading = .pi - heading }
            if pos.x > width - m { pos.x = width - m; heading = .pi - heading }
            if pos.y < m + 40 { pos.y = m + 40; heading = -heading }
            if pos.y > height - m { pos.y = height - m; heading = -heading }
            targetRadius = max(minR * 0.35, maxR * CGFloat(1 - t / 2.2))
            if time - lastPuff > 0.07 {
                lastPuff = time
                let back = CGPoint(x: pos.x - CGFloat(cos(heading)) * radius * 1.2, y: pos.y - CGFloat(sin(heading)) * radius * 1.2)
                particles.add(Particle(kind: .emoji(EmojiArt.balloonPuff), p: back,
                                       v: CGVector(dx: -CGFloat(cos(heading)) * 120, dy: -CGFloat(sin(heading)) * 120),
                                       life: 0.7, size: 30, color: .white, rotation: heading + .pi, spin: 0, gravity: 0))
            }
            if t > 2.3 { newBalloon() }
        case .popped(let since):
            if time - since > 0.35 { newBalloon() }                // a fresh balloon within 350 ms
        }
    }

    override func touchBegan(id: Int, at p: CGPoint) {
        guard case .inflating = phase else {
            sparkles(at: p, count: 6, color: palette.color(rng.int(0..<8)))
            return
        }
        ring(at: p, color: palette.swatch(swatch).lighter(0.2))
        pumps += 1
        targetRadius = minR + (maxR - minR) * CGFloat(pumps) / CGFloat(pumpsNeeded)
        radiusVel += 260
        pumpAt = time
        play(.squeak(pumps), minInterval: 0.16)                   // squeak rises with the pumps; never closer than 160 ms
        Haptics.tap()
        if pumps >= pumpsNeeded { release() }
    }

    private func release() {
        if popEnding {
            phase = .popped(since: time)
            confetti(at: pos, count: calm ? 4 : 70, colors: [palette.color(swatch), palette.swatch(swatch).lighter(0.3), .white], power: 1.4)
            floatEmoji(face, at: pos, size: maxR, rise: 220)
            play(.pop(4))
            play(.giggle(config.variant))
            RouteAudio.shared.react()                            // the big pop
            Haptics.thump()
            targetRadius = 0
            radius = 0
            radiusVel = 0
        } else {
            phase = .flying(since: time)
            heading = -.pi / 2 + rng.range(-0.6, 0.6)
            play(calm ? .toot(0) : .deflate)
            Haptics.thump()
        }
    }

    override func draw(_ ctx: GraphicsContext) {
        if case .popped = phase { return }
        let r = radius
        guard r > 1 else { return }
        let sw = palette.swatch(swatch)

        var flying = false
        if case .flying = phase { flying = true }

        if !flying {
            var string = Path()
            string.move(to: CGPoint(x: pos.x, y: pos.y + r * 1.3))
            let bottom = CGPoint(x: anchor.x, y: height - 50)
            let sway = CGFloat(sin(time * 2)) * 30
            string.addCurve(to: bottom, control1: CGPoint(x: pos.x + sway, y: pos.y + r * 1.3 + 60),
                            control2: CGPoint(x: bottom.x - sway, y: bottom.y - 60))
            ctx.stroke(string, with: .color(palette.foreground.opacity(0.6)), lineWidth: 2.5)
        }

        var c = ctx
        c.translateBy(x: pos.x, y: pos.y)
        c.rotate(by: .radians(flying ? heading + .pi / 2 : sin(time * 1.4) * 0.06))
        let sq = flying ? CGSize(width: 1, height: 1) : SensoryPolish.balloonSquash.scale(at: time - pumpAt)
        let rx = r * CGFloat(1 + (calm ? 0 : 0.03 * sin(time * 4))) * sq.width
        let ry = r * 1.15 * sq.height
        let body = Path(ellipseIn: CGRect(x: -rx, y: -ry, width: 2 * rx, height: 2 * ry))
        c.fill(body, with: .radialGradient(Gradient(colors: [sw.lighter(0.35), sw.color, sw.darker(0.2)]),
                                           center: CGPoint(x: -rx * 0.35, y: -ry * 0.4), startRadius: 0, endRadius: r * 1.7))
        var knot = Path()
        knot.move(to: CGPoint(x: 0, y: ry - 2))
        knot.addLine(to: CGPoint(x: -r * 0.12, y: ry + r * 0.16))
        knot.addLine(to: CGPoint(x: r * 0.12, y: ry + r * 0.16))
        knot.closeSubpath()
        c.fill(knot, with: .color(sw.darker(0.2)))
        c.fill(Path(ellipseIn: CGRect(x: -rx * 0.6, y: -ry * 0.72, width: rx * 0.32, height: ry * 0.24)), with: .color(.white.opacity(0.55)))
        c.emoji(face, at: CGPoint(x: 0, y: -ry * 0.05), size: r * 0.95)

        // Little pointing hint until the first pump.
        if !flying, pumps == 0, time - bornAt > 1.5 {
            let bob = CGFloat(sin(time * 5)) * 8
            ctx.emoji("👆", at: CGPoint(x: anchor.x + r + 40, y: anchor.y + r + 30 + bob), size: 44, opacity: 0.85)
        }
    }
}
