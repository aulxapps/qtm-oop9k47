import SwiftUI
import QuartzCore

/// Hand-drawn, animated cartoon characters that replace emoji everywhere in the app.
/// `GraphicsContext.emoji(...)` asks `Cartoon.draw` first, so every game gets them automatically.
/// Each character is drawn in a 100×100 box centred on the origin, in one consistent style:
/// soft colours, a rounded plum outline, glossy eyes that blink, rosy cheeks, and its own
/// idle animation (ear wiggles, tail wags, flapping wings, waving tentacles, a breathing bob).
enum Cartoon {
    static func draw(_ name: String, in ctx: GraphicsContext, size: CGFloat) -> Bool {
        guard let fn = table[name] else { return false }
        let t = CACurrentMediaTime()
        let ph = phase(name)
        var c = ctx
        let k = size * 1.05 / 100
        c.scaleBy(x: k, y: k)
        let breathe = sin(t * 2.4 + ph)
        c.translateBy(x: 0, y: CGFloat(breathe * 1.6))
        c.scaleBy(x: CGFloat(1 + breathe * 0.02), y: CGFloat(1 - breathe * 0.02))
        fn(Pen(c: c, t: t, phase: ph))
        return true
    }

    static func has(_ name: String) -> Bool { table[name] != nil }
    static var all: [String] { table.keys.sorted() }

    private static func phase(_ s: String) -> Double {
        var h: UInt32 = 2166136261
        for u in s.unicodeScalars { h = (h ^ u.value) &* 16777619 }
        return Double(h % 1000) / 1000 * 6.28
    }

    private static let table: [String: (Pen) -> Void] = [
        "🐮": cow, "🐷": pig, "🐑": sheep, "🐔": chicken, "🐥": chick, "🐦": bird, "🐴": horse, "🦆": duck,
        "🐸": frog, "🐶": dog, "🐱": cat, "🐰": bunny, "🐹": hamster, "🦁": lion, "🐯": tiger, "🐵": monkey,
        "🐘": elephant, "🦒": giraffe, "🦓": zebra, "🦊": fox, "🐳": whale, "🐬": dolphin, "🐟": fish,
        "🐠": clownfish, "🐙": octopus, "🦀": crab, "🐢": turtle, "🦜": parrot, "🐝": bee, "🐞": ladybug,
        "🦋": butterfly, "🐌": snail, "🐛": caterpillar,
        "🍎": apple, "🍌": banana, "🍓": strawberry, "🍒": cherries, "🍉": watermelon, "🍊": orange,
        "🍍": pineapple, "🍇": grapes, "🥝": kiwi, "🍐": pear, "💩": poop, "\u{1F4A9}\u{200D}": poop,
    ]
}

private func hx(_ v: UInt32) -> Color {
    Color(red: Double((v >> 16) & 0xFF) / 255, green: Double((v >> 8) & 0xFF) / 255, blue: Double(v & 0xFF) / 255)
}

private func pt(_ x: Double, _ y: Double) -> CGPoint { CGPoint(x: x, y: y) }

/// Small drawing vocabulary shared by all characters.
struct Pen {
    let c: GraphicsContext
    let t: Double
    let phase: Double

    static let ink = Color(red: 0.24, green: 0.17, blue: 0.29)
    static let blush = Color(red: 1, green: 0.55, blue: 0.62).opacity(0.55)
    static let mouthIn = Color(red: 0.6, green: 0.2, blue: 0.28)

    var blink: Bool { (t + phase).truncatingRemainder(dividingBy: 3.7) < 0.14 }
    func wave(_ speed: Double, _ amp: Double, _ offset: Double = 0) -> Double { sin(t * speed + phase + offset) * amp }

    func oval(_ x: Double, _ y: Double, _ rx: Double, _ ry: Double, _ fill: Color, rot: Double = 0, line: Double = 2.8) {
        var g = c
        g.translateBy(x: x, y: y)
        if rot != 0 { g.rotate(by: .radians(rot)) }
        let p = Path(ellipseIn: CGRect(x: -rx, y: -ry, width: rx * 2, height: ry * 2))
        g.fill(p, with: .color(fill))
        if line > 0 { g.stroke(p, with: .color(Pen.ink), lineWidth: line) }
    }

    func circ(_ x: Double, _ y: Double, _ r: Double, _ fill: Color, line: Double = 2.8) { oval(x, y, r, r, fill, line: line) }

    func shape(_ p: Path, _ fill: Color, line: Double = 2.8) {
        c.fill(p, with: .color(fill))
        if line > 0 { c.stroke(p, with: .color(Pen.ink), style: StrokeStyle(lineWidth: line, lineJoin: .round)) }
    }

    func poly(_ pts: [(Double, Double)], _ fill: Color, line: Double = 2.8) {
        var p = Path()
        p.addLines(pts.map { pt($0.0, $0.1) })
        p.closeSubpath()
        shape(p, fill, line: line)
    }

    func curve(_ a: (Double, Double), _ ctrl: (Double, Double), _ b: (Double, Double)) -> Path {
        var p = Path()
        p.move(to: pt(a.0, a.1))
        p.addQuadCurve(to: pt(b.0, b.1), control: pt(ctrl.0, ctrl.1))
        return p
    }

    func line(_ p: Path, width: Double = 2.8, color: Color = Pen.ink) {
        c.stroke(p, with: .color(color), style: StrokeStyle(lineWidth: width, lineCap: .round, lineJoin: .round))
    }

    /// A thick limb / trunk / tentacle with an outline.
    func tube(_ p: Path, _ color: Color, width: Double) {
        c.stroke(p, with: .color(Pen.ink), style: StrokeStyle(lineWidth: width + 5.5, lineCap: .round, lineJoin: .round))
        c.stroke(p, with: .color(color), style: StrokeStyle(lineWidth: width, lineCap: .round, lineJoin: .round))
    }

    func rotated(_ x: Double, _ y: Double, _ a: Double, _ body: (Pen) -> Void) {
        var g = c
        g.translateBy(x: x, y: y)
        g.rotate(by: .radians(a))
        g.translateBy(x: -x, y: -y)
        body(Pen(c: g, t: t, phase: phase))
    }

    func scaled(_ x: Double, _ y: Double, _ sx: Double, _ sy: Double, _ body: (Pen) -> Void) {
        var g = c
        g.translateBy(x: x, y: y)
        g.scaleBy(x: sx, y: sy)
        g.translateBy(x: -x, y: -y)
        body(Pen(c: g, t: t, phase: phase))
    }

    func clipped(_ p: Path, _ body: (Pen) -> Void) {
        var g = c
        g.clip(to: p)
        body(Pen(c: g, t: t, phase: phase))
    }

    func eye(_ x: Double, _ y: Double, _ r: Double = 5.5) {
        if blink {
            line(curve((x - r, y), (x, y + r * 1.1), (x + r, y)), width: 2.6)
        } else {
            oval(x, y, r * 0.86, r, Pen.ink, line: 0)
            circ(x + r * 0.32, y - r * 0.38, r * 0.34, .white, line: 0)
        }
    }

    func eyes(_ y: Double, spread: Double, r: Double = 5.5) {
        eye(-spread, y, r)
        eye(spread, y, r)
    }

    func smile(_ y: Double, width w: Double, open: Bool = false, x: Double = 0) {
        var p = Path()
        p.move(to: pt(x - w, y))
        p.addQuadCurve(to: pt(x + w, y), control: pt(x, y + w * 0.95))
        if open {
            p.closeSubpath()
            c.fill(p, with: .color(Pen.mouthIn))
            c.stroke(p, with: .color(Pen.ink), style: StrokeStyle(lineWidth: 2.4, lineJoin: .round))
        } else {
            line(p, width: 2.6)
        }
    }

    func cheeks(_ y: Double, spread: Double, r: Double = 6) {
        oval(-spread, y, r, r * 0.62, Pen.blush, line: 0)
        oval(spread, y, r, r * 0.62, Pen.blush, line: 0)
    }

    /// Standard cute face for fruit and round critters.
    func face(_ y: Double, spread: Double = 10, r: Double = 4.8, open: Bool = true) {
        eyes(y, spread: spread, r: r)
        cheeks(y + r * 2.2, spread: spread + r * 1.6, r: r * 1.1)
        smile(y + r * 2.0, width: r * 1.5, open: open)
    }
}

// MARK: - Farm

extension Cartoon {
    static func cow(_ p: Pen) {
        let ear = p.wave(3, 0.14)
        p.rotated(-28, -16, -0.3 + ear) { q in
            q.oval(-40, -16, 15, 8, hx(0xF4EEE6)); q.oval(-40, -16, 8, 4, hx(0xFFB9C6), line: 0)
        }
        p.rotated(28, -16, 0.3 - ear) { q in
            q.oval(40, -16, 15, 8, hx(0xF4EEE6)); q.oval(40, -16, 8, 4, hx(0xFFB9C6), line: 0)
        }
        p.poly([(-20, -30), (-27, -47), (-12, -35)], hx(0xFFE9B0))
        p.poly([(20, -30), (27, -47), (12, -35)], hx(0xFFE9B0))
        p.circ(0, 0, 37, .white)
        p.oval(-17, -20, 10, 8, hx(0x6A5C72), line: 0)
        p.oval(22, -5, 8, 11, hx(0x6A5C72), line: 0)
        p.oval(0, 20, 26, 16, hx(0xFFB9C6))
        p.oval(-8, 19, 3.5, 5, hx(0xE07D93), line: 0)
        p.oval(8, 19, 3.5, 5, hx(0xE07D93), line: 0)
        p.eyes(-6, spread: 14)
    }

    static func pig(_ p: Pen) {
        let ear = p.wave(3.4, 0.12)
        p.rotated(-24, -30, -ear) { q in q.poly([(-32, -20), (-34, -46), (-12, -32)], hx(0xFF9EB8)) }
        p.rotated(24, -30, ear) { q in q.poly([(32, -20), (34, -46), (12, -32)], hx(0xFF9EB8)) }
        p.circ(0, 2, 37, hx(0xFFC6D6))
        p.eyes(-10, spread: 15)
        p.cheeks(10, spread: 26)
        p.oval(0, 13, 15, 11, hx(0xFF9EB8))
        p.oval(-5, 13, 3, 4.5, hx(0xD9668A), line: 0)
        p.oval(5, 13, 3, 4.5, hx(0xD9668A), line: 0)
        p.smile(27, width: 7)
    }

    static func sheep(_ p: Pen) {
        let wool = hx(0xFFFDF6)
        for k in 0..<11 {
            let a = -Double.pi * 1.1 + Double(k) * Double.pi * 1.2 / 10
            p.circ(cos(a) * 32, sin(a) * 30 + 2, 13, wool)
        }
        let ear = p.wave(2.8, 0.15)
        p.rotated(-30, 4, ear) { q in q.oval(-36, 6, 12, 6, hx(0xF2CBB3), rot: 0.3) }
        p.rotated(30, 4, -ear) { q in q.oval(36, 6, 12, 6, hx(0xF2CBB3), rot: -0.3) }
        p.oval(0, 10, 24, 28, hx(0xF7DCC8))
        p.circ(-9, -16, 9, wool); p.circ(9, -16, 9, wool); p.circ(0, -22, 10, wool)
        p.eyes(4, spread: 10)
        p.oval(0, 19, 4, 3, Pen.ink, line: 0)
        p.smile(24, width: 6)
        p.cheeks(15, spread: 17, r: 4.5)
    }

    static func chicken(_ p: Pen) {
        let comb = hx(0xFF7A6B)
        p.rotated(0, -34, p.wave(4, 0.1)) { q in
            q.circ(-10, -37, 9, comb); q.circ(0, -42, 10, comb); q.circ(10, -37, 9, comb)
        }
        p.circ(0, 2, 36, .white)
        p.eyes(-8, spread: 14)
        p.cheeks(6, spread: 22)
        p.poly([(-9, 3), (9, 3), (0, 16)], hx(0xFFB43A))
        p.oval(0, 22, 5, 8, comb)
    }

    static func chick(_ p: Pen) {
        let body = hx(0xFFE066)
        let flap = p.wave(7, 0.35)
        p.rotated(-30, 8, -flap) { q in q.oval(-36, 10, 10, 14, body, rot: 0.4) }
        p.rotated(30, 8, flap) { q in q.oval(36, 10, 10, 14, body, rot: -0.4) }
        p.circ(0, 4, 34, body)
        p.line(p.curve((0, -30), (-6, -44), (4, -46)), width: 3)
        p.line(p.curve((0, -30), (8, -42), (12, -40)), width: 3)
        p.eyes(-4, spread: 12)
        p.cheeks(8, spread: 20)
        p.poly([(-7, 4), (7, 4), (0, 13)], hx(0xFF9F3A))
    }

    static func bird(_ p: Pen) {
        let body = hx(0x7CC8FF)
        let flap = p.wave(8, 0.4)
        p.rotated(-30, 8, -flap) { q in q.oval(-36, 10, 10, 15, hx(0x5AA8E8), rot: 0.4) }
        p.rotated(30, 8, flap) { q in q.oval(36, 10, 10, 15, hx(0x5AA8E8), rot: -0.4) }
        p.circ(0, 4, 34, body)
        p.oval(0, 20, 20, 14, hx(0xE3F4FF), line: 0)
        p.eyes(-6, spread: 12)
        p.cheeks(6, spread: 20)
        p.poly([(-7, 2), (7, 2), (0, 12)], hx(0xFFB43A))
    }

    static func horse(_ p: Pen) {
        let ear = p.wave(3, 0.12)
        p.rotated(-16, -30, -ear) { q in q.poly([(-24, -24), (-22, -50), (-8, -32)], hx(0xD7A06A)) }
        p.rotated(16, -30, ear) { q in q.poly([(24, -24), (22, -50), (8, -32)], hx(0xD7A06A)) }
        p.oval(0, 0, 30, 40, hx(0xD7A06A))
        p.rotated(0, -34, p.wave(2, 0.08)) { q in
            q.circ(-8, -36, 9, hx(0x9A6A4A)); q.circ(4, -38, 10, hx(0x9A6A4A)); q.circ(14, -33, 8, hx(0x9A6A4A))
        }
        p.oval(0, -10, 5, 15, .white, line: 0)
        p.oval(0, 24, 24, 16, hx(0xF2D3B0))
        p.oval(-8, 22, 3, 4, Pen.ink, line: 0)
        p.oval(8, 22, 3, 4, Pen.ink, line: 0)
        p.eyes(-8, spread: 14)
    }

    static func duck(_ p: Pen) {
        let body = hx(0xFFE46B)
        p.oval(8, 16, 34, 22, body)
        p.rotated(14, 12, p.wave(5, 0.2)) { q in q.oval(14, 12, 16, 10, hx(0xF7C948), rot: 0.2) }
        p.circ(-14, -14, 22, body)
        p.oval(-37, -8, 13, 6, hx(0xFF9F3A))
        p.eye(-18, -18, 5)
        p.oval(-6, -6, 5, 3, Pen.blush, line: 0)
    }

    static func frog(_ p: Pen) {
        let skin = hx(0x86D873)
        p.circ(-20, -24, 15, skin)
        p.circ(20, -24, 15, skin)
        p.oval(0, 8, 44, 32, skin)
        p.circ(-20, -24, 9, .white, line: 0)
        p.circ(20, -24, 9, .white, line: 0)
        p.eyes(-24, spread: 20, r: 6)
        p.oval(0, 20, 30, 12, hx(0xC9F2B8), line: 0)
        p.cheeks(8, spread: 30, r: 7)
        p.smile(6, width: 20, open: p.wave(1.5, 1) > 0.6)
    }
}

// MARK: - Pets

extension Cartoon {
    static func dog(_ p: Pen) {
        let ear = p.wave(4, 0.18)
        p.rotated(-30, -18, 0.25 + ear) { q in q.oval(-34, 2, 12, 24, hx(0xB98252), rot: 0.2) }
        p.rotated(30, -18, -0.25 - ear) { q in q.oval(34, 2, 12, 24, hx(0xB98252), rot: -0.2) }
        p.circ(0, 0, 35, hx(0xF1C27D))
        p.oval(14, -10, 11, 10, hx(0xE3A866), line: 0)
        p.eyes(-8, spread: 14)
        p.oval(0, 17, 18, 13, hx(0xFFF3E0))
        p.oval(0, 11, 7, 5, Pen.ink, line: 0)
        p.oval(0 + p.wave(5, 1.5), 28, 5, 7, hx(0xFF8FA3))
        p.smile(17, width: 8)
    }

    static func cat(_ p: Pen) {
        let fur = hx(0xFFB45E)
        let ear = p.wave(3.5, 0.1)
        p.rotated(-22, -30, -ear) { q in
            q.poly([(-34, -12), (-28, -46), (-8, -30)], fur)
            q.poly([(-28, -18), (-26, -38), (-14, -28)], hx(0xFFC2CF), line: 0)
        }
        p.rotated(22, -30, ear) { q in
            q.poly([(34, -12), (28, -46), (8, -30)], fur)
            q.poly([(28, -18), (26, -38), (14, -28)], hx(0xFFC2CF), line: 0)
        }
        p.circ(0, 2, 35, fur)
        let stripe = hx(0xE68A2E)
        p.line(p.curve((-8, -30), (-8, -24), (-6, -18)), width: 3.5, color: stripe)
        p.line(p.curve((0, -32), (0, -26), (0, -19)), width: 3.5, color: stripe)
        p.line(p.curve((8, -30), (8, -24), (6, -18)), width: 3.5, color: stripe)
        p.eyes(-6, spread: 14)
        p.circ(-6, 14, 8, hx(0xFFF3E0), line: 0)
        p.circ(6, 14, 8, hx(0xFFF3E0), line: 0)
        p.poly([(-4, 8), (4, 8), (0, 12)], hx(0xFF8FA3), line: 1.5)
        for s in [-1.0, 1.0] {
            p.line(p.curve((s * 14, 14), (s * 26, 10), (s * 36, 10)), width: 1.6)
            p.line(p.curve((s * 14, 18), (s * 26, 18), (s * 36, 20)), width: 1.6)
        }
        p.cheeks(12, spread: 22)
    }

    static func bunny(_ p: Pen) {
        let fur = hx(0xFAF7FB)
        let ear = p.wave(2.6, 0.12)
        p.rotated(-12, -24, -0.12 + ear) { q in
            q.oval(-13, -40, 9, 24, fur); q.oval(-13, -40, 4.5, 16, hx(0xFFC2CF), line: 0)
        }
        p.rotated(12, -24, 0.12 + ear * 0.6) { q in
            q.oval(13, -40, 9, 24, fur); q.oval(13, -40, 4.5, 16, hx(0xFFC2CF), line: 0)
        }
        p.circ(0, 8, 32, fur)
        p.eyes(2, spread: 12)
        p.cheeks(14, spread: 20)
        p.oval(0, 13, 4.5, 3.5, hx(0xFF8FA3), line: 1.5)
        p.poly([(-4, 18), (4, 18), (4, 25), (-4, 25)], .white, line: 1.8)
    }

    static func hamster(_ p: Pen) {
        let fur = hx(0xF2B47E)
        p.circ(-24, -26, 9, fur)
        p.circ(24, -26, 9, fur)
        p.circ(0, 4, 36, fur)
        p.oval(0, 14, 26, 20, hx(0xFFF1DE), line: 0)
        let puff = 11 + p.wave(3, 1.2)
        p.circ(-22, 14, puff, hx(0xFFE2C6), line: 0)
        p.circ(22, 14, puff, hx(0xFFE2C6), line: 0)
        p.eyes(-4, spread: 14)
        p.oval(0, 8, 3.5, 2.5, hx(0xFF8FA3), line: 1.2)
        p.smile(13, width: 5)
    }
}

// MARK: - Jungle

extension Cartoon {
    static func lion(_ p: Pen) {
        p.rotated(0, 0, p.wave(1.6, 0.08)) { q in
            for k in 0..<12 {
                let a = Double(k) * Double.pi / 6
                q.circ(cos(a) * 33, sin(a) * 33, 14, k % 2 == 0 ? hx(0xF09A3E) : hx(0xE8862C))
            }
        }
        let face = hx(0xFFD27A)
        p.circ(-21, -21, 8, face)
        p.circ(21, -21, 8, face)
        p.circ(0, 2, 29, face)
        p.eyes(-4, spread: 11)
        p.oval(0, 13, 13, 9, hx(0xFFF1D0), line: 0)
        p.poly([(-5, 7), (5, 7), (0, 12)], hx(0xA8674A), line: 1.5)
        p.smile(16, width: 6)
        p.cheeks(9, spread: 17, r: 4.5)
    }

    static func tiger(_ p: Pen) {
        let fur = hx(0xFFA04A)
        p.circ(-26, -26, 10, fur)
        p.circ(26, -26, 10, fur)
        p.circ(0, 2, 36, fur)
        let s = hx(0xC9581E)
        p.line(p.curve((-6, -32), (-4, -26), (-6, -20)), width: 4, color: s)
        p.line(p.curve((6, -32), (4, -26), (6, -20)), width: 4, color: s)
        for side in [-1.0, 1.0] {
            p.line(p.curve((side * 36, -4), (side * 28, -2), (side * 22, 2)), width: 4, color: s)
            p.line(p.curve((side * 35, 8), (side * 28, 10), (side * 24, 12)), width: 4, color: s)
        }
        p.oval(-8, 16, 11, 9, .white, line: 0)
        p.oval(8, 16, 11, 9, .white, line: 0)
        p.eyes(-6, spread: 14)
        p.poly([(-5, 8), (5, 8), (0, 13)], hx(0xFF8FA3), line: 1.5)
        p.smile(17, width: 6)
    }

    static func monkey(_ p: Pen) {
        let fur = hx(0xB57A4C)
        let peach = hx(0xFFD9B3)
        let ear = p.wave(3, 0.15)
        p.rotated(-34, 2, ear) { q in q.circ(-36, 2, 12, fur); q.circ(-36, 2, 6, peach, line: 0) }
        p.rotated(34, 2, -ear) { q in q.circ(36, 2, 12, fur); q.circ(36, 2, 6, peach, line: 0) }
        p.circ(0, 0, 34, fur)
        p.circ(-11, -6, 13, peach, line: 0)
        p.circ(11, -6, 13, peach, line: 0)
        p.oval(0, 13, 22, 16, peach, line: 0)
        p.eyes(-6, spread: 11)
        p.circ(-3, 8, 1.8, Pen.ink, line: 0)
        p.circ(3, 8, 1.8, Pen.ink, line: 0)
        p.smile(14, width: 11, open: true)
    }

    static func elephant(_ p: Pen) {
        let skin = hx(0xB7C9E8)
        let flap = 1 + p.wave(3, 0.12)
        p.scaled(-24, 0, flap, 1) { q in q.oval(-36, 0, 22, 28, skin); q.oval(-36, 2, 13, 18, hx(0xFFC9D6), line: 0) }
        p.scaled(24, 0, flap, 1) { q in q.oval(36, 0, 22, 28, skin); q.oval(36, 2, 13, 18, hx(0xFFC9D6), line: 0) }
        p.circ(0, -4, 29, skin)
        let sway = p.wave(2.2, 8)
        var trunk = Path()
        trunk.move(to: pt(0, 8))
        trunk.addQuadCurve(to: pt(8 + sway, 42), control: pt(-6, 32))
        trunk.addQuadCurve(to: pt(20 + sway, 34), control: pt(14 + sway, 46))
        p.tube(trunk, skin, width: 11)
        p.eyes(-10, spread: 12)
        p.cheeks(2, spread: 20, r: 5)
    }

    static func giraffe(_ p: Pen) {
        let skin = hx(0xF7CE5B)
        for s in [-1.0, 1.0] {
            p.line(p.curve((s * 9, -28), (s * 10, -38), (s * 12, -46)), width: 5)
            p.circ(s * 12, -47, 5, hx(0xC9873F))
        }
        let ear = p.wave(3, 0.15)
        p.rotated(-24, -18, -0.3 + ear) { q in q.oval(-32, -18, 11, 6, skin) }
        p.rotated(24, -18, 0.3 - ear) { q in q.oval(32, -18, 11, 6, skin) }
        p.oval(0, 0, 27, 36, skin)
        let spot = hx(0xDB9450)
        p.oval(-14, -16, 6, 5, spot, line: 0); p.oval(14, -20, 5, 6, spot, line: 0)
        p.oval(-17, 2, 4, 5, spot, line: 0); p.oval(16, 4, 5, 4, spot, line: 0)
        p.oval(0, 22, 22, 14, hx(0xFFE7A8))
        p.oval(-7, 20, 2.5, 3.5, Pen.ink, line: 0)
        p.oval(7, 20, 2.5, 3.5, Pen.ink, line: 0)
        p.eyes(-6, spread: 12)
    }

    static func zebra(_ p: Pen) {
        let stripe = hx(0x5E5168)
        p.rotated(0, -34, p.wave(2, 0.08)) { q in
            q.oval(0, -38, 10, 12, .white)
            q.line(q.curve((-8, -40), (0, -38), (8, -40)), width: 3.5, color: stripe)
            q.line(q.curve((-8, -33), (0, -31), (8, -33)), width: 3.5, color: stripe)
        }
        p.poly([(-22, -20), (-24, -44), (-8, -30)], .white)
        p.poly([(22, -20), (24, -44), (8, -30)], .white)
        p.oval(0, 0, 28, 38, .white)
        p.clipped(Path(ellipseIn: CGRect(x: -28, y: -38, width: 56, height: 76))) { q in
            for k in 0..<4 {
                let y = -26 + Double(k) * 9
                q.line(q.curve((-30, y), (-18, y + 4), (-12, y - 2)), width: 4, color: stripe)
                q.line(q.curve((30, y), (18, y + 4), (12, y - 2)), width: 4, color: stripe)
            }
        }
        p.oval(0, 24, 22, 14, hx(0x9C8FA3))
        p.oval(-7, 22, 2.5, 3.5, Pen.ink, line: 0)
        p.oval(7, 22, 2.5, 3.5, Pen.ink, line: 0)
        p.eyes(-6, spread: 13)
    }

    static func fox(_ p: Pen) {
        let fur = hx(0xFF8A3D)
        let ear = p.wave(3.2, 0.1)
        p.rotated(-22, -28, -ear) { q in
            q.poly([(-34, -10), (-30, -46), (-8, -28)], fur)
            q.poly([(-32, -36), (-30, -46), (-24, -40)], hx(0x6A5C72), line: 0)
        }
        p.rotated(22, -28, ear) { q in
            q.poly([(34, -10), (30, -46), (8, -28)], fur)
            q.poly([(32, -36), (30, -46), (24, -40)], hx(0x6A5C72), line: 0)
        }
        p.circ(0, 0, 34, fur)
        p.clipped(Path(ellipseIn: CGRect(x: -34, y: -34, width: 68, height: 68))) { q in
            q.poly([(-36, 4), (-4, 4), (0, 36), (-36, 36)], .white, line: 0)
            q.poly([(36, 4), (4, 4), (0, 36), (36, 36)], .white, line: 0)
        }
        p.circ(0, 0, 34, .clear)
        p.eyes(-6, spread: 13)
        p.oval(0, 16, 5, 4, Pen.ink, line: 0)
        p.smile(20, width: 5)
    }

    static func parrot(_ p: Pen) {
        let green = hx(0x4CD18C)
        p.rotated(0, 34, p.wave(3, 0.15)) { q in q.poly([(-8, 30), (8, 30), (4, 48), (-4, 48)], hx(0x3AA6E8)) }
        p.oval(0, 14, 24, 30, green)
        p.rotated(14, 10, p.wave(6, 0.25)) { q in q.oval(16, 12, 10, 20, hx(0x2FB874), rot: -0.2) }
        p.circ(0, -18, 22, green)
        p.oval(-6, -18, 10, 12, .white, line: 0)
        p.eye(-6, -20, 4.5)
        var beak = Path()
        beak.move(to: pt(8, -24))
        beak.addQuadCurve(to: pt(14, -8), control: pt(22, -22))
        beak.addLine(to: pt(6, -12))
        beak.closeSubpath()
        p.shape(beak, hx(0xFFB43A))
        p.circ(-4, -36, 6, hx(0xFFD43B))
    }
}

// MARK: - Ocean

extension Cartoon {
    static func whale(_ p: Pen) {
        let blue = hx(0x6FB8F2)
        p.rotated(34, 2, p.wave(3, 0.2)) { q in q.poly([(32, 0), (52, -18), (46, 2), (52, 20)], blue) }
        p.oval(-4, 6, 40, 28, blue)
        p.clipped(Path(ellipseIn: CGRect(x: -44, y: -22, width: 80, height: 56))) { q in
            q.oval(-6, 28, 34, 14, hx(0xDDF0FF), line: 0)
        }
        let up = (p.t * 1.2 + p.phase).truncatingRemainder(dividingBy: 1)
        for k in 0..<3 {
            let r = 4.0 - Double(k)
            p.circ(-10 + Double(k - 1) * 7 * up, -24 - up * 22 - Double(k) * 4, r, hx(0xBEE5FF), line: 1.5)
        }
        p.eye(-22, -2, 5)
        p.smile(10, width: 9, x: -24)
        p.oval(-12, 8, 5, 3, Pen.blush, line: 0)
    }

    static func dolphin(_ p: Pen) {
        let skin = hx(0x8CC2EA)
        p.rotated(36, 4, p.wave(3.5, 0.25)) { q in q.poly([(34, 2), (50, -12), (46, 4), (52, 18)], skin) }
        p.poly([(-4, -16), (8, -36), (16, -14)], skin)
        p.oval(-4, 4, 40, 20, skin, rot: -0.1)
        p.oval(-44, 10, 10, 5, skin)
        p.oval(-8, 14, 26, 8, hx(0xE3F2FF), line: 0)
        p.eye(-22, -2, 4.5)
        p.smile(9, width: 7, x: -34)
    }

    static func fish(_ p: Pen) { fishBody(p, body: hx(0xFFB04D), stripes: false) }
    static func clownfish(_ p: Pen) { fishBody(p, body: hx(0xFF9233), stripes: true) }

    private static func fishBody(_ p: Pen, body: Color, stripes: Bool) {
        p.rotated(26, 0, p.wave(6, 0.3)) { q in q.poly([(26, 0), (48, -20), (44, 0), (48, 20)], body) }
        p.poly([(-10, -20), (6, -32), (14, -18)], body)
        p.oval(-4, 0, 32, 23, body)
        if stripes {
            p.clipped(Path(ellipseIn: CGRect(x: -36, y: -23, width: 64, height: 46))) { q in
                q.oval(-12, 0, 6, 26, .white, line: 2.4)
                q.oval(12, 0, 6, 26, .white, line: 2.4)
            }
        }
        p.rotated(0, 6, p.wave(5, 0.3)) { q in q.oval(2, 8, 8, 5, body, rot: 0.6) }
        p.eye(-20, -4, 5)
        p.smile(7, width: 5, x: -22)
    }

    static func octopus(_ p: Pen) {
        let pink = hx(0xFF94C8)
        for k in 0..<6 {
            let x = -25 + Double(k) * 10
            let w = p.wave(3, 8, Double(k))
            var leg = Path()
            leg.move(to: pt(x, 4))
            leg.addQuadCurve(to: pt(x + w, 42), control: pt(x - w, 26))
            p.tube(leg, pink, width: 9)
        }
        p.oval(0, -8, 33, 31, pink)
        p.circ(-14, -24, 5, .white.opacity(0.5), line: 0)
        p.eyes(-4, spread: 12)
        p.cheeks(6, spread: 21)
        p.smile(9, width: 6)
    }

    static func crab(_ p: Pen) {
        let shell = hx(0xFF8A70)
        for s in [-1.0, 1.0] {
            for k in 0..<3 {
                p.line(p.curve((s * 22, 12 + Double(k) * 5), (s * 36, 16 + Double(k) * 6), (s * 40, 28 + Double(k) * 4)), width: 4)
            }
            let snap = p.wave(5, 0.25, s)
            p.rotated(s * 30, -6, s * snap) { q in
                q.line(q.curve((s * 22, 0), (s * 30, -10), (s * 36, -16)), width: 5)
                q.circ(s * 40, -22, 11, shell)
                q.poly([(s * 40, -22), (s * 52, -30), (s * 50, -18)], hx(0xFAF7F2), line: 2)
            }
        }
        p.oval(0, 10, 30, 21, shell)
        p.line(p.curve((-8, -8), (-9, -16), (-8, -22)), width: 3)
        p.line(p.curve((8, -8), (9, -16), (8, -22)), width: 3)
        p.circ(-8, -24, 6, .white)
        p.circ(8, -24, 6, .white)
        p.circ(-8, -24, 3, Pen.ink, line: 0)
        p.circ(8, -24, 3, Pen.ink, line: 0)
        p.cheeks(12, spread: 16)
        p.smile(10, width: 8)
    }

    static func turtle(_ p: Pen) {
        let skin = hx(0x9BDB86)
        for (x, y) in [(-22.0, 24.0), (16.0, 24.0)] { p.oval(x, y, 9, 7, skin) }
        let peek = p.wave(1.5, 3)
        p.circ(36 + peek, -2, 14, skin)
        p.eye(40 + peek, -6, 4.5)
        p.smile(2, width: 5, x: 40 + peek)
        p.oval(-4, 6, 34, 24, hx(0x5DB55A))
        p.clipped(Path(ellipseIn: CGRect(x: -38, y: -18, width: 68, height: 48))) { q in
            q.poly([(-12, -4), (4, -4), (10, 8), (4, 20), (-12, 20), (-18, 8)], hx(0x86CF6A), line: 2.2)
            q.poly([(-30, -2), (-20, -2), (-16, 10), (-24, 22), (-34, 20)], hx(0x86CF6A), line: 2.2)
            q.poly([(14, -2), (24, -2), (30, 10), (24, 22), (14, 20)], hx(0x86CF6A), line: 2.2)
        }
    }
}

// MARK: - Bugs

extension Cartoon {
    static func bee(_ p: Pen) {
        let flap = 0.55 + abs(p.wave(18, 0.45))
        p.scaled(0, -20, 1, flap) { q in
            q.oval(-10, -26, 12, 18, .white.opacity(0.75), rot: -0.4, line: 2)
            q.oval(12, -26, 12, 18, .white.opacity(0.75), rot: 0.4, line: 2)
        }
        p.poly([(30, 4), (44, 8), (30, 12)], hx(0x6A5C72))
        let body = Path(ellipseIn: CGRect(x: -34, y: -18, width: 68, height: 48))
        p.shape(body, hx(0xFFD43B))
        p.clipped(body) { q in
            q.poly([(2, -20), (12, -20), (12, 32), (2, 32)], hx(0x6A5C72), line: 0)
            q.poly([(20, -20), (28, -20), (28, 32), (20, 32)], hx(0x6A5C72), line: 0)
        }
        p.shape(body, .clear)
        p.line(p.curve((-14, -16), (-18, -28), (-24, -32)), width: 2.4)
        p.line(p.curve((-6, -18), (-6, -30), (-2, -34)), width: 2.4)
        p.circ(-24, -32, 3, Pen.ink, line: 0)
        p.circ(-2, -34, 3, Pen.ink, line: 0)
        p.eyes(0, spread: 8, r: 4.5)
        p.smile(10, width: 5, x: -12)
        p.oval(-24, 8, 4, 3, Pen.blush, line: 0)
    }

    static func ladybug(_ p: Pen) {
        p.circ(0, -24, 16, hx(0x5E5168))
        p.circ(-6, -26, 5, .white, line: 0)
        p.circ(6, -26, 5, .white, line: 0)
        if !p.blink {
            p.circ(-5, -25, 2.5, Pen.ink, line: 0)
            p.circ(7, -25, 2.5, Pen.ink, line: 0)
        }
        let open = abs(p.wave(1.2, 0.15))
        p.rotated(0, -10, -open) { q in q.oval(-14, 8, 17, 30, hx(0xFF6B6B)) }
        p.rotated(0, -10, open) { q in q.oval(14, 8, 17, 30, hx(0xFF6B6B)) }
        for (x, y, r) in [(-14.0, -2.0, 5.0), (-16.0, 18.0, 4.0), (14.0, 0.0, 5.0), (15.0, 20.0, 4.0)] {
            p.circ(x, y, r, hx(0x5E5168), line: 0)
        }
    }

    static func butterfly(_ p: Pen) {
        let flap = 0.35 + abs(p.wave(6, 0.65))
        p.scaled(0, 0, flap, 1) { q in
            q.oval(-22, -12, 22, 20, hx(0x9B8CFF), rot: -0.3)
            q.oval(22, -12, 22, 20, hx(0x9B8CFF), rot: 0.3)
            q.oval(-16, 16, 15, 13, hx(0xFFA6D9), rot: 0.3)
            q.oval(16, 16, 15, 13, hx(0xFFA6D9), rot: -0.3)
            q.circ(-24, -14, 6, .white.opacity(0.8), line: 0)
            q.circ(24, -14, 6, .white.opacity(0.8), line: 0)
        }
        p.oval(0, 6, 6, 24, hx(0x7E6E8C))
        p.circ(0, -22, 9, hx(0x7E6E8C))
        p.line(p.curve((-3, -30), (-8, -40), (-14, -42)), width: 2.2)
        p.line(p.curve((3, -30), (8, -40), (14, -42)), width: 2.2)
        p.circ(-3, -23, 2, .white, line: 0)
        p.circ(3, -23, 2, .white, line: 0)
    }

    static func snail(_ p: Pen) {
        let skin = hx(0xBDE6A0)
        let stretch = p.wave(1.5, 3)
        p.oval(-4 - stretch, 28, 42 + stretch, 10, skin)
        p.oval(-34 - stretch, 8, 10, 22, skin)
        p.line(p.curve((-38 - stretch, -10), (-42 - stretch, -22), (-44 - stretch, -28)), width: 2.6)
        p.line(p.curve((-30 - stretch, -10), (-28 - stretch, -22), (-26 - stretch, -28)), width: 2.6)
        p.circ(-44 - stretch, -30, 4, Pen.ink, line: 0)
        p.circ(-26 - stretch, -30, 4, Pen.ink, line: 0)
        p.smile(6, width: 5, x: -34 - stretch)
        p.circ(10, 4, 27, hx(0xFFB46B))
        var spiral = Path()
        spiral.move(to: pt(10, 4))
        for k in 1...40 {
            let a = Double(k) * 0.4
            let r = Double(k) * 0.55
            spiral.addLine(to: pt(10 + cos(a) * r, 4 + sin(a) * r))
        }
        p.line(spiral, width: 2.6, color: hx(0xD9822E))
    }

    static func caterpillar(_ p: Pen) {
        let skin = hx(0x8EDB6C)
        for k in (0..<5).reversed() {
            let x = 36 - Double(k) * 14
            let y = 14 + p.wave(5, 5, Double(k) * 0.8)
            p.circ(x, y, 13, k % 2 == 0 ? skin : hx(0xB7EB8F))
        }
        let hy = 2 + p.wave(5, 5, 4)
        p.line(p.curve((-36, hy - 14), (-40, hy - 26), (-46, hy - 30)), width: 2.4)
        p.line(p.curve((-26, hy - 14), (-24, hy - 26), (-20, hy - 32)), width: 2.4)
        p.circ(-46, hy - 30, 3.5, hx(0xFF8FA3), line: 0)
        p.circ(-20, hy - 32, 3.5, hx(0xFF8FA3), line: 0)
        p.circ(-31, hy, 18, skin)
        p.eyes(hy - 4, spread: 7, r: 4)
        p.smile(hy + 6, width: 5, x: -31)
    }
}

// MARK: - Fruit (with faces)

extension Cartoon {
    private static func leaf(_ p: Pen, _ x: Double, _ y: Double, _ rot: Double) {
        p.rotated(x, y, rot + p.wave(2.5, 0.12)) { q in q.oval(x + 9, y, 10, 5, hx(0x6BCB5E), rot: -0.3) }
    }

    static func apple(_ p: Pen) {
        p.line(p.curve((0, -26), (2, -36), (6, -42)), width: 4, color: hx(0x9A6A4A))
        leaf(p, 4, -36, -0.4)
        var body = Path()
        body.move(to: pt(0, -24))
        body.addCurve(to: pt(0, 40), control1: pt(-50, -46), control2: pt(-46, 40))
        body.addCurve(to: pt(0, -24), control1: pt(46, 40), control2: pt(50, -46))
        p.shape(body, hx(0xFF5F66))
        p.oval(-18, -10, 6, 10, .white.opacity(0.45), rot: 0.4, line: 0)
        p.face(4)
    }

    static func banana(_ p: Pen) {
        var b = Path()
        b.move(to: pt(-42, -26))
        b.addQuadCurve(to: pt(42, -30), control: pt(0, 56))
        b.addQuadCurve(to: pt(-42, -26), control: pt(0, 10))
        b.closeSubpath()
        p.shape(b, hx(0xFFE066))
        p.line(p.curve((-32, -14), (0, 24), (32, -18)), width: 2, color: hx(0xF2C230))
        p.circ(-42, -26, 4, hx(0x9A6A4A), line: 0)
        p.circ(42, -30, 4, hx(0x9A6A4A), line: 0)
        p.face(-1, spread: 9, r: 4.2)
    }

    static func strawberry(_ p: Pen) {
        var b = Path()
        b.move(to: pt(0, 42))
        b.addQuadCurve(to: pt(-34, -8), control: pt(-38, 26))
        b.addQuadCurve(to: pt(34, -8), control: pt(0, -30))
        b.addQuadCurve(to: pt(0, 42), control: pt(38, 26))
        p.shape(b, hx(0xFF6B7A))
        for (x, y) in [(-20.0, 6.0), (20.0, 6.0), (-12.0, 26.0), (12.0, 26.0), (0.0, 34.0), (-24.0, -6.0), (24.0, -6.0)] {
            p.oval(x, y, 1.8, 2.6, hx(0xFFE27A), line: 0)
        }
        p.rotated(0, -16, p.wave(2.5, 0.08)) { q in
            q.poly([(-22, -12), (-8, -18), (0, -30), (8, -18), (22, -12), (6, -10), (0, -4), (-6, -10)], hx(0x6BCB5E))
        }
        p.face(6, spread: 10, r: 4.6)
    }

    static func cherries(_ p: Pen) {
        let sway = p.wave(2.5, 3)
        p.line(p.curve((-16, 6), (-8, -20), (6 + sway, -38)), width: 3.5, color: hx(0x7AA84E))
        p.line(p.curve((16, 10), (14, -16), (6 + sway, -38)), width: 3.5, color: hx(0x7AA84E))
        leaf(p, 6 + sway, -38, -0.2)
        for (x, y) in [(-16.0, 20.0), (16.0, 24.0)] {
            p.circ(x, y, 17, hx(0xFF5C6C))
            p.circ(x - 6, y - 6, 4, .white.opacity(0.5), line: 0)
            p.eye(x - 5, y - 2, 3)
            p.eye(x + 5, y - 2, 3)
            p.smile(y + 5, width: 3.5, x: x)
        }
    }

    static func watermelon(_ p: Pen) {
        var rind = Path()
        rind.addArc(center: pt(0, -10), radius: 44, startAngle: .degrees(0), endAngle: .degrees(180), clockwise: false)
        rind.closeSubpath()
        p.shape(rind, hx(0x5DBB63))
        var white = Path()
        white.addArc(center: pt(0, -10), radius: 38, startAngle: .degrees(0), endAngle: .degrees(180), clockwise: false)
        white.closeSubpath()
        p.shape(white, hx(0xF2FFE6), line: 0)
        var flesh = Path()
        flesh.addArc(center: pt(0, -10), radius: 34, startAngle: .degrees(0), endAngle: .degrees(180), clockwise: false)
        flesh.closeSubpath()
        p.shape(flesh, hx(0xFF7A8A), line: 0)
        p.line(Path { $0.move(to: pt(-44, -10)); $0.addLine(to: pt(44, -10)) }, width: 2.8)
        for (x, y) in [(-22.0, 2.0), (22.0, 2.0), (-8.0, 14.0), (8.0, 14.0)] {
            p.oval(x, y, 2, 3, hx(0x5E5168), line: 0)
        }
        p.face(-2, spread: 10, r: 4.2)
    }

    static func orange(_ p: Pen) {
        leaf(p, 2, -34, -0.5)
        p.circ(0, 4, 36, hx(0xFFA53A))
        for (x, y) in [(-20.0, -12.0), (22.0, 16.0), (-24.0, 20.0), (16.0, -20.0)] { p.circ(x, y, 1.6, hx(0xE88A20), line: 0) }
        p.oval(-16, -10, 6, 10, .white.opacity(0.4), rot: 0.5, line: 0)
        p.face(2)
    }

    static func pineapple(_ p: Pen) {
        p.rotated(0, -24, p.wave(2.5, 0.1)) { q in
            q.poly([(-14, -18), (-20, -44), (-4, -26)], hx(0x5DBB63))
            q.poly([(14, -18), (20, -44), (4, -26)], hx(0x5DBB63))
            q.poly([(-6, -20), (0, -50), (6, -20)], hx(0x6BCB5E))
        }
        let body = Path(ellipseIn: CGRect(x: -26, y: -20, width: 52, height: 66))
        p.shape(body, hx(0xFFC94A))
        p.clipped(body) { q in
            for k in -3...3 {
                let o = Double(k) * 14
                q.line(Path { $0.move(to: pt(o - 30, -20)); $0.addLine(to: pt(o + 30, 46)) }, width: 1.8, color: hx(0xE0A030))
                q.line(Path { $0.move(to: pt(o + 30, -20)); $0.addLine(to: pt(o - 30, 46)) }, width: 1.8, color: hx(0xE0A030))
            }
        }
        p.shape(body, .clear)
        p.face(10, spread: 9, r: 4.4)
    }

    static func grapes(_ p: Pen) {
        p.line(p.curve((0, -30), (2, -38), (6, -44)), width: 4, color: hx(0x7AA84E))
        leaf(p, 4, -36, -0.3)
        let purple = hx(0xA57BFF)
        let spots: [(Double, Double)] = [(-18, -18), (0, -20), (18, -18), (-24, 0), (-8, -2), (8, -2), (24, 0),
                                         (-16, 16), (0, 16), (16, 16), (-8, 32), (8, 32), (0, 44)]
        for (k, s) in spots.enumerated() {
            p.circ(s.0, s.1 + p.wave(4, 1.2, Double(k)), 11, purple)
            p.circ(s.0 - 3, s.1 - 3, 2.5, .white.opacity(0.5), line: 0)
        }
        p.face(4, spread: 9, r: 4.2)
    }

    static func kiwi(_ p: Pen) {
        p.circ(0, 0, 40, hx(0xB08850))
        p.circ(0, 0, 35, hx(0x9BD65C), line: 0)
        p.circ(0, 0, 13, hx(0xF4FBE0), line: 0)
        for k in 0..<12 {
            let a = Double(k) * Double.pi / 6
            p.oval(cos(a) * 19, sin(a) * 19, 1.6, 3, hx(0x5E5168), rot: a + .pi / 2, line: 0)
        }
        p.face(-2, spread: 7, r: 3.6, open: false)
    }

    static func pear(_ p: Pen) {
        let skin = hx(0xC8E35A)
        p.line(p.curve((0, -34), (2, -42), (6, -46)), width: 4, color: hx(0x9A6A4A))
        leaf(p, 4, -40, -0.3)
        p.circ(0, -16, 18, skin)
        p.circ(0, 16, 30, skin)
        p.circ(0, -16, 16.6, skin, line: 0)
        p.oval(-12, 4, 5, 9, .white.opacity(0.4), rot: 0.4, line: 0)
        p.face(10, spread: 10, r: 4.6)
    }

    static func poop(_ p: Pen) {
        let brown = hx(0xA86B3C)
        let squish = p.wave(3, 0.04)
        p.scaled(0, 40, 1 + squish, 1 - squish) { q in
            q.line(q.curve((0, -30), (10, -40), (4, -46)), width: 9, color: Pen.ink)
            q.line(q.curve((0, -30), (10, -40), (4, -46)), width: 4.5, color: brown)
            q.oval(0, -20, 18, 12, brown)
            q.oval(0, -2, 30, 14, brown)
            q.oval(0, 20, 42, 18, brown)
            q.oval(-14, -24, 6, 3, .white.opacity(0.35), rot: -0.3, line: 0)
            q.oval(-24, 12, 9, 3.5, .white.opacity(0.3), rot: -0.2, line: 0)
        }
        p.eyes(4, spread: 11, r: 5.5)
        p.cheeks(16, spread: 22)
        p.smile(16, width: 10, open: true)
    }
}

/// Screenshot-only gallery of every character (launch with `-cartoonGallery YES`).
struct CartoonGalleryView: View {
    var body: some View {
        TimelineView(.animation) { _ in
            Canvas { ctx, size in
                ctx.fill(Path(CGRect(origin: .zero, size: size)), with: .color(Color(red: 0.96, green: 0.98, blue: 1)))
                let names = Cartoon.all
                let cols = 5
                let cell = size.width / CGFloat(cols)
                for (i, n) in names.enumerated() {
                    let p = CGPoint(x: cell * (CGFloat(i % cols) + 0.5), y: 80 + cell * (CGFloat(i / cols) + 0.5))
                    ctx.emoji(n, at: p, size: cell * 0.8)
                }
            }
        }
        .ignoresSafeArea()
    }
}
