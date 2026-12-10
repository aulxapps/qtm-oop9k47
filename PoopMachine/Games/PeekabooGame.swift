import SwiftUI

/// Tap clouds, gifts, leaves or eggs to reveal a laughing character. Covers drop back after a few
/// seconds with a new surprise underneath. Uncover everything at once for a celebration.
final class PeekabooGame: MiniGame {
    override var reactsOnQuietPlay: Bool { false }   // reacts at its own counted moments (react() below)
    private struct Cell {
        var rect: CGRect
        var hider: String
        var swatch: Int
        var openedAt: Double?        // nil = covered
        var coveredAt: Double = -10
        var pokedAt: Double = -10
    }

    private var cells: [Cell] = []
    private let cols: Int
    private let rows: Int
    private let cover: String
    private let stayOpen = 3.2
    private var celebratedAt = -10.0
    private var peek: (cell: Int, at: Double)?
    private var nextPeek = 2.0

    private func sway(_ i: Int) -> CGVector {
        CGVector(dx: CGFloat(sin(time * 1.3 + Double(i) * 1.7)) * 9, dy: CGFloat(cos(time * 1.7 + Double(i))) * 7)
    }

    override init(config: GameConfig) {
        let grids = [(2, 2), (2, 3), (3, 3), (2, 4)]
        let grid = grids[config.variant % grids.count]
        cols = grid.0
        rows = grid.1
        let covers = ["☁️", "🎁", "🍃", "🌸", "📦", "🥚", "🌳"]
        cover = covers[Int(config.seed % UInt64(covers.count))]
        super.init(config: config)
    }

    override var funnyWords: [String] { ["Peekaboo!", "Where is it?", "Boo!", "Found you!", "Hello!"] }

    override func layout(first: Bool) {
        let area = playRect
        let gap: CGFloat = 14
        let w = (area.width - gap * CGFloat(cols - 1)) / CGFloat(cols)
        let h = (area.height - gap * CGFloat(rows - 1)) / CGFloat(rows)
        cells = []
        for r in 0..<rows {
            for c in 0..<cols {
                let rect = CGRect(x: area.minX + CGFloat(c) * (w + gap), y: area.minY + CGFloat(r) * (h + gap), width: w, height: h)
                cells.append(Cell(rect: rect, hider: randomCharacter(), swatch: r * cols + c, openedAt: nil, coveredAt: time))
            }
        }
        if LaunchOptions.demo, cells.count > 1 {
            cells[0].openedAt = time + 1.5
            cells[cells.count - 1].openedAt = time + 1.5
        }
    }

    override func update(_ dt: Double) {
        for i in cells.indices {
            if let opened = cells[i].openedAt, time - opened > stayOpen {
                cells[i].openedAt = nil
                cells[i].coveredAt = time
                cells[i].hider = randomCharacter()
                play(.boing, minInterval: 0.15)
            }
        }
        if time > nextPeek {
            nextPeek = time + rng.range(2.2, 3.6)
            let covered = cells.indices.filter { cells[$0].openedAt == nil }
            if let i = covered.randomElement() {
                peek = (i, time)
                play(.giggle(i), volume: 0.45, minInterval: 0.5)
            }
        }
        if let pk = peek, time - pk.at > 1.0 { peek = nil }
        if !cells.isEmpty, cells.allSatisfy({ $0.openedAt != nil }), time - celebratedAt > 4 {
            celebratedAt = time
            play(.tada)
            RouteAudio.shared.react()                            // everyone found
            for c in cells { confetti(at: CGPoint(x: c.rect.midX, y: c.rect.midY), count: 18) }
            Haptics.success()
        }
    }

    override func touchBegan(id: Int, at p: CGPoint) {
        guard let i = cells.firstIndex(where: { $0.rect.contains(p) }) else { tapFeedback(at: p); return }
        let center = CGPoint(x: cells[i].rect.midX, y: cells[i].rect.midY)
        if cells[i].openedAt == nil {
            cells[i].openedAt = time
            play(.whoosh)
            play(voice(for: cells[i].hider, salt: i))
            if cells[i].hider == EmojiArt.poo || rng.chance(config.silliness * 0.4) { play(.giggle(i)) }
            confetti(at: center, count: 20)
        } else {
            cells[i].openedAt = time      // keep it open a bit longer
            cells[i].pokedAt = time
            play(voice(for: cells[i].hider, salt: i + 1))
            sparkles(at: center, count: 8, color: palette.swatch(i).lighter(0.3))
        }
        Haptics.tap()
    }

    override func draw(_ ctx: GraphicsContext) {
        for (i, c) in cells.enumerated() {
            let sw = palette.swatch(c.swatch)
            let sv = sway(i)
            let rect = c.rect.offsetBy(dx: sv.dx, dy: sv.dy)
            // Sneaky peek: the hidden friend pops its head up over the cover
            if let pk = peek, pk.cell == i, c.openedAt == nil {
                let u = (time - pk.at) / 1.0
                let rise = CGFloat(sin(u * .pi)) * rect.height * 0.32
                ctx.emoji(c.hider, at: CGPoint(x: rect.midX + CGFloat(sin(time * 12)) * 4, y: rect.minY + rect.height * 0.12 - rise),
                          size: min(rect.width, rect.height) * 0.42)
            }
            let corner = min(rect.width, rect.height) * 0.18
            let center = CGPoint(x: rect.midX, y: rect.midY)
            let side = min(rect.width, rect.height)

            // Stage behind the cover.
            ctx.fill(Path(roundedRect: rect, cornerRadius: corner), with: .color(sw.lighter(0.35).opacity(0.45)))
            ctx.stroke(Path(roundedRect: rect, cornerRadius: corner), with: .color(.white.opacity(0.35)), lineWidth: 3)

            if let opened = c.openedAt {
                let t = time - opened
                let s = max(0, Anim.spring(t, freq: 13, damping: 5))
                let poke = Anim.bounce(time - c.pokedAt, freq: 16, damping: 5)
                let wiggle = sin(time * 14) * 0.18 * exp(-t * 1.2) + poke * 0.3
                let hop = CGFloat(abs(sin(time * 9))) * 8 * CGFloat(exp(-t * 0.8))
                ctx.emoji(c.hider, at: CGPoint(x: center.x, y: center.y - hop), size: side * 0.62 * CGFloat(s), rotation: wiggle)

                // Cover flies up and away.
                let u = Anim.easeOut(t / 0.45)
                if u < 1 {
                    var cc = ctx
                    cc.opacity = 1 - u
                    cc.fill(Path(roundedRect: rect.offsetBy(dx: 0, dy: -CGFloat(u) * rect.height * 0.9), cornerRadius: corner), with: .color(sw.color))
                    cc.emoji(cover, at: CGPoint(x: center.x, y: center.y - CGFloat(u) * rect.height * 0.9),
                             size: side * 0.75 * CGFloat(1 + 0.3 * u))
                }
            } else {
                // Cover drops back in with a bounce.
                let s = max(0, Anim.spring(time - c.coveredAt, freq: 14, damping: 6))
                let drop = CGFloat(1 - min(1, s)) * rect.height * 0.4
                let bob = CGFloat(sin(time * 2 + Double(i))) * 4
                var cc = ctx
                cc.opacity = min(1, s * 1.5)
                cc.fill(Path(roundedRect: rect.offsetBy(dx: 0, dy: -drop), cornerRadius: corner),
                        with: .linearGradient(Gradient(colors: [sw.lighter(0.15), sw.color]),
                                              startPoint: CGPoint(x: rect.midX, y: rect.minY), endPoint: CGPoint(x: rect.midX, y: rect.maxY)))
                cc.emoji(cover, at: CGPoint(x: center.x, y: center.y - drop + bob), size: side * 0.62,
                         rotation: sin(time * 1.5 + Double(i)) * 0.06)
            }
        }
    }
}
