import SwiftUI

/// Giant xylophone bars stacked full-width (low notes at the bottom). Every finger plays its own
/// note; sliding a finger up or down glides across the bars. One bar may be a silly "toot" key.
final class PianoGame: MiniGame {
    override var reactsOnQuietPlay: Bool { false }   // reacts at its own counted moments (react() below)
    // RouteAudio: counts real gameplay moments so a rare spoken reaction follows play, never every tap
    private var notesSinceLine = 0
    private var lastNoteAt = -100.0
    private struct Key {
        var rect: CGRect
        var midi: Int
        var swatch: Int
        var emoji: String
        var silly: Bool
        var pressedAt: Double = -10
        var releasedAt: Double = -10
    }
    private var notes = SensoryPolish.Gate(perSecond: 12)          // Phase 4: never more than ~6 notes ringing at once
    private static let scale = SensoryPolish.pentatonic(upTo: 1047) // C-major pentatonic, 262–1,047 Hz

    private struct Flyer { var emoji: String; var from: CGPoint; var born: Double; var drift: CGFloat; var swatch: Int }
    private var keys: [Key] = []
    private var flyers: [Flyer] = []
    private var waves: [(key: Int, at: Double)] = []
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
            return Key(rect: rect, midi: Self.scale[min(i, Self.scale.count - 1)], swatch: i,
                       emoji: silly ? EmojiArt.poo : character(i), silly: silly)
        }
    }

    private func keyIndex(at p: CGPoint) -> Int {
        let i = Int(floor((playRect.maxY - p.y) / rowHeight))
        return min(max(i, 0), keyCount - 1)
    }

    private var held: Set<Int> { Set(touchKey.values) }

    private func press(_ i: Int) {
        guard keys.indices.contains(i) else { return }
        let again = time - keys[i].pressedAt < 0.12                  // the same bar within 120 ms: no retrigger
        keys[i].pressedAt = time
        guard !again, notes.allow(time) else { return }
        let k = keys[i]
        notesSinceLine += 1; lastNoteAt = time
        if k.silly {
            play(.toot(config.variant), minInterval: 0)                // the toot key always toots at one pitch
        } else {
            play(.note(k.midi, config.instrument), minInterval: 0)
        }
        Haptics.tap()
        guard !calm else { return }                                   // calm: just the bar lighting up
        floatEmoji(Bool.random() ? "🎵" : "🎶", at: CGPoint(x: k.rect.maxX - 30, y: k.rect.midY), size: 30, rise: 140)
        flyers.append(Flyer(emoji: k.emoji, from: CGPoint(x: k.rect.minX + 70, y: k.rect.midY), born: time,
                            drift: rng.cg(-1, 1), swatch: k.swatch))
        if flyers.count > 14 { flyers.removeFirst() }
        waves.append((i, time))
        if waves.count > 12 { waves.removeFirst() }
        sparkles(at: CGPoint(x: k.rect.midX, y: k.rect.midY), count: 6, color: palette.swatch(k.swatch).lighter(0.3))
    }

    override func touchBegan(id: Int, at p: CGPoint) {
        let i = keyIndex(at: p)
        touchKey[id] = i
        press(i)
    }

    override func touchMoved(id: Int, to p: CGPoint) {
        let i = keyIndex(at: p)
        if touchKey[id] != i {
            if let old = touchKey[id] { keys[old].releasedAt = time }
            touchKey[id] = i
            press(i)
        }
    }

    override func touchEnded(id: Int, at p: CGPoint) { if let i = touchKey.removeValue(forKey: id) { keys[i].releasedAt = time } }
    override func touchCancelled(id: Int) { if let i = touchKey.removeValue(forKey: id) { keys[i].releasedAt = time } }

    override func update(_ dt: Double) {
        if notesSinceLine >= 16, time - lastNoteAt > 4 { notesSinceLine = 0; RouteAudio.shared.react() }   // a tune finished: praise it, never over the notes
        flyers.removeAll { time - $0.born > 1.6 }
        waves.removeAll { time - $0.at > 1.2 }
    }

    private func waveGlow(_ index: Int) -> Double {
        var g = 0.0
        for w in waves {
            let delay = Double(abs(w.key - index)) * 0.07
            let t = time - w.at - delay
            if t > 0 { g = max(g, exp(-t * 6) * (1 - Double(abs(w.key - index)) * 0.18)) }
        }
        return max(0, g)
    }

    override func draw(_ ctx: GraphicsContext) {
        for (index, k) in keys.enumerated() {
            let t = time - k.pressedAt
            // ChatGPT: a held bar dips 4 pt and squashes 8 % (in 45 ms), springing back over 110 ms after release
            let down = held.contains(index) ? min(1, t / 0.045) : max(0, 1 - (time - k.releasedAt) / SensoryPolish.pianoRelease)
            let press = calm ? (t < 0.15 ? 1 : 0) : max(down, waveGlow(index) * 0.6)
            let sw = palette.swatch(k.swatch)
            let dip = calm ? 0 : SensoryPolish.pianoPress * CGFloat(down)
            let r = k.rect.insetBy(dx: 0, dy: k.rect.height * SensoryPolish.pianoSquash / 2 * CGFloat(calm ? 0 : down)).offsetBy(dx: 0, dy: dip)
            let corner = min(22, r.height * 0.35)

            ctx.fill(Path(roundedRect: r.offsetBy(dx: 0, dy: 6), cornerRadius: corner), with: .color(.black.opacity(0.22)))
            // ChatGPT's plush xylophone bar, tinted with the key's colour; ends keep their shape, the middle stretches
            let plush = ctx.artSlices("sensory_piano_bar", in: r, tint: press > 0.02 ? sw.lighter(0.15 + 0.3 * press) : sw.color)
            if !plush {
                ctx.fill(Path(roundedRect: r, cornerRadius: corner),
                         with: .linearGradient(Gradient(colors: [sw.lighter(0.15 + 0.3 * press), sw.color]),
                                               startPoint: CGPoint(x: r.midX, y: r.minY), endPoint: CGPoint(x: r.midX, y: r.maxY)))
            }
            if press > 0.02 {
                ctx.stroke(Path(roundedRect: r, cornerRadius: corner), with: .color(.white.opacity(0.85 * press)), lineWidth: 5)
            }
            for x in [r.minX + 22, r.maxX - 22] where !plush {          // the plush bar has its own pegs
                ctx.fill(Paths.circle(CGPoint(x: x, y: r.midY), 6), with: .color(.white.opacity(0.6)))
            }
            let emojiSize = min(r.height * 0.7, 64)
            let jump = calm ? 0 : CGFloat(max(0, Anim.bounce(t, freq: 12, damping: 5))) * 14
            let dance = calm ? 0 : CGFloat(sin(time * 4 + Double(index) * 0.8)) * 6
            ctx.emoji(k.emoji, at: CGPoint(x: r.minX + 40 + emojiSize / 2, y: r.midY - jump + dance),
                      size: emojiSize, rotation: sin(time * 3 + Double(k.swatch)) * 0.15,
                      scaleX: CGFloat(1 + 0.35 * press), scaleY: CGFloat(1 + 0.35 * press))
        }
        // Each note sends its character flying up in a wiggly arc
        for f in flyers {
            let u = (time - f.born) / 1.6
            let x = f.from.x + CGFloat(u) * width * 0.5 * (0.6 + f.drift * 0.3) + CGFloat(sin(u * 12)) * 20
            let y = f.from.y - CGFloat(u) * (f.from.y - playRect.minY + 40)
            let s = CGFloat(1 - u * 0.4)
            ctx.fill(Paths.circle(CGPoint(x: x, y: y), 30 * s), with: .color(palette.swatch(f.swatch).lighter(0.3).opacity(0.5 * (1 - u))))
            ctx.emoji(f.emoji, at: CGPoint(x: x, y: y), size: 44 * s, rotation: u * 8, opacity: 1 - u * 0.7)
        }
    }
}
