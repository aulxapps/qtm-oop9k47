import SwiftUI

/// A grid of big, bouncy buttons. Each character squashes, jumps and makes its own sound
/// (moo, quack, toot, giggle, honk...). Every finger works independently.
final class SoundboardGame: MiniGame {
    private struct Pad {
        var center: CGPoint
        var radius: CGFloat
        var emoji: String
        var sound: Sound
        var swatch: Int
        var pressedAt: Double = -10
    }

    private var pads: [Pad] = []
    private let cols: Int
    private let rows: Int

    override init(config: GameConfig) {
        let grids = [(2, 3), (2, 2), (2, 4), (3, 3)]
        let grid = grids[config.variant % grids.count]
        cols = grid.0
        rows = grid.1
        super.init(config: config)
    }

    override var wantsTapNotes: Bool { false }
    override var funnyWords: [String] { ["Moo!", "Again!", "Silly!", "Hee hee!", "Beep beep!"] }

    override func layout(first: Bool) {
        let area = playRect
        let cw = area.width / CGFloat(cols)
        let ch = area.height / CGFloat(rows)
        let radius = min(cw, ch) * 0.42
        pads = []
        for r in 0..<rows {
            for c in 0..<cols {
                let i = r * cols + c
                let emoji = character(i)
                pads.append(Pad(center: CGPoint(x: area.minX + cw * (CGFloat(c) + 0.5), y: area.minY + ch * (CGFloat(r) + 0.5)),
                                radius: radius, emoji: emoji, sound: voice(for: emoji, salt: i), swatch: i))
            }
        }
    }

    override func touchBegan(id: Int, at p: CGPoint) {
        guard let i = pads.firstIndex(where: { distance($0.center, p) < $0.radius * 1.15 }) else {
            tapFeedback(at: p)
            return
        }
        pads[i].pressedAt = time
        let pad = pads[i]
        play(pad.sound, minInterval: 0.12)
        ring(at: pad.center, color: palette.swatch(pad.swatch).lighter(0.3), size: pad.radius)
        sparkles(at: pad.center, count: 10, color: .white, spread: 260)
        Haptics.tap()
    }

    override func draw(_ ctx: GraphicsContext) {
        for (i, pad) in pads.enumerated() {
            let t = time - pad.pressedAt
            let squash = CGFloat(Anim.bounce(t, freq: 18, damping: 6))
            let idle = CGFloat(sin(time * 2.2 + Double(i))) * 3
            let r = pad.radius
            let center = CGPoint(x: pad.center.x, y: pad.center.y + idle)
            let sw = palette.swatch(pad.swatch)

            ctx.fill(Path(ellipseIn: CGRect(x: center.x - r * 0.8, y: pad.center.y + r * 0.85, width: r * 1.6, height: r * 0.3)),
                     with: .color(.black.opacity(0.18)))

            var c = ctx
            c.translateBy(x: center.x, y: center.y)
            c.scaleBy(x: 1 + 0.18 * squash, y: 1 - 0.18 * squash)
            let disc = Paths.circle(.zero, r)
            c.fill(disc, with: .radialGradient(Gradient(colors: [sw.lighter(0.3), sw.color]),
                                               center: CGPoint(x: -r * 0.3, y: -r * 0.3), startRadius: 0, endRadius: r * 1.4))
            c.stroke(disc, with: .color(.white.opacity(0.85)), lineWidth: 5)

            let jump = CGFloat(max(0, Anim.bounce(t, freq: 10, damping: 4))) * r * 0.45
            let shake = t < 1.5 ? sin(time * 20) * 0.2 * exp(-t * 3) : 0
            c.emoji(pad.emoji, at: CGPoint(x: 0, y: -jump), size: r * 1.05, rotation: shake)
        }
    }
}
