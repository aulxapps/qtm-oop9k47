import SwiftUI

/// Giant xylophone bars stacked full-width (low notes at the bottom). Every finger plays its own
/// note; sliding a finger up or down glides across the bars. One bar may be a silly "toot" key.
final class PianoGame: MiniGame {
    private struct Key {
        var rect: CGRect
        var midi: Int
        var swatch: Int
        var emoji: String
        var silly: Bool
        var pressedAt: Double = -10
    }

    private var keys: [Key] = []
    private var touchKey: [Int: Int] = [:]
    private let keyCount: Int
    private let sillyKey: Int?

    override init(config: GameConfig) {
        let count = [5, 6, 7, 8][config.variant % 4]
        keyCount = count
        sillyKey = config.silliness > 0.5 ? (config.variant * 7) % count : nil
        super.init(config: config)
    }

    override var wantsTapNotes: Bool { false }
    override var wantsTrailNotes: Bool { false }
    override var wantsMusic: Bool { false }
    override var funnyWords: [String] { ["La la la!", "Ding dong!", "Music!", "Toot toot!", "Sing along!"] }

    private var rowHeight: CGFloat { playRect.height / CGFloat(keyCount) }

    override func layout(first: Bool) {
        let area = playRect
        keys = (0..<keyCount).map { i in
            let y = area.maxY - CGFloat(i + 1) * rowHeight
            let widthFactor = 1.0 - 0.3 * CGFloat(i) / CGFloat(max(1, keyCount - 1))
            let w = area.width * widthFactor
            let rect = CGRect(x: area.midX - w / 2, y: y + 5, width: w, height: rowHeight - 10)
            let silly = i == sillyKey
            return Key(rect: rect, midi: config.scale.midi(i), swatch: i,
                       emoji: silly ? "💩" : character(i), silly: silly)
        }
    }

    private func keyIndex(at p: CGPoint) -> Int {
        let i = Int(floor((playRect.maxY - p.y) / rowHeight))
        return min(max(i, 0), keyCount - 1)
    }

    private func press(_ i: Int) {
        guard keys.indices.contains(i) else { return }
        keys[i].pressedAt = time
        let k = keys[i]
        if k.silly {
            play(.toot(i + config.variant), minInterval: 0.08)
        } else {
            play(.note(k.midi, config.instrument), minInterval: 0.04)
        }
        floatEmoji(Bool.random() ? "🎵" : "🎶", at: CGPoint(x: k.rect.maxX - 30, y: k.rect.midY), size: 30, rise: 140)
        sparkles(at: CGPoint(x: k.rect.midX, y: k.rect.midY), count: 6, color: palette.swatch(k.swatch).lighter(0.3))
        Haptics.tap()
    }

    override func touchBegan(id: Int, at p: CGPoint) {
        let i = keyIndex(at: p)
        touchKey[id] = i
        press(i)
    }

    override func touchMoved(id: Int, to p: CGPoint) {
        let i = keyIndex(at: p)
        if touchKey[id] != i {
            touchKey[id] = i
            press(i)
        }
    }

    override func touchEnded(id: Int, at p: CGPoint) { touchKey[id] = nil }
    override func touchCancelled(id: Int) { touchKey[id] = nil }

    override func draw(_ ctx: GraphicsContext) {
        for k in keys {
            let t = time - k.pressedAt
            let press = max(0, exp(-t * 7))
            let sw = palette.swatch(k.swatch)
            let r = k.rect.insetBy(dx: k.rect.width * 0.015 * CGFloat(press), dy: k.rect.height * 0.06 * CGFloat(press))
            let corner = min(22, r.height * 0.35)

            ctx.fill(Path(roundedRect: r.offsetBy(dx: 0, dy: 6), cornerRadius: corner), with: .color(.black.opacity(0.22)))
            ctx.fill(Path(roundedRect: r, cornerRadius: corner),
                     with: .linearGradient(Gradient(colors: [sw.lighter(0.15 + 0.3 * press), sw.color]),
                                           startPoint: CGPoint(x: r.midX, y: r.minY), endPoint: CGPoint(x: r.midX, y: r.maxY)))
            if press > 0.02 {
                ctx.stroke(Path(roundedRect: r, cornerRadius: corner), with: .color(.white.opacity(0.85 * press)), lineWidth: 5)
            }
            for x in [r.minX + 22, r.maxX - 22] {
                ctx.fill(Paths.circle(CGPoint(x: x, y: r.midY), 6), with: .color(.white.opacity(0.6)))
            }
            let emojiSize = min(r.height * 0.7, 64)
            let jump = CGFloat(max(0, Anim.bounce(t, freq: 12, damping: 5))) * 14
            ctx.emoji(k.emoji, at: CGPoint(x: r.minX + 40 + emojiSize / 2, y: r.midY - jump),
                      size: emojiSize, rotation: sin(time * 2 + Double(k.swatch)) * 0.08,
                      scaleX: CGFloat(1 + 0.35 * press), scaleY: CGFloat(1 + 0.35 * press))
        }
    }
}
