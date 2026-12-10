import SwiftUI

/// Smiling shapes bounce slowly around. Tap one and it hops in an arc into the basket with a
/// rising note. Fill the basket for a confetti party, then it empties and the game starts again.
final class ShapeCatcherGame: MiniGame {
    override var reactsOnQuietPlay: Bool { false }   // reacts at its own counted moments (react() below)
    private enum ShapeKind: CaseIterable { case circle, star, heart, triangle, square, diamond }

    private struct Flight { var from: CGPoint; var start: Double; var duration: Double; var landX: CGFloat }
    private struct Critter {
        var kind: ShapeKind
        var p: CGPoint
        var v: CGVector
        var r: CGFloat
        var swatch: Int
        var born: Double
        var spin: Double
        var flight: Flight?
    }
    private struct Caught { var kind: ShapeKind; var swatch: Int; var offset: CGPoint; var rot: Double }

    private var critters: [Critter] = []
    private var caught: [Caught] = []
    private var pendingSpawns: [Double] = []
    private var basketHitAt = -10.0
    private var celebratingSince: Double?
    private let goal: Int
    private let onScreen: Int

    override init(config: GameConfig) {
        goal = 6 + config.variant % 3
        onScreen = 4 + config.variant % 3
        super.init(config: config)
    }

    override var funnyWords: [String] { ["Catch it!", "In the basket!", "Yay!", "Got one!"] }

    private var basket: CGRect {
        let w = min(width * 0.58, 330)
        let h = min(120, height * 0.14)
        return CGRect(x: width / 2 - w / 2, y: height - h - 46, width: w, height: h)
    }

    private var arena: CGRect {
        CGRect(x: 12, y: playRect.minY, width: width - 24, height: max(100, basket.minY - 50 - playRect.minY))
    }

    override func layout(first: Bool) {
        critters.removeAll()
        pendingSpawns.removeAll()
        for _ in 0..<onScreen { spawn() }
    }

    private func spawn() {
        let r = rng.cg(40, 54)
        let a = arena.insetBy(dx: r, dy: r)
        let ang = rng.range(0, 2 * .pi)
        let s = rng.cg(35, 70) * CGFloat(config.speed)
        critters.append(Critter(kind: rng.pick(ShapeKind.allCases),
                                p: CGPoint(x: rng.cg(a.minX, a.maxX), y: rng.cg(a.minY, a.maxY)),
                                v: CGVector(dx: CGFloat(cos(ang)) * s, dy: CGFloat(sin(ang)) * s),
                                r: r, swatch: rng.int(0..<8), born: time, spin: 0, flight: nil))
    }

    private func flightPosition(_ f: Flight, _ u: Double) -> CGPoint {
        let to = CGPoint(x: f.landX, y: basket.minY + 6)
        let ctrl = CGPoint(x: (f.from.x + to.x) / 2, y: min(f.from.y, to.y) - 160)
        let uu = CGFloat(u), v = 1 - uu
        return CGPoint(x: v * v * f.from.x + 2 * v * uu * ctrl.x + uu * uu * to.x,
                       y: v * v * f.from.y + 2 * v * uu * ctrl.y + uu * uu * to.y)
    }

    override func update(_ dt: Double) {
        let fdt = CGFloat(dt)
        var landed: [Int] = []
        for i in critters.indices {
            if let f = critters[i].flight {
                critters[i].spin += dt * 9
                if (time - f.start) / f.duration >= 1 { landed.append(i) }
                continue
            }
            var c = critters[i]
            c.p.x += c.v.dx * fdt
            c.p.y += c.v.dy * fdt
            let a = arena
            if c.p.x < a.minX + c.r { c.v.dx = abs(c.v.dx) }
            if c.p.x > a.maxX - c.r { c.v.dx = -abs(c.v.dx) }
            if c.p.y < a.minY + c.r { c.v.dy = abs(c.v.dy) }
            if c.p.y > a.maxY - c.r { c.v.dy = -abs(c.v.dy) }
            c.spin = sin(time * 1.5 + Double(i)) * 0.15
            critters[i] = c
        }
        for i in landed.reversed() {
            let c = critters.remove(at: i)
            let x = (c.flight?.landX ?? basket.midX) - basket.midX
            caught.append(Caught(kind: c.kind, swatch: c.swatch,
                                 offset: CGPoint(x: x, y: rng.cg(-6, 14)), rot: rng.range(-0.5, 0.5)))
            basketHitAt = time
            play(.note(config.scale.midi(caught.count + 2), .xylophone))
            sparkles(at: CGPoint(x: basket.midX + x, y: basket.minY), count: 10, color: palette.swatch(c.swatch).lighter(0.3))
            pendingSpawns.append(time + 0.7)
        }
        if caught.count >= goal, celebratingSince == nil {
            celebratingSince = time
            play(.tada)
            RouteAudio.shared.react()                            // every shape caught
            play(.giggle(config.variant))
            for k in 0..<5 { confetti(at: CGPoint(x: width * CGFloat(k + 1) / 6, y: playRect.minY + 40), count: 18, power: 1.1) }
            Haptics.success()
        }
        if let since = celebratingSince, time - since > 2.2 {
            celebratingSince = nil
            caught.removeAll()
            play(.whoosh)
        }
        let due = pendingSpawns.filter { $0 <= time }
        if !due.isEmpty {
            pendingSpawns.removeAll { $0 <= time }
            for _ in due where critters.count < onScreen { spawn() }
        }
    }

    override func touchBegan(id: Int, at p: CGPoint) {
        guard let i = critters.lastIndex(where: { $0.flight == nil && distance($0.p, p) < $0.r * 1.35 }) else {
            tapFeedback(at: p)
            return
        }
        let landX = basket.midX + rng.cg(-basket.width * 0.3, basket.width * 0.3)
        critters[i].flight = Flight(from: critters[i].p, start: time, duration: 0.65, landX: landX)
        ring(at: critters[i].p, color: palette.color(critters[i].swatch))
        play(.boing, minInterval: 0.08)
        Haptics.tap()
    }

    private func path(_ kind: ShapeKind, _ c: CGPoint, _ r: CGFloat) -> Path {
        switch kind {
        case .circle: return Paths.circle(c, r)
        case .star: return Paths.star(c, r * 1.15, points: 5, inner: 0.55)
        case .heart: return Paths.heart(c, r * 0.95)
        case .triangle: return Paths.polygon(c, r * 1.15, sides: 3)
        case .square: return Paths.roundedSquare(c, r)
        case .diamond: return Paths.polygon(c, r * 1.1, sides: 4)
        }
    }

    private func drawCritter(_ ctx: GraphicsContext, kind: ShapeKind, at p: CGPoint, r: CGFloat, swatch: Int, rotation: Double, laughing: Bool) {
        var c = ctx
        c.translateBy(x: p.x, y: p.y)
        c.rotate(by: .radians(rotation))
        let sw = palette.swatch(swatch)
        let shape = path(kind, .zero, r)
        c.fill(shape, with: .radialGradient(Gradient(colors: [sw.lighter(0.3), sw.color]),
                                            center: CGPoint(x: -r * 0.3, y: -r * 0.4), startRadius: 0, endRadius: r * 1.5))
        c.stroke(shape, with: .color(.white.opacity(0.9)), lineWidth: max(2, r * 0.08))
        let faceY: CGFloat = kind == .triangle ? r * 0.2 : (kind == .heart ? -r * 0.05 : 0)
        let blink = (time + Double(swatch)).truncatingRemainder(dividingBy: 3.7) < 0.12
        c.cuteFace(at: CGPoint(x: 0, y: faceY), radius: r * 0.55, laughing: laughing, blink: blink)
    }

    override func draw(_ ctx: GraphicsContext) {
        let b = basket
        let squash = CGFloat(Anim.bounce(time - basketHitAt, freq: 16, damping: 6)) * 0.12

        // Caught shapes peek out of the basket (drawn behind its front).
        for item in caught {
            let p = CGPoint(x: b.midX + item.offset.x, y: b.minY + item.offset.y)
            drawCritter(ctx, kind: item.kind, at: p, r: 26, swatch: item.swatch, rotation: item.rot, laughing: celebratingSince != nil)
        }

        var bc = ctx
        bc.translateBy(x: b.midX, y: b.maxY)
        bc.scaleBy(x: 1 + squash, y: 1 - squash)
        let local = CGRect(x: -b.width / 2, y: -b.height, width: b.width, height: b.height)
        var body = Path()
        body.move(to: CGPoint(x: local.minX, y: local.minY))
        body.addLine(to: CGPoint(x: local.maxX, y: local.minY))
        body.addLine(to: CGPoint(x: local.maxX - b.width * 0.11, y: local.maxY))
        body.addLine(to: CGPoint(x: local.minX + b.width * 0.11, y: local.maxY))
        body.closeSubpath()
        let wicker = Color(hue: 0.08, saturation: 0.6, brightness: 0.72)
        bc.fill(body, with: .linearGradient(Gradient(colors: [wicker, Color(hue: 0.07, saturation: 0.7, brightness: 0.5)]),
                                            startPoint: CGPoint(x: 0, y: local.minY), endPoint: CGPoint(x: 0, y: local.maxY)))
        for k in 1..<4 {
            let y = local.minY + b.height * CGFloat(k) / 4
            var line = Path()
            line.move(to: CGPoint(x: local.minX + b.width * 0.11 * CGFloat(k) / 4, y: y))
            line.addLine(to: CGPoint(x: local.maxX - b.width * 0.11 * CGFloat(k) / 4, y: y))
            bc.stroke(line, with: .color(.black.opacity(0.18)), lineWidth: 3)
        }
        bc.fill(Path(roundedRect: CGRect(x: local.minX - 8, y: local.minY - 8, width: b.width + 16, height: 18), cornerRadius: 9),
                with: .color(Color(hue: 0.09, saturation: 0.5, brightness: 0.85)))

        // Progress dots under the basket.
        for k in 0..<goal {
            let x = b.midX + (CGFloat(k) - CGFloat(goal - 1) / 2) * 22
            let filled = k < caught.count
            ctx.fill(Paths.circle(CGPoint(x: x, y: b.maxY + 22), filled ? 8 : 6),
                     with: .color(filled ? palette.color(k) : palette.foreground.opacity(0.25)))
        }

        for c in critters {
            var p = c.p
            var r = c.r * CGFloat(max(0, Anim.spring(time - c.born, freq: 12, damping: 6)))
            if let f = c.flight {
                let u = min(1, (time - f.start) / f.duration)
                p = flightPosition(f, u)
                r = c.r * CGFloat(1 - 0.45 * u)
            }
            guard r > 1 else { continue }
            drawCritter(ctx, kind: c.kind, at: p, r: r, swatch: c.swatch, rotation: c.spin, laughing: c.flight != nil)
        }
    }
}
