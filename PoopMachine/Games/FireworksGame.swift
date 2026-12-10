import SwiftUI

/// Night sky over a sleepy city. Every touch launches a whistling rocket to exactly where the finger
/// is, and it bursts into a pattern: sphere, ring, heart, smiley face, star or a shower of characters.
/// Dragging fires a continuous stream; several fingers = a finale. Idle sky launches its own.
final class FireworksGame: MiniGame {
    private struct Rocket { var from: CGPoint; var to: CGPoint; var start: Double; var duration: Double; var hue: Double; var pattern: Int; var silent = false }
    private struct Star { var p: CGPoint; var r: CGFloat; var phase: Double }
    private struct Building { var rect: CGRect; var windows: [CGPoint] }

    private var rockets: [Rocket] = []
    private var stars: [Star] = []
    private var buildings: [Building] = []
    private var lastStream: [Int: Double] = [:]
    private var lastAuto = 0.0
    private var flashUntil = -10.0
    private var flashHue = 0.0
    private var burstCount = 0

    override var wantsBuddies: Bool { false }
    override var wantsTapNotes: Bool { false }
    override var wantsTrailNotes: Bool { false }
    override var funnyWords: [String] { ["Ka-boom!", "Ooooh!", "Aaaah!", "Wow!", "Bang!", "Sparkly!", "Pretty!"] }
    override var idleHintPoint: CGPoint { CGPoint(x: width * 0.5, y: height * 0.4) }

    override func layout(first: Bool) {
        stars = (0..<70).map { _ in Star(p: CGPoint(x: rng.cg(0, width), y: rng.cg(0, height * 0.7)), r: rng.cg(0.8, 2.4), phase: rng.range(0, 6.28)) }
        buildings = []
        var x: CGFloat = -10
        while x < width + 10 {
            let w = rng.cg(46, 90)
            let h = rng.cg(height * 0.08, height * 0.2)
            let rect = CGRect(x: x, y: height - h, width: w, height: h)
            var windows: [CGPoint] = []
            var wy = rect.minY + 12
            while wy < rect.maxY - 14 {
                var wx = rect.minX + 10
                while wx < rect.maxX - 12 {
                    if rng.chance(0.45) { windows.append(CGPoint(x: wx, y: wy)) }
                    wx += 16
                }
                wy += 20
            }
            buildings.append(Building(rect: rect, windows: windows))
            x += w + rng.cg(2, 10)
        }
    }

    // Phase 4 (SensoryPolish): bursts at most 3 a second, idle fireworks are silent, whistles never overlap
    private var bursts = SensoryPolish.Gate(perSecond: 3)
    private var streamAt: [Int: CGPoint] = [:]

    private func launch(to p: CGPoint, silent: Bool = false) {
        let target = CGPoint(x: p.x, y: min(p.y, height * 0.72))
        let hue = rng.double()
        if !silent {                                                    // a 14 pt coloured bloom under the finger at once
            particles.add(Particle(kind: .glow, p: p, v: .zero, life: 0.3, size: 14, color: Color(hue: hue, saturation: 0.6, brightness: 1),
                                   rotation: 0, spin: 0, gravity: 0))
        }
        if calm {                                                       // calm: a gentle bloom right there, no rocket
            explode(Rocket(from: target, to: target, start: time, duration: 0, hue: hue, pattern: 0), silent: silent)
            return
        }
        let from = CGPoint(x: target.x + rng.cg(-50, 50), y: height + 10)
        rockets.append(Rocket(from: from, to: target, start: time, duration: rng.range(0.55, 0.8),
                              hue: hue, pattern: rng.int(0..<6), silent: silent))
        if !silent { play(.whistle(rng.int(0..<5)), volume: 0.7, minInterval: 0.3) }
    }

    override func touchBegan(id: Int, at p: CGPoint) {
        launch(to: p)
        lastStream[id] = time
        streamAt[id] = p
    }

    override func touchMoved(id: Int, to p: CGPoint) {
        // dragging: another rocket every 180 ms AND 45 pt of movement
        if time - (lastStream[id] ?? 0) >= SensoryPolish.fireworksDragGap,
           distance(streamAt[id] ?? .zero, p) >= SensoryPolish.fireworksDragDistance {
            launch(to: p)
            lastStream[id] = time
            streamAt[id] = p
        }
    }

    override func touchEnded(id: Int, at p: CGPoint) { lastStream[id] = nil; streamAt[id] = nil }
    override func touchCancelled(id: Int) { lastStream[id] = nil; streamAt[id] = nil }

    private func position(_ r: Rocket, _ u: Double) -> CGPoint {
        let e = CGFloat(Anim.easeOut(u))
        let wobble = CGFloat(sin(u * 18)) * 6 * (1 - e)
        return CGPoint(x: r.from.x + (r.to.x - r.from.x) * e + wobble, y: r.from.y + (r.to.y - r.from.y) * e)
    }

    override func update(_ dt: Double) {
        var done: [Int] = []
        for (i, r) in rockets.enumerated() {
            let u = (time - r.start) / r.duration
            if u >= 1 { done.append(i); continue }
            let p = position(r, u)
            particles.add(Particle(kind: .glow, p: p, v: CGVector(dx: .random(in: -20...20), dy: .random(in: 20...60)),
                                   life: 0.35, size: 3.5, color: Color(hue: 0.1, saturation: 0.6, brightness: 1),
                                   rotation: 0, spin: 0, gravity: 60))
        }
        for i in done.reversed() { explode(rockets.remove(at: i)) }

        if !calm, time - lastTouchTime > 2.5, time - lastAuto > 1.4 {   // idle sky: silent; none at all when calm
            lastAuto = time
            launch(to: CGPoint(x: rng.cg(width * 0.15, width * 0.85), y: rng.cg(height * 0.18, height * 0.45)), silent: true)
        }
    }

    private func spark(_ p: CGPoint, _ v: CGVector, _ color: Color, size: CGFloat = 6.5, life: Double = 0.78) {
        if calm, Int.random(in: 0..<6) != 0 { return }                 // calm: a few slow sparks only
        let v = calm ? CGVector(dx: v.dx * 0.15, dy: v.dy * 0.15) : v
        // sparks fade by ~650 ms and are recycled by 900 ms (ChatGPT), calm blooms by 350 ms
        particles.add(Particle(kind: .glow, p: p, v: v, life: min(0.9, (calm ? 0.35 : life) * Double.random(in: 0.85...1.15)), size: size, color: color,
                               rotation: 0, spin: 0, gravity: 70, drag: 1.15))
    }

    private func explode(_ r: Rocket, silent: Bool = false) {
        let silent = silent || r.silent
        let c = r.to
        let color = Color(hue: r.hue, saturation: 0.85, brightness: 1)
        let color2 = Color(hue: (r.hue + 0.45).truncatingRemainder(dividingBy: 1), saturation: 0.8, brightness: 1)
        let speed: CGFloat = 270
        switch r.pattern {
        case 0: // sphere
            for _ in 0..<60 {
                let a = Double.random(in: 0..<(2 * .pi))
                let s = speed * CGFloat.random(in: 0.3...1)
                spark(c, CGVector(dx: CGFloat(cos(a)) * s, dy: CGFloat(sin(a)) * s), Bool.random() ? color : .white)
            }
        case 1: // double ring
            for k in 0..<40 {
                let a = Double(k) / 40 * 2 * .pi
                spark(c, CGVector(dx: CGFloat(cos(a)) * speed, dy: CGFloat(sin(a)) * speed), color)
                spark(c, CGVector(dx: CGFloat(cos(a)) * speed * 0.55, dy: CGFloat(sin(a)) * speed * 0.55), color2, size: 5)
            }
        case 2: // heart
            for k in 0..<48 {
                let t = Double(k) / 48 * 2 * .pi
                let x = 16 * pow(sin(t), 3)
                let y = -(13 * cos(t) - 5 * cos(2 * t) - 2 * cos(3 * t) - cos(4 * t))
                spark(c, CGVector(dx: CGFloat(x) * 15, dy: CGFloat(y) * 15), Color(hue: 0.95, saturation: 0.7, brightness: 1))
            }
        case 3: // smiley
            for k in 0..<36 {
                let a = Double(k) / 36 * 2 * .pi
                spark(c, CGVector(dx: CGFloat(cos(a)) * speed, dy: CGFloat(sin(a)) * speed), Color(hue: 0.15, saturation: 0.9, brightness: 1))
            }
            for ex in [-0.35, 0.35] {
                for _ in 0..<5 { spark(c, CGVector(dx: CGFloat(ex) * speed + CGFloat.random(in: -8...8), dy: -0.35 * speed + CGFloat.random(in: -8...8)), .white) }
            }
            for k in 0..<12 {
                let a = 0.2 * .pi + Double(k) / 11 * 0.6 * .pi
                spark(c, CGVector(dx: CGFloat(cos(a)) * speed * 0.55, dy: CGFloat(sin(a)) * speed * 0.55), .white)
            }
        case 4: // star
            for k in 0..<50 {
                let a = Double(k) / 50 * 2 * .pi - .pi / 2
                let spike = 0.55 + 0.45 * pow(abs(cos(2.5 * (a + .pi / 2))), 6)
                spark(c, CGVector(dx: CGFloat(cos(a) * spike) * speed, dy: CGFloat(sin(a) * spike) * speed), k % 2 == 0 ? color : color2)
            }
        default: // character shower
            for k in 0..<9 {
                let a = Double(k) / 9 * 2 * .pi
                particles.add(Particle(kind: .emoji(character(k + burstCount)), p: c,
                                       v: CGVector(dx: CGFloat(cos(a)) * 200, dy: CGFloat(sin(a)) * 200 - 60),
                                       life: 1.5, size: 38, color: .white, rotation: 0, spin: .random(in: -3...3), gravity: 160, drag: 1.0))
            }
            for _ in 0..<30 {
                let a = Double.random(in: 0..<(2 * .pi))
                spark(c, CGVector(dx: CGFloat(cos(a)) * speed * 0.8, dy: CGFloat(sin(a)) * speed * 0.8), color)
            }
        }
        burstCount += 1
        if !calm { flashUntil = time + 0.18 }                          // calm: no flash
        flashHue = r.hue
        if !silent, bursts.allow(time) { play(.boom(burstCount), volume: 0.85, minInterval: 0); Haptics.thump() }
        if burstCount % 5 == 0 { shout(funnyWords, at: c) }
    }

    override func drawBackground(_ ctx: GraphicsContext) {
        let rect = CGRect(origin: .zero, size: size)
        ctx.fill(Path(rect), with: .linearGradient(
            Gradient(colors: [Color(hue: 0.73, saturation: 0.42, brightness: 0.66), Color(hue: 0.8, saturation: 0.38, brightness: 0.76), Color(hue: 0.88, saturation: 0.3, brightness: 0.86)]),
            startPoint: .zero, endPoint: CGPoint(x: 0, y: height)))
        if time < flashUntil {
            ctx.fill(Path(rect), with: .color(Color(hue: flashHue, saturation: 0.5, brightness: 1).opacity(0.18 * (flashUntil - time) / 0.18)))
        }
        for s in stars {
            let tw = 0.4 + 0.6 * abs(sin(time * 1.3 + s.phase))
            ctx.fill(Paths.circle(s.p, s.r), with: .color(.white.opacity(tw)))
        }
        ctx.emoji("🌙", at: CGPoint(x: width * 0.82, y: 150), size: 54, opacity: 0.9)
    }

    override func draw(_ ctx: GraphicsContext) {
        for r in rockets {
            let u = (time - r.start) / r.duration
            let p = position(r, u)
            // the head swells to 135 % (60 ms) then squashes to 85 % (40 ms) as it arrives
            let left = (1 - u) * r.duration
            let k: CGFloat = left > 0.1 ? 1 : left > 0.04 ? 1 + 0.35 * CGFloat((0.1 - left) / 0.06) : 1.35 - 0.5 * CGFloat((0.04 - left) / 0.04)
            ctx.fill(Paths.circle(p, 10 * k), with: .color(Color(hue: r.hue, saturation: 0.5, brightness: 1).opacity(0.35)))
            ctx.fill(Paths.circle(p, 4.5 * k), with: .color(.white))
        }
        // City skyline in front of the sparks' fall.
        for b in buildings {
            ctx.fill(Path(roundedRect: b.rect, cornerRadius: 4), with: .color(Color(hue: 0.62 + Double(b.rect.minX.truncatingRemainder(dividingBy: 3)) * 0.04, saturation: 0.25, brightness: 0.95)))
            for w in b.windows {
                let lit = sin(time * 0.7 + Double(w.x * 0.13 + w.y * 0.07)) > -0.6
                ctx.fill(Path(CGRect(x: w.x, y: w.y, width: 7, height: 9)),
                         with: .color(lit ? Color(hue: 0.13, saturation: 0.6, brightness: 1).opacity(0.85) : Color.white.opacity(0.6)))
            }
        }
    }
}
