import SwiftUI

/// The signature flush game (the app's original signature game). Tap anywhere to drop a poop (or a friend) that tumbles with real
/// physics. Grab and throw them. Land one in the toilet for a PLOP and a splash. Pull the handle (or tap
/// the tank) and everything in the bowl swirls down a whirlpool: "Bye bye poopy!"
final class FlushGame: MiniGame {
    private struct Item {
        var p: CGPoint
        var v: CGVector
        var emoji: String
        var rot: Double
        var spin: Double
        var size: CGFloat
        var inBowl = false
        var heldBy: Int?
        var grabbedAt: Double = 0
        var phase: Double
        var flushFrom: (angle: Double, radius: CGFloat)?
        var landedAt: Double = -10                                  // Phase 4: squash on landing
    }

    private var items: [Item] = []
    private var flushStart: Double?
    private var fullWarned = false
    private var heldHistory: [Int: (p: CGPoint, t: Double)] = [:]
    private var splashes = SensoryPolish.Gate(perSecond: 3)        // Phase 4: at most 3 splashes a second
    private var handlePressedAt = -10.0
    private static let whirl: Double = 1.2                          // the whirlpool finishes in 1,200 ms

    override var wantsBuddies: Bool { false }
    override var funnyWords: [String] { ["Plop!", "Poopy!", "Uh-oh!", "Stinky!", "Eww!", "Toot toot!", "Splat!"] }
    override var idleHintPoint: CGPoint { handle }

    // Geometry
    private var bowlCenter: CGPoint { CGPoint(x: width / 2, y: height * 0.7) }
    private var bowlRX: CGFloat { min(width * 0.34, 190) }
    private var bowlRY: CGFloat { bowlRX * 0.32 }
    private var tankRect: CGRect {
        let w = bowlRX * 1.35
        return CGRect(x: width / 2 - w / 2, y: bowlCenter.y - bowlRX * 1.45, width: w, height: bowlRX * 0.95)
    }
    private var handle: CGPoint { CGPoint(x: tankRect.maxX - 26, y: tankRect.minY + 30) }
    private var floorY: CGFloat { height - 40 }
    private var flushing: Bool { flushStart != nil }

    override func layout(first: Bool) {
        guard first else { return }
        if LaunchOptions.demo {
            for k in 0..<3 { addItem(at: CGPoint(x: bowlCenter.x - 60 + CGFloat(k) * 60, y: bowlCenter.y), inBowl: true) }
            addItem(at: CGPoint(x: width * 0.3, y: height * 0.3), inBowl: false)
        }
    }

    private func addItem(at p: CGPoint, inBowl: Bool) {
        let emoji = rng.chance(0.7) ? EmojiArt.poo : randomCharacter()
        items.append(Item(p: p, v: CGVector(dx: rng.cg(-60, 60), dy: -rng.cg(40, 160)), emoji: emoji,
                          rot: rng.range(-0.4, 0.4), spin: calm ? 0 : rng.range(-3, 3), size: rng.cg(58, 74),
                          inBowl: inBowl, phase: rng.range(0, 6.28)))
        if items.count > 14, let i = items.firstIndex(where: { !$0.inBowl && $0.heldBy == nil }) { items.remove(at: i) }
    }

    // MARK: Touch

    override func touchBegan(id: Int, at p: CGPoint) {
        if distance(p, handle) < 60 || tankRect.insetBy(dx: -10, dy: -10).contains(p) {
            handlePressedAt = time                                  // the handle dips 6 pt at once
            flush()
            return
        }
        if let i = items.lastIndex(where: { $0.heldBy == nil && !$0.inBowl && $0.flushFrom == nil && distance($0.p, p) < $0.size * 0.75 }) {
            items[i].heldBy = id
            items[i].grabbedAt = time
            heldHistory[id] = (p, time)
            play(.plop(i), volume: 0.6)
            maybeShout(["Got it!", "Wheee!", "Up we go!"], at: p, chance: 0.25)
            return
        }
        addItem(at: p, inBowl: false)
        Sfx.fx(.toot, volume: 0.8, minInterval: 0.12)
        maybeShout(funnyWords, at: p, chance: 0.2)
    }

    override func touchMoved(id: Int, to p: CGPoint) {
        guard let i = items.firstIndex(where: { $0.heldBy == id }) else { return }
        if let h = heldHistory[id] {
            let dt = max(time - h.t, 1.0 / 120)
            items[i].v = CGVector(dx: (p.x - h.p.x) / CGFloat(dt), dy: (p.y - h.p.y) / CGFloat(dt))
        }
        heldHistory[id] = (p, time)
        items[i].p = p
    }

    override func touchEnded(id: Int, at p: CGPoint) { release(id) }
    override func touchCancelled(id: Int) { release(id) }

    private func release(_ id: Int) {
        heldHistory[id] = nil
        guard let i = items.firstIndex(where: { $0.heldBy == id }) else { return }
        items[i].heldBy = nil
        items[i].v.dx = max(-1400, min(1400, items[i].v.dx))
        items[i].v.dy = max(-1400, min(1400, items[i].v.dy))
        items[i].spin = calm ? 0 : Double(items[i].v.dx) / 120
    }

    private func flush() {
        guard !flushing else { return }
        flushStart = time
        fullWarned = false
        play(.flush)
        shake(0.4)
        Haptics.thump()
        let inBowl = items.indices.filter { items[$0].inBowl }
        for i in inBowl {
            let dx = items[i].p.x - bowlCenter.x
            let dy = (items[i].p.y - bowlCenter.y) * bowlRX / bowlRY
            items[i].flushFrom = (atan2(Double(dy), Double(dx)), min(bowlRX * 0.8, hypot(dx, dy)))
        }
        shout(inBowl.isEmpty ? ["Flush!", "Whoooosh!"] : ["Bye bye poopy!", "Whoooosh!", "Down it goes!"], at: CGPoint(x: width / 2, y: tankRect.minY))
    }

    // MARK: Physics

    override func update(_ dt: Double) {
        let fdt = CGFloat(dt)
        let rimY = bowlCenter.y - bowlRY * 0.25
        for i in items.indices {
            if items[i].heldBy != nil { items[i].rot += (0 - items[i].rot) * 0.2; continue }
            if let from = items[i].flushFrom, let start = flushStart {
                let u = min(1, (time - start) / Self.whirl)
                let a = from.angle + (calm ? 0 : u * 14)                 // calm: no swirl, it just fades away
                let r = from.radius * CGFloat(1 - u)
                items[i].p = CGPoint(x: bowlCenter.x + CGFloat(cos(a)) * r, y: bowlCenter.y + CGFloat(sin(a)) * r * bowlRY / bowlRX)
                if !calm { items[i].rot += 12 * dt }
                continue
            }
            if items[i].inBowl {
                // Bob on the water and drift inside the bowl.
                let p = items[i].p
                let t = time * 0.8 + items[i].phase
                let target = CGPoint(x: bowlCenter.x + CGFloat(sin(t)) * bowlRX * 0.45, y: bowlCenter.y + CGFloat(sin(time * 2.4 + items[i].phase)) * 4)
                items[i].p = CGPoint(x: p.x + (target.x - p.x) * 0.02, y: p.y + (target.y - p.y) * 0.1)
                items[i].rot = sin(time * 2 + items[i].phase) * 0.15
                continue
            }
            var it = items[i]
            let prevY = it.p.y
            it.v.dy += 1300 * fdt
            it.p.x += it.v.dx * fdt
            it.p.y += it.v.dy * fdt
            it.rot += it.spin * dt
            let half = it.size / 2
            if it.p.x < half { it.p.x = half; it.v.dx = abs(it.v.dx) * 0.6; bonk(it.p) }
            if it.p.x > width - half { it.p.x = width - half; it.v.dx = -abs(it.v.dx) * 0.6; bonk(it.p) }
            if it.p.y < half + 40 { it.p.y = half + 40; it.v.dy = abs(it.v.dy) * 0.5 }

            let dx = it.p.x - bowlCenter.x
            // Falling into the bowl opening from above → plop!
            if prevY < rimY, it.p.y >= rimY, abs(dx) < bowlRX * 0.8, it.v.dy > 0 {
                it.inBowl = true
                it.p.y = bowlCenter.y
                it.v = .zero
                it.landedAt = time
                splash(at: CGPoint(x: it.p.x, y: bowlCenter.y))
                items[i] = it
                continue
            }
            // Bounce off the bowl's outside (rim + body) and the tank.
            if abs(dx) < bowlRX * 1.05, it.p.y > rimY, it.p.y < floorY - half {
                it.p.x = bowlCenter.x + (dx < 0 ? -1 : 1) * bowlRX * 1.05
                it.v.dx = (dx < 0 ? -1 : 1) * max(abs(it.v.dx), 120) * 0.6
            }
            if tankRect.contains(it.p), it.v.dy > 0 {
                it.p.y = tankRect.minY - half * 0.2
                it.v.dy = -abs(it.v.dy) * 0.45
                bonk(it.p)
            }
            if it.p.y > floorY - half {
                it.p.y = floorY - half
                if it.v.dy > 250 { bonk(it.p); it.landedAt = time }
                it.v.dy = -abs(it.v.dy) * 0.45
                it.v.dx *= 0.85
                it.spin *= 0.7
            }
            items[i] = it
        }

        if let start = flushStart, time - start > Self.whirl + 0.1 {
            let flushedAny = items.contains { $0.flushFrom != nil }
            items.removeAll { $0.flushFrom != nil }
            flushStart = nil
            if flushedAny {
                play(.tada)
                confetti(at: bowlCenter, count: 40, power: 1.2)
                shout(["All gone!", "Flushed!", "Yay! Clean!"], at: CGPoint(x: width / 2, y: tankRect.minY - 20))
            }
        }

        let inBowl = items.filter { $0.inBowl && $0.flushFrom == nil }.count
        if inBowl >= 5, !fullWarned, !flushing {
            fullWarned = true
            shake(0.5)
            shout(["It's full!", "Flush it!", "Uh-oh! Full!"], at: CGPoint(x: width / 2, y: tankRect.minY))
        }
    }

    private func bonk(_ p: CGPoint) {
        play(.boing, volume: 0.45, minInterval: 0.12)
        sparkles(at: p, count: 4, color: .white, spread: 90)
    }

    private func splash(at p: CGPoint) {
        if splashes.allow(time) { play(.plop(rng.int(0..<5))); play(.splash(rng.int(0..<4)), volume: 0.6, minInterval: 0) }
        for _ in 0..<(calm ? 0 : 14) {                              // calm: no flying droplets
            particles.add(Particle(kind: .dot, p: p, v: CGVector(dx: .random(in: -180...180), dy: .random(in: -420 ... -160)),
                                   life: 0.7, size: .random(in: 7...12), color: Color(hue: 0.55, saturation: 0.6, brightness: 1),
                                   rotation: 0, spin: 0, gravity: 1100))
        }
        maybeShout(["Plop!", "Splash!", "In the potty!", "Yay!"], at: p, chance: 0.5)
        Haptics.tap()
    }

    // MARK: Drawing

    override func drawBackground(_ ctx: GraphicsContext) {
        let wall = CGRect(x: 0, y: 0, width: width, height: floorY)
        let h = palette.roomHue
        ctx.fill(Path(wall), with: .linearGradient(Gradient(colors: [Color(hue: h, saturation: 0.18, brightness: 1), Color(hue: h, saturation: 0.28, brightness: 0.95)]),
                                                    startPoint: .zero, endPoint: CGPoint(x: 0, y: floorY)))
        let tile: CGFloat = 46
        var grid = Path()
        var x: CGFloat = 0
        while x < width { grid.move(to: CGPoint(x: x, y: 0)); grid.addLine(to: CGPoint(x: x, y: floorY)); x += tile }
        var y: CGFloat = 0
        while y < floorY { grid.move(to: CGPoint(x: 0, y: y)); grid.addLine(to: CGPoint(x: width, y: y)); y += tile }
        ctx.stroke(grid, with: .color(.white.opacity(0.6)), lineWidth: 2)
        ctx.fill(Path(CGRect(x: 0, y: floorY, width: width, height: height - floorY)),
                 with: .color(Color(hue: h, saturation: 0.3, brightness: 0.85)))
    }

    override func draw(_ ctx: GraphicsContext) {
        let b = bowlCenter
        let porcelain = Color(white: 0.98)
        let shadeC = Color(white: 0.84)
        let flushU = flushStart.map { min(1, (time - $0) / Self.whirl) }
        let wobble = flushU.map { CGFloat(sin($0 * 40)) * 3 * CGFloat(1 - $0) } ?? 0

        var c = ctx
        c.translateBy(x: wobble, y: 0)

        // Tank with a happy face.
        let tank = tankRect
        c.fill(Path(roundedRect: tank.offsetBy(dx: 0, dy: 6), cornerRadius: 22), with: .color(.black.opacity(0.12)))
        c.fill(Path(roundedRect: tank, cornerRadius: 22), with: .linearGradient(Gradient(colors: [porcelain, shadeC]), startPoint: CGPoint(x: tank.minX, y: 0), endPoint: CGPoint(x: tank.maxX, y: 0)))
        c.fill(Path(roundedRect: CGRect(x: tank.minX - 8, y: tank.minY - 6, width: tank.width + 16, height: 18), cornerRadius: 9), with: .color(porcelain))
        c.cuteFace(at: CGPoint(x: tank.midX - 10, y: tank.midY + 6), radius: tank.height * 0.32, laughing: flushing,
                   blink: (time.truncatingRemainder(dividingBy: 4.1)) < 0.12)
        // Handle lever
        let h = handle
        let leverAngle = calm ? 0 : (flushU.map { -0.6 * sin(Double.pi * min(1, $0 * 3)) } ?? 0)
        let dip = time - handlePressedAt < 0.15 ? 6 * CGFloat(1 - (time - handlePressedAt) / 0.15) : 0   // 6 pt dip, back in 150 ms
        var lc = c
        lc.translateBy(x: h.x, y: h.y + dip)
        lc.rotate(by: .radians(leverAngle))
        // ChatGPT's chunky plush handle (its round base on the pivot, the knob out to the left); drawn lever as fallback
        if !lc.art("sensory_flush_handle", at: CGPoint(x: -14, y: 0), size: 64, scaleX: -1, shadow: nil) {
            lc.fill(Path(roundedRect: CGRect(x: -34, y: -6, width: 40, height: 12), cornerRadius: 6), with: .color(Color(white: 0.7)))
            lc.fill(Paths.circle(.zero, 9), with: .color(Color(white: 0.6)))
        }
        if !flushing, time.truncatingRemainder(dividingBy: 3) < 0.5 {
            c.stroke(Paths.circle(h, 22 + CGFloat(time.truncatingRemainder(dividingBy: 0.5)) * 40), with: .color(.white.opacity(0.7)), lineWidth: 3)
        }

        // Pedestal + bowl body
        var ped = Path()
        ped.move(to: CGPoint(x: b.x - bowlRX * 0.45, y: b.y + bowlRY))
        ped.addLine(to: CGPoint(x: b.x + bowlRX * 0.45, y: b.y + bowlRY))
        ped.addLine(to: CGPoint(x: b.x + bowlRX * 0.35, y: floorY + 4))
        ped.addLine(to: CGPoint(x: b.x - bowlRX * 0.35, y: floorY + 4))
        ped.closeSubpath()
        c.fill(ped, with: .color(shadeC))
        let body = Path(ellipseIn: CGRect(x: b.x - bowlRX * 1.08, y: b.y - bowlRY * 1.1, width: bowlRX * 2.16, height: bowlRY * 4.2))
        c.fill(body, with: .linearGradient(Gradient(colors: [porcelain, shadeC]), startPoint: CGPoint(x: b.x, y: b.y), endPoint: CGPoint(x: b.x, y: b.y + bowlRY * 3)))
        // Rim + water
        let rim = Path(ellipseIn: CGRect(x: b.x - bowlRX * 1.08, y: b.y - bowlRY * 1.1, width: bowlRX * 2.16, height: bowlRY * 2.2))
        c.fill(rim, with: .color(porcelain))
        c.stroke(rim, with: .color(shadeC), lineWidth: 3)
        let water = Path(ellipseIn: CGRect(x: b.x - bowlRX * 0.86, y: b.y - bowlRY * 0.8, width: bowlRX * 1.72, height: bowlRY * 1.6))
        c.fill(water, with: .radialGradient(Gradient(colors: [Color(hue: 0.55, saturation: 0.7, brightness: flushing ? 0.6 : 0.85), Color(hue: 0.56, saturation: 0.5, brightness: 1)]),
                                            center: b, startRadius: 0, endRadius: bowlRX))
        if let u = flushU, !calm {                                   // calm: the water simply goes darker for a moment
            var wc = c
            wc.clip(to: water)
            for k in 0..<4 {
                var spiral = Path()
                for s in 0...30 {
                    let f = Double(s) / 30
                    let a = Double(k) * .pi / 2 + f * 4 - u * 30
                    let r = bowlRX * 0.85 * CGFloat(1 - f)
                    let pt = CGPoint(x: b.x + CGFloat(cos(a)) * r, y: b.y + CGFloat(sin(a)) * r * bowlRY / bowlRX)
                    if s == 0 { spiral.move(to: pt) } else { spiral.addLine(to: pt) }
                }
                wc.stroke(spiral, with: .color(.white.opacity(0.75)), style: StrokeStyle(lineWidth: 5, lineCap: .round))
            }
        }

        // Items (in-bowl ones first so falling ones are in front)
        for it in items where it.inBowl || it.flushFrom != nil {
            let shrink = it.flushFrom != nil ? CGFloat(1 - min(1, (time - (flushStart ?? time)) / Self.whirl)) : 1
            let land = SensoryPolish.flushLand.scale(at: time - it.landedAt)
            c.emoji(it.emoji, at: it.p, size: it.size * 0.8 * shrink, rotation: it.rot, scaleX: land.width, scaleY: land.height)
        }
        for it in items where !it.inBowl && it.flushFrom == nil {
            if it.heldBy == nil {
                ctx.fill(Path(ellipseIn: CGRect(x: it.p.x - it.size * 0.35, y: floorY - 6, width: it.size * 0.7, height: 10)),
                         with: .color(.black.opacity(0.1)))
            }
            let squash: CGFloat = it.heldBy != nil ? 1.12 : 1
            let land = calm ? CGSize(width: 1, height: 1) : SensoryPolish.flushLand.scale(at: time - it.landedAt)   // 125 % × 70 % on landing
            ctx.emoji(it.emoji, at: it.p, size: it.size, rotation: it.rot, scaleX: squash * land.width, scaleY: squash * land.height)
        }
    }
}
