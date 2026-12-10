import SwiftUI

/// Squishy jelly friends with real soft-body wobble. Poke one and it dents and jiggles with a boing
/// (big jellies sing low, small ones high), tap to make it jump, grab to carry it, fling it to bounce
/// off the walls and squish into its friends. Their eyes follow your finger.
final class JellyGame: MiniGame {
    override var reactsOnQuietPlay: Bool { false }   // reacts at its own counted moments (react() below)
    // RouteAudio: counts real gameplay moments so a rare spoken reaction follows play, never every tap
    private var pokesSinceLine = 0
    private static let n = 28

    private struct Blob {
        var c: CGPoint
        var v: CGVector
        var r: CGFloat
        var offs: [CGFloat]
        var vel: [CGFloat]
        var swatch: Int
        var heldBy: Int?
        var grabOffset: CGVector = .zero
        var pokedAt: Double = -10
        var touchStart: (p: CGPoint, t: Double) = (.zero, 0)
        var lastHeld: (p: CGPoint, t: Double) = (.zero, 0)
        var fingerV: CGVector = .zero
        var lastBoing: Double = -10
    }
    private var boings = SensoryPolish.Gate(perSecond: 4)          // Phase 4: at most 4 boings a second
    /// One boing for jelly i: never twice within 180 ms for the same jelly; pitch follows size (big = low).
    private func boing(_ i: Int, step: Int = 0, volume: Float = 1) {
        guard time - blobs[i].lastBoing >= 0.18, boings.allow(time) else { return }
        blobs[i].lastBoing = time
        play(.wobble(pitch(blobs[i]) + step), volume: volume, minInterval: 0)
    }

    private var blobs: [Blob] = []

    override var wantsTapNotes: Bool { false }
    override var funnyWords: [String] { ["Squishy!", "Jiggle jiggle!", "Wobble!", "Boing!", "Bouncy!"] }
    override var idleHintPoint: CGPoint { blobs.first?.c ?? CGPoint(x: width / 2, y: height * 0.7) }

    private var floorY: CGFloat { height - 60 }

    override func layout(first: Bool) {
        let count = 3 + config.variant % 3
        blobs = (0..<count).map { k in
            let r = rng.cg(58, 96)
            let x = width * (CGFloat(k) + 0.5) / CGFloat(count)
            return Blob(c: CGPoint(x: x, y: floorY - r - rng.cg(0, 200)), v: .zero, r: r,
                        offs: Array(repeating: 0, count: Self.n), vel: Array(repeating: 0, count: Self.n), swatch: k)
        }
    }

    private func pitch(_ b: Blob) -> Int { max(0, 6 - Int((b.r - 50) / 9)) }

    private func dent(_ i: Int, angle phi: Double, amount: CGFloat) {
        let amount = calm ? min(amount, SensoryPolish.jellyCalmDent) : min(amount, blobs[i].r * 0.25)   // up to 25 % (calm 8 pt)
        for k in 0..<Self.n {
            let theta = Double(k) / Double(Self.n) * 2 * .pi
            let d = cos(theta - phi)
            if d > 0 { blobs[i].vel[k] -= amount * CGFloat(pow(d, 3)) * 14 }
            else { blobs[i].vel[k] += amount * CGFloat(-d) * 3 }
        }
    }

    // MARK: Touch

    override func touchBegan(id: Int, at p: CGPoint) {
        if let i = blobs.lastIndex(where: { distance($0.c, p) < $0.r * 1.15 && $0.heldBy == nil }) {
            blobs[i].heldBy = id
            blobs[i].grabOffset = CGVector(dx: p.x - blobs[i].c.x, dy: p.y - blobs[i].c.y)
            blobs[i].pokedAt = time
            blobs[i].touchStart = (p, time)
            blobs[i].lastHeld = (p, time)
            blobs[i].fingerV = .zero
            dent(i, angle: atan2(Double(p.y - blobs[i].c.y), Double(p.x - blobs[i].c.x)), amount: blobs[i].r * 0.3)
            boing(i)
            maybeShout(funnyWords, at: p, chance: 0.25)
            Haptics.tap()
        } else if !calm, let i = blobs.indices.min(by: { distance(blobs[$0].c, p) < distance(blobs[$1].c, p) }) {   // calm: no hopping
            // Tap empty space: the nearest jelly hops toward your finger.
            let dx = p.x - blobs[i].c.x
            blobs[i].v = CGVector(dx: max(-500, min(500, dx * 1.5)), dy: -650)
            blobs[i].pokedAt = time
            dent(i, angle: .pi / 2, amount: blobs[i].r * 0.25)
            boing(i, volume: 0.7)
        }
    }

    override func touchMoved(id: Int, to p: CGPoint) {
        guard let i = blobs.firstIndex(where: { $0.heldBy == id }) else { return }
        let dt = max(time - blobs[i].lastHeld.t, 1.0 / 120)
        let fv = CGVector(dx: (p.x - blobs[i].lastHeld.p.x) / CGFloat(dt), dy: (p.y - blobs[i].lastHeld.p.y) / CGFloat(dt))
        blobs[i].fingerV = CGVector(dx: blobs[i].fingerV.dx * 0.5 + fv.dx * 0.5, dy: blobs[i].fingerV.dy * 0.5 + fv.dy * 0.5)
        blobs[i].lastHeld = (p, time)
    }

    override func touchEnded(id: Int, at p: CGPoint) {
        guard let i = blobs.firstIndex(where: { $0.heldBy == id }) else { return }
        blobs[i].heldBy = nil
        pokesSinceLine += 1
        if pokesSinceLine >= 12 { pokesSinceLine = 0; RouteAudio.shared.react() }
        let moved = distance(p, blobs[i].touchStart.p)
        if moved < 20 {
            if !calm { blobs[i].v = CGVector(dx: rng.cg(-160, 160), dy: -780) }          // calm: no jump
            dent(i, angle: .pi / 2, amount: blobs[i].r * 0.35)
            boing(i, step: 1)
        } else {
            let cap: CGFloat = calm ? 300 : 900                                          // fling capped at 900 pt/s
            blobs[i].v = CGVector(dx: max(-cap, min(cap, blobs[i].fingerV.dx)), dy: max(-cap, min(cap, blobs[i].fingerV.dy)))
        }
    }

    override func touchCancelled(id: Int) {
        if let i = blobs.firstIndex(where: { $0.heldBy == id }) { blobs[i].heldBy = nil }
    }

    // MARK: Physics

    override func update(_ dt: Double) {
        let steps = 2
        let h = dt / Double(steps)
        let fh = CGFloat(h)
        for _ in 0..<steps {
            for i in blobs.indices {
                var b = blobs[i]
                if b.heldBy != nil {
                    let target = CGPoint(x: b.lastHeld.p.x - b.grabOffset.dx, y: b.lastHeld.p.y - b.grabOffset.dy)
                    b.v = CGVector(dx: (target.x - b.c.x) * 14, dy: (target.y - b.c.y) * 14)
                } else {
                    b.v.dy += 1400 * fh
                }
                b.c.x += b.v.dx * fh
                b.c.y += b.v.dy * fh

                var impacts: [(Double, CGFloat)] = []
                if b.c.x - b.r < 0 { b.c.x = b.r; impacts.append((.pi, abs(b.v.dx))); b.v.dx = abs(b.v.dx) * 0.55 }
                if b.c.x + b.r > width { b.c.x = width - b.r; impacts.append((0, abs(b.v.dx))); b.v.dx = -abs(b.v.dx) * 0.55 }
                if b.c.y - b.r < playRect.minY { b.c.y = playRect.minY + b.r; impacts.append((-.pi / 2, abs(b.v.dy))); b.v.dy = abs(b.v.dy) * 0.5 }
                if b.c.y + b.r > floorY {
                    b.c.y = floorY - b.r
                    if b.v.dy > 60 { impacts.append((.pi / 2, b.v.dy)) }
                    b.v.dy = -abs(b.v.dy) * 0.42
                    b.v.dx *= 0.9
                }
                blobs[i] = b
                for (angle, speed) in impacts where speed > 120 {
                    dent(i, angle: angle, amount: min(b.r * 0.35, speed * 0.02))
                    boing(i, volume: Float(min(1, speed / 1200)))
                }

                // Soft-body ring: springs back to round, neighbours smooth each other.
                let n = Self.n
                for k in 0..<n {
                    let l = blobs[i].offs[(k + n - 1) % n]
                    let r = blobs[i].offs[(k + 1) % n]
                    let o = blobs[i].offs[k]
                    let acc = calm ? -900 * o + 90 * (l + r - 2 * o) - 60 * blobs[i].vel[k]   // calm: settles in ~150 ms, no wobble
                                   : -170 * o + 90 * (l + r - 2 * o) - 7 * blobs[i].vel[k]
                    blobs[i].vel[k] += acc * fh
                }
                for k in 0..<n {
                    blobs[i].offs[k] = max(-blobs[i].r * 0.5, min(blobs[i].r * 0.5, blobs[i].offs[k] + blobs[i].vel[k] * fh))
                }
            }

            // Jelly vs jelly
            for i in blobs.indices {
                for j in blobs.indices where j > i {
                    let dx = blobs[j].c.x - blobs[i].c.x
                    let dy = blobs[j].c.y - blobs[i].c.y
                    let d = max(0.001, hypot(dx, dy))
                    let overlap = blobs[i].r + blobs[j].r - d
                    guard overlap > 0 else { continue }
                    let nx = dx / d, ny = dy / d
                    if blobs[i].heldBy == nil { blobs[i].c.x -= nx * overlap * 0.5; blobs[i].c.y -= ny * overlap * 0.5 }
                    if blobs[j].heldBy == nil { blobs[j].c.x += nx * overlap * 0.5; blobs[j].c.y += ny * overlap * 0.5 }
                    let rel = (blobs[j].v.dx - blobs[i].v.dx) * nx + (blobs[j].v.dy - blobs[i].v.dy) * ny
                    if rel < 0 {
                        let imp = -rel * 0.8
                        blobs[i].v.dx -= nx * imp * 0.5; blobs[i].v.dy -= ny * imp * 0.5
                        blobs[j].v.dx += nx * imp * 0.5; blobs[j].v.dy += ny * imp * 0.5
                        let a = atan2(Double(ny), Double(nx))
                        dent(i, angle: a, amount: min(20, imp * 0.03))
                        dent(j, angle: a + .pi, amount: min(20, imp * 0.03))
                        if imp > 200 { boing(j, volume: 0.5) }
                    }
                }
            }
        }
    }

    // MARK: Draw

    // MARK: ChatGPT jelly skins (final_assets.txt: "USE as a texture on the soft-body mesh, existing eyes on top")
    // The live soft-body ring stays the jelly: shape, hit area (b.c / b.r), dents, eyes and mouth are unchanged. The
    // skin only recolours it with the picture's own jelly colours, adds plush stitching that follows the same
    // deforming ring, and rides the picture's own topping (cut from the approved picture, faded into the jelly) on the
    // ring's top point, tilting and squashing with it. Missing toppings fall back to the original palette jelly.
    struct Skin { let topping: String; let light: Color; let mid: Color; let dark: Color }
    static let skins: [Skin] = [
        Skin(topping: "jelly_topping_mint", light: Color(red: 223 / 255, green: 252 / 255, blue: 202 / 255),
             mid: Color(red: 144 / 255, green: 242 / 255, blue: 165 / 255), dark: Color(red: 84 / 255, green: 190 / 255, blue: 120 / 255)),
        Skin(topping: "jelly_topping_peach", light: Color(red: 255 / 255, green: 214 / 255, blue: 195 / 255),
             mid: Color(red: 253 / 255, green: 179 / 255, blue: 141 / 255), dark: Color(red: 222 / 255, green: 128 / 255, blue: 92 / 255)),
        Skin(topping: "jelly_topping_lavender", light: Color(red: 251 / 255, green: 205 / 255, blue: 254 / 255),
             mid: Color(red: 229 / 255, green: 157 / 255, blue: 248 / 255), dark: Color(red: 176 / 255, green: 108 / 255, blue: 204 / 255)),
    ]
    static func skin(for swatch: Int) -> Skin { skins[((swatch % skins.count) + skins.count) % skins.count] }
    /// The ring's top point (index 3n/4 is straight up on screen), its surface tilt and how stretched it is there.
    static func topPose(c: CGPoint, r: CGFloat, offs: [CGFloat]) -> (p: CGPoint, tilt: Double, stretch: CGFloat) {
        let n = offs.count, k = n * 3 / 4
        func pt(_ i: Int) -> CGPoint {
            let theta = Double(i) / Double(n) * 2 * .pi, rr = r + offs[(i + n) % n]
            return CGPoint(x: c.x + CGFloat(cos(theta)) * rr, y: c.y + CGFloat(sin(theta)) * rr)
        }
        let a = pt(k - 1), b = pt(k + 1)
        return (pt(k), atan2(Double(b.y - a.y), Double(b.x - a.x)), max(0.8, min(1.2, (r + offs[k]) / r)))
    }

    private func outline(_ b: Blob, scale: CGFloat = 1) -> Path {
        let n = Self.n
        let pts: [CGPoint] = (0..<n).map { k in
            let theta = Double(k) / Double(n) * 2 * .pi
            let rr = (b.r + b.offs[k]) * scale
            return CGPoint(x: b.c.x + CGFloat(cos(theta)) * rr, y: b.c.y + CGFloat(sin(theta)) * rr)
        }
        var path = Path()
        func mid(_ a: CGPoint, _ c: CGPoint) -> CGPoint { CGPoint(x: (a.x + c.x) / 2, y: (a.y + c.y) / 2) }
        path.move(to: mid(pts[n - 1], pts[0]))
        for k in 0..<n {
            path.addQuadCurve(to: mid(pts[k], pts[(k + 1) % n]), control: pts[k])
        }
        path.closeSubpath()
        return path
    }

    override func draw(_ ctx: GraphicsContext) {
        ctx.fill(Path(CGRect(x: 0, y: floorY, width: width, height: height - floorY)), with: .color(palette.foreground.opacity(0.12)))
        ctx.stroke(Path { $0.move(to: CGPoint(x: 0, y: floorY)); $0.addLine(to: CGPoint(x: width, y: floorY)) },
                   with: .color(palette.foreground.opacity(0.3)), lineWidth: 3)

        for b in blobs {
            let sw = palette.swatch(b.swatch)
            let heightAbove = max(0, floorY - (b.c.y + b.r))
            let sh = max(0.3, 1 - heightAbove / 400)
            ctx.fill(Path(ellipseIn: CGRect(x: b.c.x - b.r * sh, y: floorY - 8, width: 2 * b.r * sh, height: 16)), with: .color(.black.opacity(0.18 * Double(sh))))

            let shape = outline(b)
            let skin = Self.skin(for: b.swatch)
            if ArtImageCache.has(skin.topping) {
                ctx.fill(shape, with: .radialGradient(Gradient(colors: [skin.light, skin.mid, skin.dark]),
                                                      center: CGPoint(x: b.c.x - b.r * 0.35, y: b.c.y - b.r * 0.4), startRadius: 0, endRadius: b.r * 1.6))
                ctx.stroke(shape, with: .color(skin.dark), lineWidth: 3)
                ctx.stroke(outline(b, scale: 0.86), with: .color(Color(red: 1, green: 0.86, blue: 0.45).opacity(0.85)),   // plush stitching
                           style: StrokeStyle(lineWidth: max(2, b.r * 0.035), lineCap: .round, dash: [b.r * 0.1, b.r * 0.08]))
                let top = Self.topPose(c: b.c, r: b.r, offs: b.offs)
                let side = b.r * 1.2, h = side * 0.47
                ctx.art(skin.topping, at: CGPoint(x: top.p.x + CGFloat(sin(top.tilt)) * h * 0.3, y: top.p.y - CGFloat(cos(top.tilt)) * h * 0.3),
                        size: side, rotation: top.tilt, scaleY: top.stretch)
            } else {
                ctx.fill(shape, with: .radialGradient(Gradient(colors: [sw.lighter(0.35), sw.color, sw.darker(0.15)]),
                                                      center: CGPoint(x: b.c.x - b.r * 0.35, y: b.c.y - b.r * 0.4), startRadius: 0, endRadius: b.r * 1.6))
                ctx.stroke(shape, with: .color(sw.darker(0.25)), lineWidth: 3)
            }
            ctx.fill(Path(ellipseIn: CGRect(x: b.c.x - b.r * 0.55, y: b.c.y - b.r * 0.7, width: b.r * 0.45, height: b.r * 0.25)), with: .color(.white.opacity(0.55)))

            // Eyes look at the finger
            let look = lastTouchPoint ?? CGPoint(x: width / 2, y: height / 2)
            let laughing = time - b.pokedAt < 0.9
            for side in [-1.0, 1.0] {
                let e = CGPoint(x: b.c.x + CGFloat(side) * b.r * 0.3, y: b.c.y - b.r * 0.12)
                let er = b.r * 0.17
                if laughing {
                    var arc = Path()
                    arc.move(to: CGPoint(x: e.x - er, y: e.y + er * 0.2))
                    arc.addQuadCurve(to: CGPoint(x: e.x + er, y: e.y + er * 0.2), control: CGPoint(x: e.x, y: e.y - er * 1.1))
                    ctx.stroke(arc, with: .color(Color(white: 0.1)), style: StrokeStyle(lineWidth: 4, lineCap: .round))
                } else {
                    ctx.fill(Paths.circle(e, er), with: .color(.white))
                    let a = atan2(Double(look.y - e.y), Double(look.x - e.x))
                    let pp = CGPoint(x: e.x + CGFloat(cos(a)) * er * 0.45, y: e.y + CGFloat(sin(a)) * er * 0.45)
                    ctx.fill(Paths.circle(pp, er * 0.5), with: .color(Color(white: 0.08)))
                }
            }
            var mouth = Path()
            mouth.move(to: CGPoint(x: b.c.x - b.r * 0.22, y: b.c.y + b.r * 0.2))
            mouth.addQuadCurve(to: CGPoint(x: b.c.x + b.r * 0.22, y: b.c.y + b.r * 0.2), control: CGPoint(x: b.c.x, y: b.c.y + b.r * (laughing ? 0.62 : 0.45)))
            if laughing {
                mouth.closeSubpath()
                ctx.fill(mouth, with: .color(Color(white: 0.1)))
            } else {
                ctx.stroke(mouth, with: .color(Color(white: 0.1)), style: StrokeStyle(lineWidth: 4, lineCap: .round))
            }
        }
    }
}
