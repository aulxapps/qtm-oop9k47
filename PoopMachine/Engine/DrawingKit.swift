import SwiftUI

// MARK: - Particles

struct Particle {
    enum Kind { case confetti, spark, dot, ring, glow, emoji(String) }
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
            case .glow:
                let r = p.size * CGFloat(0.5 + 0.5 * f)
                c.fill(Paths.circle(p.p, r * 2.4), with: .color(p.color.opacity(0.22)))
                c.fill(Paths.circle(p.p, r), with: .color(p.color))
                c.fill(Paths.circle(p.p, r * 0.45), with: .color(.white.opacity(0.9)))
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
        if EmojiArt.draw(s, in: c, size: size) { return }          // owner-approved picture for this emoji
        if Cartoon.draw(s, in: c, size: size) { return }
        c.draw(Text(s).font(.system(size: size)), at: .zero, anchor: .center)
    }

    /// An owner-approved picture by bundle name (Art/Objects), fitted into `size`, with optional tint and a soft contact
    /// shadow below it (ClassicArt: the 3D feel). Returns false when the picture is not bundled, so callers keep their
    /// drawn fallback.
    @discardableResult
    @discardableResult
    func art(_ name: String, at p: CGPoint, size: CGFloat, rotation: Double = 0, scaleX: CGFloat = 1, scaleY: CGFloat = 1,
             opacity: Double = 1, tint: Color? = nil, shadow: ClassicArt.Shadow? = nil) -> Bool {
        guard size > 1, let img = ArtImageCache.image(name), img.size.width > 0, img.size.height > 0 else { return false }
        let k = size / max(img.size.width, img.size.height)
        let w = img.size.width * k, h = img.size.height * k
        if let sh = shadow {
            var s = self
            s.opacity *= opacity * sh.opacity
            s.addFilter(.blur(radius: sh.blur))
            s.fill(Path(ellipseIn: CGRect(x: p.x - w * 0.38 * scaleX, y: p.y + h * 0.5 * scaleY - sh.blur * 0.5 + sh.offset,
                                          width: w * 0.76 * scaleX, height: max(6, h * 0.12))), with: .color(.black))
        }
        var c = self
        c.opacity *= opacity
        c.translateBy(x: p.x, y: p.y)
        if rotation != 0 { c.rotate(by: .radians(rotation)) }
        if scaleX != 1 || scaleY != 1 { c.scaleBy(x: scaleX, y: scaleY) }
        if let t = tint { c.addFilter(.colorMultiply(t)) }
        c.draw(Image(uiImage: img), in: CGRect(x: -w / 2, y: -h / 2, width: w, height: h))
        return true
    }

    /// Draws a horizontal picture into `rect` as a three-slice (ChatGPT: "nine-slice" for the piano bars): both rounded,
    /// stitched ends keep their shape and only the middle stretches. `cap` = share of the picture's width per end.
    /// Returns false when the picture is missing, so the caller keeps its drawn fallback.
    @discardableResult
    func artSlices(_ name: String, in rect: CGRect, cap: CGFloat = 0.2, tint: Color? = nil, opacity: Double = 1) -> Bool {
        guard rect.width > 2, rect.height > 2, let img = ArtImageCache.image(name), img.size.width > 0, img.size.height > 0 else { return false }
        let iw = img.size.width, ih = img.size.height, k = rect.height / ih
        let c = iw * cap, capD = min(c * k, rect.width / 2)
        var base = self
        base.opacity *= opacity
        if let t = tint { base.addFilter(.colorMultiply(t)) }
        let pic = Image(uiImage: img)
        var l = base; l.clip(to: Path(CGRect(x: rect.minX, y: rect.minY, width: capD, height: rect.height)))
        l.draw(pic, in: CGRect(x: rect.minX, y: rect.minY, width: iw * k, height: rect.height))
        var r = base; r.clip(to: Path(CGRect(x: rect.maxX - capD, y: rect.minY, width: capD, height: rect.height)))
        r.draw(pic, in: CGRect(x: rect.maxX - iw * k, y: rect.minY, width: iw * k, height: rect.height))
        let midD = rect.width - 2 * capD
        if midD > 0 {
            let sx = midD / max(1, iw - 2 * c)
            var m = base; m.clip(to: Path(CGRect(x: rect.minX + capD, y: rect.minY, width: midD, height: rect.height)))
            m.draw(pic, in: CGRect(x: rect.minX + capD - c * sx, y: rect.minY, width: iw * sx, height: rect.height))
        }
        return true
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

/// Named shapes for the learning games.
enum FunShape: CaseIterable {
    case circle, star, heart, triangle, square, diamond

    var name: String {
        switch self {
        case .circle: return "circle"
        case .star: return "star"
        case .heart: return "heart"
        case .triangle: return "triangle"
        case .square: return "square"
        case .diamond: return "diamond"
        }
    }

    func path(_ c: CGPoint, _ r: CGFloat) -> Path {
        switch self {
        case .circle: return Paths.circle(c, r)
        case .star: return Paths.star(c, r * 1.15, points: 5, inner: 0.55)
        case .heart: return Paths.heart(c, r * 0.95)
        case .triangle: return Paths.polygon(c, r * 1.15, sides: 3)
        case .square: return Paths.roundedSquare(c, r)
        case .diamond: return Paths.polygon(c, r * 1.1, sides: 4)
        }
    }
}

extension GraphicsContext {
    /// Big bubbly cartoon text with a dark outline.
    func bubbleText(_ s: String, at p: CGPoint, size: CGFloat, color: Color, rotation: Double = 0, scale: CGFloat = 1) {
        var c = self
        c.translateBy(x: p.x, y: p.y)
        if rotation != 0 { c.rotate(by: .radians(rotation)) }
        if scale != 1 { c.scaleBy(x: scale, y: scale) }
        let font = Font.system(size: size, weight: .black, design: .rounded)
        let o = max(2, size * 0.05)
        for (dx, dy) in [(-o, 0), (o, 0), (0, -o), (0, o), (-o, -o), (o, o), (-o, o), (o, -o), (0, o * 2)] {
            c.draw(Text(s).font(font).foregroundColor(Color(white: 0.12)), at: CGPoint(x: dx, y: dy))
        }
        c.draw(Text(s).font(font).foregroundColor(.white), at: CGPoint(x: 0, y: -o * 0.6))
        c.draw(Text(s).font(font).foregroundColor(color), at: .zero)
    }
}

/// Decoded pictures for `GraphicsContext.art` — decoded once, not every frame. Missing names are remembered too.
enum ArtImageCache {
    private static var images: [String: UIImage] = [:]
    private static var missing: Set<String> = []
    static func image(_ name: String) -> UIImage? {
        if let i = images[name] { return i }
        if missing.contains(name) { return nil }
        guard let i = ArtLoader.image(name) else { missing.insert(name); return nil }
        images[name] = i
        return i
    }
    static func has(_ name: String) -> Bool { image(name) != nil }
}
