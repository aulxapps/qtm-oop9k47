import SwiftUI

/// Space Zoom: a real 3D warp-speed starfield. The rocket chases your finger; keep a finger down to
/// BOOST (stars stretch into streaks, the screen rumbles). Fly into stars to collect them while the
/// voice counts out loud ("Three stars!"). Bonk the poop asteroids. Ten stars → HYPERSPACE!
final class SpaceZoomGame: MiniGame {
    private struct Dust { var x: CGFloat; var y: CGFloat; var z: CGFloat }
    private struct Thing { var x: CGFloat; var y: CGFloat; var z: CGFloat; var kind: Int; var emoji: String; var spin: Double; var hit: Bool; var vx: CGFloat; var vy: CGFloat }

    private static let numberWords = ["Zero", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten"]
    private var dust: [Dust] = []
    private var things: [Thing] = []
    private var rocket = CGPoint.zero
    private var rocketVX: CGFloat = 0
    private var speed: CGFloat = 1
    private var held = Set<Int>()
    private var nextThing = 0.5
    private var collected = 0
    private var warpUntil = -10.0
    private var effects = SensoryPolish.Gate(perSecond: 4)         // Phase 4: ≤ 4 sound effects a second (the voice comes first)
    private var bonkedAt = -10.0

    override var wantsBuddies: Bool { false }
    override var wantsTrail: Bool { false }
    override var funnyWords: [String] { ["Zoom!", "Whoosh!", "Blast off!", "Faster!"] }
    override var idleHintPoint: CGPoint { CGPoint(x: width * 0.65, y: height * 0.7) }

    private var center: CGPoint { CGPoint(x: width / 2, y: height * 0.42) }
    private var focal: CGFloat { width * 0.55 }
    private var boosting: Bool { !held.isEmpty }

    override func layout(first: Bool) {
        rocket = CGPoint(x: width / 2, y: height * 0.75)
        dust = (0..<170).map { _ in Dust(x: rng.cg(-3, 3), y: rng.cg(-3, 3), z: rng.cg(0.3, 8)) }
    }

    private func project(_ x: CGFloat, _ y: CGFloat, _ z: CGFloat) -> CGPoint {
        CGPoint(x: center.x + x / z * focal, y: center.y + y / z * focal)
    }

    override func touchBegan(id: Int, at p: CGPoint) {
        held.insert(id)
        play(.whoosh, volume: 0.7, minInterval: 0.3)
    }
    override func touchEnded(id: Int, at p: CGPoint) { held.remove(id) }
    override func touchCancelled(id: Int) { held.remove(id) }

    override func update(_ dt: Double) {
        let fdt = CGFloat(dt)
        let warping = time < warpUntil
        let targetSpeed: CGFloat = calm ? 0.7 : warping ? 7 : (boosting ? 3.4 : 1.1)   // calm: one gentle speed
        speed += (targetSpeed - speed) * min(1, 3 * fdt)
        if boosting { shake(0.05) }

        for i in dust.indices where !calm {                          // calm: the starfield stays still
            dust[i].z -= speed * 1.6 * fdt
            if dust[i].z < 0.25 { dust[i] = Dust(x: rng.cg(-3, 3), y: rng.cg(-3, 3), z: 8) }
        }

        if time >= nextThing {
            nextThing = time + Double(0.55 / max(0.6, speed))
            let roll = rng.double()
            let kind = roll < 0.62 ? 0 : (roll < 0.85 ? 1 : 2)
            let emoji = kind == 0 ? "⭐️" : (kind == 1 ? EmojiArt.poo : rng.pick(["🪐", "🌎", "🌙", "👽", "🛸", "asteroid"]))
            things.append(Thing(x: rng.cg(-1.3, 1.3), y: rng.cg(-0.6, 1.6), z: 8, kind: kind, emoji: emoji,
                                spin: rng.range(-2, 2), hit: false, vx: 0, vy: 0))
        }

        // Rocket chases the finger (or loops lazily when idle)
        let target = lastTouchPoint.flatMap { boosting || time - lastTouchTime < 1.5 ? $0 : nil }
            ?? CGPoint(x: width / 2 + CGFloat(sin(time * 0.8)) * width * 0.3, y: height * 0.72 + CGFloat(sin(time * 1.3)) * 40)
        let old = rocket.x
        var step = CGVector(dx: (target.x - rocket.x) * min(1, 7 * fdt), dy: (min(target.y, height - 80) - rocket.y) * min(1, 7 * fdt))
        if calm { let m = hypot(step.dx, step.dy), cap = 150 * fdt; if m > cap { step = CGVector(dx: step.dx / m * cap, dy: step.dy / m * cap) } }   // calm: ≤ 150 pt/s
        rocket.x += step.dx
        rocket.y += step.dy
        rocketVX = (rocket.x - old) / max(fdt, 0.001)

        // Flame
        let flameBase = CGPoint(x: rocket.x, y: rocket.y + 42)
        for _ in 0..<(calm ? 0 : boosting ? 3 : 1) {
            particles.add(Particle(kind: .glow, p: flameBase,
                                   v: CGVector(dx: CGFloat.random(in: -40...40), dy: CGFloat.random(in: 160...320) * (boosting ? 1.8 : 1)),
                                   life: 0.35, size: boosting ? 11 : 8,
                                   color: Color(hue: .random(in: 0.02...0.12), saturation: 0.9, brightness: 1),
                                   rotation: 0, spin: 0, gravity: 0, drag: 2))
        }

        for i in things.indices.reversed() {
            var t = things[i]
            t.z -= speed * 1.6 * fdt
            t.x += t.vx * fdt
            t.y += t.vy * fdt
            t.spin += Double(fdt) * (t.hit ? 12 : 1)
            if !t.hit, t.z < 1.0, t.z > 0.3 {
                let sp = project(t.x, t.y, t.z)
                if distance(sp, rocket) < 85 {
                    t.hit = true
                    if t.kind == 0 {
                        collected += 1
                        if effects.allow(time) {                       // the chime climbs 262–784 Hz as the stars add up
                            play(.chime(SensoryPolish.note(Double(collected) / 10, upTo: 784)), minInterval: 0)
                            play(.sparkle, volume: 0.6)
                        }
                        sparkles(at: sp, count: 16, color: .yellow, spread: 300)
                        let word = Self.numberWords[min(10, collected)]
                        FunnyVoice.shared.teach(collected == 1 ? "One star!" : "\(word) stars!")
                        if collected >= 10 {
                            collected = 0
                            warpUntil = time + (calm ? 0 : 0.9)           // hyperspace in 900 ms, steering never stops
                            play(.tada)
                            shout(["HYPERSPACE!", "Ten stars! Warp speed!"], at: CGPoint(x: width / 2, y: height * 0.3), speak: false)
                        }
                        things.remove(at: i)
                        Haptics.tap()
                        continue
                    } else if t.kind == 1 {
                        t.vx = (sp.x < rocket.x ? -1 : 1) * 2.5
                        t.vy = -1.5
                        bonkedAt = time
                        if effects.allow(time) { play(.boing, minInterval: 0); play(.toot(i), volume: 0.6) }
                        shout(["Bonk!", "Eww, space poop!", "Boing!"], at: sp)
                        shake(0.25)
                        Haptics.thump()
                    }
                }
            }
            if t.z < 0.2 { things.remove(at: i); continue }
            things[i] = t
        }
    }

    override func drawBackground(_ ctx: GraphicsContext) {
        let rect = CGRect(origin: .zero, size: size)
        ctx.fill(Path(rect), with: .radialGradient(Gradient(colors: [Color(hue: 0.78, saturation: 0.38, brightness: 0.78), Color(hue: 0.72, saturation: 0.5, brightness: 0.55)]),
                                                   center: center, startRadius: 0, endRadius: max(width, height)))
        if time < warpUntil, !calm {
            let k = min(1, (warpUntil - time) / 0.3)
            for ring in 0..<8 {
                let r = CGFloat((time * 600 + Double(ring) * 80).truncatingRemainder(dividingBy: 640))
                ctx.stroke(Paths.circle(center, r), with: .color(Color(hue: Double(ring) / 8, saturation: 0.8, brightness: 1).opacity(0.5 * k)), lineWidth: 14)
            }
        }
        // Star streaks: longer the faster we fly
        for d in dust {
            let p = project(d.x, d.y, d.z)
            let tail = project(d.x, d.y, d.z + 0.05 + speed * 0.06)
            let b = Double(min(1, 1.6 / d.z))
            var line = Path()
            line.move(to: tail)
            line.addLine(to: p)
            ctx.stroke(line, with: .color(.white.opacity(b)), style: StrokeStyle(lineWidth: max(1, 2.6 / d.z), lineCap: .round))
        }
    }

    override func draw(_ ctx: GraphicsContext) {
        for t in things.sorted(by: { $0.z > $1.z }) {
            let p = project(t.x, t.y, t.z)
            let size = min(220, (t.kind == 2 ? 120 : 64) / t.z)
            if t.kind == 0 {
                ctx.fill(Paths.circle(p, size * 0.55), with: .color(Color.yellow.opacity(0.25)))
            }
            // ChatGPT's soft plush asteroid: a bouncy obstacle (the emoji stays as the fallback)
            if t.emoji == "asteroid", ctx.art("sensory_asteroid", at: p, size: size, rotation: calm ? 0 : t.spin, shadow: nil) { continue }
            ctx.emoji(t.emoji == "asteroid" ? "🪐" : t.emoji, at: p, size: size, rotation: t.spin)
        }
        // Rocket (the 🚀 emoji points up-right, so turn it to point up, tilted by sideways speed)
        let tilt = Double(max(-0.5, min(0.5, rocketVX / 900)))
        if boosting, let f = lastTouchPoint {                        // an 18 pt glow under the steering finger
            ctx.fill(Paths.circle(f, 18), with: .color(.white.opacity(0.35)))
        }
        // stretches to 115 % while boosting, squashes to 85 % on a bonk and recovers over 220 ms
        let bonk = SensoryPolish.rocketBonk.scale(at: time - bonkedAt)
        let len: CGFloat = calm ? 1 : (boosting ? 1.15 : 1) * (time - bonkedAt < SensoryPolish.rocketBonk.total ? bonk.height : 1)
        ctx.emoji("🚀", at: rocket, size: 92, rotation: -Double.pi / 4 + tilt, scaleX: 1 / sqrt(len), scaleY: len)
        // Star counter
        if collected > 0 {
            ctx.bubbleText("⭐️ \(collected)", at: CGPoint(x: width / 2, y: 120), size: 40, color: .yellow)
        }
    }
}
