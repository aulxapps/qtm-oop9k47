import SwiftUI

// MARK: - ABC: "A is for Apple!"

/// A giant bouncy letter with its picture word. The voice says "A! A is for Apple!".
/// Tap the letter to hear its name, tap the picture to hear the word, tap the arrows (or the
/// bottom half of the screen) to go to the next or previous letter. Covers A–Z.
final class ABCGame: MiniGame {
    private static let alphabet: [(letter: String, word: String, emoji: String)] = [
        ("A", "Apple", "🍎"), ("B", "Ball", "⚽️"), ("C", "Cow", "🐮"), ("D", "Dog", "🐶"), ("E", "Elephant", "🐘"),
        ("F", "Fish", "🐟"), ("G", "Grapes", "🍇"), ("H", "Horse", "🐴"), ("I", "Ice cream", "🍦"), ("J", "Jellyfish", "🪼"),
        ("K", "Kite", "🪁"), ("L", "Lion", "🦁"), ("M", "Monkey", "🐵"), ("N", "Nest", "🪺"), ("O", "Octopus", "🐙"),
        ("P", "Pig", "🐷"), ("Q", "Queen", "👸"), ("R", "Rainbow", "🌈"), ("S", "Sun", "☀️"), ("T", "Tiger", "🐯"),
        ("U", "Umbrella", "☂️"), ("V", "Violin", "🎻"), ("W", "Whale", "🐳"), ("X", "Fox", "🦊"), ("Y", "Yo-yo", "🪀"),
        ("Z", "Zebra", "🦓"),
    ]

    private var index: Int
    private var shownAt = 0.0
    private var letterPokedAt = -10.0
    private var picturePokedAt = -10.0
    private var introduced = false
    private var soup: [(ch: String, p: CGPoint, v: CGVector, rot: Double, spin: Double, hue: Double)] = []
    // ClassicArt: the letter rides on the alphabet balloon; the bunting fills one flag per new letter (progress)
    private static let flags = 8
    private var learned = 0
    private var flagAt = -10.0

    override init(config: GameConfig) {
        index = (config.variant * 5) % Self.alphabet.count
        super.init(config: config)
    }

    override var wantsTapNotes: Bool { false }
    override var wantsMusic: Bool { false }
    override var funnyWords: [String] { [] }
    override var idleHintPoint: CGPoint { nextButton }

    private var entry: (letter: String, word: String, emoji: String) { Self.alphabet[index] }
    private var letterCenter: CGPoint { CGPoint(x: width / 2, y: height * 0.3) }
    private var pictureCenter: CGPoint { CGPoint(x: width / 2, y: height * 0.6) }
    private var nextButton: CGPoint { CGPoint(x: width - 64, y: height - 110) }
    private var prevButton: CGPoint { CGPoint(x: 64, y: height - 110) }

    private func sentence() -> String {
        entry.letter == "X" ? "X! Fox ends with X!" : "\(entry.letter)! \(entry.letter) is for \(entry.word)!"
    }

    private func go(_ step: Int) {
        index = (index + step + Self.alphabet.count) % Self.alphabet.count
        shownAt = time
        play(.whoosh)
        play(.note(config.scale.midi(index % 8), .xylophone), volume: 0.6)
        FunnyVoice.shared.teach(sentence())
        if index == 0, step > 0 {
            confetti(at: CGPoint(x: width / 2, y: height * 0.3), count: 50, power: 1.3)
        }
        if step > 0 {                                               // a new flag on the bunting for every new letter
            learned += 1; flagAt = time
            if learned > Self.flags { learned = 1 }
            if learned == Self.flags { play(.tada); confetti(at: CGPoint(x: width / 2, y: playRect.minY + height * 0.06), count: 30) }
        }
    }

    override func update(_ dt: Double) {
        if !introduced, time > 0.6 {
            introduced = true
            shownAt = time
            FunnyVoice.shared.teach(sentence())
        }
        if soup.isEmpty, width > 0 {
            soup = (0..<14).map { _ in
                (Self.alphabet[rng.int(0..<26)].letter, CGPoint(x: rng.cg(0, width), y: rng.cg(0, height)),
                 CGVector(dx: rng.cg(-25, 25), dy: rng.cg(-35, -10)), rng.range(0, 6), rng.range(-1, 1), rng.double())
            }
        }
        for i in soup.indices {
            soup[i].p.x += soup[i].v.dx * CGFloat(dt)
            soup[i].p.y += soup[i].v.dy * CGFloat(dt)
            soup[i].rot += soup[i].spin * dt
            if soup[i].p.y < -40 { soup[i].p.y = height + 40; soup[i].p.x = rng.cg(0, width) }
            if soup[i].p.x < -40 { soup[i].p.x = width + 40 }
            if soup[i].p.x > width + 40 { soup[i].p.x = -40 }
        }
    }

    override func touchBegan(id: Int, at p: CGPoint) {
        if distance(p, nextButton) < 70 { go(1); return }
        if distance(p, prevButton) < 70 { go(-1); return }
        if distance(p, letterCenter) < min(width, height) * 0.25 {
            letterPokedAt = time
            FunnyVoice.shared.teach(entry.letter == "A" || entry.letter == "E" || entry.letter == "I" || entry.letter == "O" ? "\(entry.letter)!" : "\(entry.letter)! \(entry.letter)!")
            sparkles(at: letterCenter, count: 14, color: palette.swatch(index).lighter(0.3), spread: 260)
            return
        }
        if distance(p, pictureCenter) < 120 {
            picturePokedAt = time
            FunnyVoice.shared.teach(entry.word + "!")
            play(voice(for: entry.emoji, salt: index), volume: 0.6)
            confetti(at: pictureCenter, count: 18)
            return
        }
        if p.y > height * 0.5 { go(1) }
    }

    override func draw(_ ctx: GraphicsContext) {
        for s in soup {
            var c = ctx
            c.opacity = 0.35
            c.translateBy(x: s.p.x, y: s.p.y)
            c.rotate(by: .radians(s.rot))
            c.draw(Text(s.ch).font(.system(size: 44, weight: .black, design: .rounded)).foregroundColor(Color(hue: s.hue, saturation: 0.7, brightness: 1)), at: .zero)
        }
        let sw = palette.swatch(index)
        let appear = CGFloat(max(0, Anim.spring(time - shownAt, freq: 11, damping: 5)))
        let poke = CGFloat(Anim.bounce(time - letterPokedAt, freq: 16, damping: 5))
        let letterSize = min(width * 0.42, 190)
        // The letter rides on the plush alphabet balloon. A tap = ChatGPT's funny moment: bottom wiggle ±12°, squash to
        // 82 % × 115 %, hop 24 pt, settled by 450 ms (calm: a 150 ms colour highlight instead).
        let tp = time - letterPokedAt
        let hop = calm ? 0 : ClassicArt.hop(tp, height: 24, duration: 0.45)
        let lc = CGPoint(x: letterCenter.x, y: letterCenter.y - hop)
        let sq = calm ? CGSize(width: 1, height: 1) : ClassicArt.squash(tp, sx: 1.15, sy: 0.82, duration: 0.45)
        let tilt = calm ? 0 : ClassicArt.wiggle(tp, degrees: 12, count: 2, duration: 0.45)
        let drewBalloon = ctx.art(ClassicArt.abcBalloon, at: CGPoint(x: lc.x, y: lc.y + letterSize * 0.12), size: min(letterSize * 1.6, max(120, (letterCenter.y - playRect.minY - height * 0.1) * 2.1)) * appear,   // never under the bunting
                                  rotation: tilt, scaleX: sq.width, scaleY: sq.height,
                                  tint: calm && tp < 0.15 ? sw.lighter(0.4) : nil, shadow: ClassicArt.contact)
        if !drewBalloon {
            ctx.fill(Paths.circle(lc, letterSize * 0.78 * appear), with: .color(.white.opacity(0.85)))
            ctx.stroke(Paths.circle(lc, letterSize * 0.78 * appear), with: .color(sw.color), lineWidth: 8)
        }
        ctx.bubbleText(entry.letter, at: CGPoint(x: lc.x - letterSize * 0.18, y: lc.y), size: letterSize * (drewBalloon ? 0.8 : 1), color: sw.color,
                       rotation: (calm ? 0 : sin(time * 2) * 0.05 + Double(poke) * 0.2) + tilt, scale: appear * (1 + (calm ? 0 : poke * 0.25)))
        ctx.bubbleText(entry.letter.lowercased(), at: CGPoint(x: lc.x + letterSize * 0.36, y: lc.y + letterSize * 0.12),
                       size: letterSize * (drewBalloon ? 0.45 : 0.55), color: palette.swatch(index + 3).color, rotation: -0.08 + tilt, scale: appear)

        // Bunting across the top 12 %: one more flag hangs for every new letter (a progress line); the newest flips in.
        let bandY = playRect.minY + height * 0.06
        if ctx.art(ClassicArt.abcBunting, at: CGPoint(x: width / 2, y: bandY), size: min(width * 0.92, 620), shadow: nil) {
            let span = min(width * 0.8, 540)
            for k in 0..<ClassicArt.flagsLit(correct: learned, flags: Self.flags) {
                let x = width / 2 - span / 2 + span * (CGFloat(k) + 0.5) / CGFloat(Self.flags)
                let newest = k == learned - 1
                let flip = newest && !calm ? CGFloat(cos(min(1, (time - flagAt) / 0.35) * .pi * 2)) : 1   // a little flip
                let swing = calm ? 0 : sin(time * 2 + Double(k)) * 8 * .pi / 180                          // flags tilt ±8°
                var fc = ctx
                fc.translateBy(x: x, y: bandY + height * 0.035)
                fc.rotate(by: .radians(swing))
                fc.scaleBy(x: flip, y: 1)
                var tri = Path(); tri.move(to: CGPoint(x: -12, y: 0)); tri.addLine(to: CGPoint(x: 12, y: 0)); tri.addLine(to: CGPoint(x: 0, y: 22)); tri.closeSubpath()
                fc.fill(tri, with: .color(palette.swatch(k).lighter(0.2)))
                fc.stroke(tri, with: .color(.white), style: StrokeStyle(lineWidth: 2, dash: [3, 2]))
            }
        }

        let pp = pictureCenter
        let ppoke = CGFloat(Anim.bounce(time - picturePokedAt, freq: 14, damping: 5))
        let bob = calm ? 0 : CGFloat(sin(time * 2.4)) * 8
        ctx.emoji(entry.emoji, at: CGPoint(x: pp.x, y: pp.y + bob - (calm ? 0 : ppoke * 30)), size: 140 * appear,
                  rotation: Double(ppoke) * 0.3, scaleX: 1 + ppoke * 0.2, scaleY: 1 + ppoke * 0.2)

        // The word, with its first letter highlighted
        let wordY = height * 0.77
        let first = String(entry.word.prefix(1))
        let rest = String(entry.word.dropFirst())
        let font = Font.system(size: 52, weight: .heavy, design: .rounded)
        let word = Text(first).foregroundColor(sw.color) + Text(rest).foregroundColor(palette.foreground)
        var wc = ctx
        wc.opacity = Double(min(1, appear))
        wc.draw(word.font(font), at: CGPoint(x: width / 2, y: wordY))

        for (p, arrow) in [(prevButton, "◀︎"), (nextButton, "▶︎")] {
            let pulse = calm ? 1 : 1 + 0.06 * CGFloat(sin(time * 4))
            ctx.fill(Paths.circle(p, 42 * pulse), with: .color(Color(hue: 0.33, saturation: 0.7, brightness: 0.85)))
            ctx.stroke(Paths.circle(p, 42 * pulse), with: .color(.white), lineWidth: 4)
            ctx.draw(Text(arrow).font(.system(size: 34, weight: .black)).foregroundColor(.white), at: p)
        }
    }
}

// MARK: - Counting 1–10

/// "How many?" Each round shows 1–10 things. Tap them one by one and the voice counts out loud
/// while each one jumps and gets its number. Finish and it says "Five ducks!" with a celebration,
/// then the next round has one more.
final class CountingGame: MiniGame {
    #if DEBUG
    override var supportsInstructionReplay: Bool { true }
    override func currentReplayInstruction() -> String? {
        guard introduced, doneAt == nil else { return nil }
        return "Let's count the \(thing.plural)!"
    }
    #endif

    private static let things: [(emoji: String, plural: String)] = [
        ("🍎", "apples"), ("🦆", "ducks"), ("⭐️", "stars"), ("🐶", "puppies"), ("🍓", "strawberries"), ("🚗", "cars"),
        ("🐸", "frogs"), ("🎈", "balloons"), ("🍌", "bananas"), ("🐱", "kitties"), (EmojiArt.poo, "poops"), ("🐟", "fish"),
    ]
    private static let words = ["", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten"]

    private struct Thing { var p: CGPoint; var number: Int?; var countedAt: Double; var phase: Double }

    private var target: Int
    private var thingIndex: Int
    private var things: [Thing] = []
    private var counted = 0
    private var roundStart = 0.0
    private var doneAt: Double?
    private var introduced = false

    override init(config: GameConfig) {
        target = 1 + config.variant % 5
        thingIndex = config.variant % Self.things.count
        super.init(config: config)
    }

    override var wantsTapNotes: Bool { false }
    override var wantsMusic: Bool { false }
    override var funnyWords: [String] { [] }
    override var idleHintPoint: CGPoint { things.first(where: { $0.number == nil })?.p ?? CGPoint(x: width / 2, y: height / 2) }

    private var thing: (emoji: String, plural: String) { Self.things[thingIndex] }

    override func layout(first: Bool) { newRound(announce: false) }

    private func newRound(announce: Bool) {
        counted = 0
        doneAt = nil
        roundStart = time
        let area = CGRect(x: 40, y: height * 0.3, width: width - 80, height: height * 0.55)
        let cols = target <= 4 ? 2 : (target <= 9 ? 3 : 4)
        let rows = Int(ceil(Double(target) / Double(cols)))
        things = (0..<target).map { k in
            let r = k / cols, c = k % cols
            let inRow = min(cols, target - r * cols)
            let cw = area.width / CGFloat(cols)
            let x = area.midX + (CGFloat(c) - CGFloat(inRow - 1) / 2) * cw
            let y = area.minY + area.height * (CGFloat(r) + 0.5) / CGFloat(rows)
            return Thing(p: CGPoint(x: x + rng.cg(-12, 12), y: y + rng.cg(-12, 12)), number: nil, countedAt: -10, phase: rng.range(0, 6))
        }
        if announce { FunnyVoice.shared.teach("Let's count the \(thing.plural)!") }
    }

    override func update(_ dt: Double) {
        if !introduced, time > 0.6 {
            introduced = true
            FunnyVoice.shared.teach("Let's count the \(thing.plural)!")
        }
        if let d = doneAt, time - d > 3.2 {
            target = target % 10 + 1
            thingIndex = (thingIndex + 1) % Self.things.count
            newRound(announce: true)
        }
    }

    override func touchBegan(id: Int, at p: CGPoint) {
        guard doneAt == nil else { return }
        let size = thingSize
        guard let i = things.indices.min(by: { distance(displayPos(things[$0]), p) < distance(displayPos(things[$1]), p) }),
              distance(displayPos(things[i]), p) < size * 0.9 else { return }
        things[i].p = displayPos(things[i])
        if let n = things[i].number {
            things[i].countedAt = time
            FunnyVoice.shared.teach(Self.words[n] + "!")
            return
        }
        counted += 1
        things[i].number = counted
        things[i].countedAt = time
        play(.note(config.scale.midi(counted - 1), .xylophone), volume: 0.7)
        sparkles(at: things[i].p, count: 10, color: palette.swatch(counted).lighter(0.3))
        if counted == target {
            doneAt = time
            FeedbackVoice.legacyWin("\(Self.words[target])! \(Self.words[target]) \(target == 1 ? singular : thing.plural)! Well done!")
            play(.tada)
            for k in 0..<5 { confetti(at: CGPoint(x: width * CGFloat(k + 1) / 6, y: height * 0.25), count: 16) }
            Haptics.success()
        } else {
            FunnyVoice.shared.teach(Self.words[counted] + "!")
        }
    }

    /// Uncounted things wander around so the child has to follow them.
    private func displayPos(_ t: Thing) -> CGPoint {
        guard t.number == nil, doneAt == nil else { return t.p }
        return CGPoint(x: t.p.x + CGFloat(sin(time * 0.9 + t.phase)) * 28, y: t.p.y + CGFloat(cos(time * 0.7 + t.phase * 1.3)) * 20)
    }

    private var singular: String {
        let p = thing.plural
        if p == "puppies" { return "puppy" }
        if p == "kitties" { return "kitty" }
        if p == "strawberries" { return "strawberry" }
        if p == "fish" { return "fish" }
        return String(p.dropLast())
    }

    private var thingSize: CGFloat { target <= 4 ? 120 : (target <= 6 ? 96 : 78) }

    override func draw(_ ctx: GraphicsContext) {
        // Big running number at the top
        let shown = counted
        let pop = CGFloat(max(0, Anim.spring(time - (things.map(\.countedAt).max() ?? 0), freq: 14, damping: 6)))
        if shown > 0 {
            ctx.bubbleText("\(shown)", at: CGPoint(x: width / 2, y: height * 0.17), size: 110, color: palette.swatch(shown).color,
                           scale: 0.7 + 0.3 * pop)
        } else {
            ctx.bubbleText("?", at: CGPoint(x: width / 2, y: height * 0.17), size: 100, color: palette.swatch(0).color,
                           rotation: sin(time * 3) * 0.15)
        }

        for (k, t) in things.enumerated() {
            let appear = CGFloat(max(0, Anim.spring(time - roundStart - Double(k) * 0.08, freq: 12, damping: 6)))
            let jump = CGFloat(max(0, Anim.bounce(time - t.countedAt, freq: 10, damping: 4))) * 40
            let celebrate = doneAt.map { CGFloat(abs(sin((time - $0) * 8 + Double(k)))) * 18 } ?? 0
            let bob = t.number == nil ? CGFloat(sin(time * 2 + t.phase)) * 5 : 0
            let base = displayPos(t)
            let p = CGPoint(x: base.x, y: base.y - jump - celebrate + bob)
            if t.number != nil {
                ctx.fill(Paths.circle(t.p, thingSize * 0.6), with: .color(.white.opacity(0.35)))
            }
            ctx.emoji(thing.emoji, at: p, size: thingSize * appear, rotation: Double(jump) * 0.005)
            if let n = t.number {
                let badge = CGPoint(x: t.p.x + thingSize * 0.38, y: t.p.y - thingSize * 0.38)
                ctx.fill(Paths.circle(badge, 24), with: .color(palette.swatch(n).color))
                ctx.stroke(Paths.circle(badge, 24), with: .color(.white), lineWidth: 3)
                ctx.draw(Text("\(n)").font(.system(size: 26, weight: .black, design: .rounded)).foregroundColor(.white), at: badge)
            }
        }
    }
}

// MARK: - Colors & Shapes

/// Big friendly shapes in bright colors. Tapping one says its name ("Blue star!"). Every few
/// seconds the voice asks "Can you find the red heart?". Finding it earns cheers; any other tap
/// just names that shape, so there are no "wrong" answers.
final class ColorsShapesGame: MiniGame {
    #if DEBUG
    override var supportsInstructionReplay: Bool { true }
    override func currentReplayInstruction() -> String? {
        guard foundAt < 0, let i = askIndex, items.indices.contains(i) else { return nil }
        return "Can you find the \(name(items[i]))?"
    }
    #endif

    private static let colors: [(name: String, hue: Double, sat: Double, bri: Double)] = [
        ("red", 0.0, 0.85, 0.95), ("orange", 0.08, 0.9, 1), ("yellow", 0.15, 0.85, 1), ("green", 0.33, 0.75, 0.8),
        ("blue", 0.6, 0.8, 0.95), ("purple", 0.78, 0.6, 0.85), ("pink", 0.92, 0.5, 1),
    ]

    private struct Item { var shape: FunShape; var color: Int; var p: CGPoint; var r: CGFloat; var pokedAt: Double; var phase: Double; var v: CGVector = .zero; var spin: Double = 0; var plush: Int? = nil }

    /// ClassicArt answer objects: the plush lavender hexagon and the stitched peach oval are real things to find
    /// ("Can you find the purple hexagon?"). Their names match the pictures' colours (purple, orange).
    static let plushShapes: [(art: String, shape: String, color: Int)] = [
        (ClassicArt.shapeHexagon, "hexagon", 5), (ClassicArt.shapeOval, "oval", 1),
    ]

    private var items: [Item] = []
    private var askIndex: Int?
    private var nextAsk = 2.5
    private var foundAt = -10.0

    override var wantsTapNotes: Bool { false }
    override var wantsMusic: Bool { false }
    override var funnyWords: [String] { [] }
    override var idleHintPoint: CGPoint { askIndex.map { items[$0].p } ?? CGPoint(x: width / 2, y: height / 2) }

    override func layout(first: Bool) { reshuffle() }

    private func name(_ it: Item) -> String {
        if let k = it.plush { return "\(Self.colors[Self.plushShapes[k].color].name) \(Self.plushShapes[k].shape)" }
        return "\(Self.colors[it.color].name) \(it.shape.name)"
    }

    private func reshuffle() {
        let count = 4 + config.variant % 3
        let shapes = FunShape.allCases.shuffled(using: &rng)
        let colors = Array(0..<Self.colors.count).shuffled(using: &rng)
        let area = CGRect(x: 20, y: height * 0.22, width: width - 40, height: height * 0.66)
        let cols = 2
        let rows = Int(ceil(Double(count) / Double(cols)))
        items = (0..<count).map { k in
            let r = k / cols, c = k % cols
            let cw = area.width / CGFloat(cols), ch = area.height / CGFloat(rows)
            let p = CGPoint(x: area.minX + cw * (CGFloat(c) + 0.5), y: area.minY + ch * (CGFloat(r) + 0.5))
            let a = rng.range(0, 2 * .pi)
            return Item(shape: shapes[k % shapes.count], color: colors[k % colors.count], p: p,
                        r: min(cw, ch) * 0.34, pokedAt: -10, phase: rng.range(0, 6),
                        v: CGVector(dx: CGFloat(cos(a)) * 55, dy: CGFloat(sin(a)) * 55))
        }
        // Both plush shapes join every round (when their pictures are bundled), each with its own colour, and no
        // drawn shape keeps that same colour so every ask has exactly one answer.
        for (k, ps) in Self.plushShapes.enumerated() where ArtImageCache.has(ps.art) && items.count > k + 2 {
            let slot = items.count - 1 - k
            items[slot].plush = k
            items[slot].color = ps.color
            for j in items.indices where j != slot && items[j].plush == nil && items[j].color == ps.color {
                let used = Set(items.map(\.color))
                if let free = (0..<Self.colors.count).first(where: { !used.contains($0) }) { items[j].color = free }
            }
        }
        askIndex = nil
        nextAsk = time + 2.5
    }

    override func update(_ dt: Double) {
        if askIndex == nil, time >= nextAsk, !items.isEmpty {
            let i = rng.int(0..<items.count)
            askIndex = i
            FunnyVoice.shared.teach("Can you find the \(name(items[i]))?")
        }
        let fdt = calm ? 0 : CGFloat(dt)           // calm: shapes stay put and true to shape
        for i in items.indices {
            items[i].p.x += items[i].v.dx * fdt
            items[i].p.y += items[i].v.dy * fdt
            items[i].spin = calm ? 0 : sin(time * 0.8 + items[i].phase) * 0.25
            let r = items[i].r
            if items[i].p.x < r { items[i].v.dx = abs(items[i].v.dx) }
            if items[i].p.x > width - r { items[i].v.dx = -abs(items[i].v.dx) }
            if items[i].p.y < playRect.minY + r { items[i].v.dy = abs(items[i].v.dy) }
            if items[i].p.y > height - 50 - r { items[i].v.dy = -abs(items[i].v.dy) }
        }
        for i in items.indices {
            for j in items.indices where j > i {
                let dx = items[j].p.x - items[i].p.x, dy = items[j].p.y - items[i].p.y
                let d = max(0.001, hypot(dx, dy))
                let overlap = items[i].r + items[j].r - d
                if overlap > 0 {
                    let nx = dx / d, ny = dy / d
                    items[i].p.x -= nx * overlap / 2; items[i].p.y -= ny * overlap / 2
                    items[j].p.x += nx * overlap / 2; items[j].p.y += ny * overlap / 2
                    let tv = items[i].v; items[i].v = items[j].v; items[j].v = tv
                }
            }
        }
        if foundAt > 0, time - foundAt > 2.6 {
            foundAt = -10
            reshuffle()
        }
    }

    override func touchBegan(id: Int, at p: CGPoint) {
        guard let i = items.indices.min(by: { distance(items[$0].p, p) < distance(items[$1].p, p) }),
              distance(items[i].p, p) < items[i].r * 1.3 else { return }
        items[i].pokedAt = time
        play(.note(config.scale.midi(items[i].color), .bell), volume: 0.6)
        if let ask = askIndex, ask == i, foundAt < 0 {
            foundAt = time
            askIndex = nil
            FeedbackVoice.legacyWin("Yes! \(name(items[i]).capitalized)! Well done!")
            play(.tada)
            confetti(at: items[i].p, count: 40, power: 1.2)
            Haptics.success()
        } else {
            FunnyVoice.shared.teach(name(items[i]).capitalized + "!")
            sparkles(at: items[i].p, count: 10, color: .white)
            if askIndex == nil, foundAt < 0 { nextAsk = max(nextAsk, time + 3) }
        }
    }

    override func draw(_ ctx: GraphicsContext) {
        for (k, it) in items.enumerated() {
            let c = Self.colors[it.color]
            let col = Color(hue: c.hue, saturation: c.sat, brightness: c.bri)
            let poke = calm ? 0 : CGFloat(Anim.bounce(time - it.pokedAt, freq: 16, damping: 5))
            let hinted = askIndex == k && time - nextAsk > 6
            let pulse = hinted && !calm ? 1 + 0.08 * CGFloat(sin(time * 8)) : 1
            let bob = calm ? 0 : CGFloat(sin(time * 2 + it.phase)) * 5
            let center = CGPoint(x: it.p.x, y: it.p.y + bob - poke * 20)
            let won = foundAt > 0 && it.pokedAt >= foundAt - 0.001
            if calm, won, time - foundAt < 0.25 {        // calm success: a soft 3 pt outline for 250 ms
                ctx.stroke(Paths.circle(it.p, it.r * 1.15), with: .color(.white), lineWidth: 3)
            }
            if let pk = it.plush {
                // The right plush shape turns to jelly: ±8 pt sideways, three times over 450 ms; 10 % squash, ±10° tilt.
                let jelly = won && !calm ? CGFloat(ClassicArt.wiggle(time - foundAt, degrees: 8, count: 3, duration: 0.45) * 180 / .pi) : 0
                let sq = ClassicArt.squash(calm ? -1 : time - it.pokedAt, sx: 1.1, sy: 0.9, duration: 0.3)
                let tilt = calm ? 0 : ClassicArt.wiggle(time - it.pokedAt, degrees: 10, count: 1, duration: 0.4)
                if ctx.art(Self.plushShapes[pk].art, at: CGPoint(x: center.x + jelly, y: center.y), size: it.r * 2.3 * pulse,
                           rotation: tilt, scaleX: sq.width, scaleY: sq.height, shadow: ClassicArt.Shadow(blur: 6, opacity: 0.18, offset: 3)) {
                    ctx.cuteFace(at: CGPoint(x: center.x + jelly, y: center.y), radius: it.r * 0.45,
                                 laughing: !calm && (time - it.pokedAt < 0.8 || (foundAt > 0 && time - foundAt < 2.5)))
                    continue
                }
            }
            var g = ctx
            g.translateBy(x: center.x, y: center.y)
            g.rotate(by: .radians(it.spin))
            g.scaleBy(x: (1 + poke * 0.15) * pulse, y: (1 - poke * 0.1) * pulse)
            let path = it.shape.path(.zero, it.r)
            g.fill(path, with: .radialGradient(Gradient(colors: [col.opacity(0.75), col]), center: CGPoint(x: -it.r * 0.3, y: -it.r * 0.3), startRadius: 0, endRadius: it.r * 1.4))
            g.stroke(path, with: .color(.white), lineWidth: 5)
            let faceY: CGFloat = it.shape == .triangle ? it.r * 0.2 : 0
            g.cuteFace(at: CGPoint(x: 0, y: faceY), radius: it.r * 0.5, laughing: time - it.pokedAt < 0.8 || (foundAt > 0 && time - foundAt < 2.5))
        }
    }
}
