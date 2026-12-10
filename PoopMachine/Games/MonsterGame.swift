import SwiftUI

/// A big, fluffy, googly-eyed monster whose eyes follow the child's finger. Drag (or just tap) food
/// into its mouth: CHOMP, crumbs, "Yummy!". It spits out broccoli ("Yuck!"), giggles when its tummy
/// is tickled, grows a little with every bite, and after six snacks lets out a giant BURP.
final class MonsterGame: MiniGame {
    private struct Food {
        var p: CGPoint
        var home: CGPoint
        var emoji: String
        var heldBy: Int?
        var flightFrom: CGPoint?
        var flightStart: Double = 0
        var born: Double
        var phase: Double
        var spit: CGVector?
    }

    private var foods: [Food] = []
    private var pending: [(at: Double, home: CGPoint)] = []
    private var mouthOpen: CGFloat = 0.3
    private var chompAt = -10.0
    private var tickleAt = -10.0
    private var yuckAt = -10.0
    private var burpAt: Double?
    private var grow: CGFloat = 1
    private var eaten = 0
    private let furSwatch: Int
    private let menu = ["🍪", "🍕", "🍩", "🍓", "🧁", "🍌", "🍉", "🍎", "🍦", "🥦", "🧀", "🍔"]

    override init(config: GameConfig) {
        furSwatch = config.variant % 8
        super.init(config: config)
    }

    override var funnyWords: [String] { ["Yummy!", "Num num num!", "Hungry!", "Feed me!", "More please!"] }
    override var idleHintPoint: CGPoint { foods.first?.p ?? CGPoint(x: width / 2, y: height * 0.8) }

    private var center: CGPoint { CGPoint(x: width / 2, y: height * 0.42) }
    private var radius: CGFloat { min(width * 0.34, height * 0.2) * grow }
    private var mouth: CGPoint { CGPoint(x: center.x, y: center.y + radius * 0.32) }

    override func layout(first: Bool) {
        foods.removeAll()
        pending.removeAll()
        for k in 0..<5 { spawnFood(home: homeSpot(k)) }
    }

    private func homeSpot(_ k: Int) -> CGPoint {
        let cols: [CGFloat] = [0.14, 0.38, 0.62, 0.86, 0.5]
        let rows: [CGFloat] = [0.78, 0.86, 0.78, 0.86, 0.93]
        return CGPoint(x: width * cols[k % 5], y: min(height * rows[k % 5], height - 60))
    }

    private func spawnFood(home: CGPoint) {
        let emoji = rng.chance(0.15) ? "🥦" : rng.pick(menu.filter { $0 != "🥦" })
        foods.append(Food(p: home, home: home, emoji: emoji, born: time, phase: rng.range(0, 6.28)))
    }

    // MARK: Touch

    override func touchBegan(id: Int, at p: CGPoint) {
        if let i = foods.lastIndex(where: { $0.heldBy == nil && $0.flightFrom == nil && $0.spit == nil && distance($0.p, p) < 56 }) {
            foods[i].heldBy = id
            play(.pop(i), volume: 0.6)
            return
        }
        if distance(p, center) < radius {
            tickleAt = time
            play(.giggle(rng.int(0..<4)))
            shake(0.2)
            shout(["Hee hee!", "That tickles!", "Ha ha ha!", "Tickle tickle!"], at: CGPoint(x: center.x, y: center.y - radius))
        }
    }

    override func touchMoved(id: Int, to p: CGPoint) {
        guard let i = foods.firstIndex(where: { $0.heldBy == id }) else { return }
        foods[i].p = p
        if distance(p, mouth) < radius * 0.55 { eat(i) }
    }

    override func touchEnded(id: Int, at p: CGPoint) {
        guard let i = foods.firstIndex(where: { $0.heldBy == id }) else { return }
        foods[i].heldBy = nil
        // A tap (or a drop anywhere) sends the snack flying into the mouth: toddler-proof.
        foods[i].flightFrom = foods[i].p
        foods[i].flightStart = time
        play(.whistle(i), volume: 0.4)
    }

    override func touchCancelled(id: Int) {
        if let i = foods.firstIndex(where: { $0.heldBy == id }) { foods[i].heldBy = nil }
    }

    private func eat(_ i: Int) {
        let food = foods.remove(at: i)
        pending.append((time + 1.0, food.home))
        if food.emoji == "🥦" {
            yuckAt = time
            var spat = food
            spat.p = mouth
            spat.spit = CGVector(dx: rng.chance(0.5) ? 420 : -420, dy: -620)
            spat.born = time
            foods.append(spat)
            play(.toot(3))
            shout(["Yuck! Broccoli!", "Bleh!", "No thank you!"], at: CGPoint(x: center.x, y: center.y - radius))
            return
        }
        chompAt = time
        Sfx.fx(.gulp, volume: 0.7, minInterval: 0.4)          // ChatGPT's original gulp (synth fallback)
        eaten += 1
        grow = min(1.3, grow + 0.05)
        play(.chomp)
        Haptics.thump()
        for _ in 0..<12 {
            particles.add(Particle(kind: .dot, p: mouth, v: CGVector(dx: .random(in: -160...160), dy: .random(in: -260 ... -40)),
                                   life: 0.6, size: .random(in: 6...10), color: Color(hue: 0.08, saturation: 0.6, brightness: 0.75),
                                   rotation: 0, spin: 0, gravity: 900))
        }
        shout(["Yummy!", "Num num num!", "Delicious!", "Mmmm!", "More please!"], at: CGPoint(x: center.x, y: center.y - radius))
        if eaten % 6 == 0 { burpAt = time + 0.8 }
    }

    // MARK: Update

    override func update(_ dt: Double) {
        for i in foods.indices.reversed() {
            if let v = foods[i].spit {
                var f = foods[i]
                f.spit = CGVector(dx: v.dx, dy: v.dy + 1200 * CGFloat(dt))
                f.p.x += v.dx * CGFloat(dt)
                f.p.y += v.dy * CGFloat(dt)
                if f.p.y > height + 60 || f.p.x < -60 || f.p.x > width + 60 { foods.remove(at: i); continue }
                foods[i] = f
                continue
            }
            if let from = foods[i].flightFrom {
                let u = min(1, (time - foods[i].flightStart) / 0.45)
                let e = CGFloat(Anim.easeOut(u))
                let arc = CGFloat(sin(u * .pi)) * 90
                foods[i].p = CGPoint(x: from.x + (mouth.x - from.x) * e, y: from.y + (mouth.y - from.y) * e - arc)
                if u >= 1 { eat(i) }
                continue
            }
            if foods[i].heldBy == nil {
                let h = foods[i].home
                foods[i].p = CGPoint(x: h.x, y: h.y + CGFloat(sin(time * 2 + foods[i].phase)) * 6)
            }
        }
        let due = pending.filter { $0.at <= time }
        pending.removeAll { $0.at <= time }
        for d in due { spawnFood(home: d.home) }

        if let b = burpAt, time >= b {
            burpAt = nil
            play(.burp)
            shake(0.7)
            confetti(at: mouth, count: 40, power: 1.3)
            shout(["BUUURP!", "Excuse me!", "Oops! Burp!"], at: CGPoint(x: center.x, y: center.y - radius * 1.1))
            grow = 1
        }

        let wantsOpen = foods.contains { $0.heldBy != nil || $0.flightFrom != nil }
        let target: CGFloat = wantsOpen ? 1 : (time - yuckAt < 0.6 ? 0.7 : 0.25 + 0.08 * CGFloat(sin(time * 3)))
        mouthOpen += (target - mouthOpen) * CGFloat(min(1, 10 * dt))
    }

    // MARK: Draw

    override func draw(_ ctx: GraphicsContext) {
        let sw = palette.swatch(furSwatch)
        let chomp = calm ? 0 : CGFloat(Anim.bounce(time - chompAt, freq: 22, damping: 7))
        let tickle = calm ? 0 : CGFloat(Anim.bounce(time - tickleAt, freq: 18, damping: 4))
        let breathe = calm ? 0 : CGFloat(sin(time * 2)) * 0.02
        // Phase 5 (ChatGPT): a swallowed snack puffs the cheeks to 118 % wide with two 8 % chewing pulses over 500 ms,
        // and the belly swells 6 %. Calm: a still, satisfied face (no chewing pulses).
        let tc = time - chompAt
        let cheeks = calm ? 1 : ClassicArt.squash(tc, sx: 1.18, sy: 1, duration: 0.5).width * ClassicArt.pulse(tc, amount: 0.08, count: 2, duration: 0.5)
        let belly: CGFloat = calm ? 1 : 1 + 0.06 * CGFloat(tc >= 0 && tc < 0.5 ? sin(tc / 0.5 * .pi) : 0)
        let R = radius
        let c = center

        var m = ctx
        m.translateBy(x: c.x, y: c.y + R)
        m.scaleBy(x: (1 + breathe + chomp * 0.08 + tickle * 0.05) * cheeks, y: 1 - breathe - chomp * 0.1 + tickle * 0.06)
        m.rotate(by: .radians(Double(tickle) * 0.08))
        m.translateBy(x: 0, y: -R)

        // ChatGPT's plush Monster Munch: open-mouthed and hungry, then puffed cheeks while it chews (the drawn monster
        // stays as the fallback).
        let chewing = time - chompAt < 0.6
        let drewArt = m.art(chewing ? "monster_chewing" : "monster_hungry", at: CGPoint(x: 0, y: R * 0.05), size: R * 2.5,
                            scaleY: belly, shadow: ClassicArt.contact)
        if !drewArt {
        // Feet
        for side in [-1.0, 1.0] {
            m.fill(Path(ellipseIn: CGRect(x: CGFloat(side) * R * 0.45 - R * 0.28, y: R * 0.82, width: R * 0.56, height: R * 0.3)), with: .color(sw.darker(0.15)))
        }
        // Horns
        for side in [-1.0, 1.0] {
            var horn = Path()
            horn.move(to: CGPoint(x: CGFloat(side) * R * 0.45, y: -R * 0.78))
            horn.addLine(to: CGPoint(x: CGFloat(side) * R * 0.62, y: -R * 1.2))
            horn.addLine(to: CGPoint(x: CGFloat(side) * R * 0.25, y: -R * 0.88))
            horn.closeSubpath()
            m.fill(horn, with: .color(Color(hue: 0.12, saturation: 0.3, brightness: 1)))
        }
        // Furry body: overlapping tufts around a circle
        let tufts = 30
        for k in 0..<tufts {
            let a = Double(k) / Double(tufts) * 2 * .pi
            let wob = CGFloat(sin(time * 3 + Double(k) * 1.7)) * R * 0.02
            let p = CGPoint(x: CGFloat(cos(a)) * (R + wob), y: CGFloat(sin(a)) * (R + wob))
            m.fill(Paths.circle(p, R * 0.17), with: .color(sw.color))
        }
        m.fill(Paths.circle(.zero, R), with: .radialGradient(Gradient(colors: [sw.lighter(0.2), sw.color]),
                                                             center: CGPoint(x: -R * 0.3, y: -R * 0.4), startRadius: 0, endRadius: R * 1.3))
        m.fill(Path(ellipseIn: CGRect(x: -R * 0.55 * belly, y: R * 0.05, width: R * 1.1 * belly, height: R * 0.8 * belly)), with: .color(sw.lighter(0.35).opacity(0.6)))

        // Googly eyes that follow the finger
        let look = lastTouchPoint ?? CGPoint(x: c.x + CGFloat(sin(time * 0.7)) * 100, y: c.y + 120)
        let blink = time.truncatingRemainder(dividingBy: 3.3) < 0.12
        for side in [-1.0, 1.0] {
            let e = CGPoint(x: CGFloat(side) * R * 0.36, y: -R * 0.3)
            let er = R * 0.27
            m.fill(Paths.circle(e, er), with: .color(.white))
            m.stroke(Paths.circle(e, er), with: .color(sw.darker(0.3)), lineWidth: 3)
            if blink {
                m.fill(Path(ellipseIn: CGRect(x: e.x - er, y: e.y - er * 0.15, width: er * 2, height: er * 0.3)), with: .color(sw.darker(0.2)))
            } else {
                let worldEye = CGPoint(x: c.x + e.x, y: c.y + e.y)
                let ang = atan2(Double(look.y - worldEye.y), Double(look.x - worldEye.x))
                let pr = er * 0.45
                let pp = CGPoint(x: e.x + CGFloat(cos(ang)) * (er - pr) * 0.8, y: e.y + CGFloat(sin(ang)) * (er - pr) * 0.8)
                m.fill(Paths.circle(pp, pr), with: .color(Color(white: 0.08)))
                m.fill(Paths.circle(CGPoint(x: pp.x + pr * 0.35, y: pp.y - pr * 0.35), pr * 0.3), with: .color(.white))
            }
        }
        // Mouth
        let mw = R * 0.75
        let mh = R * (0.12 + 0.42 * mouthOpen) * (1 - chomp * 0.6)
        let mouthRect = CGRect(x: -mw / 2, y: R * 0.32 - mh / 2, width: mw, height: max(6, mh))
        m.fill(Path(roundedRect: mouthRect, cornerRadius: min(mw, mh) / 2), with: .color(Color(hue: 0.98, saturation: 0.8, brightness: 0.35)))
        if mh > 20 {
            m.fill(Path(ellipseIn: CGRect(x: -mw * 0.25, y: mouthRect.maxY - mh * 0.45, width: mw * 0.5, height: mh * 0.4)), with: .color(Color.pink))
        }
        for k in 0..<4 {
            let tx = mouthRect.minX + mw * (0.18 + CGFloat(k) * 0.21)
            var tooth = Path()
            tooth.move(to: CGPoint(x: tx - 8, y: mouthRect.minY))
            tooth.addLine(to: CGPoint(x: tx + 8, y: mouthRect.minY))
            tooth.addLine(to: CGPoint(x: tx, y: mouthRect.minY + min(16, mh * 0.5)))
            tooth.closeSubpath()
            m.fill(tooth, with: .color(.white))
        }

        }

        // Food
        for f in foods {
            let appear = CGFloat(max(0, Anim.spring(time - f.born, freq: 12, damping: 6)))
            let held: CGFloat = f.heldBy != nil ? 1.25 : 1
            // calm: food on its way in simply crossfades into the mouth over 150 ms
            let fade = calm && f.flightFrom != nil ? max(0, 1 - (time - f.flightStart) / 0.15) : 1
            ctx.emoji(f.emoji, at: f.p, size: 64 * appear * held, rotation: calm ? 0 : (f.spit != nil ? time * 10 : sin(time * 2 + f.phase) * 0.1), opacity: fade)
        }
    }
}
