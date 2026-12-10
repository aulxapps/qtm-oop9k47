import SwiftUI

/// Base class for every mini-game. A game is a plain object that is stepped and drawn every frame
/// by a SwiftUI `Canvas` inside a `TimelineView(.animation)` (60/120 fps), and receives raw
/// multi-touch events (every finger independently) from `GameFeedView`.
///
/// On top of each game's own rules, the base class runs the "juice" layer, so a toddler touching
/// ANYWHERE always gets a response:
///  • a musical note chosen by where the finger lands (left→right = up the scale, high = higher octave)
///  • a ripple + burst of themed particles, and a sparkle trail with arpeggio notes when dragging
///  • big comic words ("BOING!", "WHEEE!") that a silly voice also says out loud
///  • 3+ fingers at once → "Whoa!" rainbow shockwave
///  • mashing fast fills an excitement meter → PARTY MODE (shake, rainbow flash, fanfare, double-time music)
///  • gentle generative background music in the card's key, and an idle "touch me" hand
class MiniGame {
    let config: GameConfig
    var rng: SeededRandom
    var particles = ParticleSystem()

    private(set) var size: CGSize = .zero
    /// Points-per-game-unit. Games are laid out on a phone-sized canvas; bigger screens (iPad, large
    /// windows) magnify everything, so characters, text and buttons grow with the device automatically.
    private(set) var uiScale: CGFloat = 1

    static func scale(for screen: CGSize) -> CGFloat {
        let s = min(screen.width, screen.height) / 430
        return min(max(s, 1), 1.9)
    }
    private(set) var time: Double = 0
    private var lastTimestamp: Double?
    private var bokeh: [Bokeh] = []

    // Juice state
    private(set) var lastTouchTime: Double = -100
    private(set) var lastTouchPoint: CGPoint?
    private(set) var activeTouchCount = 0
    private var touchTrails: [Int: (last: CGPoint, sinceSpark: CGFloat, sinceNote: CGFloat)] = [:]
    private var comicWords: [ComicWord] = []
    private var excitement: Double = 0
    private var partyUntil: Double = -10
    private var partyCooldownUntil: Double = 0
    private var shakeUntil: Double = -10
    private var whoaCooldownUntil: Double = 0
    private var tapCount = 0
    private var nextBeat: Double = 0.8
    private var beatIndex = 0
    private var melody: [Int?] = []
    private var idleSpoken = false

    private struct Bokeh { var p: CGPoint; var r: CGFloat; var v: CGVector; var swatch: Int }
    private struct Buddy { var emoji: String; var p: CGPoint; var v: CGVector; var phase: Double; var swatch: Int; var spinUntil: Double = -10 }
    private struct Cloud { var p: CGPoint; var scale: CGFloat; var speed: CGFloat }
    private var buddies: [Buddy] = []
    private var clouds: [Cloud] = []
    private struct ComicWord { var text: String; var p: CGPoint; var born: Double; var color: Color; var rot: Double }

    init(config: GameConfig) {
        self.config = config
        self.rng = SeededRandom(seed: config.seed)
        var mrng = SeededRandom(seed: config.seed ^ 0xB0B0)
        var degree = 4
        melody = (0..<16).map { i in
            if i % 4 != 0 && mrng.chance(0.35) { return nil }
            degree = max(0, min(9, degree + mrng.pick([-2, -1, -1, 0, 1, 1, 2])))
            return degree
        }
    }

    // MARK: Convenience

    var width: CGFloat { size.width }
    var height: CGFloat { size.height }
    var palette: Palette { config.palette }
    var characters: [String] { config.characters }
    func character(_ i: Int) -> String { characters[((i % characters.count) + characters.count) % characters.count] }
    func randomCharacter() -> String { character(rng.int(0..<characters.count)) }
    var isPartying: Bool { time < partyUntil }

    /// Area that avoids the Dynamic Island / parent button at the top and the home indicator at the bottom.
    var playRect: CGRect {
        CGRect(x: 16, y: 92, width: max(1, width - 32), height: max(1, height - 92 - 44))
    }

    // MARK: Overridables

    func layout(first: Bool) {}
    func update(_ dt: Double) {}
    /// RouteAudio: after a good run of play (12 touches), once the child pauses, the game may say one of its own rare
    /// reaction lines (RouteAudio decides: cap, spacing, never over another voice). Games that call react() at their own
    /// moments turn this off.
    var reactsOnQuietPlay: Bool { true }
    private var playsSinceLine = 0
    func draw(_ ctx: GraphicsContext) {}
    func touchBegan(id: Int, at p: CGPoint) {}
    func touchMoved(id: Int, to p: CGPoint) {}
    func touchEnded(id: Int, at p: CGPoint) {}
    func touchCancelled(id: Int) {}
    /// Whether a horizontal swipe starting at `p` may switch cards. Drag-heavy games restrict this.
    func allowsNavigationSwipe(from p: CGPoint) -> Bool { true }

    /// Juice options a game can switch off when it already makes its own sound/visual for that.
    var wantsTapNotes: Bool { true }
    var wantsTrail: Bool { true }
    var wantsTrailNotes: Bool { true }
    var wantsMusic: Bool { true }
    var funnyWords: [String] { FunnyWords.general }
    /// Floating balloon buddies that drift behind the game and react to touch.
    var wantsBuddies: Bool { true }
    /// Where the idle "touch me" hand points.
    var idleHintPoint: CGPoint { CGPoint(x: width * 0.5, y: height * 0.55) }

    #if DEBUG
    // Optional owner-review preview; absent from production builds.
    var supportsInstructionReplay: Bool { false }
    func currentReplayInstruction() -> String? { nil }
    private var lastInstructionReplay: Double = -100
    final func replayCurrentInstruction() {
        guard supportsInstructionReplay, time > 0.6,
              !FunnyVoice.suppressed, AppSettings.soundEnabled, AppSettings.voiceEnabled,
              time - lastInstructionReplay >= 0.8,
              let instruction = currentReplayInstruction() else { return }
        lastInstructionReplay = time
        FunnyVoice.shared.teach(instruction)
    }
    #endif

    // MARK: Frame loop (called by GameCanvasView)

    final func step(to timestamp: Double, size screenSize: CGSize) {
        guard screenSize.width > 1, screenSize.height > 1 else { return }
        let k = Self.scale(for: screenSize)
        let newSize = CGSize(width: screenSize.width / k, height: screenSize.height / k)
        if newSize != size {
            uiScale = k
            let first = size == .zero
            size = newSize
            if bokeh.isEmpty { makeBokeh() }
            if buddies.isEmpty { makeBuddies() }
            layout(first: first)
        }
        var dt = 1.0 / 60
        if let last = lastTimestamp { dt = min(max(timestamp - last, 0), 1.0 / 20) }
        lastTimestamp = timestamp
        guard dt > 0 else { return }
        time += dt
        updateBokeh(dt)
        updateBuddies(dt)
        update(dt)
        if reactsOnQuietPlay, playsSinceLine >= 12, time - lastTouchTime > 2.5 { playsSinceLine = 0; RouteAudio.shared.react() }   // a run of play, then quiet
        updateJuice(dt)
        particles.update(dt)
    }

    final func render(in ctx: GraphicsContext) {
        var c = ctx
        if uiScale != 1 { c.scaleBy(x: uiScale, y: uiScale) }
        if time < shakeUntil {
            let k = CGFloat((shakeUntil - time) * 14)
            c.translateBy(x: CGFloat(sin(time * 71)) * k, y: CGFloat(cos(time * 63)) * k)
        }
        drawBackground(c)
        if wantsBuddies { drawBuddies(c) }
        if isPartying {
            let k = min(1, (partyUntil - time) / 0.6)
            c.fill(Path(CGRect(origin: .zero, size: size)),
                   with: .color(Color(hue: (time * 0.9).truncatingRemainder(dividingBy: 1), saturation: 0.8, brightness: 1).opacity(0.2 * k)))
        }
        draw(c)
        particles.draw(c)
        drawJuiceOverlay(c)
    }

    // MARK: Touch entry points (called by the feed); juice first, then the game's own rules

    /// Screen-space check used by the feed before it lets a swipe change cards.
    final func allowsNavigationSwipe(fromScreen p: CGPoint) -> Bool { allowsNavigationSwipe(from: toGame(p)) }

    private func toGame(_ p: CGPoint) -> CGPoint { CGPoint(x: p.x / uiScale, y: p.y / uiScale) }

    final func handleTouchBegan(id: Int, at screenP: CGPoint) {
        let p = toGame(screenP)
        lastTouchTime = time
        lastTouchPoint = p
        activeTouchCount += 1
        tapCount += 1
        playsSinceLine += 1
        excitement += 1
        touchTrails[id] = (p, 0, 0)
        if wantsBuddies { pokeBuddies(near: p) }

        ring(at: p, color: palette.foreground, size: 26)
        let themed = palette.swatch(tapCount)
        for _ in 0..<(calm ? 3 : 7) {
            let a = Double.random(in: 0..<(2 * .pi))
            let s = CGFloat.random(in: 120...300) * (calm ? 0.3 : 1)
            particles.add(Particle(kind: Bool.random() ? .spark : .glow, p: p,
                                   v: CGVector(dx: CGFloat(cos(a)) * s, dy: CGFloat(sin(a)) * s),
                                   life: .random(in: 0.4...0.8), size: .random(in: 6...11),
                                   color: Bool.random() ? themed.lighter(0.25) : .white,
                                   rotation: 0, spin: .random(in: -6...6), gravity: 200))
        }
        if wantsTapNotes { play(.note(noteFor(p), .bell), volume: 0.45, minInterval: 0.02) }
        Haptics.tap()

        if activeTouchCount >= 3, time > whoaCooldownUntil {
            whoaCooldownUntil = time + 3
            let center = CGPoint(x: width / 2, y: height / 2)
            for k in 0..<6 { ring(at: center, color: Color(hue: Double(k) / 6, saturation: 0.8, brightness: 1), size: 30 + CGFloat(k) * 26) }
            play(.sparkle)
            shout(["Whoa!", "So many fingers!", "Wow wow wow!"], at: center)
        } else if tapCount % 7 == 0 || rng.chance(0.12) {
            shout(funnyWords, at: p)
        }

        touchBegan(id: id, at: p)
    }

    final func handleTouchMoved(id: Int, to screenP: CGPoint) {
        let p = toGame(screenP)
        lastTouchTime = time
        lastTouchPoint = p
        if var trail = touchTrails[id] {
            let d = distance(trail.last, p)
            trail.sinceSpark += d
            trail.sinceNote += d
            excitement += Double(d) / 900
            if wantsTrail, trail.sinceSpark > 18 {
                trail.sinceSpark = 0
                particles.add(Particle(kind: .glow, p: p, v: CGVector(dx: .random(in: -30...30), dy: .random(in: -60...0)),
                                       life: 0.7, size: .random(in: 5...9),
                                       color: Color(hue: (time * 0.5).truncatingRemainder(dividingBy: 1), saturation: 0.7, brightness: 1),
                                       rotation: 0, spin: 0, gravity: -40))
            }
            if wantsTrailNotes, trail.sinceNote > 70 {
                trail.sinceNote = 0
                play(.note(noteFor(p) + 12, .xylophone), volume: 0.3, minInterval: 0.05)
            }
            trail.last = p
            touchTrails[id] = trail
        }
        touchMoved(id: id, to: p)
    }

    final func handleTouchEnded(id: Int, at screenP: CGPoint) {
        let p = toGame(screenP)
        endTrail(id)
        touchEnded(id: id, at: p)
    }

    final func handleTouchCancelled(id: Int) {
        endTrail(id)
        touchCancelled(id: id)
    }

    private func endTrail(_ id: Int) {
        if touchTrails.removeValue(forKey: id) != nil { activeTouchCount = max(0, activeTouchCount - 1) }
    }

    /// Left→right walks up the scale; higher on screen = higher octave. Always in key.
    func noteFor(_ p: CGPoint) -> Int {
        let degree = Int((p.x / max(width, 1)) * 7)
        let octave = p.y < height * 0.4 ? 12 : (p.y > height * 0.75 ? -12 : 0)
        return config.scale.midi(degree) + octave
    }

    // MARK: Funny words

    /// Show a big comic word (and say it in a silly voice).
    func shout(_ options: [String], at p: CGPoint? = nil, speak: Bool = true) {
        guard let word = options.randomElement() else { return }
        let at = p ?? CGPoint(x: width / 2, y: height * 0.3)
        let x = min(max(at.x, 110), width - 110)
        let y = min(max(at.y - 70, 140), height - 90)
        comicWords.append(ComicWord(text: word, p: CGPoint(x: x, y: y), born: time,
                                    color: Color(hue: Double.random(in: 0...1), saturation: 0.75, brightness: 1),
                                    rot: Double.random(in: -0.18...0.18)))
        if comicWords.count > 4 { comicWords.removeFirst() }
        if speak { FunnyVoice.shared.say(word) }
    }

    func maybeShout(_ options: [String], at p: CGPoint?, chance: Double = 0.35) {
        if rng.chance(chance) { shout(options, at: p) }
    }

    /// System Reduce Motion (or the in-app calm setting): no screen shake, few slow particles, no spinning.
    /// Sound, haptics and the game itself are unchanged (Phase 4: every classic game respects it).
    var calm: Bool { CalmMotion.enabled }

    func shake(_ seconds: Double = 0.35) {
        guard !calm else { return }
        shakeUntil = max(shakeUntil, time + seconds)
    }

    // MARK: Juice update & overlay

    private func updateJuice(_ dt: Double) {
        excitement *= exp(-0.45 * dt)
        if excitement > 11, time > partyCooldownUntil {
            excitement = 0
            partyUntil = time + 3.2
            partyCooldownUntil = time + 10
            shake(0.6)
            play(.tada)
            shout(["Party time!", "Woo-hoo!", "Yippee!"], at: CGPoint(x: width / 2, y: height * 0.35))
            for k in 0..<7 {
                confetti(at: CGPoint(x: width * CGFloat(k + 1) / 8, y: playRect.minY), count: 16, power: 1.2)
            }
            Haptics.success()
        }

        // Generative background music, in the card's key.
        if wantsMusic, AppSettings.musicEnabled, time >= nextBeat {
            let beat = (isPartying ? 0.17 : 0.34) / config.speed
            nextBeat = time + beat
            if let degree = melody[beatIndex % melody.count] {
                play(.note(config.scale.midi(degree), config.instrument == .bell ? .bell : .xylophone),
                     volume: isPartying ? 0.32 : 0.18, minInterval: 0)
            }
            if beatIndex % 4 == 0 {
                play(.note(config.scale.midi(beatIndex % 8 == 0 ? 0 : 4) - 12, .bell), volume: 0.16, minInterval: 0)
            }
            beatIndex += 1
        }

        // Idle: say hello once if nobody touches for a while.
        if !idleSpoken, time > 7, time - lastTouchTime > 7 {
            idleSpoken = true
            shout(["Touch me!", "Hello!", "Tap tap tap!"], at: idleHintPoint)
        }

        comicWords.removeAll { time - $0.born > 1.5 }
    }

    private func drawJuiceOverlay(_ ctx: GraphicsContext) {
        // Idle pointing hand
        if time > 4, time - lastTouchTime > 4 {
            let hp = idleHintPoint
            let bob = CGFloat(sin(time * 5)) * 12
            let fade = min(1, (time - lastTouchTime - 4) / 0.5)
            ctx.emoji("👆", at: CGPoint(x: hp.x + 30, y: hp.y + 40 + bob), size: 56, rotation: -0.3, opacity: 0.9 * fade)
        }
        // Comic words
        for w in comicWords {
            let age = time - w.born
            let s = CGFloat(max(0, Anim.spring(age, freq: 14, damping: 6)))
            var c = ctx
            c.opacity = age < 1.1 ? 1 : max(0, (1.5 - age) / 0.4)
            c.translateBy(x: w.p.x, y: w.p.y - CGFloat(age) * 30)
            c.rotate(by: .radians(w.rot))
            c.scaleBy(x: s, y: s)
            let font = Font.system(size: 44, weight: .black, design: .rounded)
            for (dx, dy) in [(-3, 0), (3, 0), (0, -3), (0, 3), (-2, -2), (2, 2), (-2, 2), (2, -2), (0, 6)] {
                c.draw(Text(w.text).font(font).foregroundColor(Color(white: 0.1)), at: CGPoint(x: dx, y: dy))
            }
            c.draw(Text(w.text).font(font).foregroundColor(.white), at: CGPoint(x: 0, y: -2))
            c.draw(Text(w.text).font(font).foregroundColor(w.color), at: .zero)
        }
    }

    // MARK: Feedback helpers

    func play(_ sound: Sound, volume: Float = 1, minInterval: Double = 0.03) {
        SoundEngine.shared.play(sound, volume: volume, minInterval: minInterval)
    }
    func voice(for emoji: String, salt: Int = 0) -> Sound { ProceduralGameEngine.voice(for: emoji, variant: config.variant + salt) }

    func confetti(at p: CGPoint, count: Int = 24, colors: [Color]? = nil, power: CGFloat = 1) {
        let cols = colors ?? (0..<6).map { palette.color($0) }
        let count = calm ? min(count, 4) : count, power = calm ? power * 0.25 : power, spinK: Double = calm ? 0 : 1
        for _ in 0..<count {
            let a = Double.random(in: 0..<(2 * .pi))
            let s = CGFloat.random(in: 160...420) * power
            particles.add(Particle(kind: Bool.random() ? .confetti : .dot, p: p,
                                   v: CGVector(dx: CGFloat(cos(a)) * s, dy: CGFloat(sin(a)) * s - 120 * power),
                                   life: .random(in: 0.7...1.3), size: .random(in: 9...16),
                                   color: cols.randomElement() ?? .white, rotation: .random(in: 0...6),
                                   spin: .random(in: -10...10) * spinK, gravity: calm ? 60 : 520))
        }
    }

    func sparkles(at p: CGPoint, count: Int = 10, color: Color = .white, spread: CGFloat = 220) {
        let count = calm ? min(count, 4) : count, spread = calm ? max(41, spread * 0.3) : spread
        for _ in 0..<count {
            let a = Double.random(in: 0..<(2 * .pi))
            let s = CGFloat.random(in: 40...spread)
            particles.add(Particle(kind: .spark, p: p, v: CGVector(dx: CGFloat(cos(a)) * s, dy: CGFloat(sin(a)) * s),
                                   life: .random(in: 0.4...0.9), size: .random(in: 7...14), color: color,
                                   rotation: .random(in: 0...6), spin: calm ? 0 : .random(in: -4...4), gravity: 0))
        }
    }

    func ring(at p: CGPoint, color: Color = .white, size: CGFloat = 30) {
        particles.add(Particle(kind: .ring, p: p, v: .zero, life: 0.5, size: size, color: color.opacity(0.8),
                               rotation: 0, spin: 0, gravity: 0))
    }

    func floatEmoji(_ e: String, at p: CGPoint, size: CGFloat, rise: CGFloat = 160) {
        particles.add(Particle(kind: .emoji(e), p: p,
                               v: CGVector(dx: .random(in: -60...60), dy: -rise),
                               life: 1.1, size: size, color: .white, rotation: 0,
                               spin: .random(in: -2...2), gravity: 0))
    }

    /// Extra feedback for a touch that hit "nothing" in a game (the juice layer already rang a note).
    func tapFeedback(at p: CGPoint) {
        sparkles(at: p, count: 5, color: palette.color(rng.int(0..<8)), spread: 120)
    }

    // MARK: Background

    private func makeBokeh() {
        bokeh = (0..<7).map { i in
            Bokeh(p: CGPoint(x: rng.cg(0, width), y: rng.cg(0, height)), r: rng.cg(40, 150),
                  v: CGVector(dx: rng.cg(-12, 12), dy: rng.cg(-10, 10)), swatch: i)
        }
    }

    private func makeBuddies() {
        buddies = (0..<3).map { k in
            Buddy(emoji: character(k + 2), p: CGPoint(x: rng.cg(40, width - 40), y: rng.cg(height * 0.2, height * 0.8)),
                  v: CGVector(dx: rng.cg(-28, 28), dy: rng.cg(-16, 16)), phase: rng.range(0, 6.28), swatch: k + 3)
        }
        clouds = (0..<4).map { _ in Cloud(p: CGPoint(x: rng.cg(0, width), y: rng.cg(height * 0.12, height * 0.55)),
                                          scale: rng.cg(0.6, 1.3), speed: rng.cg(8, 22)) }
    }

    private func updateBuddies(_ dt: Double) {
        let fdt = CGFloat(dt)
        for i in buddies.indices {
            var b = buddies[i]
            let spinning = time < b.spinUntil
            if !spinning {
                b.v.dx += CGFloat(sin(time * 0.6 + b.phase)) * 6 * fdt
                let speed = hypot(b.v.dx, b.v.dy)
                if speed > 40 { b.v.dx *= 0.97; b.v.dy *= 0.97 }
            }
            b.p.x += b.v.dx * fdt
            b.p.y += (b.v.dy + CGFloat(sin(time * 1.3 + b.phase)) * 10) * fdt
            if b.p.x < 30 { b.v.dx = abs(b.v.dx) }
            if b.p.x > width - 30 { b.v.dx = -abs(b.v.dx) }
            if b.p.y < 120 { b.v.dy = abs(b.v.dy) }
            if b.p.y > height - 80 { b.v.dy = -abs(b.v.dy) }
            buddies[i] = b
        }
        for i in clouds.indices {
            clouds[i].p.x += clouds[i].speed * fdt
            if clouds[i].p.x > width + 120 { clouds[i].p.x = -120 }
        }
    }

    private func pokeBuddies(near p: CGPoint) {
        for i in buddies.indices where distance(buddies[i].p, CGPoint(x: p.x, y: p.y + 30)) < 60 {
            let away = CGVector(dx: buddies[i].p.x - p.x, dy: buddies[i].p.y - p.y)
            let len = max(1, hypot(away.dx, away.dy))
            buddies[i].v = CGVector(dx: away.dx / len * 320, dy: away.dy / len * 320 - 80)
            buddies[i].spinUntil = time + 1.0
            play(.giggle(i + tapCount), volume: 0.7, minInterval: 0.3)
            sparkles(at: buddies[i].p, count: 8, color: palette.swatch(buddies[i].swatch).lighter(0.3))
        }
    }

    private func drawBuddies(_ ctx: GraphicsContext) {
        for b in buddies {
            let spinning = time < b.spinUntil
            let sw = palette.swatch(b.swatch)
            let balloon = CGPoint(x: b.p.x + CGFloat(sin(time * 1.7 + b.phase)) * 6, y: b.p.y - 58)
            var string = Path()
            string.move(to: CGPoint(x: b.p.x, y: b.p.y - 18))
            string.addQuadCurve(to: CGPoint(x: balloon.x, y: balloon.y + 22), control: CGPoint(x: b.p.x + 10, y: b.p.y - 36))
            ctx.stroke(string, with: .color(palette.foreground.opacity(0.4)), lineWidth: 1.5)
            ctx.fill(Path(ellipseIn: CGRect(x: balloon.x - 18, y: balloon.y - 22, width: 36, height: 44)),
                     with: .radialGradient(Gradient(colors: [sw.lighter(0.35), sw.color]), center: CGPoint(x: balloon.x - 6, y: balloon.y - 10), startRadius: 0, endRadius: 34))
            ctx.emoji(b.emoji, at: b.p, size: 40,
                      rotation: spinning ? (b.spinUntil - time) * 14 : sin(time * 2 + b.phase) * 0.2, opacity: 0.95)
        }
    }

    private func updateBokeh(_ dt: Double) {
        for i in bokeh.indices {
            bokeh[i].p.x += bokeh[i].v.dx * CGFloat(dt)
            bokeh[i].p.y += bokeh[i].v.dy * CGFloat(dt)
            let r = bokeh[i].r
            if bokeh[i].p.x < -r { bokeh[i].p.x = width + r }
            if bokeh[i].p.x > width + r { bokeh[i].p.x = -r }
            if bokeh[i].p.y < -r { bokeh[i].p.y = height + r }
            if bokeh[i].p.y > height + r { bokeh[i].p.y = -r }
        }
    }

    func drawBackground(_ ctx: GraphicsContext) {
        let rect = CGRect(origin: .zero, size: size)
        ctx.fill(Path(rect), with: .linearGradient(Gradient(colors: palette.background),
                                                    startPoint: .zero, endPoint: CGPoint(x: width, y: height)))
        // Slowly turning sunburst
        let center = CGPoint(x: width / 2, y: height * 0.42)
        let rays = 14
        for i in 0..<rays where i % 2 == 0 {
            let a0 = time * 0.08 + Double(i) * 2 * .pi / Double(rays)
            ctx.fill(Paths.wedge(center, max(width, height), from: a0, to: a0 + 2 * .pi / Double(rays)),
                     with: .color(.white.opacity(palette.isDark ? 0.035 : 0.12)))
        }
        for b in bokeh {
            let c = palette.isDark ? Color.white.opacity(0.06) : palette.color(b.swatch).opacity(0.10)
            ctx.fill(Paths.circle(b.p, b.r), with: .color(c))
        }
        // Drifting puffy clouds
        for cl in clouds {
            let s = 40 * cl.scale
            let col = Color.white.opacity(palette.isDark ? 0.07 : 0.55)
            for (dx, dy, r) in [(-1.0, 0.2, 0.7), (0.0, -0.2, 1.0), (1.0, 0.2, 0.75), (0.4, 0.35, 0.7), (-0.5, 0.4, 0.6)] {
                ctx.fill(Paths.circle(CGPoint(x: cl.p.x + CGFloat(dx) * s, y: cl.p.y + CGFloat(dy) * s), CGFloat(r) * s), with: .color(col))
            }
        }
    }
}

enum FunnyWords {
    static let general = ["Boing!", "Pop!", "Wheee!", "Yay!", "Woo-hoo!", "Uh-oh!", "Oopsie!", "Toot toot!",
                          "Poopy!", "Yippee!", "Ka-boom!", "Hee hee!", "Silly!", "Bonk!", "Splat!", "Wow!",
                          "Zoom!", "Boop!", "Tickle tickle!", "Again!"]
}
