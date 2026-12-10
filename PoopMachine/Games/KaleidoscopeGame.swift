import SwiftUI

/// Magic mirror painting. Whatever a finger draws is mirrored 6, 8 or 12 times around the centre
/// into a glowing, slowly spinning snowflake, with notes that rise toward the middle.
/// Taps bloom into flowers with a character in the middle. Everything gently fades.
final class KaleidoscopeGame: MiniGame {
    override var reactsOnQuietPlay: Bool { false }   // reacts at its own counted moments (react() below)
    // RouteAudio: counts real gameplay moments so a rare spoken reaction follows play, never every tap
    private var drawingsSinceLine = 0
    private struct Seg { var a: CGPoint; var b: CGPoint; var hue: Double; var born: Double }
    private struct Bloom { var p: CGPoint; var hue: Double; var emoji: String; var born: Double }
    private struct Pen { var last: CGPoint; var hue: Double; var sinceNote: CGFloat }

    private var segs: [Seg] = []
    private var blooms: [Bloom] = []
    private var pens: [Int: Pen] = [:]
    private let folds: Int
    private let lifetime = 7.0                                      // marks fade over 7,000 ms
    private var chimes = SensoryPolish.Gate(perSecond: 3)          // Phase 4: ≤ 3 notes a second, however many mirrors

    override init(config: GameConfig) {
        folds = [6, 8, 12][config.variant % 3]
        super.init(config: config)
    }

    override var wantsBuddies: Bool { false }
    override var wantsTapNotes: Bool { false }
    override var wantsTrail: Bool { false }
    override var wantsTrailNotes: Bool { false }
    override var funnyWords: [String] { ["Magic!", "Ooh, pretty!", "Snowflake!", "Sparkly!", "Wow!"] }
    override var idleHintPoint: CGPoint { CGPoint(x: width * 0.65, y: height * 0.4) }
    override func allowsNavigationSwipe(from p: CGPoint) -> Bool { p.x < 34 || p.x > width - 34 }

    private var center: CGPoint { CGPoint(x: width / 2, y: height / 2) }
    private func rel(_ p: CGPoint) -> CGPoint { CGPoint(x: p.x - center.x, y: p.y - center.y) }
    private var spin: Double { calm ? 0 : time * 0.12 }             // calm: the pattern stays still
    /// Convert a screen point into the slowly spinning pattern's frame.
    private func patternPoint(_ p: CGPoint) -> CGPoint {
        let r = rel(p)
        let a = -spin
        return CGPoint(x: r.x * CGFloat(cos(a)) - r.y * CGFloat(sin(a)), y: r.x * CGFloat(sin(a)) + r.y * CGFloat(cos(a)))
    }

    override func layout(first: Bool) {
        guard first, LaunchOptions.demo else { return }
        for k in 0..<3 {
            var prev: CGPoint?
            for i in 0...40 {
                let t = Double(i) / 40
                let r = CGFloat(60 + 140 * t + Double(k) * 30)
                let a = t * 3 + Double(k)
                let p = CGPoint(x: r * CGFloat(cos(a)), y: r * CGFloat(sin(a)) * 0.6)
                if let q = prev { segs.append(Seg(a: q, b: p, hue: Double(k) * 0.3 + t * 0.3, born: time + 3)) }
                prev = p
            }
        }
        blooms.append(Bloom(p: CGPoint(x: 0, y: -120), hue: 0.9, emoji: character(0), born: time))
    }

    private func note(at p: CGPoint) {
        let r = distance(p, center) / max(1, min(width, height) / 2)
        guard chimes.allow(time) else { return }                     // five-note pentatonic 262–659 Hz, higher toward the middle
        play(.chime(SensoryPolish.note(Double(1 - min(1, r)), upTo: 659)), volume: 0.7, minInterval: 0)
    }

    override func touchBegan(id: Int, at p: CGPoint) {
        let pp = patternPoint(p)
        pens[id] = Pen(last: pp, hue: rng.double(), sinceNote: 0)
        blooms.append(Bloom(p: pp, hue: rng.double(), emoji: randomCharacter(), born: time))
        if blooms.count > 10 { blooms.removeFirst() }
        note(at: p)
        play(.sparkle, volume: 0.5, minInterval: 0.2)
    }

    override func touchMoved(id: Int, to p: CGPoint) {
        guard var pen = pens[id] else { return }
        let pp = patternPoint(p)
        let d = distance(pen.last, pp)
        guard d > 4 else { return }
        segs.append(Seg(a: pen.last, b: pp, hue: pen.hue, born: time))
        if segs.count > 420 { segs.removeFirst(segs.count - 420) }
        pen.hue = (pen.hue + Double(d) / 700).truncatingRemainder(dividingBy: 1)
        pen.sinceNote += d
        if pen.sinceNote > 60 { pen.sinceNote = 0; note(at: p) }
        pen.last = pp
        pens[id] = pen
    }

    override func touchEnded(id: Int, at p: CGPoint) {
        if pens[id] != nil { drawingsSinceLine += 1 }
        pens[id] = nil
        if drawingsSinceLine >= 10 { drawingsSinceLine = 0; RouteAudio.shared.react() }
    }
    override func touchCancelled(id: Int) { pens[id] = nil }

    override func update(_ dt: Double) {
        if let first = segs.firstIndex(where: { time - $0.born < lifetime }) {
            if first > 0 { segs.removeFirst(first) }
        } else {
            segs.removeAll()
        }
        blooms.removeAll { time - $0.born > lifetime }
    }

    override func drawBackground(_ ctx: GraphicsContext) {
        ctx.fill(Path(CGRect(origin: .zero, size: size)), with: .radialGradient(
            Gradient(colors: [Color(hue: palette.roomHue, saturation: 0.22, brightness: 1), Color(hue: palette.roomHue, saturation: 0.4, brightness: 0.9)]),
            center: center, startRadius: 0, endRadius: max(width, height) * 0.7))
        // faint mirror guide lines
        for k in 0..<folds {
            let a = spin + Double(k) / Double(folds) * 2 * .pi
            var line = Path()
            line.move(to: center)
            line.addLine(to: CGPoint(x: center.x + CGFloat(cos(a)) * 900, y: center.y + CGFloat(sin(a)) * 900))
            ctx.stroke(line, with: .color(.white.opacity(0.05)), lineWidth: 1)
        }
    }

    override func draw(_ ctx: GraphicsContext) {
        // Bucket segments by colour and fade so the whole pattern costs only a few hundred strokes.
        let hueBuckets = 10, fadeBuckets = 3
        var paths = Array(repeating: Path(), count: hueBuckets * fadeBuckets)
        for s in segs {
            let age = time - s.born
            let fade = age < lifetime - 2 ? 0 : min(fadeBuckets - 1, 1 + Int((age - (lifetime - 2)) / 1.0))
            let hb = min(hueBuckets - 1, Int(s.hue * Double(hueBuckets)))
            paths[hb * fadeBuckets + fade].move(to: s.a)
            paths[hb * fadeBuckets + fade].addLine(to: s.b)
        }
        let alphas = [1.0, 0.55, 0.22]

        for k in 0..<folds {
            for mirror in [CGFloat(1), CGFloat(-1)] {
                var c = ctx
                c.translateBy(x: center.x, y: center.y)
                c.rotate(by: .radians(spin + Double(k) / Double(folds) * 2 * .pi))
                c.scaleBy(x: 1, y: mirror)
                for (idx, path) in paths.enumerated() where !path.isEmpty {
                    let hue = (Double(idx / fadeBuckets) + 0.5) / Double(hueBuckets)
                    let alpha = alphas[idx % fadeBuckets]
                    let col = Color(hue: hue, saturation: 0.85, brightness: 1)
                    c.stroke(path, with: .color(col.opacity(0.25 * alpha)), style: StrokeStyle(lineWidth: 16, lineCap: .round, lineJoin: .round))
                    c.stroke(path, with: .color(col.opacity(alpha)), style: StrokeStyle(lineWidth: 5, lineCap: .round, lineJoin: .round))
                }
                for b in blooms {
                    let age = time - b.born
                    // petals open from 85 % to 110 % in 100 ms and settle at 100 % by 280 ms (calm: just there)
                    let s: CGFloat = calm ? 1 : age < 0.1 ? 0.85 + 0.25 * CGFloat(age / 0.1) : age < 0.28 ? 1.1 - 0.1 * CGFloat((age - 0.1) / 0.18) : 1
                    let alpha = age < lifetime - 1.5 ? 1 : max(0, (lifetime - age) / 1.5)
                    var bc = c
                    bc.opacity = alpha
                    for petal in 0..<6 {
                        let a = Double(petal) / 6 * 2 * .pi + (calm ? 0 : age)
                        let pc = CGPoint(x: b.p.x + CGFloat(cos(a)) * 22 * s, y: b.p.y + CGFloat(sin(a)) * 22 * s)
                        bc.fill(Paths.circle(pc, 13 * s), with: .color(Color(hue: b.hue, saturation: 0.7, brightness: 1).opacity(0.75)))
                    }
                    bc.emoji(b.emoji, at: b.p, size: 28 * s)
                }
            }
        }
        ctx.fill(Paths.circle(center, 10 + (calm ? 0 : CGFloat(sin(time * 3)) * 3)), with: .color(.white.opacity(0.8)))
    }
}
