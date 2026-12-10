import SwiftUI
import QuartzCore

/// A big prize wheel. Drag it around (or just tap it) to spin; it clicks past the pointer and the
/// winning character pops out with sparkles and its sound. Card swipes only start outside the wheel.
final class SpinningWheelGame: MiniGame {
    override var reactsOnQuietPlay: Bool { false }   // reacts at its own counted moments (react() below)
    private var angle: Double = 0
    private var omega: Double = 0
    private var grabID: Int?
    private var lastTouchAngle: Double = 0
    private var grabMoveTime: CFTimeInterval = 0
    private var grabTravel: Double = 0
    private var lastSegment = -1
    private var pointerKick: Double = 0
    private var spinning = false
    private var winner: (emoji: String, segment: Int, at: Double)?
    private let segments: Int
    private var items: [String] = []
    // Phase 4 (SensoryPolish)
    private var clicks = SensoryPolish.Gate(perSecond: 6)          // ≤ 6 clicks a second
    private var decel: Double = 0                                   // every spin settles in ~2.2 s (1.8–2.6 s)
    private var pressedAt = -10.0
    private var touchedSegment: Int?
    private var calmSpin: (start: Double, from: Int, steps: Int)?    // calm: a highlight steps round instead of spinning
    private var calmLit: Int?

    override init(config: GameConfig) {
        segments = [6, 8, 6, 10][config.variant % 4]
        super.init(config: config)
    }

    override var wantsTrailNotes: Bool { false }
    override var funnyWords: [String] { ["Spin spin!", "Round and round!", "Wheee!", "Dizzy!"] }

    private var center: CGPoint { CGPoint(x: width / 2, y: height * 0.53) }
    private var radius: CGFloat { min(width * 0.43, height * 0.3) }
    private var segmentAngle: Double { 2 * .pi / Double(segments) }

    override func layout(first: Bool) {
        if items.isEmpty { items = (0..<segments).map { character($0) } }
    }

    override func allowsNavigationSwipe(from p: CGPoint) -> Bool {
        distance(p, center) > radius * 1.08
    }

    private func normalized(_ a: Double) -> Double {
        let t = a.truncatingRemainder(dividingBy: 2 * .pi)
        return t < 0 ? t + 2 * .pi : t
    }

    private func segmentAtPointer() -> Int {
        Int(normalized(-.pi / 2 - angle) / segmentAngle) % segments
    }

    private func touchAngle(_ p: CGPoint) -> Double { atan2(Double(p.y - center.y), Double(p.x - center.x)) }

    override func touchBegan(id: Int, at p: CGPoint) {
        guard grabID == nil, distance(p, center) <= radius * 1.08 else {
            tapFeedback(at: p)
            return
        }
        grabID = id
        pressedAt = time
        calmSpin = nil; calmLit = nil
        touchedSegment = Int(normalized(touchAngle(p) - angle) / segmentAngle) % segments   // light the touched segment at once
        lastTouchAngle = touchAngle(p)
        grabMoveTime = CACurrentMediaTime()
        grabTravel = 0
        omega = 0
        spinning = false
        winner = nil
        Haptics.tap()
    }

    override func touchMoved(id: Int, to p: CGPoint) {
        guard id == grabID else { return }
        let a = touchAngle(p)
        var d = a - lastTouchAngle
        if d > .pi { d -= 2 * .pi }
        if d < -.pi { d += 2 * .pi }
        angle += d
        grabTravel += abs(d)
        let now = CACurrentMediaTime()
        let dt = max(now - grabMoveTime, 1.0 / 240)
        omega = 0.6 * omega + 0.4 * (d / dt)
        grabMoveTime = now
        lastTouchAngle = a
    }

    override func touchEnded(id: Int, at p: CGPoint) {
        guard id == grabID else { return }
        grabID = nil
        let stale = CACurrentMediaTime() - grabMoveTime > 0.15
        if grabTravel < 0.15 || (stale && abs(omega) < 2) {
            // A simple tap (or a slow push) still gives a satisfying spin.
            omega = (rng.chance(0.5) ? 1 : -1) * rng.range(9, 15)
        } else {
            omega = min(max(omega, -28), 28)
            if abs(omega) < 6 { omega = omega < 0 ? -6 : 6 }
        }
        spinning = true
        touchedSegment = nil
        play(.whoosh)
        if calm {                                                   // calm: no spinning, a highlight steps round every 250 ms
            omega = 0
            calmSpin = (time, segmentAtPointer(), rng.int(2..<6))
            return
        }
        decel = max(1, abs(omega) / 2.2)
    }

    override func touchCancelled(id: Int) {
        if id == grabID { grabID = nil; touchedSegment = nil }
    }

    override func update(_ dt: Double) {
        if let cs = calmSpin {
            let k = min(cs.steps, Int((time - cs.start) / 0.25))
            let lit = (cs.from + k) % segments
            if lit != calmLit { calmLit = lit; if clicks.allow(time) { play(.pop(2), volume: 0.7, minInterval: 0) } }
            if k >= cs.steps { calmSpin = nil; spinning = false; announceWinner(segment: lit) }
            return
        }
        if grabID == nil {
            angle += omega * dt
            let slow = decel * dt                                   // steady braking: stops in ~2.2 s
            omega = abs(omega) <= slow ? 0 : omega - (omega > 0 ? slow : -slow)
            if spinning, abs(omega) < 0.12 {
                omega = 0
                spinning = false
                announceWinner()
            }
        }
        pointerKick *= exp(-25 * dt)                               // the pointer springs back in ~90 ms
        let seg = segmentAtPointer()
        if seg != lastSegment {
            if lastSegment >= 0, clicks.allow(time) {
                play(.pop(min(4, Int(abs(omega) / 6))), volume: 0.6, minInterval: 0)   // a short pop, higher when faster
                pointerKick = 1
                if abs(omega) < 10 { Haptics.tap() }
            }
            lastSegment = seg
        }
    }

    private func announceWinner(segment: Int? = nil) {
        guard !items.isEmpty else { return }
        let seg = segment ?? segmentAtPointer()
        let emoji = items[seg % items.count]
        winner = (emoji, seg, time)
        RouteAudio.shared.react()                                // the wheel has stopped
        play(voice(for: emoji, salt: seg))
        play(.sparkle)
        if !calm { confetti(at: CGPoint(x: center.x, y: center.y - radius), count: 30) }
        Haptics.success()
    }

    override func draw(_ ctx: GraphicsContext) {
        let c = center
        let press = time - pressedAt < 0.06 ? 1 - 0.03 * CGFloat((time - pressedAt) / 0.06) : grabID != nil ? SensoryPolish.wheelPress : 1
        let R = radius * (calm ? 1 : press)                        // the wheel dips to 97 % on contact
        ctx.fill(Paths.circle(CGPoint(x: c.x, y: c.y + 10), R + 6), with: .color(.black.opacity(0.25)))

        for i in 0..<segments {
            let a0 = angle + Double(i) * segmentAngle
            let a1 = a0 + segmentAngle
            let wedge = Paths.wedge(c, R, from: a0, to: a1)
            let sw = palette.swatch(i)
            let isWinner = winner?.segment == i && time - (winner?.at ?? 0) < 2.5
            let lit = touchedSegment == i || calmLit == i
            ctx.fill(wedge, with: .color(isWinner ? sw.lighter(0.25 + (calm ? 0 : 0.15 * sin(time * 12))) : lit ? sw.lighter(0.3) : sw.color))
            ctx.stroke(wedge, with: .color(.white.opacity(0.9)), lineWidth: 3)

            let mid = a0 + segmentAngle / 2
            let p = CGPoint(x: c.x + R * 0.68 * CGFloat(cos(mid)), y: c.y + R * 0.68 * CGFloat(sin(mid)))
            let emoji = items.isEmpty ? EmojiArt.poo : items[i % items.count]
            ctx.emoji(emoji, at: p, size: R * (segments > 8 ? 0.22 : 0.28), rotation: mid + .pi / 2)
        }

        ctx.stroke(Paths.circle(c, R), with: .color(.white), lineWidth: 10)
        let bulbs = segments * 2
        for k in 0..<bulbs {
            let a = Double(k) * 2 * .pi / Double(bulbs) + angle
            let on = calm ? k % 2 == 0 : (Int(time * 6) + k) % 2 == 0
            ctx.fill(Paths.circle(CGPoint(x: c.x + R * CGFloat(cos(a)), y: c.y + R * CGFloat(sin(a))), 5),
                     with: .color(on ? Color.yellow : Color.white.opacity(0.6)))
        }

        ctx.fill(Paths.circle(c, R * 0.18), with: .color(.white))
        ctx.emoji(EmojiArt.poo, at: c, size: R * 0.22)

        // Pointer at the top, flicking as segments pass.
        var pc = ctx
        pc.translateBy(x: c.x, y: c.y - R - 24)
        pc.rotate(by: .radians(pointerKick * SensoryPolish.wheelPointerBend * (omega >= 0 ? -1 : 1)))   // bends 12° at each click
        // ChatGPT's soft golden plush pointer (pivoting at its top); the drawn triangle stays as the fallback
        if !pc.art("sensory_wheel_pointer", at: CGPoint(x: 0, y: 22), size: 58, shadow: ClassicArt.soft) {
            var tri = Path()
            tri.move(to: CGPoint(x: -22, y: -4))
            tri.addLine(to: CGPoint(x: 22, y: -4))
            tri.addLine(to: CGPoint(x: 0, y: 44))
            tri.closeSubpath()
            pc.fill(tri, with: .color(Color(hue: 0.0, saturation: 0.85, brightness: 0.95)))
            pc.stroke(tri, with: .color(.white), lineWidth: 3)
        }

        if let w = winner {
            let t = time - w.at
            if t < 2.5 {
                let s = CGFloat(max(0, Anim.spring(t, freq: 11, damping: 5)))
                let alpha = t < 2 ? 1 : max(0, (2.5 - t) / 0.5)
                var wc = ctx
                wc.opacity = alpha
                wc.fill(Paths.circle(c, R * 0.42 * s), with: .color(.white.opacity(0.9)))
                wc.emoji(w.emoji, at: c, size: R * 0.55 * (calm ? 1 : s), rotation: calm ? 0 : sin(time * 10) * 0.15)
            }
        }
    }
}
