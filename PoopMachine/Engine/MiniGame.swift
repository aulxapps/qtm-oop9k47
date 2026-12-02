import SwiftUI

/// Base class for every mini-game. A game is a plain object that is stepped and drawn every frame
/// by a SwiftUI `Canvas` inside a `TimelineView(.animation)` (60/120 fps), and receives raw
/// multi-touch events (every finger independently) from `GameFeedView`.
class MiniGame {
    let config: GameConfig
    var rng: SeededRandom
    var particles = ParticleSystem()

    private(set) var size: CGSize = .zero
    private(set) var time: Double = 0
    private var lastTimestamp: Double?
    private var bokeh: [Bokeh] = []

    private struct Bokeh { var p: CGPoint; var r: CGFloat; var v: CGVector; var swatch: Int }

    init(config: GameConfig) {
        self.config = config
        self.rng = SeededRandom(seed: config.seed)
    }

    // MARK: Convenience

    var width: CGFloat { size.width }
    var height: CGFloat { size.height }
    var palette: Palette { config.palette }
    var characters: [String] { config.characters }
    func character(_ i: Int) -> String { characters[((i % characters.count) + characters.count) % characters.count] }
    func randomCharacter() -> String { character(rng.int(0..<characters.count)) }

    /// Area that avoids the Dynamic Island / parent button at the top and the home indicator at the bottom.
    var playRect: CGRect {
        CGRect(x: 16, y: 92, width: max(1, width - 32), height: max(1, height - 92 - 44))
    }

    // MARK: Frame loop (called by GameCanvasView)

    final func step(to timestamp: Double, size newSize: CGSize) {
        guard newSize.width > 1, newSize.height > 1 else { return }
        if newSize != size {
            let first = size == .zero
            size = newSize
            if bokeh.isEmpty { makeBokeh() }
            layout(first: first)
        }
        var dt = 1.0 / 60
        if let last = lastTimestamp { dt = min(max(timestamp - last, 0), 1.0 / 20) }
        lastTimestamp = timestamp
        guard dt > 0 else { return }
        time += dt
        updateBokeh(dt)
        update(dt)
        particles.update(dt)
    }

    final func render(in ctx: GraphicsContext) {
        drawBackground(ctx)
        draw(ctx)
        particles.draw(ctx)
    }

    // MARK: Overridables

    func layout(first: Bool) {}
    func update(_ dt: Double) {}
    func draw(_ ctx: GraphicsContext) {}
    func touchBegan(id: Int, at p: CGPoint) {}
    func touchMoved(id: Int, to p: CGPoint) {}
    func touchEnded(id: Int, at p: CGPoint) {}
    func touchCancelled(id: Int) {}
    /// Whether a horizontal swipe starting at `p` may switch cards. Drag-heavy games restrict this.
    func allowsNavigationSwipe(from p: CGPoint) -> Bool { true }

    // MARK: Feedback helpers

    func play(_ sound: Sound, minInterval: Double = 0.03) { SoundEngine.shared.play(sound, minInterval: minInterval) }
    func voice(for emoji: String, salt: Int = 0) -> Sound { ProceduralGameEngine.voice(for: emoji, variant: config.variant + salt) }

    func confetti(at p: CGPoint, count: Int = 24, colors: [Color]? = nil, power: CGFloat = 1) {
        let cols = colors ?? (0..<6).map { palette.color($0) }
        for _ in 0..<count {
            let a = Double.random(in: 0..<(2 * .pi))
            let s = CGFloat.random(in: 160...420) * power
            particles.add(Particle(kind: Bool.random() ? .confetti : .dot, p: p,
                                   v: CGVector(dx: CGFloat(cos(a)) * s, dy: CGFloat(sin(a)) * s - 120 * power),
                                   life: .random(in: 0.7...1.3), size: .random(in: 9...16),
                                   color: cols.randomElement() ?? .white, rotation: .random(in: 0...6),
                                   spin: .random(in: -10...10), gravity: 520))
        }
    }

    func sparkles(at p: CGPoint, count: Int = 10, color: Color = .white, spread: CGFloat = 220) {
        for _ in 0..<count {
            let a = Double.random(in: 0..<(2 * .pi))
            let s = CGFloat.random(in: 40...spread)
            particles.add(Particle(kind: .spark, p: p, v: CGVector(dx: CGFloat(cos(a)) * s, dy: CGFloat(sin(a)) * s),
                                   life: .random(in: 0.4...0.9), size: .random(in: 7...14), color: color,
                                   rotation: .random(in: 0...6), spin: .random(in: -4...4), gravity: 0))
        }
    }

    func ring(at p: CGPoint, color: Color = .white, size: CGFloat = 30) {
        particles.add(Particle(kind: .ring, p: p, v: .zero, life: 0.5, size: size, color: color.opacity(0.8),
                               rotation: 0, spin: 0, gravity: 0))
    }

    func floatEmoji(_ e: String, at p: CGPoint, size: CGFloat, rise: CGFloat = 160) {
        particles.add(Particle(kind: .emoji(e), p: p,
                               v: CGVector(dx: .random(in: -60...60), dy: -rise),
                               life: 1.1, size: size, color: .white, rotation: 0,
                               spin: .random(in: -2...2), gravity: 0))
    }

    /// Something always happens where a little finger lands, even on "empty" space.
    func tapFeedback(at p: CGPoint) {
        ring(at: p, color: palette.foreground)
        sparkles(at: p, count: 5, color: palette.color(rng.int(0..<8)), spread: 120)
        play(.chime(config.scale.midi(rng.int(0..<7)) + 12), minInterval: 0.06)
        Haptics.tap()
    }

    // MARK: Background

    private func makeBokeh() {
        bokeh = (0..<7).map { i in
            Bokeh(p: CGPoint(x: rng.cg(0, width), y: rng.cg(0, height)), r: rng.cg(40, 150),
                  v: CGVector(dx: rng.cg(-12, 12), dy: rng.cg(-10, 10)), swatch: i)
        }
    }

    private func updateBokeh(_ dt: Double) {
        for i in bokeh.indices {
            bokeh[i].p.x += bokeh[i].v.dx * CGFloat(dt)
            bokeh[i].p.y += bokeh[i].v.dy * CGFloat(dt)
            let r = bokeh[i].r
            if bokeh[i].p.x < -r { bokeh[i].p.x = width + r }
            if bokeh[i].p.x > width + r { bokeh[i].p.x = -r }
            if bokeh[i].p.y < -r { bokeh[i].p.y = height + r }
            if bokeh[i].p.y > height + r { bokeh[i].p.y = -r }
        }
    }

    func drawBackground(_ ctx: GraphicsContext) {
        let rect = CGRect(origin: .zero, size: size)
        ctx.fill(Path(rect), with: .linearGradient(Gradient(colors: palette.background),
                                                    startPoint: .zero, endPoint: CGPoint(x: width, y: height)))
        for b in bokeh {
            let c = palette.isDark ? Color.white.opacity(0.06) : palette.color(b.swatch).opacity(0.10)
            ctx.fill(Paths.circle(b.p, b.r), with: .color(c))
        }
    }
}

// MARK: - Particles

struct Particle {
    enum Kind { case confetti, spark, dot, ring, emoji(String) }
    var kind: Kind
    var p: CGPoint
    var v: CGVector
    var life: Double
    let maxLife: Double
    var size: CGFloat
    var color: Color
    var rotation: Double
    var spin: Double
    var gravity: CGFloat
    var drag: Double

    init(kind: Kind, p: CGPoint, v: CGVector, life: Double, size: CGFloat, color: Color,
         rotation: Double, spin: Double, gravity: CGFloat, drag: Double = 0.6) {
        self.kind = kind; self.p = p; self.v = v; self.life = life; self.maxLife = life
        self.size = size; self.color = color; self.rotation = rotation; self.spin = spin
        self.gravity = gravity; self.drag = drag
    }
}

struct ParticleSystem {
    private(set) var items: [Particle] = []
    var limit = 700

    mutating func add(_ p: Particle) {
        items.append(p)
        if items.count > limit { items.removeFirst(items.count - limit) }
    }

    mutating func update(_ dt: Double) {
        guard !items.isEmpty else { return }
        let fdt = CGFloat(dt)
        for i in items.indices {
            items[i].life -= dt
            items[i].v.dy += items[i].gravity * fdt
            let k = CGFloat(exp(-items[i].drag * dt))
            items[i].v.dx *= k
            items[i].v.dy *= k
            items[i].p.x += items[i].v.dx * fdt
            items[i].p.y += items[i].v.dy * fdt
            items[i].rotation += items[i].spin * dt
        }
        items.removeAll { $0.life <= 0 }
    }

    func draw(_ ctx: GraphicsContext) {
        for p in items {
            let f = max(0, p.life / p.maxLife)
            var c = ctx
            c.opacity = min(1, f * 2.2)
            switch p.kind {
            case .confetti:
                c.translateBy(x: p.p.x, y: p.p.y)
                c.rotate(by: .radians(p.rotation))
                c.fill(Path(CGRect(x: -p.size / 2, y: -p.size * 0.3, width: p.size, height: p.size * 0.6)), with: .color(p.color))
            case .spark:
                c.fill(Paths.star(p.p, p.size, points: 4, inner: 0.35, rotation: p.rotation), with: .color(p.color))
            case .dot:
                c.fill(Paths.circle(p.p, p.size * CGFloat(0.4 + 0.6 * f) / 2), with: .color(p.color))
            case .ring:
                let r = p.size * CGFloat(1 + 2.2 * (1 - f))
                c.stroke(Paths.circle(p.p, r), with: .color(p.color), lineWidth: CGFloat(4 * f + 1))
            case .emoji(let e):
                c.emoji(e, at: p.p, size: p.size, rotation: p.rotation)
            }
        }
    }
}

// MARK: - Animation curves

enum Anim {
    /// 0 → 1 with a springy overshoot.
    static func spring(_ t: Double, freq: Double = 12, damping: Double = 6) -> Double {
        t <= 0 ? 0 : 1 - exp(-damping * t) * cos(freq * t)
    }
    /// 0 → bump → 0 (squash / jump impulse).
    static func bounce(_ t: Double, freq: Double = 14, damping: Double = 7) -> Double {
        t <= 0 ? 0 : exp(-damping * t) * sin(freq * t)
    }
    static func easeOut(_ u: Double) -> Double { 1 - pow(1 - min(max(u, 0), 1), 3) }
}

func distance(_ a: CGPoint, _ b: CGPoint) -> CGFloat { hypot(a.x - b.x, a.y - b.y) }

// MARK: - Drawing helpers

enum Paths {
    static func circle(_ c: CGPoint, _ r: CGFloat) -> Path {
        Path(ellipseIn: CGRect(x: c.x - r, y: c.y - r, width: 2 * r, height: 2 * r))
    }

    static func polygon(_ c: CGPoint, _ r: CGFloat, sides: Int, rotation: Double = -.pi / 2) -> Path {
        var p = Path()
        for i in 0..<sides {
            let a = rotation + Double(i) * 2 * .pi / Double(sides)
            let pt = CGPoint(x: c.x + r * CGFloat(cos(a)), y: c.y + r * CGFloat(sin(a)))
            if i == 0 { p.move(to: pt) } else { p.addLine(to: pt) }
        }
        p.closeSubpath()
        return p
    }

    static func star(_ c: CGPoint, _ r: CGFloat, points: Int = 5, inner: CGFloat = 0.45, rotation: Double = -.pi / 2) -> Path {
        var p = Path()
        for i in 0..<(points * 2) {
            let a = rotation + Double(i) * .pi / Double(points)
            let rr = i % 2 == 0 ? r : r * inner
            let pt = CGPoint(x: c.x + rr * CGFloat(cos(a)), y: c.y + rr * CGFloat(sin(a)))
            if i == 0 { p.move(to: pt) } else { p.addLine(to: pt) }
        }
        p.closeSubpath()
        return p
    }

    static func heart(_ c: CGPoint, _ s: CGFloat) -> Path {
        var p = Path()
        p.move(to: CGPoint(x: c.x, y: c.y + 0.9 * s))
        p.addCurve(to: CGPoint(x: c.x - s, y: c.y - 0.25 * s),
                   control1: CGPoint(x: c.x - 0.35 * s, y: c.y + 0.55 * s), control2: CGPoint(x: c.x - s, y: c.y + 0.25 * s))
        p.addCurve(to: CGPoint(x: c.x, y: c.y - 0.45 * s),
                   control1: CGPoint(x: c.x - s, y: c.y - 0.95 * s), control2: CGPoint(x: c.x - 0.05 * s, y: c.y - 0.95 * s))
        p.addCurve(to: CGPoint(x: c.x + s, y: c.y - 0.25 * s),
                   control1: CGPoint(x: c.x + 0.05 * s, y: c.y - 0.95 * s), control2: CGPoint(x: c.x + s, y: c.y - 0.95 * s))
        p.addCurve(to: CGPoint(x: c.x, y: c.y + 0.9 * s),
                   control1: CGPoint(x: c.x + s, y: c.y + 0.25 * s), control2: CGPoint(x: c.x + 0.35 * s, y: c.y + 0.55 * s))
        p.closeSubpath()
        return p
    }

    static func roundedSquare(_ c: CGPoint, _ r: CGFloat) -> Path {
        Path(roundedRect: CGRect(x: c.x - r * 0.85, y: c.y - r * 0.85, width: r * 1.7, height: r * 1.7), cornerRadius: r * 0.35)
    }

    /// Pie slice built from line segments (no arc-direction ambiguity).
    static func wedge(_ c: CGPoint, _ r: CGFloat, from a0: Double, to a1: Double) -> Path {
        var p = Path()
        p.move(to: c)
        let steps = 24
        for i in 0...steps {
            let a = a0 + (a1 - a0) * Double(i) / Double(steps)
            p.addLine(to: CGPoint(x: c.x + r * CGFloat(cos(a)), y: c.y + r * CGFloat(sin(a))))
        }
        p.closeSubpath()
        return p
    }
}

extension GraphicsContext {
    func emoji(_ s: String, at p: CGPoint, size: CGFloat, rotation: Double = 0,
               scaleX: CGFloat = 1, scaleY: CGFloat = 1, opacity: Double = 1) {
        guard size > 1 else { return }
        var c = self
        c.opacity *= opacity
        c.translateBy(x: p.x, y: p.y)
        if rotation != 0 { c.rotate(by: .radians(rotation)) }
        if scaleX != 1 || scaleY != 1 { c.scaleBy(x: scaleX, y: scaleY) }
        c.draw(Text(s).font(.system(size: size)), at: .zero, anchor: .center)
    }

    /// Simple smiling face (eyes, rosy cheeks, smile or open laugh).
    func cuteFace(at c: CGPoint, radius r: CGFloat, laughing: Bool = false, blink: Bool = false) {
        let ink = Color(white: 0.12)
        for side in [-1.0, 1.0] {
            let e = CGPoint(x: c.x + CGFloat(side) * 0.34 * r, y: c.y - 0.12 * r)
            if blink || laughing {
                var arc = Path()
                arc.move(to: CGPoint(x: e.x - 0.12 * r, y: e.y + 0.02 * r))
                arc.addQuadCurve(to: CGPoint(x: e.x + 0.12 * r, y: e.y + 0.02 * r), control: CGPoint(x: e.x, y: e.y - 0.14 * r))
                stroke(arc, with: .color(ink), style: StrokeStyle(lineWidth: 0.07 * r, lineCap: .round))
            } else {
                fill(Paths.circle(e, 0.11 * r), with: .color(ink))
                fill(Paths.circle(CGPoint(x: e.x + 0.04 * r, y: e.y - 0.04 * r), 0.035 * r), with: .color(.white))
            }
            fill(Paths.circle(CGPoint(x: c.x + CGFloat(side) * 0.55 * r, y: c.y + 0.12 * r), 0.11 * r),
                 with: .color(Color.pink.opacity(0.45)))
        }
        var mouth = Path()
        mouth.move(to: CGPoint(x: c.x - 0.3 * r, y: c.y + 0.15 * r))
        mouth.addQuadCurve(to: CGPoint(x: c.x + 0.3 * r, y: c.y + 0.15 * r), control: CGPoint(x: c.x, y: c.y + (laughing ? 0.75 : 0.55) * r))
        if laughing {
            mouth.closeSubpath()
            fill(mouth, with: .color(ink))
        } else {
            stroke(mouth, with: .color(ink), style: StrokeStyle(lineWidth: 0.08 * r, lineCap: .round))
        }
    }
}
