import SwiftUI

/// Chain Reaction Pop: a never-ending rush of balloons carrying letters or numbers floats up.
/// Pop one and the voice says it ("B!", "Seven!"), and the blast pops its neighbours, which pop
/// theirs: huge combos with rising notes, screen shake and "Mega pop!". Learning at full speed.
final class ChainPopGame: MiniGame {
    private struct Balloon { var p: CGPoint; var vy: CGFloat; var r: CGFloat; var hue: Double; var label: String; var spoken: String; var born: Double; var phase: Double; var popped: Double? }
    private struct Blast { var p: CGPoint; var born: Double; var maxR: CGFloat; var chain: Int; var hue: Double }

    private static let numberWords = ["Zero", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten"]
    private var balloons: [Balloon] = []
    private var blasts: [Blast] = []
    private var nextSpawn = 0.0
    private var combo = 0
    private var comboEndsAt = 0.0
    private let mode: Int   // 0 letters, 1 numbers, 2 mixed
    private var popSounds = SensoryPolish.Gate(perSecond: 5)        // Phase 4: at most 5 pop sounds a second

    override init(config: GameConfig) {
        mode = config.variant % 3
        super.init(config: config)
    }

    override var wantsTapNotes: Bool { false }
    override var funnyWords: [String] { [] }
    override var idleHintPoint: CGPoint { balloons.first(where: { $0.popped == nil && $0.p.y < height * 0.8 })?.p ?? CGPoint(x: width / 2, y: height / 2) }

    override func layout(first: Bool) {
        guard first else { return }
        for _ in 0..<10 { spawn(y: rng.cg(height * 0.25, height * 0.95)) }
    }

    private func spawn(y: CGFloat? = nil) {
        let useNumber = mode == 1 || (mode == 2 && rng.chance(0.5))
        let label: String
        let spoken: String
        if useNumber {
            let n = rng.int(1..<11)
            label = "\(n)"
            spoken = Self.numberWords[n]
        } else {
            let letter = String(UnicodeScalar(UInt8(65 + rng.int(0..<26))))
            label = letter
            spoken = letter
        }
        let r = rng.cg(40, 56)
        balloons.append(Balloon(p: CGPoint(x: rng.cg(r, width - r), y: y ?? height + r + 10), vy: -rng.cg(70, 150) * CGFloat(config.speed) * (calm ? 0.4 : 1),
                                r: r, hue: rng.double(), label: label, spoken: spoken, born: time, phase: rng.range(0, 6), popped: nil))
    }

    override func touchBegan(id: Int, at p: CGPoint) {
        if !popAt(p) {
            blasts.append(Blast(p: p, born: time, maxR: 70, chain: 0, hue: rng.double()))
            play(.pop(4), volume: 0.5)
        }
    }

    override func touchMoved(id: Int, to p: CGPoint) { popAt(p) }

    @discardableResult
    private func popAt(_ p: CGPoint) -> Bool {
        guard let i = balloons.lastIndex(where: { $0.popped == nil && distance($0.p, p) < $0.r * 1.25 }) else { return false }
        pop(i, chain: 0)
        return true
    }

    private func pop(_ i: Int, chain: Int) {
        balloons[i].popped = time
        let b = balloons[i]
        blasts.append(Blast(p: b.p, born: time, maxR: b.r * 2.6, chain: chain, hue: b.hue))
        if !calm { confetti(at: b.p, count: 14, colors: [Color(hue: b.hue, saturation: 0.8, brightness: 1), .white, .yellow], power: 0.9) }
        if popSounds.allow(time) {                                   // rising pentatonic notes C4…C5 as the chain grows
            play(.pop(chain), volume: 0.8, minInterval: 0)
            play(.note(SensoryPolish.note(Double(min(chain, 5)) / 5, upTo: 523), .xylophone), volume: 0.5, minInterval: 0)
        }
        if chain == 0 { FunnyVoice.shared.teach(b.spoken + "!") }
        combo += 1
        comboEndsAt = time + 0.9                                     // combo resets after 900 ms; touches never wait
        Haptics.tap()
    }

    override func update(_ dt: Double) {
        let fdt = CGFloat(dt)
        // Spawn faster the longer you play (calmer when idle).
        if time >= nextSpawn {
            let busy = time - lastTouchTime < 4
            nextSpawn = time + (busy ? 0.28 : 0.6)
            if balloons.filter({ $0.popped == nil }).count < 26 { spawn() }
        }
        for i in balloons.indices where balloons[i].popped == nil {
            balloons[i].p.y += balloons[i].vy * fdt
            if !calm { balloons[i].p.x += CGFloat(sin(time * 1.4 + balloons[i].phase)) * 22 * fdt }
        }
        // Blasts pop whatever they touch → chain reactions
        for blast in blasts {
            let age = time - blast.born
            guard age < 0.3, age >= SensoryPolish.chainStagger, !calm else { continue }   // neighbours pop 65 ms later; calm: no chain blast
            let radius = blast.maxR * CGFloat(Anim.easeOut(age / 0.25))
            for i in balloons.indices where balloons[i].popped == nil && distance(balloons[i].p, blast.p) < radius + balloons[i].r * 0.6 {
                pop(i, chain: blast.chain + 1)
            }
        }
        blasts.removeAll { time - $0.born > 0.45 }
        balloons.removeAll { b in
            if let t = b.popped { return time - t > SensoryPolish.chainSquash.total + 0.06 }
            return b.p.y < -b.r * 2
        }
        if combo > 0, time > comboEndsAt {
            if combo >= 3 {
                let words = combo >= 8 ? ["MEGA POP!", "Super duper!", "Wow wow wow!"] : ["Combo!", "Pop pop pop!", "Yay!"]
                shout(words.map { "\($0) x\(combo)" }, at: CGPoint(x: width / 2, y: height * 0.3), speak: false)
                FunnyVoice.shared.say(combo >= 8 ? "Mega pop!" : "Combo!", minGap: 0.5)
                shake(combo >= 8 ? 0.6 : 0.3)
                if combo >= 8 { play(.tada) }
            }
            combo = 0
        }
    }

    override func draw(_ ctx: GraphicsContext) {
        for blast in blasts {
            let age = time - blast.born
            let u = min(1, age / 0.45)
            let r = blast.maxR * CGFloat(Anim.easeOut(u))
            let col = Color(hue: blast.hue, saturation: 0.8, brightness: 1)
            ctx.fill(Paths.circle(blast.p, r), with: .color(col.opacity(0.25 * (1 - u))))
            ctx.stroke(Paths.circle(blast.p, r), with: .color(.white.opacity(1 - u)), lineWidth: CGFloat(8 * (1 - u)) + 1)
        }
        for b in balloons {
            var scale: CGFloat = 1
            var alpha = 1.0
            if let t = b.popped {                                   // inflate to 115 %, squash to 75 %, then gone
                let sq = SensoryPolish.chainSquash, a = time - t
                if calm { alpha = max(0, 1 - a / (sq.total + 0.06)) }
                else if a < sq.down { scale = 1 + 0.15 * CGFloat(a / sq.down) }
                else if a < sq.total { scale = 1.15 - 0.4 * CGFloat((a - sq.down) / sq.up) }
                else { scale = 0.75; alpha = max(0, 1 - (a - sq.total) / 0.06) }
            }
            let r = b.r * scale
            let col = Color(hue: b.hue, saturation: 0.75, brightness: 1)
            var c = ctx
            c.opacity = alpha
            var string = Path()
            string.move(to: CGPoint(x: b.p.x, y: b.p.y + r * 1.15))
            string.addCurve(to: CGPoint(x: b.p.x, y: b.p.y + r * 2.4),
                            control1: CGPoint(x: b.p.x + 12 * CGFloat(sin(time * 3 + b.phase)), y: b.p.y + r * 1.6),
                            control2: CGPoint(x: b.p.x - 12 * CGFloat(sin(time * 3 + b.phase)), y: b.p.y + r * 2))
            c.stroke(string, with: .color(palette.foreground.opacity(0.5)), lineWidth: 1.5)
            let body = Path(ellipseIn: CGRect(x: b.p.x - r, y: b.p.y - r * 1.15, width: 2 * r, height: 2.3 * r))
            c.fill(body, with: .radialGradient(Gradient(colors: [Color(hue: b.hue, saturation: 0.35, brightness: 1), col, Color(hue: b.hue, saturation: 0.85, brightness: 0.75)]),
                                               center: CGPoint(x: b.p.x - r * 0.35, y: b.p.y - r * 0.5), startRadius: 0, endRadius: r * 1.8))
            c.fill(Path(ellipseIn: CGRect(x: b.p.x - r * 0.6, y: b.p.y - r * 0.85, width: r * 0.35, height: r * 0.5)), with: .color(.white.opacity(0.45)))
            if b.popped != nil { c.stroke(body, with: .color(.white.opacity(0.9)), lineWidth: 5) }     // touched: a 5 pt glow outline at once
            c.bubbleText(b.label, at: CGPoint(x: b.p.x, y: b.p.y - r * 0.05), size: r * 1.05, color: .white)
        }
    }
}
