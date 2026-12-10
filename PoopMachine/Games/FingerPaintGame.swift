import SwiftUI

/// Every finger leaves a glowing trail that slowly fades away (so the screen never fills up), with
/// gentle chimes that rise in pitch toward the top. Brushes: rainbow, neon, sparkle, emoji stamps.
/// Because painting is all dragging, card swipes only start from the edge strips (shown as chevrons).
final class FingerPaintGame: MiniGame {
    override var reactsOnQuietPlay: Bool { false }   // reacts at its own counted moments (react() below)
    // RouteAudio: counts real gameplay moments so a rare spoken reaction follows play, never every tap
    private var strokesSinceLine = 0
    private struct Segment { var a: CGPoint; var b: CGPoint; var color: Color; var width: CGFloat; var born: Double }
    private struct Stamp { var p: CGPoint; var emoji: String; var born: Double; var rot: Double }
    private struct Stroke { var last: CGPoint; var hue: Double; var swatch: Int; var travelled: CGFloat = 0; var sinceStamp: CGFloat = 0 }

    private var segments: [Segment] = []
    private var stamps: [Stamp] = []
    private var strokes: [Int: Stroke] = [:]
    private let brush: Int
    private let lifetime = 5.0                                      // strokes fade over 5,000 ms (Phase 4)
    private var chimes = SensoryPolish.Gate(perSecond: 4, minGap: 0.18)   // ≤ 4 a second, ≥ 180 ms apart
    private let maxSegments = 1000

    override init(config: GameConfig) {
        brush = config.variant % 4
        super.init(config: config)
    }

    override var wantsBuddies: Bool { false }
    override var wantsTapNotes: Bool { false }
    override var wantsTrail: Bool { false }
    override var wantsTrailNotes: Bool { false }
    override var funnyWords: [String] { ["Pretty!", "Swirly!", "Rainbow!", "Wiggle wiggle!", "Ooh, sparkly!"] }

    private var strip: CGFloat { max(30, width * 0.085) }

    override func allowsNavigationSwipe(from p: CGPoint) -> Bool {
        p.x < strip || p.x > width - strip
    }

    override func touchBegan(id: Int, at p: CGPoint) {
        guard !allowsNavigationSwipe(from: p) else { return }
        let s = Stroke(last: p, hue: rng.double(), swatch: rng.int(0..<8))
        strokes[id] = s
        segments.append(Segment(a: p, b: p, color: color(for: s), width: brushWidth, born: time))
        ring(at: p, color: color(for: s))
        chime(at: p)
        Haptics.tap()
    }

    override func touchMoved(id: Int, to p: CGPoint) {
        guard var s = strokes[id] else { return }
        let d = distance(s.last, p)
        guard d >= 3 else { return }
        if brush == 0 { s.hue = (s.hue + Double(d) / 900).truncatingRemainder(dividingBy: 1) }
        segments.append(Segment(a: s.last, b: p, color: color(for: s), width: brushWidth, born: time))
        if segments.count > maxSegments { segments.removeFirst(segments.count - maxSegments) }

        s.travelled += d
        if s.travelled > 35, chime(at: p) { s.travelled = 0 }          // after 35 pt of movement (and the gate's 180 ms)

        if brush == 2, !calm, rng.chance(0.5) {
            sparkles(at: p, count: 1, color: rng.chance(0.5) ? .white : palette.swatch(s.swatch).lighter(0.3), spread: 60)
        }
        if brush == 3 {
            s.sinceStamp += d
            if s.sinceStamp > 70 {
                s.sinceStamp = 0
                stamps.append(Stamp(p: p, emoji: randomCharacter(), born: time, rot: rng.range(-0.4, 0.4)))
                if stamps.count > 80 { stamps.removeFirst() }
            }
        }
        s.last = p
        strokes[id] = s
    }

    override func touchEnded(id: Int, at p: CGPoint) {
        if strokes[id] != nil { strokesSinceLine += 1 }
        strokes[id] = nil
        if strokesSinceLine >= 8 { strokesSinceLine = 0; RouteAudio.shared.react() }   // admire the picture between strokes
    }
    override func touchCancelled(id: Int) { strokes[id] = nil }

    private var brushWidth: CGFloat { brush == 3 ? 10 : 22 }

    private func color(for s: Stroke) -> Color {
        switch brush {
        case 0: return Color(hue: s.hue, saturation: 0.9, brightness: 1)
        case 2: return palette.swatch(s.swatch).lighter(0.2)
        default: return palette.color(s.swatch)
        }
    }

    /// Pentatonic 262–784 Hz by height (higher on screen = higher note). Returns whether it rang.
    @discardableResult
    private func chime(at p: CGPoint) -> Bool {
        guard chimes.allow(time) else { return false }
        play(.chime(SensoryPolish.note(Double(1 - p.y / max(height, 1)), upTo: 784)), minInterval: 0)
        return true
    }

    override func layout(first: Bool) {
        guard first, LaunchOptions.demo else { return }
        // Pre-drawn squiggles for screenshots.
        for k in 0..<4 {
            var s = Stroke(last: .zero, hue: Double(k) * 0.25, swatch: k)
            var prev: CGPoint?
            for i in 0...60 {
                let u = CGFloat(i) / 60
                let p = CGPoint(x: width * (0.15 + 0.7 * u), y: height * (0.25 + 0.17 * CGFloat(k)) + sin(u * 9 + CGFloat(k)) * 50)
                if let a = prev { segments.append(Segment(a: a, b: p, color: color(for: s), width: brushWidth, born: time + 3)) }
                s.hue = (s.hue + 0.012).truncatingRemainder(dividingBy: 1)
                prev = p
                if brush == 3, i % 10 == 0 { stamps.append(Stamp(p: p, emoji: character(i / 10 + k), born: time + 3, rot: 0.2)) }
            }
        }
    }

    override func update(_ dt: Double) {
        if let firstAlive = segments.firstIndex(where: { time - $0.born < lifetime }) {
            if firstAlive > 0 { segments.removeFirst(firstAlive) }
        } else {
            segments.removeAll()
        }
        stamps.removeAll { time - $0.born > lifetime }
    }

    override func draw(_ ctx: GraphicsContext) {
        // Edge hints: swipe from here to change game.
        for left in [true, false] {
            let x = left ? strip / 2 : width - strip / 2
            let pill = CGRect(x: x - strip * 0.32, y: height / 2 - 60, width: strip * 0.64, height: 120)
            ctx.fill(Path(roundedRect: pill, cornerRadius: strip * 0.32), with: .color(palette.foreground.opacity(0.08)))
            var chevron = Path()
            let dir: CGFloat = left ? -1 : 1
            chevron.move(to: CGPoint(x: x - dir * 5, y: height / 2 - 12))
            chevron.addLine(to: CGPoint(x: x + dir * 5, y: height / 2))
            chevron.addLine(to: CGPoint(x: x - dir * 5, y: height / 2 + 12))
            ctx.stroke(chevron, with: .color(palette.foreground.opacity(0.35)), style: StrokeStyle(lineWidth: 3, lineCap: .round, lineJoin: .round))
        }

        for seg in segments {
            let age = time - seg.born
            let alpha = age < lifetime - 2 ? 1 : max(0, (lifetime - age) / 2)
            var path = Path()
            path.move(to: seg.a)
            path.addLine(to: seg.b)
            let w = seg.width * (calm ? 1 : SensoryPolish.paintSquash.scale(at: age).width)   // a fresh mark swells to 115 % and settles
            if !calm { ctx.stroke(path, with: .color(seg.color.opacity(0.22 * alpha)), style: StrokeStyle(lineWidth: w * 2.4, lineCap: .round)) }
            ctx.stroke(path, with: .color(seg.color.opacity(alpha)), style: StrokeStyle(lineWidth: w, lineCap: .round))
            if brush == 1 {
                ctx.stroke(path, with: .color(.white.opacity(0.7 * alpha)), style: StrokeStyle(lineWidth: seg.width * 0.35, lineCap: .round))
            }
        }

        for s in stamps {
            let age = time - s.born
            let alpha = age < lifetime - 1.5 ? 1 : max(0, (lifetime - age) / 1.5)
            let scale = calm ? 1 : CGFloat(max(0, Anim.spring(age, freq: 14, damping: 6)))
            ctx.emoji(s.emoji, at: s.p, size: 46, rotation: s.rot, scaleX: scale, scaleY: scale, opacity: alpha)
        }
    }
}
