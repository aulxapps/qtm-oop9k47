import SwiftUI

/// Bath time with real wave physics. Slap the water and waves ripple across the tub, rocking the
/// floating ducks and toys. Grab a toy and drop it from up high for a huge SPLASH. Tap the sky to
/// drop in a new toy, pop the bubbles rising from the bottom. (Yes, sometimes a 💩 floats by. "Eww!")
final class BathGame: MiniGame {
    private static let cols = 72

    private struct Toy {
        var x: CGFloat
        var y: CGFloat
        var vx: CGFloat
        var vy: CGFloat
        var emoji: String
        var size: CGFloat
        var floating: Bool
        var heldBy: Int?
        var rot: Double
        var born: Double
        var lastHeld: (p: CGPoint, t: Double) = (.zero, 0)
        var landedAt = -10.0
    }
    private struct Bubble { var p: CGPoint; var r: CGFloat; var phase: Double }

    private var heights = [CGFloat](repeating: 0, count: cols)
    private var speeds = [CGFloat](repeating: 0, count: cols)
    private var toys: [Toy] = []
    private var bubbles: [Bubble] = []
    private var wakes: [Int: CGFloat] = [:]
    private var popping: [(b: Bubble, at: Double)] = []      // Phase 5: a tapped bubble stretches to 120 % before it pops
    private let toyBox = ["🦆", "🦆", "🐳", "🐙", "⛵️", "🐢", "🐠", "🦆", EmojiArt.poo]

    override var wantsBuddies: Bool { false }
    override var wantsTapNotes: Bool { false }
    override var funnyWords: [String] { ["Splish splash!", "Splashy!", "Quack quack!", "Bubbles!", "Wheee!"] }
    override var idleHintPoint: CGPoint { CGPoint(x: width * 0.5, y: waterY + 80) }

    private var waterY: CGFloat { height * 0.5 }
    private var colW: CGFloat { width / CGFloat(Self.cols - 1) }

    private func col(_ x: CGFloat) -> Int { max(0, min(Self.cols - 1, Int((x / colW).rounded()))) }

    private func surface(_ x: CGFloat) -> CGFloat {
        let f = max(0, min(CGFloat(Self.cols - 1), x / colW))
        let i = Int(f)
        let j = min(Self.cols - 1, i + 1)
        let t = f - CGFloat(i)
        return waterY + heights[i] * (1 - t) + heights[j] * t
    }

    private func slope(_ x: CGFloat) -> CGFloat { (surface(x + 10) - surface(x - 10)) / 20 }

    override func layout(first: Bool) {
        guard first else { return }
        for k in 0..<3 {
            toys.append(Toy(x: width * (0.25 + 0.25 * CGFloat(k)), y: waterY, vx: 0, vy: 0, emoji: k == 1 ? "🐳" : "🦆",
                            size: 72, floating: true, rot: 0, born: time))
        }
    }

    private func disturb(_ x: CGFloat, _ amount: CGFloat, spread: Int = 3) {
        let c = col(x)
        for d in -spread...spread {
            let i = c + d
            guard i >= 0, i < Self.cols else { continue }
            speeds[i] += amount * CGFloat(1 - Double(abs(d)) / Double(spread + 1))
        }
    }

    private func splash(_ x: CGFloat, power: CGFloat) {
        disturb(x, 380 * power, spread: 4)
        let y = surface(x)
        for _ in 0..<(calm ? 0 : Int(10 + 14 * power)) {           // calm: no splashing particles
            particles.add(Particle(kind: .dot, p: CGPoint(x: x + CGFloat.random(in: -20...20), y: y),
                                   v: CGVector(dx: CGFloat.random(in: -200...200) * power, dy: -CGFloat.random(in: 200...520) * power),
                                   life: 0.9, size: .random(in: 7...13), color: Color(hue: 0.53, saturation: 0.45, brightness: 1),
                                   rotation: 0, spin: 0, gravity: 1300))
        }
        play(.splash(rng.int(0..<4)), volume: Float(min(1, 0.4 + power * 0.4)), minInterval: 0.06)
    }

    // MARK: Touch

    override func touchBegan(id: Int, at p: CGPoint) {
        if let i = toys.lastIndex(where: { $0.heldBy == nil && hypot($0.x - p.x, $0.y - p.y) < $0.size * 0.7 }) {
            toys[i].heldBy = id
            toys[i].floating = false
            toys[i].lastHeld = (p, time)
            if toys[i].emoji == "🦆" { play(.voice(.quack)) }
            return
        }
        if let i = bubbles.lastIndex(where: { distance($0.p, p) < $0.r * 1.6 }) {
            let b = bubbles.remove(at: i)
            play(.pop(i))
            if calm { sparkles(at: b.p, count: 6, color: .white, spread: 100) } else { popping.append((b, time)) }
            return
        }
        if p.y > surface(p.x) {
            splash(p.x, power: 1)
            wakes[id] = p.x
            for _ in 0..<3 { bubbles.append(Bubble(p: CGPoint(x: p.x + rng.cg(-30, 30), y: p.y + rng.cg(0, 40)), r: rng.cg(8, 18), phase: rng.range(0, 6))) }
            maybeShout(["Splish splash!", "Splashy!", "Wheee!"], at: p, chance: 0.25)
        } else {
            let emoji = rng.pick(toyBox)
            toys.append(Toy(x: p.x, y: p.y, vx: 0, vy: 0, emoji: emoji, size: rng.cg(62, 80), floating: false, rot: 0, born: time))
            if toys.count > 8, let old = toys.firstIndex(where: { $0.heldBy == nil }) { toys.remove(at: old) }
            play(.whistle(2), volume: 0.4)
        }
    }

    override func touchMoved(id: Int, to p: CGPoint) {
        if let i = toys.firstIndex(where: { $0.heldBy == id }) {
            let dt = max(time - toys[i].lastHeld.t, 1.0 / 120)
            toys[i].vx = (p.x - toys[i].lastHeld.p.x) / CGFloat(dt)
            toys[i].vy = (p.y - toys[i].lastHeld.p.y) / CGFloat(dt)
            toys[i].x = p.x
            toys[i].y = p.y
            toys[i].lastHeld = (p, time)
            if p.y > surface(p.x) { disturb(p.x, toys[i].vx * 0.1) }
            return
        }
        if let last = wakes[id], p.y > surface(p.x) {
            if abs(p.x - last) > 30 {
                disturb(p.x, (p.x - last) > 0 ? 140 : -140)
                wakes[id] = p.x
                play(.plop(rng.int(0..<5)), volume: 0.35, minInterval: 0.08)
            }
        }
    }

    override func touchEnded(id: Int, at p: CGPoint) { drop(id) }
    override func touchCancelled(id: Int) { drop(id) }

    private func drop(_ id: Int) {
        wakes[id] = nil
        guard let i = toys.firstIndex(where: { $0.heldBy == id }) else { return }
        toys[i].heldBy = nil
        toys[i].vx = max(-900, min(900, toys[i].vx))
        toys[i].vy = max(-1200, min(1200, toys[i].vy))
    }

    // MARK: Physics

    override func update(_ dt: Double) {
        let steps = 3
        let h = CGFloat(dt / Double(steps))
        let n = Self.cols
        for _ in 0..<steps {
            for i in 0..<n {
                let l = heights[max(0, i - 1)]
                let r = heights[min(n - 1, i + 1)]
                let acc = 2600 * (l + r - 2 * heights[i]) / 4 - 30 * heights[i] - 2.2 * speeds[i]
                speeds[i] += acc * h
            }
            for i in 0..<n { heights[i] = max(-80, min(80, heights[i] + speeds[i] * h)) }
        }

        let fdt = CGFloat(dt)
        for i in toys.indices where toys[i].heldBy == nil {
            var t = toys[i]
            if t.floating {
                let s = surface(t.x)
                let sl = slope(t.x)
                t.vx += -sl * 600 * fdt
                t.vx *= 0.985
                t.vx += CGFloat(sin(time * 0.5 + Double(i))) * 4 * fdt
                t.x += t.vx * fdt
                t.y = s - t.size * 0.18
                t.rot = Double(atan(sl)) * 0.9
            } else {
                t.vy += 1400 * fdt
                t.x += t.vx * fdt
                t.y += t.vy * fdt
                t.rot += Double(t.vx) / 400 * dt * 6
                if t.y >= surface(t.x) - t.size * 0.18, t.vy > 0 {
                    let power = min(2.2, max(0.3, t.vy / 700))
                    splash(t.x, power: power)
                    if power > 1.2 { shake(0.3); shout(["SPLASH!", "Ka-sploosh!", "Whoa!"], at: CGPoint(x: t.x, y: waterY - 60)) }
                    if t.emoji == EmojiArt.poo { shout(["Eww! Poopy in the bath!", "Uh-oh! Stinky!"], at: CGPoint(x: t.x, y: waterY - 60)) }
                    else if t.emoji == "🦆" { play(.voice(.quack), minInterval: 0.3) }
                    t.floating = true
                    t.landedAt = time                                   // Phase 5: a ticklish wiggle as it lands
                    t.vy = 0
                    t.vx *= 0.4
                }
            }
            if t.x < t.size / 2 { t.x = t.size / 2; t.vx = abs(t.vx) * 0.5 }
            if t.x > width - t.size / 2 { t.x = width - t.size / 2; t.vx = -abs(t.vx) * 0.5 }
            toys[i] = t
        }

        // Bubbles rise and pop at the surface
        for i in bubbles.indices { bubbles[i].p.y -= (40 + bubbles[i].r * 2) * fdt; if !calm { bubbles[i].p.x += CGFloat(sin(time * 3 + bubbles[i].phase)) * 0.5 } }
        for pb in popping where time - pb.at >= 0.12 { sparkles(at: pb.b.p, count: 6, color: .white, spread: 100) }
        popping.removeAll { time - $0.at >= 0.12 }
        let surfaced = bubbles.filter { $0.p.y < surface($0.p.x) + 4 }
        for b in surfaced { sparkles(at: b.p, count: 3, color: .white, spread: 60) }
        bubbles.removeAll { $0.p.y < surface($0.p.x) + 4 }
        if bubbles.count < 6, rng.chance(dt * 1.5) {
            bubbles.append(Bubble(p: CGPoint(x: rng.cg(20, width - 20), y: height - 30), r: rng.cg(9, 22), phase: rng.range(0, 6)))
        }
    }

    // MARK: Draw

    override func drawBackground(_ ctx: GraphicsContext) {
        let h = palette.roomHue
        ctx.fill(Path(CGRect(origin: .zero, size: size)),
                 with: .linearGradient(Gradient(colors: [Color(hue: h, saturation: 0.15, brightness: 1), Color(hue: h, saturation: 0.25, brightness: 0.95)]),
                                       startPoint: .zero, endPoint: CGPoint(x: 0, y: waterY)))
        let tile: CGFloat = 52
        var grid = Path()
        var x: CGFloat = 0
        while x < width { grid.move(to: CGPoint(x: x, y: 0)); grid.addLine(to: CGPoint(x: x, y: waterY)); x += tile }
        var y: CGFloat = 0
        while y < waterY { grid.move(to: CGPoint(x: 0, y: y)); grid.addLine(to: CGPoint(x: width, y: y)); y += tile }
        ctx.stroke(grid, with: .color(.white.opacity(0.7)), lineWidth: 2)
        ctx.emoji("🚿", at: CGPoint(x: width - 60, y: 150), size: 60)
    }

    override func draw(_ ctx: GraphicsContext) {
        // Toys behind the water front so they look half-submerged
        for t in toys where t.heldBy == nil {
            let appear = CGFloat(max(0, Anim.spring(time - t.born, freq: 12, damping: 6)))
            // Phase 5 (ChatGPT): a ticklish ±8° wiggle with a 10 % squash as it lands; calm: none
            let q = Phase5Polish.pose(Phase5Polish.reactions["bath"] ?? .init(), at: calm ? -1 : time - t.landedAt)
            ctx.emoji(t.emoji, at: CGPoint(x: t.x, y: t.y), size: t.size * appear, rotation: t.rot + q.rot, scaleX: q.sx, scaleY: q.sy)
        }

        var water = Path()
        water.move(to: CGPoint(x: 0, y: height))
        for i in 0..<Self.cols { water.addLine(to: CGPoint(x: CGFloat(i) * colW, y: waterY + heights[i])) }
        water.addLine(to: CGPoint(x: width, y: height))
        water.closeSubpath()
        ctx.fill(water, with: .linearGradient(Gradient(colors: [Color(hue: 0.52, saturation: 0.55, brightness: 1).opacity(0.72),
                                                                 Color(hue: 0.58, saturation: 0.8, brightness: 0.8).opacity(0.92)]),
                                              startPoint: CGPoint(x: 0, y: waterY), endPoint: CGPoint(x: 0, y: height)))
        var foam = Path()
        for i in 0..<Self.cols {
            let p = CGPoint(x: CGFloat(i) * colW, y: waterY + heights[i])
            if i == 0 { foam.move(to: p) } else { foam.addLine(to: p) }
        }
        ctx.stroke(foam, with: .color(.white.opacity(0.9)), style: StrokeStyle(lineWidth: 5, lineCap: .round, lineJoin: .round))

        for pb in popping {                                         // stretched to 120 % wide, then pop
            let k = CGFloat(min(1, (time - pb.at) / 0.12))
            ctx.stroke(Path(ellipseIn: CGRect(x: pb.b.p.x - pb.b.r * (1 + 0.2 * k), y: pb.b.p.y - pb.b.r * (1 - 0.1 * k),
                                              width: pb.b.r * 2 * (1 + 0.2 * k), height: pb.b.r * 2 * (1 - 0.1 * k))),
                       with: .color(.white.opacity(0.85)), lineWidth: 2.5)
        }
        for b in bubbles {
            ctx.stroke(Paths.circle(b.p, b.r), with: .color(.white.opacity(0.85)), lineWidth: 2.5)
            ctx.fill(Paths.circle(CGPoint(x: b.p.x - b.r * 0.35, y: b.p.y - b.r * 0.35), b.r * 0.25), with: .color(.white.opacity(0.8)))
        }

        for t in toys where t.heldBy != nil {
            ctx.emoji(t.emoji, at: CGPoint(x: t.x, y: t.y), size: t.size * 1.15, rotation: sin(time * 8) * 0.15)
        }
    }
}
