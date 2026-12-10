import SwiftUI

/// Dino Stomp: a big T-rex marches to wherever you tap. Tap the dino to make it jump, and when it
/// lands, STOMP! The ground shakes and nearby letter-block towers go flying with real tumbling
/// physics. Flick a block and the voice says its letter. When a tower falls, it rebuilds itself
/// and the voice spells the word: "C... A... T... Cat!"
final class DinoStompGame: MiniGame {
    private struct Block {
        var tower: Int
        var slot: Int
        var p: CGPoint
        var v: CGVector = .zero
        var rot: Double = 0
        var spin: Double = 0
        var letter: String
        var swatch: Int
        var dynamic = false
    }
    private struct Tower { var x: CGFloat; var word: String; var knockedAt: Double?; var rebuildAt: Double? }

    private static let words = ["CAT", "DOG", "SUN", "BUS", "COW", "PIG", "HAT", "BED", "CUP", "FOX", "BEE", "EGG", "CAR", "MOP", "BOX"]
    private static let wordNames = ["CAT": "Cat", "DOG": "Dog", "SUN": "Sun", "BUS": "Bus", "COW": "Cow", "PIG": "Pig", "HAT": "Hat", "BED": "Bed",
                                    "CUP": "Cup", "FOX": "Fox", "BEE": "Bee", "EGG": "Egg", "CAR": "Car", "MOP": "Mop", "BOX": "Box"]
    private static let wordEmoji = ["CAT": "🐱", "DOG": "🐶", "SUN": "☀️", "BUS": "🚌", "COW": "🐮", "PIG": "🐷", "HAT": "🎩", "BED": "🛏️",
                                    "CUP": "🥤", "FOX": "🦊", "BEE": "🐝", "EGG": "🥚", "CAR": "🚗", "MOP": "🧹", "BOX": "📦"]

    private var blocks: [Block] = []
    private var towers: [Tower] = []
    private var dinoX: CGFloat = 0
    private var dinoY: CGFloat = 0
    private var dinoVY: CGFloat = 0
    private var targetX: CGFloat = 0
    private var facingRight = true
    private var airborne = false
    private var wordIndex = 0
    private var rebuildFrom: [Int: [(CGPoint, Double)]] = [:]
    private var flicked: [Int: Int] = [:]
    // Phase 4 (SensoryPolish)
    private var effects = SensoryPolish.Gate(perSecond: 3)         // ≤ 3 thumps/boings a second
    private var markAt = -10.0, markX: CGFloat = 0                  // footprint where the dino is heading
    private var tappedAt = -10.0, crouchAt = -10.0, landedAt = -10.0

    override var funnyWords: [String] { [] }
    override var idleHintPoint: CGPoint { CGPoint(x: dinoX, y: dinoY - 120) }

    private var ground: CGFloat { height - 110 }
    private var blockSize: CGFloat { min(78, width * 0.17) }

    override func layout(first: Bool) {
        wordIndex = config.variant % Self.words.count
        towers = [Tower(x: width * 0.3, word: Self.words[wordIndex], knockedAt: nil, rebuildAt: nil),
                  Tower(x: width * 0.74, word: Self.words[(wordIndex + 1) % Self.words.count], knockedAt: nil, rebuildAt: nil)]
        wordIndex += 2
        blocks = []
        for (ti, t) in towers.enumerated() { buildBlocks(tower: ti, word: t.word) }
        dinoX = width * 0.1
        dinoY = ground
        targetX = width * 0.5
    }

    private func home(tower: Int, slot: Int) -> CGPoint {
        // slot 0 = top of the tower (first letter), so the word reads top → bottom
        let s = blockSize
        let count = 3
        return CGPoint(x: towers[tower].x, y: ground - s * (CGFloat(count - slot) - 0.5))
    }

    private func buildBlocks(tower: Int, word: String) {
        blocks.removeAll { $0.tower == tower }
        for (slot, ch) in word.enumerated() {
            blocks.append(Block(tower: tower, slot: slot, p: home(tower: tower, slot: slot), letter: String(ch), swatch: tower * 3 + slot))
        }
    }

    // MARK: Touch

    override func touchBegan(id: Int, at p: CGPoint) {
        let dinoRect = CGRect(x: dinoX - 90, y: dinoY - 170, width: 180, height: 180)
        if dinoRect.contains(p) {
            tappedAt = time
            jump()
            return
        }
        if let i = blocks.lastIndex(where: { distance($0.p, p) < blockSize * 0.7 }) {
            knock(i, from: p, power: 1)
            FunnyVoice.shared.teach(blocks[i].letter + "!")
            return
        }
        targetX = p.x
        markAt = time; markX = max(70, min(width - 70, p.x))         // a 20 pt footprint at the destination at once
        if p.y < ground - 260, !airborne { jump() }
    }

    private func jump() {
        guard !airborne, time - crouchAt > 0.1 else { return }
        crouchAt = time                                               // crouch to 85 % for 80 ms, then up
        if calm { Sfx.fx(.dinoRoar, volume: 0.6) }                    // calm: a crouch and a stomp, no leap
        pendingLeap = true                                           // update() leaps (or calm-stomps) once the 80 ms crouch is done
    }
    private var pendingLeap = false

    private func leap() {
        guard !airborne else { return }
        airborne = true
        dinoVY = -900
        Sfx.fx(.dinoRoar, volume: 0.8)
        shout(["ROAR!", "Stomp stomp!", "Big jump!"], at: CGPoint(x: dinoX, y: dinoY - 200))
    }

    private func knock(_ i: Int, from p: CGPoint, power: CGFloat) {
        let dir: CGFloat = blocks[i].p.x >= p.x ? 1 : -1
        let fly: CGFloat = calm ? 0 : 1                              // calm: blocks don't fly, the tower just swaps
        blocks[i].dynamic = true
        blocks[i].v = CGVector(dx: dir * rng.cg(200, 420) * power * fly, dy: -rng.cg(380, 700) * power * fly)
        blocks[i].spin = Double(dir) * rng.range(3, 8) * Double(fly)
        let t = blocks[i].tower
        if towers[t].knockedAt == nil { towers[t].knockedAt = time }
        // Blocks above a knocked block lose their support too
        for j in blocks.indices where blocks[j].tower == t && blocks[j].slot < blocks[i].slot && !blocks[j].dynamic {
            blocks[j].dynamic = true
            blocks[j].v = CGVector(dx: dir * rng.cg(60, 200) * fly, dy: -rng.cg(80, 260) * fly)
            blocks[j].spin = Double(dir) * rng.range(1, 4) * Double(fly)
        }
        if effects.allow(time) { play(.boom(i), volume: 0.35, minInterval: 0) }
    }

    private func stomp() {
        shake(0.5)
        landedAt = time                                              // 75 % × 120 % on landing, back by 300 ms
        if effects.allow(time) { Sfx.fx(.dinoStomp, volume: 0.9, minInterval: 0) }   // ChatGPT's soft padded double thump
        Haptics.thump()                                              // one thump per stomp
        for _ in 0..<(calm ? 0 : 26) {
            particles.add(Particle(kind: .dot, p: CGPoint(x: dinoX + CGFloat.random(in: -70...70), y: ground),
                                   v: CGVector(dx: .random(in: -260...260), dy: .random(in: -320 ... -80)),
                                   life: 0.8, size: .random(in: 8...16), color: Color(hue: 0.08, saturation: 0.4, brightness: 0.7),
                                   rotation: 0, spin: 0, gravity: 700))
        }
        var any = false
        for i in blocks.indices where abs(blocks[i].p.x - dinoX) < 210 && !blocks[i].dynamic {
            knock(i, from: CGPoint(x: dinoX, y: ground), power: 1.3)
            any = true
        }
        shout(any ? ["CRASH!", "Ka-boom!", "Timber!"] : ["STOMP!", "Boom!"], at: CGPoint(x: dinoX, y: ground - 230))
    }

    // MARK: Update

    override func update(_ dt: Double) {
        let fdt = CGFloat(dt)
        if pendingLeap, time - crouchAt >= 0.08 { pendingLeap = false; if calm { stomp() } else { leap() } }
        // Dino walk
        let dx = targetX - dinoX
        if abs(dx) > 8 {
            facingRight = dx > 0
            dinoX += (dx > 0 ? 1 : -1) * min(abs(dx), 240 * fdt)
        }
        dinoX = max(70, min(width - 70, dinoX))
        if airborne {
            dinoVY += 2200 * fdt
            dinoY += dinoVY * fdt
            if dinoY >= ground {
                dinoY = ground
                airborne = false
                stomp()
            }
        }
        // Walking into a standing tower knocks it over
        for i in blocks.indices where !blocks[i].dynamic && abs(blocks[i].p.x - dinoX) < blockSize * 0.5 + 50 && blocks[i].slot == 2 {
            knock(i, from: CGPoint(x: dinoX, y: ground), power: 0.8)
            Sfx.fx(.dinoRoar, volume: 0.6, minInterval: 1)
        }

        // Tumbling blocks
        for i in blocks.indices where blocks[i].dynamic {
            var b = blocks[i]
            if rebuildFrom[b.tower] != nil { continue }
            b.v.dy += 1500 * fdt
            b.p.x += b.v.dx * fdt
            b.p.y += b.v.dy * fdt
            b.rot += b.spin * dt
            let half = blockSize / 2
            if b.p.y > ground - half {
                b.p.y = ground - half
                if b.v.dy > 250, effects.allow(time) { play(.boing, volume: 0.25, minInterval: 0) }
                b.v.dy = -abs(b.v.dy) * 0.35
                b.v.dx *= 0.75
                b.spin *= 0.6
                let snap = (b.rot / (Double.pi / 2)).rounded() * Double.pi / 2
                b.rot += (snap - b.rot) * 0.3
            }
            if b.p.x < half { b.p.x = half; b.v.dx = abs(b.v.dx) * 0.5 }
            if b.p.x > width - half { b.p.x = width - half; b.v.dx = -abs(b.v.dx) * 0.5 }
            blocks[i] = b
        }

        // Rebuild fallen towers and spell the new word
        for t in towers.indices {
            if let k = towers[t].knockedAt, rebuildFrom[t] == nil, time - k > 0.5 {   // rebuild starts 500 ms after the fall
                towers[t].knockedAt = nil
                let newWord = Self.words[wordIndex % Self.words.count]
                wordIndex += 1
                towers[t].word = newWord
                var from: [(CGPoint, Double)] = []
                for (slot, ch) in newWord.enumerated() {
                    if let i = blocks.firstIndex(where: { $0.tower == t && $0.slot == slot }) {
                        from.append((blocks[i].p, blocks[i].rot))
                        blocks[i].letter = String(ch)
                    } else {
                        from.append((home(tower: t, slot: slot), 0))
                    }
                }
                rebuildFrom[t] = from
                towers[t].rebuildAt = time
                play(.whoosh)
            }
            if let start = towers[t].rebuildAt, let from = rebuildFrom[t] {
                let u = min(1, (time - start) / (calm ? 0.2 : 0.9))          // done within 1,000 ms (calm: a 200 ms swap)
                let e = CGFloat(calm ? 1 : Anim.easeOut(u))
                for i in blocks.indices where blocks[i].tower == t {
                    let s = blocks[i].slot
                    guard s < from.count else { continue }
                    let h = home(tower: t, slot: s)
                    let arc = calm ? 0 : CGFloat(sin(u * .pi)) * 120
                    blocks[i].p = CGPoint(x: from[s].0.x + (h.x - from[s].0.x) * e, y: from[s].0.y + (h.y - from[s].0.y) * e - arc)
                    blocks[i].rot = from[s].1 * Double(1 - e)
                    blocks[i].v = .zero
                    blocks[i].spin = 0
                }
                if u >= 1 {
                    for i in blocks.indices where blocks[i].tower == t { blocks[i].dynamic = false }
                    rebuildFrom[t] = nil
                    towers[t].rebuildAt = nil
                    let w = towers[t].word
                    let spelled = w.map { String($0) }.joined(separator: "... ")
                    FunnyVoice.shared.teach("\(spelled)... \(Self.wordNames[w] ?? w)!")
                    if let e = Self.wordEmoji[w] { floatEmoji(e, at: CGPoint(x: towers[t].x, y: ground - blockSize * 3.4), size: 70, rise: 90) }
                    sparkles(at: CGPoint(x: towers[t].x, y: ground - blockSize * 1.5), count: 14, color: .yellow, spread: 240)
                }
            }
        }
    }

    // MARK: Draw

    override func draw(_ ctx: GraphicsContext) {
        // Rolling hills + grass
        var hills = Path()
        hills.move(to: CGPoint(x: 0, y: ground - 40))
        var x: CGFloat = 0
        while x <= width + 20 {
            hills.addLine(to: CGPoint(x: x, y: ground - 40 - CGFloat(sin(Double(x) / 90 + 1)) * 26))
            x += 20
        }
        hills.addLine(to: CGPoint(x: width, y: height))
        hills.addLine(to: CGPoint(x: 0, y: height))
        hills.closeSubpath()
        ctx.fill(hills, with: .color(Color(hue: 0.3, saturation: 0.45, brightness: 0.72)))
        ctx.fill(Path(CGRect(x: 0, y: ground, width: width, height: height - ground)),
                 with: .linearGradient(Gradient(colors: [Color(hue: 0.3, saturation: 0.65, brightness: 0.6), Color(hue: 0.28, saturation: 0.7, brightness: 0.42)]),
                                       startPoint: CGPoint(x: 0, y: ground), endPoint: CGPoint(x: 0, y: height)))

        // Word picture above each standing tower
        for t in towers where t.knockedAt == nil && t.rebuildAt == nil {
            if let e = Self.wordEmoji[t.word] {
                ctx.emoji(e, at: CGPoint(x: t.x, y: ground - blockSize * 3 - 50 + CGFloat(sin(time * 2 + Double(t.x))) * 6), size: 56)
            }
        }

        let s = blockSize
        for b in blocks {
            let sw = palette.swatch(b.swatch)
            var c = ctx
            c.translateBy(x: b.p.x, y: b.p.y)
            c.rotate(by: .radians(b.rot))
            let rect = CGRect(x: -s / 2 + 2, y: -s / 2 + 2, width: s - 4, height: s - 4)
            if c.art("obj_letter_block", at: .zero, size: s * 1.05, tint: sw.lighter(0.25)) {   // ChatGPT: the approved plush block, tinted
                c.bubbleText(b.letter, at: CGPoint(x: -s * 0.04, y: s * 0.04), size: s * 0.5, color: .white)
                continue
            }
            c.fill(Path(roundedRect: rect.offsetBy(dx: 0, dy: 4), cornerRadius: 12), with: .color(.black.opacity(0.2)))
            c.fill(Path(roundedRect: rect, cornerRadius: 12), with: .linearGradient(Gradient(colors: [sw.lighter(0.2), sw.color]),
                                                                                    startPoint: CGPoint(x: 0, y: rect.minY), endPoint: CGPoint(x: 0, y: rect.maxY)))
            c.stroke(Path(roundedRect: rect, cornerRadius: 12), with: .color(.white.opacity(0.9)), lineWidth: 3)
            c.bubbleText(b.letter, at: .zero, size: s * 0.62, color: .white)
        }

        // The dino (with a bouncy walk). The 🦖 emoji faces left, so flip it to face right.
        let walking = abs(targetX - dinoX) > 8 && !airborne
        let bob = walking && !calm ? CGFloat(abs(sin(time * 10))) * 10 : 0
        if time - markAt < 1.2, abs(targetX - dinoX) > 8 {           // footprint at the destination
            let mark = CGPoint(x: markX, y: ground + 14)
            if !ctx.art("obj_paw", at: mark, size: 22, opacity: 0.8) {    // approved paw print; drawn dots if missing
                ctx.fill(Path(ellipseIn: CGRect(x: mark.x - 6, y: mark.y - 3, width: 12, height: 9)), with: .color(.brown.opacity(0.6)))
            }
        }
        if time - tappedAt < 0.3 {                                   // a 5 pt highlight around the tapped dino
            ctx.stroke(Path(ellipseIn: CGRect(x: dinoX - 95, y: dinoY - 175, width: 190, height: 190)), with: .color(.white.opacity(0.8)), lineWidth: 5)
        }
        // crouch 85 % (calm 94 %) before the leap; land at 75 % × 120 % and recover over 300 ms
        let crouch = time - crouchAt < 0.08 ? (calm ? 0.94 : 0.85) : 1
        let land = calm ? CGSize(width: 1, height: 1) : SensoryPolish.dinoLand.scale(at: time - landedAt)
        let squash: CGFloat = airborne ? 1.05 : 1
        ctx.fill(Path(ellipseIn: CGRect(x: dinoX - 70, y: ground - 10, width: 140, height: 20)), with: .color(.black.opacity(0.2)))
        // ChatGPT's plush mint T-rex (faces right; the 🦖 emoji, which faces left, stays as the fallback)
        if !ctx.art("sensory_dino", at: CGPoint(x: dinoX, y: dinoY - 80 - bob), size: 170, rotation: walking ? sin(time * 10) * 0.06 : 0,
                    scaleX: (facingRight ? 1 : -1) * squash * land.width, scaleY: 1 / squash * CGFloat(crouch) * land.height) {
            ctx.emoji("🦖", at: CGPoint(x: dinoX, y: dinoY - 80 - bob), size: 170,
                      rotation: walking ? sin(time * 10) * 0.06 : 0,
                      scaleX: (facingRight ? -1 : 1) * squash * land.width, scaleY: 1 / squash * CGFloat(crouch) * land.height)
        }
    }
}
