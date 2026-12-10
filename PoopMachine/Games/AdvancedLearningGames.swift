import SwiftUI

// MARK: - Trace & Learn

/// A big letter or number drawn as a glowing track. A pulsing green dot shows where to start and a
/// little star runs ahead to show the direction. The finger leaves real "paint", each part of the
/// track lights up with a rising note, and finishing the shape pops out its picture and says
/// "A! A is for Apple!". Covers A, C, L, O, T, U, V, W, Z and the numbers 1, 2 and 7.
final class TraceGame: MiniGame {
    #if DEBUG
    override var supportsInstructionReplay: Bool { true }
    override func currentReplayInstruction() -> String? {
        guard introduced, doneAt == nil, !checkpoints.isEmpty else { return nil }
        let kind = glyph.label.first?.isNumber == true ? "number" : "letter"
        return "Trace the \(kind) \(glyph.label)!"
    }
    #endif

    private struct Glyph { let label: String; let say: String; let emoji: String; let strokes: [[CGPoint]] }
    private struct Checkpoint { let p: CGPoint; let stroke: Int; var hit: Bool }

    private static func arc(_ cx: CGFloat, _ cy: CGFloat, _ rx: CGFloat, _ ry: CGFloat, _ a0: Double, _ a1: Double) -> [CGPoint] {
        (0...28).map { i in
            let a = a0 + (a1 - a0) * Double(i) / 28
            return CGPoint(x: cx + rx * CGFloat(cos(a)), y: cy + ry * CGFloat(sin(a)))
        }
    }

    private static func pts(_ xy: [(CGFloat, CGFloat)]) -> [CGPoint] { xy.map { CGPoint(x: $0.0, y: $0.1) } }

    private static let glyphs: [Glyph] = [
        Glyph(label: "A", say: "A! A is for Apple!", emoji: "🍎",
              // taught from the top: down to the left, down to the right, then across (phase 3 accuracy)
              strokes: [pts([(0.5, 0.05), (0.1, 0.95)]), pts([(0.5, 0.05), (0.9, 0.95)]), pts([(0.28, 0.62), (0.72, 0.62)])]),
        Glyph(label: "1", say: "One! You wrote number one!", emoji: "☝️",
              strokes: [pts([(0.3, 0.25), (0.55, 0.05), (0.55, 0.95)])]),
        Glyph(label: "O", say: "O! O is for Octopus!", emoji: "🐙",
              strokes: [arc(0.5, 0.5, 0.4, 0.45, -Double.pi / 2, -2.5 * Double.pi)]),     // from the top, round to the left (anticlockwise)
        Glyph(label: "L", say: "L! L is for Lion!", emoji: "🦁",
              strokes: [pts([(0.25, 0.05), (0.25, 0.95), (0.8, 0.95)])]),
        Glyph(label: "C", say: "C! C is for Cow!", emoji: "🐮",
              strokes: [arc(0.56, 0.5, 0.4, 0.45, -0.25 * Double.pi, -1.75 * Double.pi)]),
        Glyph(label: "2", say: "Two! You wrote number two!", emoji: "✌️",
              strokes: [arc(0.5, 0.3, 0.36, 0.25, -Double.pi, 0.2 * Double.pi) + pts([(0.12, 0.95), (0.9, 0.95)])]),
        Glyph(label: "T", say: "T! T is for Tiger!", emoji: "🐯",
              strokes: [pts([(0.1, 0.05), (0.9, 0.05)]), pts([(0.5, 0.05), (0.5, 0.95)])]),
        Glyph(label: "U", say: "U! U is for Umbrella!", emoji: "☂️",
              strokes: [pts([(0.15, 0.05)]) + arc(0.5, 0.6, 0.35, 0.35, Double.pi, 0) + pts([(0.85, 0.05)])]),
        Glyph(label: "V", say: "V! V is for Violin!", emoji: "🎻",
              strokes: [pts([(0.1, 0.05), (0.5, 0.95), (0.9, 0.05)])]),
        Glyph(label: "7", say: "Seven! You wrote number seven!", emoji: "7️⃣",
              strokes: [pts([(0.1, 0.05), (0.9, 0.05), (0.4, 0.95)])]),
        Glyph(label: "Z", say: "Z! Z is for Zebra!", emoji: "🦓",
              strokes: [pts([(0.1, 0.05), (0.9, 0.05), (0.1, 0.95), (0.9, 0.95)])]),
        Glyph(label: "W", say: "W! W is for Whale!", emoji: "🐳",
              strokes: [pts([(0.05, 0.05), (0.27, 0.95), (0.5, 0.35), (0.73, 0.95), (0.95, 0.05)])]),
    ]

    private var glyphIndex: Int
    private var checkpoints: [Checkpoint] = []
    private var ink: [Int: [CGPoint]] = [:]
    private var inkDone: [[CGPoint]] = []
    private var doneAt: Double?
    private var shownAt = 0.0
    private var introduced = false
    private var box: CGRect = .zero

    override init(config: GameConfig) {
        glyphIndex = config.variant % Self.glyphs.count
        super.init(config: config)
    }

    override var wantsTapNotes: Bool { false }
    override var wantsTrail: Bool { false }
    override var wantsTrailNotes: Bool { false }
    override var wantsMusic: Bool { false }
    override var wantsBuddies: Bool { false }
    override var funnyWords: [String] { [] }
    override var idleHintPoint: CGPoint { checkpoints.first(where: { !$0.hit })?.p ?? CGPoint(x: width / 2, y: height / 2) }
    override func allowsNavigationSwipe(from p: CGPoint) -> Bool { !box.insetBy(dx: -50, dy: -50).contains(p) }

    private var glyph: Glyph { Self.glyphs[glyphIndex] }
    private var progress: Double {
        checkpoints.isEmpty ? 0 : Double(checkpoints.filter { $0.hit }.count) / Double(checkpoints.count)
    }

    override func layout(first: Bool) {
        buildGlyph()
        if first, LaunchOptions.demo {
            let half = checkpoints.count / 2
            for i in 0..<half { checkpoints[i].hit = true }
            inkDone = [checkpoints.prefix(half).map { CGPoint(x: $0.p.x + 4, y: $0.p.y - 3) }]
        }
    }

    private func toScreen(_ u: CGPoint) -> CGPoint {
        CGPoint(x: box.minX + u.x * box.width, y: box.minY + u.y * box.height)
    }

    private func buildGlyph() {
        let s = min(width * 0.72, height * 0.46)
        box = CGRect(x: (width - s) / 2, y: height * 0.44 - s / 2, width: s, height: s)
        let spacing = s * 0.07
        var list: [Checkpoint] = []
        for (si, stroke) in glyph.strokes.enumerated() {
            let screen = stroke.map { toScreen($0) }
            guard var prev = screen.first else { continue }
            list.append(Checkpoint(p: prev, stroke: si, hit: false))
            var carry: CGFloat = 0
            for q in screen.dropFirst() {
                var seg = distance(prev, q)
                var start = prev
                while carry + seg >= spacing, seg > 0 {
                    let need = spacing - carry
                    let t = need / seg
                    let np = CGPoint(x: start.x + (q.x - start.x) * t, y: start.y + (q.y - start.y) * t)
                    list.append(Checkpoint(p: np, stroke: si, hit: false))
                    seg -= need
                    start = np
                    carry = 0
                }
                carry += seg
                prev = q
            }
            if let last = screen.last, let lc = list.last, distance(lc.p, last) > spacing * 0.4 {
                list.append(Checkpoint(p: last, stroke: si, hit: false))
            }
        }
        checkpoints = list
        ink = [:]
        inkDone = []
        doneAt = nil
        shownAt = time
    }

    override func touchBegan(id: Int, at p: CGPoint) {
        guard doneAt == nil else { return }
        ink[id] = [p]
        visit(p)
    }

    override func touchMoved(id: Int, to p: CGPoint) {
        guard doneAt == nil, var line = ink[id] else { return }
        if let last = line.last {
            let steps = max(1, Int(distance(last, p) / 10))
            for k in 1...steps {
                let t = CGFloat(k) / CGFloat(steps)
                visit(CGPoint(x: last.x + (p.x - last.x) * t, y: last.y + (p.y - last.y) * t))
            }
        }
        line.append(p)
        if line.count > 600 { line.removeFirst(line.count - 600) }
        ink[id] = line
    }

    override func touchEnded(id: Int, at p: CGPoint) {
        if let line = ink.removeValue(forKey: id), line.count > 1 {
            inkDone.append(line)
            if inkDone.count > 30 { inkDone.removeFirst() }
        }
    }

    override func touchCancelled(id: Int) { ink.removeValue(forKey: id) }

    private func visit(_ p: CGPoint) {
        guard doneAt == nil else { return }
        let r = max(box.width * 0.1, 36)                      // forgiving: at least a toddler's fingertip (phase 3)
        var newly = 0
        for i in checkpoints.indices where !checkpoints[i].hit && distance(checkpoints[i].p, p) < r {
            checkpoints[i].hit = true
            newly += 1
            sparkles(at: checkpoints[i].p, count: 3, color: palette.swatch(i).lighter(0.3), spread: 90)
        }
        guard newly > 0 else { return }
        let prog = progress
        play(.note(config.scale.midi(Int(prog * 9)), .xylophone), volume: 0.4, minInterval: 0.06)
        if prog >= 0.9 { finish() }
    }

    private func finish() {
        for i in checkpoints.indices { checkpoints[i].hit = true }
        doneAt = time
        play(.tada)
        Haptics.success()
        confetti(at: CGPoint(x: box.midX, y: box.midY), count: 60, power: 1.3)
        FunnyVoice.shared.teach(glyph.say)
    }

    override func update(_ dt: Double) {
        if !introduced, time > 0.6 {
            introduced = true
            let kind = glyph.label.first?.isNumber == true ? "number" : "letter"
            FunnyVoice.shared.teach("Trace the \(kind) \(glyph.label)!")
        }
        if let d = doneAt, time - d > 4.2 {
            glyphIndex = (glyphIndex + 1) % Self.glyphs.count
            buildGlyph()
            play(.whoosh)
            FunnyVoice.shared.teach("Now trace \(glyph.label)!")
        }
    }

    override func draw(_ ctx: GraphicsContext) {
        let sw = palette.swatch(glyphIndex)
        let lw = box.width * 0.16
        let appear = CGFloat(max(0, Anim.spring(time - shownAt, freq: 10, damping: 5)))

        let card = Path(roundedRect: box.insetBy(dx: -lw, dy: -lw * 0.8), cornerRadius: 40)
        ctx.fill(card, with: .color(.white.opacity(0.78)))

        for stroke in glyph.strokes {
            var path = Path()
            path.addLines(stroke.map { toScreen($0) })
            ctx.stroke(path, with: .color(sw.color.opacity(0.18)),
                       style: StrokeStyle(lineWidth: lw, lineCap: .round, lineJoin: .round))
            ctx.stroke(path, with: .color(sw.color.opacity(0.55)),
                       style: StrokeStyle(lineWidth: 5, lineCap: .round, lineJoin: .round, dash: [2, 16]))
        }
        for c in checkpoints where c.hit {
            ctx.fill(Paths.circle(c.p, lw * 0.5), with: .color(sw.color))
        }

        let inkColor = palette.swatch(glyphIndex + 3).color
        let lines = inkDone + Array(ink.values)
        for line in lines where line.count > 1 {
            var path = Path()
            path.addLines(line)
            ctx.stroke(path, with: .color(inkColor.opacity(0.85)),
                       style: StrokeStyle(lineWidth: 14, lineCap: .round, lineJoin: .round))
        }

        // ClassicArt: the plush magic pencil leads the way (tip on the next spot, tilted 10° toward the stroke, squashed to
        // 90 % while a finger traces); the gold star waits at the last spot as the reward. Finished: the pencil dances ±18°
        // three times over 600 ms and the star grows to 125 % then lands on its head like a crown (calm: still, fades in).
        let pencilSide = max(56, lw * 1.6)
        if doneAt == nil, let i = checkpoints.firstIndex(where: { !$0.hit }), let last = checkpoints.last {
            ctx.art(ClassicArt.traceStar, at: last.p, size: lw * 1.3, shadow: ClassicArt.soft)
            let tip = checkpoints[i].p
            let next = checkpoints[min(checkpoints.count - 1, i + 1)].p
            let lean = calm ? 0 : max(-0.18, min(0.18, Double(next.x - tip.x) / 60)) * (10.0 / 10.3)   // ≤ 10° toward the stroke
            let press: CGFloat = activeTouchCount > 0 && !calm ? 0.9 : 1
            ctx.art(ClassicArt.tracePencil, at: CGPoint(x: tip.x + pencilSide * 0.18, y: tip.y - pencilSide * 0.42 * press), size: pencilSide,
                    rotation: 0.35 + lean, scaleX: 1, scaleY: press, shadow: ClassicArt.soft)
        }
        if let d = doneAt, let last = checkpoints.last {
            let t = time - d
            let at = CGPoint(x: last.p.x + pencilSide * 0.18, y: last.p.y - pencilSide * 0.42)
            ctx.art(ClassicArt.tracePencil, at: at, size: pencilSide, rotation: 0.35 + (calm ? 0 : ClassicArt.wiggle(t, degrees: 18, count: 3, duration: 0.6)), shadow: ClassicArt.soft)
            let grow: CGFloat = calm ? 1 : t < 0.25 ? 1 + 0.25 * CGFloat(sin(t / 0.25 * .pi)) : 1
            let crown = CGPoint(x: at.x + pencilSide * 0.12, y: at.y - pencilSide * 0.55)
            ctx.art(ClassicArt.traceStar, at: crown, size: pencilSide * 0.55 * grow, opacity: calm ? min(1, t / 0.18) : 1)
        }

        if doneAt == nil, let i = checkpoints.firstIndex(where: { !$0.hit }) {
            let p = checkpoints[i].p
            let pulse = calm ? 1 : 1 + 0.15 * CGFloat(sin(time * 6))
            ctx.fill(Paths.circle(p, lw * 0.45 * pulse), with: .color(Color(hue: 0.33, saturation: 0.75, brightness: 0.9)))
            ctx.stroke(Paths.circle(p, lw * 0.45 * pulse), with: .color(.white), lineWidth: 4)
            let hop = Int((time * 6).truncatingRemainder(dividingBy: 5))
            let ahead = min(checkpoints.count - 1, i + 1 + hop)
            if checkpoints[ahead].stroke == checkpoints[i].stroke {
                ctx.emoji("⭐️", at: checkpoints[ahead].p, size: 26, opacity: 0.85)
            }
        }

        ctx.bubbleText(glyph.label, at: CGPoint(x: width / 2, y: playRect.minY + 40), size: 54, color: sw.color, scale: appear)
        let picY = min(height - 90, box.maxY + lw + 70)
        if let d = doneAt {
            let k = CGFloat(max(0, Anim.spring(time - d, freq: 9, damping: 5)))
            ctx.emoji(glyph.emoji, at: CGPoint(x: width / 2, y: picY), size: 120 * k, rotation: sin(time * 3) * 0.15)
        } else {
            ctx.emoji(glyph.emoji, at: CGPoint(x: width / 2, y: picY), size: 70, opacity: 0.45)
        }
    }
}

// MARK: - Shadow Match

/// Three or four friends sit at the bottom; their shadows wait at the top. Drag each one onto its
/// own shadow: it snaps in, makes its sound and the voice names it. Several fingers can drag at
/// once. Wrong shadow → a gentle "boing" and it floats home. Match them all for a party.
final class ShadowMatchGame: MiniGame {
    private static let pool: [(emoji: String, name: String)] = [
        ("🐘", "Elephant"), ("🦒", "Giraffe"), ("🐢", "Turtle"), ("🦋", "Butterfly"), ("🚀", "Rocket"),
        ("🍌", "Banana"), ("🐳", "Whale"), ("🦕", "Dinosaur"), ("🚗", "Car"), ("🐰", "Bunny"),
        ("🦀", "Crab"), ("🍎", "Apple"), ("🐶", "Puppy"), ("🦆", "Duck"), ("🐌", "Snail"), ("⭐️", "Star"),
    ]

    private struct Piece {
        let emoji: String; let name: String
        var p: CGPoint; let home: CGPoint; let slot: CGPoint
        var placed = false; var placedAt = -10.0; var held = false; var pokedAt = -10.0
    }

    private var pieces: [Piece] = []
    private var grabs: [Int: (index: Int, offset: CGVector)] = [:]
    private var doneAt: Double?
    private var cheered = false
    private var introduced = false
    private let count: Int

    override init(config: GameConfig) {
        count = config.variant < 6 ? 3 : 4
        super.init(config: config)
    }

    override var wantsTapNotes: Bool { false }
    override var wantsTrailNotes: Bool { false }
    override var wantsBuddies: Bool { false }
    override var funnyWords: [String] { [] }
    override var idleHintPoint: CGPoint { pieces.first(where: { !$0.placed })?.p ?? CGPoint(x: width / 2, y: height / 2) }
    override func allowsNavigationSwipe(from p: CGPoint) -> Bool { nearestPiece(to: p, placed: false) == nil }

    private var pieceSize: CGFloat { min(110, width / CGFloat(count) * 0.68) }

    override func layout(first: Bool) {
        newRound()
        if first, LaunchOptions.demo, !pieces.isEmpty {
            pieces[0].placed = true
            pieces[0].p = pieces[0].slot
        }
    }

    private func newRound() {
        let picks = Array(Self.pool.shuffled(using: &rng).prefix(count))
        let slotY = height * 0.34
        let homeY = height * 0.72
        let slotXs = (0..<count).map { width * (CGFloat($0) + 0.5) / CGFloat(count) }
        var homeXs = slotXs.shuffled(using: &rng)
        if count > 1, homeXs == slotXs { homeXs.swapAt(0, 1) }
        pieces = picks.enumerated().map { (k, item) -> Piece in
            let home = CGPoint(x: homeXs[k], y: homeY + (k % 2 == 0 ? -24 : 24))
            return Piece(emoji: item.emoji, name: item.name, p: home, home: home, slot: CGPoint(x: slotXs[k], y: slotY))
        }
        grabs = [:]
        doneAt = nil
        cheered = false
    }

    private func nearestPiece(to p: CGPoint, placed: Bool) -> Int? {
        var best: Int?
        var bestD = pieceSize * 0.8
        for i in pieces.indices where pieces[i].placed == placed && !pieces[i].held {
            let d = distance(pieces[i].p, p)
            if d < bestD { bestD = d; best = i }
        }
        return best
    }

    override func touchBegan(id: Int, at p: CGPoint) {
        if let i = nearestPiece(to: p, placed: false) {
            grabs[id] = (i, CGVector(dx: pieces[i].p.x - p.x, dy: pieces[i].p.y - p.y))
            pieces[i].held = true
            play(.pop(i), volume: 0.5)
            Haptics.tap()
        } else if let i = nearestPiece(to: p, placed: true) {
            pieces[i].pokedAt = time
            FunnyVoice.shared.teach(pieces[i].name + "!")
            play(voice(for: pieces[i].emoji, salt: i), volume: 0.6)
            sparkles(at: pieces[i].p, count: 10, color: palette.swatch(i).lighter(0.3))
        } else {
            tapFeedback(at: p)
        }
    }

    override func touchMoved(id: Int, to p: CGPoint) {
        guard let g = grabs[id] else { return }
        pieces[g.index].p = CGPoint(x: p.x + g.offset.dx, y: p.y + g.offset.dy)
    }

    override func touchEnded(id: Int, at p: CGPoint) {
        guard let g = grabs.removeValue(forKey: id) else { return }
        drop(g.index)
    }

    override func touchCancelled(id: Int) {
        if let g = grabs.removeValue(forKey: id) { pieces[g.index].held = false }
    }

    private func drop(_ i: Int) {
        pieces[i].held = false
        let piece = pieces[i]
        let snap = pieceSize * 0.75
        if distance(piece.p, piece.slot) < snap {
            pieces[i].placed = true
            pieces[i].placedAt = time
            pieces[i].p = piece.slot
            play(.chime(config.scale.midi(i + 5)))
            play(voice(for: piece.emoji, salt: i), volume: 0.6)
            FunnyVoice.shared.teach(piece.name + "!")
            confetti(at: piece.slot, count: 26)
            Haptics.success()
            if pieces.allSatisfy({ $0.placed }) { doneAt = time }
        } else if pieces.contains(where: { $0.slot != piece.slot && distance($0.slot, piece.p) < snap }) {
            play(.boing)
            FunnyVoice.shared.say("Oops! Try another one!")
        }
    }

    override func update(_ dt: Double) {
        if !introduced, time > 0.6 {
            introduced = true
            FunnyVoice.shared.teach("Match the shadows!")
        }
        let k = CGFloat(min(1, dt * 8))
        for i in pieces.indices where !pieces[i].held && !pieces[i].placed {
            pieces[i].p.x += (pieces[i].home.x - pieces[i].p.x) * k
            pieces[i].p.y += (pieces[i].home.y - pieces[i].p.y) * k
        }
        if let d = doneAt {
            if !cheered, time - d > 1.0 {
                cheered = true
                play(.tada)
                FunnyVoice.shared.teach("You matched them all!")
                for j in 0..<4 { confetti(at: CGPoint(x: width * CGFloat(j + 1) / 5, y: height * 0.25), count: 20, power: 1.2) }
            }
            if time - d > 4.2 { newRound(); play(.whoosh) }
        }
    }

    private func layer(_ p: Piece) -> Int { p.held ? 2 : (p.placed ? 0 : 1) }

    override func draw(_ ctx: GraphicsContext) {
        ctx.bubbleText("Match!", at: CGPoint(x: width / 2, y: playRect.minY + 34), size: 40, color: palette.color(2))
        for (i, pc) in pieces.enumerated() {
            let s = pc.slot
            let r = pieceSize * 0.64
            // ClassicArt: every silhouette stands on the plush display platform (the drop target). A match = a tiny
            // trampoline: the platform squashes 12 % and widens to 108 % while the piece bounces (calm: still).
            let tp = pc.placed && !calm ? time - pc.placedAt : -1
            let tramp = ClassicArt.squash(tp, sx: 1.08, sy: 0.88, duration: 0.45)
            let base = CGPoint(x: s.x, y: s.y + pieceSize * 0.58)
            if !ctx.art(ClassicArt.shadowPlatform, at: base, size: pieceSize * 1.25, scaleX: tramp.width, scaleY: tramp.height, shadow: ClassicArt.contact) {
                ctx.fill(Paths.circle(s, r), with: .color(.white.opacity(0.6)))
            }
            ctx.stroke(Paths.circle(s, r), with: .color(palette.foreground.opacity(0.3)),
                       style: StrokeStyle(lineWidth: 4, dash: [10, 8]))
            if !pc.placed {
                var c = ctx
                c.opacity = 0.3 + 0.08 * sin(time * 3 + Double(i))
                let sz = pieceSize
                c.drawLayer { layer in
                    var m = ColorMatrix()
                    m.r1 = 0; m.r2 = 0; m.r3 = 0; m.r5 = 0.32
                    m.g1 = 0; m.g2 = 0; m.g3 = 0; m.g5 = 0.27
                    m.b1 = 0; m.b2 = 0; m.b3 = 0; m.b5 = 0.42
                    layer.addFilter(.colorMatrix(m))
                    layer.emoji(pc.emoji, at: s, size: sz)
                }
            }
        }
        // Drag lanes: placed pieces first, held pieces on top.
        let order = pieces.indices.sorted { layer(pieces[$0]) < layer(pieces[$1]) }
        for i in order {
            let pc = pieces[i]
            let b = calm ? 0 : CGFloat(Anim.bounce(time - max(pc.placedAt, pc.pokedAt)))
            var scale: CGFloat = 1 + b * 0.35
            var at = pc.p
            if pc.placed {
                let t = time - pc.placedAt
                if calm {                                             // calm: it crossfades into its silhouette over 180 ms
                    ctx.emoji(pc.emoji, at: at, size: pieceSize, opacity: min(1, t / 0.18)); continue
                }
                at.y -= ClassicArt.hop(t, height: 18, duration: 0.45)     // bounced 18 pt off the platform and caught
                let shade = 0.10 + 0.12 * min(1, t / 0.45)               // its shadow darkens 10 % → 22 % as it lands
                ctx.fill(Path(ellipseIn: CGRect(x: pc.slot.x - pieceSize * 0.3, y: pc.slot.y + pieceSize * 0.38, width: pieceSize * 0.6, height: 12)),
                         with: .color(.black.opacity(shade)))
            }
            if pc.held {
                scale = 1.15
                ctx.fill(Path(ellipseIn: CGRect(x: pc.p.x - 40, y: pc.p.y + pieceSize * 0.45, width: 80, height: 18)),
                         with: .color(.black.opacity(0.15)))
            }
            let wobble = pc.placed || pc.held || calm ? 0 : sin(time * 2.5 + Double(i)) * 0.08
            ctx.emoji(pc.emoji, at: at, size: pieceSize, rotation: wobble, scaleX: scale, scaleY: scale)
        }
    }
}

// MARK: - Colour Sort

/// Smiley balls float in the middle; colour buckets wait at the bottom. Drag a ball into the
/// bucket of the same colour: "Blue!" plop, the bucket wiggles and fills up. Wrong bucket →
/// "That's red!" and it bounces home. Sort them all for a celebration and a new set of colours.
final class ColorSortGame: MiniGame {
    private static let colours: [(name: String, color: Color)] = [
        ("Red", Color(red: 0.95, green: 0.27, blue: 0.27)), ("Blue", Color(red: 0.22, green: 0.47, blue: 0.95)),
        ("Yellow", Color(red: 1.0, green: 0.82, blue: 0.12)), ("Green", Color(red: 0.27, green: 0.78, blue: 0.36)),
        ("Purple", Color(red: 0.62, green: 0.38, blue: 0.92)), ("Orange", Color(red: 1.0, green: 0.56, blue: 0.12)),
        ("Pink", Color(red: 1.0, green: 0.5, blue: 0.75)),
    ]

    private struct Ball {
        let colour: Int; let shape: FunShape; let home: CGPoint; let phase: Double
        var p: CGPoint; var held = false; var sorted = false; var sortedAt = -10.0
    }
    private struct Bucket { let colour: Int; let p: CGPoint; var count = 0; var wiggleAt = -10.0; var caughtAt = -10.0 }

    private var balls: [Ball] = []
    private var buckets: [Bucket] = []
    private var grabs: [Int: (index: Int, offset: CGVector)] = [:]
    private var doneAt: Double?
    private var cheered = false
    private var introduced = false
    private let bucketCount: Int
    private let ballR: CGFloat = 34

    override init(config: GameConfig) {
        bucketCount = config.variant < 4 ? 2 : 3
        super.init(config: config)
    }

    override var wantsTapNotes: Bool { false }
    override var wantsTrailNotes: Bool { false }
    override var wantsBuddies: Bool { false }
    override var funnyWords: [String] { [] }
    override var idleHintPoint: CGPoint { balls.first(where: { !$0.sorted })?.p ?? CGPoint(x: width / 2, y: height / 2) }
    override func allowsNavigationSwipe(from p: CGPoint) -> Bool { ballIndex(at: p) == nil }

    private var bucketW: CGFloat { min(150, width / CGFloat(bucketCount) * 0.8) }

    override func layout(first: Bool) {
        newRound()
        if first, LaunchOptions.demo, let i = balls.indices.first {
            sortBall(i, into: buckets.firstIndex(where: { $0.colour == balls[i].colour }) ?? 0, silent: true)
        }
    }

    private func newRound() {
        let picks = Array(Array(0..<Self.colours.count).shuffled(using: &rng).prefix(bucketCount))
        let by = height * 0.8
        buckets = picks.enumerated().map { (k, c) -> Bucket in
            Bucket(colour: c, p: CGPoint(x: width * (CGFloat(k) + 0.5) / CGFloat(bucketCount), y: by))
        }
        var list: [(Int, FunShape)] = []
        for c in picks { for _ in 0..<3 { list.append((c, rng.pick(FunShape.allCases))) } }
        list.shuffle(using: &rng)
        let cols = 3
        let rows = Int(ceil(Double(list.count) / Double(cols)))
        let area = CGRect(x: 40, y: height * 0.24, width: width - 80, height: height * 0.36)
        balls = list.enumerated().map { (k, item) -> Ball in
            let r = k / cols, c = k % cols
            let x = area.minX + area.width * (CGFloat(c) + 0.5) / CGFloat(cols) + rng.cg(-14, 14)
            let y = area.minY + area.height * (CGFloat(r) + 0.5) / CGFloat(rows) + rng.cg(-10, 10)
            let home = CGPoint(x: x, y: y)
            return Ball(colour: item.0, shape: item.1, home: home, phase: rng.range(0, 6), p: home)
        }
        grabs = [:]
        doneAt = nil
        cheered = false
    }

    private func ballIndex(at p: CGPoint) -> Int? {
        var best: Int?
        var bestD = ballR * 1.6
        for i in balls.indices where !balls[i].sorted && !balls[i].held {
            let d = distance(balls[i].p, p)
            if d < bestD { bestD = d; best = i }
        }
        return best
    }

    private func bucketIndex(at p: CGPoint) -> Int? {
        buckets.indices.first { b in
            abs(p.x - buckets[b].p.x) < bucketW * 0.6 && p.y > buckets[b].p.y - 110 && p.y < buckets[b].p.y + 70
        }
    }

    override func touchBegan(id: Int, at p: CGPoint) {
        if let i = ballIndex(at: p) {
            grabs[id] = (i, CGVector(dx: balls[i].p.x - p.x, dy: balls[i].p.y - p.y))
            balls[i].held = true
            play(.squeak(i), volume: 0.5)
            Haptics.tap()
        } else if let b = bucketIndex(at: p) {
            buckets[b].wiggleAt = time
            FunnyVoice.shared.teach(Self.colours[buckets[b].colour].name + "!")
            play(.boing, volume: 0.5)
        } else {
            tapFeedback(at: p)
        }
    }

    override func touchMoved(id: Int, to p: CGPoint) {
        guard let g = grabs[id] else { return }
        balls[g.index].p = CGPoint(x: p.x + g.offset.dx, y: p.y + g.offset.dy)
    }

    override func touchEnded(id: Int, at p: CGPoint) {
        guard let g = grabs.removeValue(forKey: id) else { return }
        let i = g.index
        balls[i].held = false
        guard let b = bucketIndex(at: balls[i].p) else { return }
        if buckets[b].colour == balls[i].colour {
            sortBall(i, into: b, silent: false)
        } else {
            buckets[b].wiggleAt = time
            play(.boing)
            FunnyVoice.shared.teach("That's \(Self.colours[balls[i].colour].name.lowercased())!")
        }
    }

    override func touchCancelled(id: Int) {
        if let g = grabs.removeValue(forKey: id) { balls[g.index].held = false }
    }

    private func sortBall(_ i: Int, into b: Int, silent: Bool) {
        balls[i].sorted = true
        balls[i].sortedAt = time
        buckets[b].count += 1
        buckets[b].wiggleAt = time
        buckets[b].caughtAt = time
        guard !silent else { return }
        let col = Self.colours[balls[i].colour]
        play(.plop(i))
        play(.note(config.scale.midi(buckets[b].count + 3), .bell), volume: 0.5)
        FunnyVoice.shared.teach(col.name + "!")
        confetti(at: buckets[b].p, count: 18, colors: [col.color, .white])
        Haptics.success()
        if balls.allSatisfy({ $0.sorted }) { doneAt = time }
    }

    override func update(_ dt: Double) {
        if !introduced, time > 0.6 {
            introduced = true
            FunnyVoice.shared.teach("Sort the colours!")
        }
        let k = CGFloat(min(1, dt * 7))
        for i in balls.indices where !balls[i].held && !balls[i].sorted {
            let bob = calm ? 0 : CGFloat(sin(time * 2 + balls[i].phase)) * 8
            balls[i].p.x += (balls[i].home.x - balls[i].p.x) * k
            balls[i].p.y += (balls[i].home.y + bob - balls[i].p.y) * k
        }
        if let d = doneAt {
            if !cheered, time - d > 0.8 {
                cheered = true
                play(.tada)
                FeedbackVoice.legacyWin("All sorted! Great job!", finished: true)
                for b in buckets { confetti(at: b.p, count: 30, power: 1.3) }
            }
            if time - d > 4 { newRound(); play(.whoosh) }
        }
    }

    override func draw(_ ctx: GraphicsContext) {
        ctx.bubbleText("Sort!", at: CGPoint(x: width / 2, y: playRect.minY + 34), size: 40, color: palette.color(1))
        // Balls on their way in are drawn first, so they slip in behind the bucket's front rim.
        for i in balls.indices where balls[i].sorted { drawBall(ctx, i) }
        for b in buckets {
            let col = Self.colours[b.colour]
            let wig = calm ? 0 : Anim.bounce(time - b.wiggleAt, freq: 18, damping: 6) * 0.25
            var c = ctx
            let tc = time - b.caughtAt
            // ClassicArt: the tinted plush bucket is the drop target. A catch = a round belly (118 % wide) and two
            // tiny 8 pt hiccup hops over 500 ms; calm keeps it still with a coloured success outline.
            let hic = calm ? 0 : ClassicArt.hop(tc, height: 8, duration: 0.5, count: 2)
            let belly = calm ? 1 : ClassicArt.squash(tc, sx: 1.18, sy: 0.96, duration: 0.5).width
            c.translateBy(x: b.p.x, y: b.p.y - hic)
            c.rotate(by: .radians(wig))
            let w = bucketW
            let shade = ClassicArt.Shadow(blur: 6 + 4 * CGFloat(min(1, max(0, 0.5 - tc) / 0.5)), opacity: 0.15, offset: 3)
            if c.art(ClassicArt.sortBucket, at: CGPoint(x: 0, y: 4), size: w * 1.15, scaleX: belly, tint: col.color.opacity(0.9) , shadow: shade) {
                if calm, tc >= 0, tc < 0.6 {
                    c.stroke(Path(ellipseIn: CGRect(x: -w * 0.6, y: -w * 0.55, width: w * 1.2, height: w * 1.15)), with: .color(col.color), lineWidth: 5)
                }
                for k in 0..<b.count {
                    c.fill(Paths.circle(CGPoint(x: CGFloat(k - 1) * 22, y: -w * 0.42), 8), with: .color(.white))
                }
                c.draw(Text(col.name).font(.system(size: 22, weight: .heavy, design: .rounded)).foregroundColor(Color(white: 0.15)),
                       at: CGPoint(x: 0, y: w * 0.62))
                continue
            }
            var body = Path()
            body.move(to: CGPoint(x: -w / 2, y: -40))
            body.addLine(to: CGPoint(x: w / 2, y: -40))
            body.addLine(to: CGPoint(x: w * 0.38, y: 50))
            body.addQuadCurve(to: CGPoint(x: -w * 0.38, y: 50), control: CGPoint(x: 0, y: 62))
            body.closeSubpath()
            c.fill(body, with: .color(col.color))
            c.stroke(body, with: .color(Color(white: 0.15)), lineWidth: 4)
            c.fill(Path(ellipseIn: CGRect(x: -w / 2, y: -52, width: w, height: 24)), with: .color(col.color.opacity(0.6)))
            c.stroke(Path(ellipseIn: CGRect(x: -w / 2, y: -52, width: w, height: 24)), with: .color(Color(white: 0.15)), lineWidth: 4)
            for k in 0..<b.count {
                c.fill(Paths.circle(CGPoint(x: CGFloat(k - 1) * 22, y: 10), 8), with: .color(.white))
            }
            c.draw(Text(col.name).font(.system(size: 22, weight: .heavy, design: .rounded)).foregroundColor(.white),
                   at: CGPoint(x: 0, y: 34))
        }
        let order = balls.indices.filter { !balls[$0].sorted }.sorted { (balls[$0].held ? 1 : 0) < (balls[$1].held ? 1 : 0) }
        for i in order { drawBall(ctx, i) }
    }

    /// One sorting thing. Round ones are the tinted stitched ball (the draggable object); the other shapes stay drawn
    /// so the shape names still teach. Into the bucket: squashed to 80 % tall on landing (calm: a 150 ms fade).
    private func drawBall(_ ctx: GraphicsContext, _ i: Int) {
        let ball = balls[i]
        var p = ball.p
        var r = ballR * (ball.held ? 1.15 : 1)
        var fade = 1.0, sy: CGFloat = 1
        if ball.sorted {
            let t = time - ball.sortedAt
            let span = calm ? 0.15 : 0.5
            guard t < span else { return }
            if let b = buckets.first(where: { $0.colour == ball.colour }) {
                if calm {
                    fade = 1 - t / span
                } else {
                    let u = CGFloat(Anim.easeOut(t / 0.5))
                    p = CGPoint(x: ball.p.x + (b.p.x - ball.p.x) * u, y: ball.p.y + (b.p.y - 20 - ball.p.y) * u)
                    r *= 1 - u * 0.6
                    if u > 0.8 { sy = 0.8 }
                }
            }
        }
        let col = Self.colours[ball.colour].color
        if ball.shape == .circle,
           ctx.art(ClassicArt.sortBall, at: p, size: r * 2.1, scaleY: sy, opacity: fade, tint: col,
                   shadow: ball.held ? ClassicArt.Shadow(blur: 6, opacity: 0.18, offset: 9) : ClassicArt.soft) {
            ctx.cuteFace(at: CGPoint(x: p.x, y: p.y + r * 0.05), radius: r * 0.6, laughing: ball.held)
            return
        }
        var c = ctx
        c.opacity *= fade
        c.fill(ball.shape.path(p, r), with: .color(col))
        c.stroke(ball.shape.path(p, r), with: .color(Color(white: 0.15)), lineWidth: 3)
        c.fill(Paths.circle(CGPoint(x: p.x - r * 0.35, y: p.y - r * 0.4), r * 0.16), with: .color(.white.opacity(0.6)))
        c.cuteFace(at: CGPoint(x: p.x, y: p.y + r * 0.05), radius: r * 0.7, laughing: ball.held)
    }
}

// MARK: - Where's my nose? (body parts)

/// A big friendly face asks "Where is the nose?". Tap the right part for a star and a cheer.
/// Every part does something silly when touched (the nose honks, ears wiggle, hair springs, eyes
/// blink, the mouth pokes out its tongue) and the voice names it, so there's no wrong answer.
final class BodyPartsGame: MiniGame {
    #if DEBUG
    override var supportsInstructionReplay: Bool { true }
    override func currentReplayInstruction() -> String? {
        guard let target else { return nil }
        return question(target)
    }
    #endif

    private enum Part: Int, CaseIterable {
        case eyes, ears, nose, mouth, hair, hands, feet
        var name: String { ["eyes", "ears", "nose", "mouth", "hair", "hands", "feet"][rawValue] }
        var plural: Bool { self == .eyes || self == .ears || self == .hands || self == .feet }
        var icon: String { ["👀", "👂", "👃", "👄", "💇", "", ""][rawValue] }     // hands/feet show their plush picture
        /// ClassicArt: the plush hand and foot are real answers on the buddy (only when their pictures are bundled).
        var art: String? { self == .hands ? ClassicArt.bodyHand : self == .feet ? ClassicArt.bodyFoot : nil }
        static var playable: [Part] { allCases.filter { p in p.art.map { ArtImageCache.has($0) } ?? true } }
    }

    private var poked: [Part: Double] = [:]
    private var target: Part?
    private var askAt = 0.8
    private var lastAsked = -100.0
    private var stars = 0
    private var cheerAt = -10.0
    private var look = CGPoint.zero
    private var order: [Part]
    private var orderIndex = 0

    override init(config: GameConfig) {
        var r = SeededRandom(seed: config.seed ^ 0xF00D)
        order = Part.playable.shuffled(using: &r)
        super.init(config: config)
    }

    override var wantsTapNotes: Bool { false }
    override var wantsMusic: Bool { false }
    override var wantsBuddies: Bool { false }
    override var funnyWords: [String] { [] }
    override var idleHintPoint: CGPoint { target.map { point(of: $0) } ?? center }

    private var center: CGPoint { CGPoint(x: width / 2, y: height * 0.5) }
    private var R: CGFloat { min(width * 0.34, height * 0.22) }

    private func point(of part: Part) -> CGPoint {
        let c = center, r = R
        switch part {
        case .eyes: return CGPoint(x: c.x - r * 0.38, y: c.y - r * 0.15)
        case .ears: return CGPoint(x: c.x - r * 1.02, y: c.y)
        case .nose: return CGPoint(x: c.x, y: c.y + r * 0.15)
        case .mouth: return CGPoint(x: c.x, y: c.y + r * 0.52)
        case .hair: return CGPoint(x: c.x, y: c.y - r * 1.0)
        case .hands: return limb(.hands, side: -1)
        case .feet: return limb(.feet, side: -1)
        }
    }

    /// Where a plush hand or foot sits: hands out to the sides below the ears, feet under the chin.
    private func limb(_ part: Part, side: CGFloat) -> CGPoint {
        let c = center, r = R
        return part == .hands ? CGPoint(x: c.x + side * r * 1.2, y: c.y + r * 0.78) : CGPoint(x: c.x + side * r * 0.42, y: c.y + r * 1.28)
    }

    private func part(at p: CGPoint) -> Part? {
        let c = center, r = R
        for side in [-1.0, 1.0] where distance(p, CGPoint(x: c.x + CGFloat(side) * r * 0.38, y: c.y - r * 0.15)) < r * 0.27 { return .eyes }
        if distance(p, point(of: .nose)) < r * 0.22 { return .nose }
        if abs(p.x - c.x) < r * 0.42, abs(p.y - (c.y + r * 0.52)) < r * 0.2 { return .mouth }
        for side in [-1.0, 1.0] where distance(p, CGPoint(x: c.x + CGFloat(side) * r * 1.02, y: c.y)) < r * 0.34 { return .ears }
        for limbPart in [Part.hands, .feet] where order.contains(limbPart) {
            for side in [-1.0, 1.0] where distance(p, limb(limbPart, side: CGFloat(side))) < r * 0.3 { return limbPart }
        }
        if p.y < c.y - r * 0.62, abs(p.x - c.x) < r * 0.95, distance(p, c) < r * 1.35 { return .hair }
        return nil
    }

    private func question(_ part: Part) -> String {
        part.plural ? "Where are the \(part.name)?" : "Where is the \(part.name)?"
    }

    private func ask() {
        let next = order[orderIndex % order.count]
        orderIndex += 1
        target = next
        lastAsked = time
        FunnyVoice.shared.teach(question(next))
    }

    override func touchBegan(id: Int, at p: CGPoint) {
        look = p
        guard let hit = part(at: p) else {
            if distance(p, center) < R { play(.giggle(id), volume: 0.6); FunnyVoice.shared.say("Hee hee!") } else { tapFeedback(at: p) }
            return
        }
        poked[hit] = time
        switch hit {
        case .eyes: play(.click); play(.sparkle, volume: 0.4)
        case .ears: play(.boing)
        case .nose: play(.voice(.honk), volume: 0.7)
        case .mouth: play(.giggle(stars))
        case .hair: play(.wobble(stars))
        case .hands: play(.sparkle, volume: 0.5)
        case .feet: play(.boing)
        }
        if hit == target {
            stars += 1
            cheerAt = time
            target = nil
            askAt = time + 2.4
            FeedbackVoice.legacyWin("Yes! " + (hit.plural ? "Those are the \(hit.name)!" : "That's the \(hit.name)!"))
            confetti(at: p, count: 30)
            Haptics.success()
            if stars % 5 == 0 { play(.tada); confetti(at: CGPoint(x: width / 2, y: height * 0.25), count: 50, power: 1.3) }
        } else {
            FunnyVoice.shared.teach(hit.plural ? "Those are the \(hit.name)!" : "That's the \(hit.name)!")
            if target != nil { askAt = time + 2.6 }
        }
    }

    override func touchMoved(id: Int, to p: CGPoint) { look = p }

    override func update(_ dt: Double) {
        if time >= askAt {
            askAt = .infinity
            if let t = target { lastAsked = time; FunnyVoice.shared.teach(question(t)) } else { ask() }
        }
        if let t = target, askAt == .infinity, time - lastTouchTime > 6, time - lastAsked > 9 {
            lastAsked = time
            FunnyVoice.shared.teach(question(t))
        }
    }

    override func draw(_ ctx: GraphicsContext) {
        let c = center, r = R
        let sw = palette.swatch(config.variant)
        let skin = Color(hue: sw.h, saturation: 0.32, brightness: 1)
        let ink = Color(white: 0.14)
        func since(_ p: Part) -> Double { time - (poked[p] ?? -10) }

        // Ears
        let earWig = Anim.bounce(since(.ears), freq: 20, damping: 5) * 0.6
        for side in [-1.0, 1.0] {
            var e = ctx
            e.translateBy(x: c.x + CGFloat(side) * r * 1.0, y: c.y)
            e.rotate(by: .radians(earWig * side))
            e.fill(Paths.circle(.zero, r * 0.28), with: .color(skin))
            e.stroke(Paths.circle(.zero, r * 0.28), with: .color(ink), lineWidth: 5)
            e.fill(Paths.circle(CGPoint(x: CGFloat(side) * 3, y: 0), r * 0.14), with: .color(Color.pink.opacity(0.4)))
        }
        // Head
        ctx.fill(Paths.circle(c, r), with: .radialGradient(Gradient(colors: [.white, skin]), center: CGPoint(x: c.x - r * 0.3, y: c.y - r * 0.4), startRadius: 0, endRadius: r * 1.4))
        ctx.stroke(Paths.circle(c, r), with: .color(ink), lineWidth: 6)
        // Hair
        let spring = CGFloat(Anim.bounce(since(.hair), freq: 16, damping: 4)) * r * 0.35
        let hairCol = palette.swatch(config.variant + 2).color
        for k in -2...2 {
            let a = Double(k) * 0.32 - Double.pi / 2
            let hp = CGPoint(x: c.x + CGFloat(cos(a)) * r * 0.9, y: c.y + CGFloat(sin(a)) * r * 0.9 - spring * (1 - CGFloat(abs(k)) * 0.25))
            ctx.fill(Paths.circle(hp, r * 0.26), with: .color(hairCol))
            ctx.stroke(Paths.circle(hp, r * 0.26), with: .color(ink), lineWidth: 4)
        }
        // Eyes
        let blink = since(.eyes) < 0.25 || (time.truncatingRemainder(dividingBy: 4.3) < 0.12)
        for side in [-1.0, 1.0] {
            let e = CGPoint(x: c.x + CGFloat(side) * r * 0.38, y: c.y - r * 0.15)
            if blink {
                var arc = Path()
                arc.move(to: CGPoint(x: e.x - r * 0.18, y: e.y))
                arc.addQuadCurve(to: CGPoint(x: e.x + r * 0.18, y: e.y), control: CGPoint(x: e.x, y: e.y + r * 0.12))
                ctx.stroke(arc, with: .color(ink), style: StrokeStyle(lineWidth: 6, lineCap: .round))
            } else {
                ctx.fill(Paths.circle(e, r * 0.21), with: .color(.white))
                ctx.stroke(Paths.circle(e, r * 0.21), with: .color(ink), lineWidth: 4)
                let dx = look.x - e.x, dy = look.y - e.y
                let len = max(1, hypot(dx, dy))
                let pp = CGPoint(x: e.x + dx / len * r * 0.08, y: e.y + dy / len * r * 0.08)
                ctx.fill(Paths.circle(pp, r * 0.11), with: .color(ink))
                ctx.fill(Paths.circle(CGPoint(x: pp.x + r * 0.04, y: pp.y - r * 0.04), r * 0.035), with: .color(.white))
            }
        }
        // Cheeks
        for side in [-1.0, 1.0] {
            ctx.fill(Path(ellipseIn: CGRect(x: c.x + CGFloat(side) * r * 0.62 - r * 0.13, y: c.y + r * 0.18, width: r * 0.26, height: r * 0.15)),
                     with: .color(Color.pink.opacity(0.45)))
        }
        // Nose
        let honk = 1 + CGFloat(Anim.bounce(since(.nose), freq: 16, damping: 5)) * 0.6
        let np = point(of: .nose)
        ctx.fill(Path(ellipseIn: CGRect(x: np.x - r * 0.15 * honk, y: np.y - r * 0.11 * honk, width: r * 0.3 * honk, height: r * 0.22 * honk)),
                 with: .color(Color(hue: 0.0, saturation: 0.55, brightness: 0.98)))
        ctx.stroke(Path(ellipseIn: CGRect(x: np.x - r * 0.15 * honk, y: np.y - r * 0.11 * honk, width: r * 0.3 * honk, height: r * 0.22 * honk)),
                   with: .color(ink), lineWidth: 4)
        // Mouth
        let mp = point(of: .mouth)
        let open = since(.mouth) < 1.2 || time - cheerAt < 1.2
        var mouth = Path()
        mouth.move(to: CGPoint(x: mp.x - r * 0.34, y: mp.y - r * 0.08))
        mouth.addQuadCurve(to: CGPoint(x: mp.x + r * 0.34, y: mp.y - r * 0.08), control: CGPoint(x: mp.x, y: mp.y + (open ? r * 0.45 : r * 0.22)))
        if open {
            mouth.closeSubpath()
            ctx.fill(mouth, with: .color(Color(red: 0.45, green: 0.1, blue: 0.15)))
            if since(.mouth) < 1.2 {
                let wag = CGFloat(sin(time * 14)) * r * 0.04
                ctx.fill(Path(ellipseIn: CGRect(x: mp.x - r * 0.12 + wag, y: mp.y + r * 0.02, width: r * 0.24, height: r * 0.26)),
                         with: .color(Color(red: 1, green: 0.5, blue: 0.55)))
            }
            ctx.stroke(mouth, with: .color(ink), style: StrokeStyle(lineWidth: 5, lineJoin: .round))
        } else {
            ctx.stroke(mouth, with: .color(ink), style: StrokeStyle(lineWidth: 6, lineCap: .round))
        }

        // ClassicArt hands and feet: real answers. Hands wave three times (±15° around the wrist, 500 ms); feet
        // stomp twice (10 pt, 400 ms), landing at 80 % tall and 115 % wide. Calm: no waving or stomping, just a
        // 300 ms highlight on the part.
        for limbPart in [Part.hands, .feet] where order.contains(limbPart) {
            let t = since(limbPart)
            for side in [-1.0, 1.0] {
                let lp = limb(limbPart, side: CGFloat(side))
                if calm, t < 0.3 { ctx.fill(Paths.circle(lp, r * 0.32), with: .color(sw.color.opacity(0.35))) }
                if limbPart == .hands {
                    let wave = calm ? 0 : ClassicArt.wiggle(t, degrees: 15, count: 3, duration: 0.5) * side
                    var h = ctx
                    h.translateBy(x: lp.x, y: lp.y + r * 0.22)               // the wrist
                    h.rotate(by: .radians(wave))
                    h.scaleBy(x: CGFloat(-side), y: 1)                        // mirror so both thumbs point up and in
                    if !h.art(ClassicArt.bodyHand, at: CGPoint(x: 0, y: -r * 0.22), size: r * 0.5, shadow: ClassicArt.soft) {
                        h.fill(Paths.circle(CGPoint(x: 0, y: -r * 0.22), r * 0.18), with: .color(skin))
                        h.stroke(Paths.circle(CGPoint(x: 0, y: -r * 0.22), r * 0.18), with: .color(ink), lineWidth: 4)
                    }
                } else {
                    let up = calm ? 0 : ClassicArt.hop(t, height: 10, duration: 0.4, count: 2)
                    let land = calm ? CGSize(width: 1, height: 1) : ClassicArt.squash(t - 0.15, sx: 1.15, sy: 0.8, duration: 0.1)
                    var f = ctx
                    f.translateBy(x: lp.x, y: lp.y - up)
                    f.scaleBy(x: CGFloat(side), y: 1)
                    if !f.art(ClassicArt.bodyFoot, at: .zero, size: r * 0.5, scaleX: land.width, scaleY: land.height, shadow: ClassicArt.soft) {
                        f.fill(Path(ellipseIn: CGRect(x: -r * 0.22, y: -r * 0.12, width: r * 0.44, height: r * 0.24)), with: .color(skin))
                        f.stroke(Path(ellipseIn: CGRect(x: -r * 0.22, y: -r * 0.12, width: r * 0.44, height: r * 0.24)), with: .color(ink), lineWidth: 4)
                    }
                }
            }
        }

        // Question bubble + stars
        if let t = target {
            let bp = CGPoint(x: width / 2, y: playRect.minY + 46)
            let pulse = 1 + 0.05 * CGFloat(sin(time * 4))
            let rect = CGRect(x: bp.x - 120 * pulse, y: bp.y - 40 * pulse, width: 240 * pulse, height: 80 * pulse)
            ctx.fill(Path(roundedRect: rect, cornerRadius: 30), with: .color(.white.opacity(0.92)))
            ctx.stroke(Path(roundedRect: rect, cornerRadius: 30), with: .color(sw.color), lineWidth: 5)
            if let a = t.art { ctx.art(a, at: CGPoint(x: bp.x - 70, y: bp.y), size: 48) } else { ctx.emoji(t.icon, at: CGPoint(x: bp.x - 70, y: bp.y), size: 44) }
            ctx.draw(Text(t.name + "?").font(.system(size: 34, weight: .heavy, design: .rounded)).foregroundColor(sw.darker(0.2)),
                     at: CGPoint(x: bp.x + 24, y: bp.y))
        }
        let shown = min(stars, 10)
        for k in 0..<shown {
            let x = width / 2 + (CGFloat(k) - CGFloat(shown - 1) / 2) * 30
            ctx.emoji("⭐️", at: CGPoint(x: x, y: height - 90), size: 26)
        }
    }
}

// MARK: - Feelings

/// A big buddy whose face changes with five feeling buttons: happy, sad, grumpy, surprised and
/// sleepy. The face morphs smoothly, the voice names the feeling ("I feel sad. Boo hoo.") and each
/// one has its own effect: tears, steam, a jump, floating Zzz, hearts. Tickling the face makes it
/// giggle. Now and then it asks "Can you make me happy?" and cheers when the child picks it.
final class FeelingsGame: MiniGame {
    #if DEBUG
    override var supportsInstructionReplay: Bool { true }
    override func currentReplayInstruction() -> String? {
        guard introduced else { return nil }
        if let t = askTarget { return "Can you make me \(Self.moods[t].name)?" }
        return "How do I feel? Tap a face!"
    }
    #endif

    private struct Mood {
        let name: String; let emoji: String; let line: String; let sound: Sound
        let mouth: CGFloat; let open: CGFloat; let tilt: CGFloat; let lift: CGFloat; let eye: CGFloat; let hue: Double
    }

    private static let moods: [Mood] = [
        Mood(name: "happy", emoji: "😀", line: "I feel happy!", sound: .tada, mouth: 1, open: 0.35, tilt: 0, lift: 0.1, eye: 1, hue: 0.14),
        Mood(name: "sad", emoji: "😢", line: "I feel sad. Boo hoo.", sound: .deflate, mouth: -0.8, open: 0, tilt: 0.7, lift: 0.1, eye: 0.85, hue: 0.58),
        Mood(name: "grumpy", emoji: "😠", line: "I feel grumpy! Hmph!", sound: .burp, mouth: -0.5, open: 0.05, tilt: -0.9, lift: -0.15, eye: 0.7, hue: 0.04),
        Mood(name: "surprised", emoji: "😮", line: "Oh! I'm surprised!", sound: .whistle(3), mouth: 0, open: 1, tilt: 0, lift: 1, eye: 1.3, hue: 0.8),
        Mood(name: "sleepy", emoji: "😴", line: "I feel sleepy. Yawn.", sound: .wobble(1), mouth: 0.1, open: 0.25, tilt: 0, lift: -0.2, eye: 0.08, hue: 0.7),
    ]

    private var mood = 0
    private var cur: (mouth: CGFloat, open: CGFloat, tilt: CGFloat, lift: CGFloat, eye: CGFloat, hue: Double) = (1, 0.35, 0, 0.1, 1, 0.14)
    private var changedAt = -10.0
    private var tickleAt = -10.0
    private var askTarget: Int?
    private var askAt = 6.0
    private var picks = 0
    private var fxTimer = 0.0
    private var stars = 0
    private var introduced = false
    private var cloudAt = -10.0, cloudSaidAt = -10.0, heartAt = -10.0

    override var wantsTapNotes: Bool { false }
    override var wantsMusic: Bool { false }
    override var wantsBuddies: Bool { false }
    override var funnyWords: [String] { [] }
    override var idleHintPoint: CGPoint { button(askTarget ?? 1) }

    /// ClassicArt: the comfort cloud beside the buddy (a cuddle helper, always there) and the feelings heart on the
    /// other side, which lights up whenever a feeling is named right. Kept on screen on narrow windows.
    private var helperSize: CGFloat { min(R * 0.7, width * 0.2) }
    private var cloudPoint: CGPoint {
        CGPoint(x: min(center.x + R * 1.25, width - helperSize * 0.55 - 6), y: center.y - R * 0.72)
    }
    private var heartPoint: CGPoint {
        CGPoint(x: max(center.x - R * 1.25, helperSize * 0.5 + 6), y: center.y - R * 0.72)
    }
    private var hasCloud: Bool { ArtImageCache.has(ClassicArt.feelCloud) }

    private var center: CGPoint { CGPoint(x: width / 2, y: height * 0.44) }
    private var R: CGFloat { min(width * 0.36, height * 0.23) }
    private func button(_ i: Int) -> CGPoint {
        let n = CGFloat(Self.moods.count)
        let gap = min(84, (width - 40) / n)
        return CGPoint(x: width / 2 + (CGFloat(i) - (n - 1) / 2) * gap, y: height - 130)
    }

    override func layout(first: Bool) {
        if first {
            mood = LaunchOptions.demo ? 3 : 0
            let m = Self.moods[mood]
            cur = (m.mouth, m.open, m.tilt, m.lift, m.eye, m.hue)
        }
    }

    private func setMood(_ i: Int) {
        mood = i
        changedAt = time
        picks += 1
        let m = Self.moods[i]
        play(m.sound, volume: 0.6)
        if let t = askTarget, t == i {
            askTarget = nil
            stars += 1
            FeedbackVoice.legacyWin("Yes! \(m.line)")
            heartAt = time
            confetti(at: center, count: 40, power: 1.2)
            Haptics.success()
        } else {
            FunnyVoice.shared.teach(m.line)
        }
        if i == 3 { shake(0.3) }
        if i == 0 { for _ in 0..<5 { floatEmoji("💛", at: center, size: 34, rise: 220) } }
        askAt = time + (askTarget == nil ? 5 : 4)
    }

    override func touchBegan(id: Int, at p: CGPoint) {
        for i in Self.moods.indices where distance(p, button(i)) < 38 {
            setMood(i)
            return
        }
        // The comfort cloud: a soft cuddle that always helps the buddy feel better (right answer or not).
        if hasCloud, distance(p, cloudPoint) < helperSize * 0.6 {
            cloudAt = time
            play(.sparkle, volume: 0.4)
            if mood != 0 {
                mood = 0
                changedAt = time
            }
            if time - cloudSaidAt > 4 {                       // voice rate limit
                cloudSaidAt = time
                FunnyVoice.shared.say("A cloud cuddle! I feel better.")
            }
            return
        }
        if distance(p, center) < R * 1.05 {
            tickleAt = time
            mood = 0
            play(.giggle(picks + id), volume: 0.8)
            FunnyVoice.shared.say("Hee hee! That tickles!")
            sparkles(at: p, count: 10, color: .white)
            return
        }
        tapFeedback(at: p)
    }

    override func update(_ dt: Double) {
        if !introduced, time > 0.6 {
            introduced = true
            FunnyVoice.shared.teach("How do I feel? Tap a face!")
        }
        let m = Self.moods[mood]
        let k = CGFloat(min(1, dt * 6))
        cur.mouth += (m.mouth - cur.mouth) * k
        cur.open += (m.open - cur.open) * k
        cur.tilt += (m.tilt - cur.tilt) * k
        cur.lift += (m.lift - cur.lift) * k
        cur.eye += (m.eye - cur.eye) * k
        cur.hue += (m.hue - cur.hue) * Double(k)

        fxTimer += dt
        if fxTimer > 0.35 {
            fxTimer = 0
            let c = center, r = R
            switch mood {
            case 1:
                for side in [-1.0, 1.0] {
                    particles.add(Particle(kind: .dot, p: CGPoint(x: c.x + CGFloat(side) * r * 0.4, y: c.y), v: CGVector(dx: CGFloat(side) * 30, dy: 40),
                                           life: 0.9, size: 12, color: Color(red: 0.4, green: 0.7, blue: 1), rotation: 0, spin: 0, gravity: 500))
                }
            case 2:
                for side in [-1.0, 1.0] {
                    particles.add(Particle(kind: .glow, p: CGPoint(x: c.x + CGFloat(side) * r * 0.6, y: c.y - r * 0.9), v: CGVector(dx: CGFloat(side) * 40, dy: -120),
                                           life: 0.8, size: 22, color: .white.opacity(0.8), rotation: 0, spin: 0, gravity: -60))
                }
            case 4:
                if rng.chance(0.5) { floatEmoji("💤", at: CGPoint(x: c.x + r * 0.8, y: c.y - r * 0.8), size: 34, rise: 70) }
            default: break
            }
        }

        if time >= askAt, time - lastTouchTime > 2 {
            var t = rng.int(0..<Self.moods.count)
            if t == mood { t = (t + 1) % Self.moods.count }
            askTarget = t
            askAt = time + 9
            FunnyVoice.shared.teach("Can you make me \(Self.moods[t].name)?")
        }
    }

    override func draw(_ ctx: GraphicsContext) {
        let r = R
        let jump = calm ? 0 : CGFloat(Anim.bounce(time - changedAt, freq: 12, damping: 5)) * (mood == 3 ? 60 : 18)
        let breathe = 1 + 0.02 * CGFloat(sin(time * (mood == 4 ? 1.2 : 2.4)))
        let c = CGPoint(x: center.x, y: center.y - jump)
        let ink = Color(white: 0.14)
        let tickling = time - tickleAt < 1.2
        let face = Color(hue: cur.hue, saturation: 0.45, brightness: 1)

        // Body blob
        ctx.fill(Path(ellipseIn: CGRect(x: c.x - r * 0.75, y: c.y + r * 0.7, width: r * 1.5, height: r * 0.9)), with: .color(face.opacity(0.9)))
        ctx.fill(Paths.circle(c, r * breathe), with: .radialGradient(Gradient(colors: [.white, face]), center: CGPoint(x: c.x - r * 0.3, y: c.y - r * 0.4), startRadius: 0, endRadius: r * 1.4))
        ctx.stroke(Paths.circle(c, r * breathe), with: .color(ink), lineWidth: 6)

        // Eyes + brows
        for side in [-1.0, 1.0] {
            let s = CGFloat(side)
            let e = CGPoint(x: c.x + s * r * 0.36, y: c.y - r * 0.12)
            let eyeH = r * 0.2 * cur.eye
            if tickling || cur.eye < 0.3 {
                var arc = Path()
                arc.move(to: CGPoint(x: e.x - r * 0.15, y: e.y))
                let up: CGFloat = tickling ? -r * 0.14 : r * 0.08
                arc.addQuadCurve(to: CGPoint(x: e.x + r * 0.15, y: e.y), control: CGPoint(x: e.x, y: e.y + up))
                ctx.stroke(arc, with: .color(ink), style: StrokeStyle(lineWidth: 6, lineCap: .round))
            } else {
                let rect = CGRect(x: e.x - r * 0.16, y: e.y - eyeH, width: r * 0.32, height: eyeH * 2)
                ctx.fill(Path(ellipseIn: rect), with: .color(.white))
                ctx.stroke(Path(ellipseIn: rect), with: .color(ink), lineWidth: 4)
                ctx.fill(Paths.circle(CGPoint(x: e.x, y: e.y + eyeH * 0.15), r * 0.09), with: .color(ink))
                ctx.fill(Paths.circle(CGPoint(x: e.x + r * 0.03, y: e.y - eyeH * 0.1), r * 0.03), with: .color(.white))
            }
            let browY = e.y - r * 0.3 - cur.lift * r * 0.14
            var brow = Path()
            brow.move(to: CGPoint(x: e.x - s * r * 0.16, y: browY - cur.tilt * r * 0.1))
            brow.addLine(to: CGPoint(x: e.x + s * r * 0.16, y: browY + cur.tilt * r * 0.1))
            ctx.stroke(brow, with: .color(ink), style: StrokeStyle(lineWidth: 7, lineCap: .round))
        }
        // Cheeks
        for side in [-1.0, 1.0] {
            ctx.fill(Path(ellipseIn: CGRect(x: c.x + CGFloat(side) * r * 0.6 - r * 0.13, y: c.y + r * 0.16, width: r * 0.26, height: r * 0.14)),
                     with: .color(Color.pink.opacity(0.5)))
        }
        // Mouth
        let mouthCurve = tickling ? 1 : cur.mouth
        let mouthOpen = tickling ? 0.8 : cur.open
        let my = c.y + r * 0.45
        let mw = r * (0.3 + 0.08 * abs(mouthCurve))
        let upperY = my + mouthCurve * r * 0.3 - mouthOpen * r * 0.2
        let lowerY = my + mouthCurve * r * 0.3 + mouthOpen * r * 0.4 + r * 0.02
        var mouth = Path()
        mouth.move(to: CGPoint(x: c.x - mw, y: my))
        mouth.addQuadCurve(to: CGPoint(x: c.x + mw, y: my), control: CGPoint(x: c.x, y: upperY))
        if mouthOpen > 0.08 {
            mouth.addQuadCurve(to: CGPoint(x: c.x - mw, y: my), control: CGPoint(x: c.x, y: lowerY))
            mouth.closeSubpath()
            ctx.fill(mouth, with: .color(Color(red: 0.45, green: 0.1, blue: 0.15)))
            ctx.stroke(mouth, with: .color(ink), style: StrokeStyle(lineWidth: 5, lineJoin: .round))
        } else {
            ctx.stroke(mouth, with: .color(ink), style: StrokeStyle(lineWidth: 7, lineCap: .round))
        }

        // Comfort cloud: puffs to 118 % wide and tilts ±8° over 500 ms when tapped (3 pt parallax with the buddy).
        // Feelings heart: dim until a feeling is named right, then two 6 % heartbeats (92 % → 106 %).
        // Calm: both stay still and warm up with a 200 ms fade.
        let hs = helperSize
        let tc = time - cloudAt
        let puff = calm ? CGSize(width: 1, height: 1) : ClassicArt.squash(tc, sx: 1.18, sy: 0.96, duration: 0.5)
        let par = calm ? 0 : -jump * 0.05 + 3 * CGFloat(sin(time * 0.9))
        let cp = cloudPoint
        _ = ctx.art(ClassicArt.feelCloud, at: CGPoint(x: cp.x + par, y: cp.y), size: hs,
                    rotation: calm ? 0 : ClassicArt.wiggle(tc, degrees: 8, count: 1, duration: 0.5),
                    scaleX: puff.width, scaleY: puff.height, opacity: calm && tc >= 0 && tc < 0.2 ? 0.75 + tc / 0.8 : 1,
                    shadow: ClassicArt.cloudShadow)
        let th = time - heartAt
        let lit = th >= 0 && th < 3.5
        var beat: CGFloat = 1
        if !calm, th >= 0, th < 0.6 { beat = th < 0.1 ? 0.92 : ClassicArt.pulse(th - 0.1, amount: 0.06, count: 2, duration: 0.5) }
        let glow = calm && lit ? min(1, th / 0.2) : (lit ? 1 : 0)
        _ = ctx.art(ClassicArt.feelHeart, at: heartPoint, size: hs * 0.85 * beat, opacity: 0.45 + 0.55 * glow,
                    tint: lit ? nil : Color(white: 0.85), shadow: ClassicArt.soft)

        // Question
        if let t = askTarget {
            let m = Self.moods[t]
            let bp = CGPoint(x: width / 2, y: playRect.minY + 40)
            ctx.fill(Path(roundedRect: CGRect(x: bp.x - 130, y: bp.y - 34, width: 260, height: 68), cornerRadius: 28), with: .color(.white.opacity(0.92)))
            ctx.emoji(m.emoji, at: CGPoint(x: bp.x - 86, y: bp.y), size: 40)
            ctx.draw(Text(m.name + "?").font(.system(size: 30, weight: .heavy, design: .rounded)).foregroundColor(ink),
                     at: CGPoint(x: bp.x + 26, y: bp.y))
        }

        // Feeling buttons
        for (i, m) in Self.moods.enumerated() {
            let p = button(i)
            let selected = i == mood
            let asked = askTarget == i
            let pulse: CGFloat = asked ? 1 + 0.12 * CGFloat(sin(time * 6)) : 1
            let rr: CGFloat = (selected ? 38 : 32) * pulse
            ctx.fill(Paths.circle(p, rr), with: .color(.white.opacity(selected ? 1 : 0.8)))
            ctx.stroke(Paths.circle(p, rr), with: .color(selected ? palette.color(i) : ink.opacity(0.3)), lineWidth: selected ? 5 : 3)
            ctx.emoji(m.emoji, at: p, size: selected ? 44 : 36)
        }
        let shown = min(stars, 10)
        for k in 0..<shown {
            let x = width / 2 + (CGFloat(k) - CGFloat(shown - 1) / 2) * 30
            ctx.emoji("⭐️", at: CGPoint(x: x, y: height - 72), size: 24)
        }
    }
}
