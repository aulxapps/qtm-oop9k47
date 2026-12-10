import SwiftUI
import UIKit

/// Animal Safari: a learning game with big pictures and real teaching speech.
/// Learn mode: "This is a cow! The cow says MOO!" followed by the animal's sound; tap the picture to
/// hear it again, tap the arrow (or the lower half) for the next animal.
/// Quiz mode (after every 3 animals): "Where is the pig?" with three pictures. A right answer
/// earns cheers; a wrong one just names that animal kindly and asks again.
///
/// PHOTOS: add licensed photos to the asset catalog named "photo-<animal>" (e.g. photo-cow,
/// photo-lion). They appear automatically. Until then, the built-in artwork is shown.
final class AnimalSafariGame: MiniGame {
    private struct Animal { let key: String; let name: String; let emoji: String; let says: String; let sound: Sound }

    private static let animals: [Animal] = [
        Animal(key: "cow", name: "cow", emoji: "🐮", says: "Moo!", sound: .voice(.moo)),
        Animal(key: "dog", name: "dog", emoji: "🐶", says: "Woof woof!", sound: .voice(.woof)),
        Animal(key: "cat", name: "cat", emoji: "🐱", says: "Meow!", sound: .voice(.meow)),
        Animal(key: "duck", name: "duck", emoji: "🦆", says: "Quack quack!", sound: .voice(.quack)),
        Animal(key: "pig", name: "pig", emoji: "🐷", says: "Oink oink!", sound: .voice(.oink)),
        Animal(key: "sheep", name: "sheep", emoji: "🐑", says: "Baa!", sound: .voice(.baa)),
        Animal(key: "lion", name: "lion", emoji: "🦁", says: "Roar!", sound: .voice(.roar)),
        Animal(key: "frog", name: "frog", emoji: "🐸", says: "Ribbit!", sound: .voice(.ribbit)),
        Animal(key: "horse", name: "horse", emoji: "🐴", says: "Neigh!", sound: .voice(.neigh)),
        Animal(key: "chicken", name: "chicken", emoji: "🐔", says: "Cluck cluck!", sound: .voice(.cluck)),
        Animal(key: "elephant", name: "elephant", emoji: "🐘", says: "Pawoo!", sound: .voice(.trumpet)),
        Animal(key: "bee", name: "bee", emoji: "🐝", says: "Buzz!", sound: .voice(.buzz)),
        Animal(key: "bird", name: "bird", emoji: "🐦", says: "Tweet tweet!", sound: .voice(.tweet)),
        Animal(key: "monkey", name: "monkey", emoji: "🐵", says: "Ooh ooh ah ah!", sound: .giggle(2)),
    ]

    private static var photoCache: [String: UIImage?] = [:]
    private static func photo(_ key: String) -> UIImage? {
        if let cached = photoCache[key] { return cached }
        let img = UIImage(named: "photo-\(key)")
        photoCache[key] = img
        return img
    }

    private var index: Int
    private var learnedInRow = 0
    private var shownAt = 0.0
    private var pokedAt = -10.0
    private var pendingSound: (sound: Sound, at: Double)?
    private var quiz: (answer: Int, choices: [Int], startedAt: Double)?
    private var wrongAt: [Int: Double] = [:]
    private var rightAt = -10.0
    private var introduced = false
    private var peekAt = -10.0, hatAt = -10.0

    override init(config: GameConfig) {
        index = config.variant % Self.animals.count
        super.init(config: config)
    }

    override var wantsTapNotes: Bool { false }
    override var wantsMusic: Bool { false }
    override var funnyWords: [String] { [] }
    override var idleHintPoint: CGPoint { quiz != nil ? CGPoint(x: width / 2, y: height * 0.55) : nextButton }

    private var animal: Animal { Self.animals[index] }

    // ClassicArt: the plush acacia tree is the hiding spot in the learn scene (each new animal steps out from behind
    // its trunk; tap the tree and it hides and peeks out again), and the stitched safari hat sits above the card as
    // the "hear it again" button for the animal's own sound.
    private var hasTree: Bool { ArtImageCache.has(ClassicArt.safariTree) && Self.photo(animal.key) == nil }
    private var hatPoint: CGPoint { CGPoint(x: cardRect.minX + 44, y: cardRect.minY - 6) }
    private var hasHat: Bool { ArtImageCache.has(ClassicArt.safariHat) }
    private func treePoint(_ rect: CGRect) -> CGPoint { CGPoint(x: rect.minX + rect.width * 0.22, y: rect.maxY - rect.height * 0.36) }
    /// How far the animal has stepped out from behind the tree (0 hidden … 1 out).
    private func emerged() -> CGFloat {
        let t1 = time - shownAt, t2 = time - peekAt
        if peekAt > shownAt {
            if t2 < 0.25 { return calm ? 1 : CGFloat(1 - t2 / 0.25) }
            if t2 < 0.65 { return calm ? 1 : CGFloat(Anim.easeOut((t2 - 0.25) / 0.4)) }
            return 1
        }
        return calm ? 1 : CGFloat(Anim.easeOut(min(1, max(0, t1) / 0.5)))
    }
    private var nextButton: CGPoint { CGPoint(x: width - 64, y: height - 100) }
    private var cardRect: CGRect {
        let w = min(width - 48, 380)
        return CGRect(x: width / 2 - w / 2, y: height * 0.2, width: w, height: w * 1.05)
    }

    private func introduce() {
        shownAt = time
        FunnyVoice.shared.teach("This is a \(animal.name)! The \(animal.name) says \(animal.says)")
        pendingSound = (animal.sound, time + 2.6)
    }

    private func nextAnimal() {
        learnedInRow += 1
        if learnedInRow >= 3 {
            learnedInRow = 0
            startQuiz()
            return
        }
        index = (index + 1) % Self.animals.count
        play(.whoosh)
        introduce()
    }

    private func startQuiz() {
        var pool = Array(0..<Self.animals.count).shuffled(using: &rng)
        pool.removeAll { $0 == index }
        let choices = ([index] + pool.prefix(2)).shuffled(using: &rng)
        quiz = (index, choices, time)
        wrongAt = [:]
        play(.sparkle)
        FunnyVoice.shared.teach("Where is the \(Self.animals[index].name)?")
    }

    private func quizRects(_ n: Int) -> [CGRect] {
        let w = min((width - 60) / 2, 200)
        let h = w * 1.05
        let top = height * 0.22
        return [CGRect(x: width / 2 - w - 8, y: top, width: w, height: h),
                CGRect(x: width / 2 + 8, y: top, width: w, height: h),
                CGRect(x: width / 2 - w / 2, y: top + h + 16, width: w, height: h)].prefix(n).map { $0 }
    }

    override func update(_ dt: Double) {
        if !introduced, time > 0.6 { introduced = true; introduce() }
        if let p = pendingSound, time >= p.at { pendingSound = nil; play(p.sound) }
        if let q = quiz, rightAt > q.startedAt, time - rightAt > 2.6 {
            quiz = nil
            index = (index + 1) % Self.animals.count
            introduce()
        }
    }

    override func touchBegan(id: Int, at p: CGPoint) {
        if let q = quiz {
            guard rightAt < q.startedAt else { return }
            for (slot, rect) in quizRects(q.choices.count).enumerated() where rect.contains(p) {
                let pick = q.choices[slot]
                let a = Self.animals[pick]
                play(a.sound)
                if pick == q.answer {
                    rightAt = time
                    FunnyVoice.shared.teach("Yes! That's the \(a.name)! Well done!")
                    play(.tada)
                    confetti(at: CGPoint(x: rect.midX, y: rect.midY), count: 50, power: 1.3)
                    Haptics.success()
                } else {
                    wrongAt[slot] = time
                    FunnyVoice.shared.teach("That's a \(a.name)! Where is the \(Self.animals[q.answer].name)?")
                }
            }
            return
        }
        if distance(p, nextButton) < 70 || (p.y > cardRect.maxY + 20 && !cardRect.contains(p)) {
            nextAnimal()
            return
        }
        if hasHat, distance(p, hatPoint) < 44 {                    // safari hat: hear the animal again
            guard time - hatAt > 0.8 else { return }                 // sound rate limit
            hatAt = time
            play(animal.sound)
            return
        }
        if hasTree, distance(p, treePoint(cardRect)) < cardRect.width * 0.2 {   // tree: hide, then peekaboo
            guard time - peekAt > 0.9 else { return }
            peekAt = time
            play(.whoosh, volume: 0.5)
            pendingSound = (animal.sound, time + 0.5)
            return
        }
        if cardRect.contains(p) {
            pokedAt = time
            play(animal.sound)
            FunnyVoice.shared.teach(animal.says)
            sparkles(at: p, count: 12, color: .yellow, spread: 260)
        }
    }

    private func drawPicture(_ ctx: GraphicsContext, _ a: Animal, in rect: CGRect, poke: CGFloat, highlight: Color?, learn: Bool = false) {
        let card = Path(roundedRect: rect, cornerRadius: 28)
        ctx.fill(Path(roundedRect: rect.offsetBy(dx: 0, dy: 8), cornerRadius: 28), with: .color(.black.opacity(0.2)))
        var c = ctx
        c.clip(to: card)
        if let img = Self.photo(a.key) {
            // Photo fills the card (aspect fill)
            let s = max(rect.width / img.size.width, rect.height / img.size.height)
            let w = img.size.width * s, h = img.size.height * s
            c.draw(Image(uiImage: img), in: CGRect(x: rect.midX - w / 2, y: rect.midY - h / 2, width: w, height: h))
        } else {
            // Illustrated scene: sky, sun, hills, then the animal
            c.fill(card, with: .linearGradient(Gradient(colors: [Color(hue: 0.55, saturation: 0.45, brightness: 1), Color(hue: 0.52, saturation: 0.25, brightness: 1)]),
                                               startPoint: CGPoint(x: 0, y: rect.minY), endPoint: CGPoint(x: 0, y: rect.maxY)))
            c.fill(Paths.circle(CGPoint(x: rect.maxX - rect.width * 0.18, y: rect.minY + rect.height * 0.16), rect.width * 0.09), with: .color(.yellow))
            c.fill(Path(ellipseIn: CGRect(x: rect.minX - rect.width * 0.2, y: rect.maxY - rect.height * 0.32, width: rect.width * 0.9, height: rect.height * 0.5)),
                   with: .color(Color(hue: 0.3, saturation: 0.5, brightness: 0.8)))
            c.fill(Path(ellipseIn: CGRect(x: rect.midX - rect.width * 0.1, y: rect.maxY - rect.height * 0.27, width: rect.width * 0.9, height: rect.height * 0.5)),
                   with: .color(Color(hue: 0.32, saturation: 0.55, brightness: 0.7)))
            let bob = calm ? 0 : CGFloat(sin(time * 2.2)) * 6
            if learn, hasTree {
                // The animal lives behind the tree (drawn first, 4 pt deeper) and steps out to the right.
                let tp = treePoint(rect)
                let u = emerged()
                let rest = CGPoint(x: rect.midX + rect.width * 0.12, y: rect.midY + rect.height * 0.08 + bob - poke * 30)
                let at = CGPoint(x: tp.x + (rest.x - tp.x) * u, y: rest.y + 4 * (1 - u))
                var a2 = c
                if calm { a2.opacity *= min(1, max(0, time - shownAt) / 0.2) }       // calm: a 200 ms crossfade
                a2.emoji(a.emoji, at: at, size: rect.width * 0.5, rotation: Double(poke) * 0.25, scaleX: 1 + poke * 0.15, scaleY: 1 + poke * 0.15)
                let wig = calm ? 0 : CGFloat(ClassicArt.wiggle(time - max(shownAt, peekAt), degrees: 6, count: 2, duration: 0.5) * 180 / .pi)
                let canopy = calm ? 1 : ClassicArt.squash(time - max(shownAt, peekAt), sx: 1.03, sy: 0.97, duration: 0.4).height
                _ = c.art(ClassicArt.safariTree, at: CGPoint(x: tp.x + wig, y: tp.y), size: rect.width * 0.55,
                          scaleY: canopy, shadow: ClassicArt.Shadow(blur: 8, opacity: 0.15, offset: 3))
            } else {
                c.emoji(a.emoji, at: CGPoint(x: rect.midX, y: rect.midY + rect.height * 0.05 + bob - poke * 30), size: rect.width * 0.58,
                        rotation: Double(poke) * 0.25, scaleX: 1 + poke * 0.15, scaleY: 1 + poke * 0.15)
            }
        }
        ctx.stroke(card, with: .color(highlight ?? .white), lineWidth: highlight == nil ? 6 : 10)
    }

    override func draw(_ ctx: GraphicsContext) {
        if let q = quiz {
            ctx.bubbleText("Where is the \(Self.animals[q.answer].name)?", at: CGPoint(x: width / 2, y: height * 0.14), size: 32, color: palette.swatch(1).color)
            let solved = rightAt > q.startedAt
            for (slot, rect) in quizRects(q.choices.count).enumerated() {
                let pick = q.choices[slot]
                let wrong = wrongAt[slot].map { time - $0 < 0.6 } ?? false
                let shakeX = wrong ? CGFloat(sin(time * 50)) * 8 : 0
                let isAnswer = pick == q.answer
                let appear = CGFloat(max(0, Anim.spring(time - q.startedAt - Double(slot) * 0.1, freq: 12, damping: 6)))
                let grow: CGFloat = solved && isAnswer ? 1.06 + 0.04 * CGFloat(sin(time * 10)) : 1
                let r = rect.offsetBy(dx: shakeX, dy: 0)
                var c = ctx
                c.translateBy(x: r.midX, y: r.midY)
                c.scaleBy(x: appear * grow, y: appear * grow)
                c.translateBy(x: -r.midX, y: -r.midY)
                c.opacity = solved && !isAnswer ? 0.35 : 1
                drawPicture(c, Self.animals[pick], in: r, poke: 0, highlight: solved && isAnswer ? .green : (wrong ? .orange : nil))
            }
            return
        }
        let appear = CGFloat(max(0, Anim.spring(time - shownAt, freq: 11, damping: 6)))
        let poke = CGFloat(Anim.bounce(time - pokedAt, freq: 14, damping: 5))
        let rect = cardRect
        var c = ctx
        c.translateBy(x: rect.midX, y: rect.midY)
        c.scaleBy(x: appear, y: appear)
        c.rotate(by: .radians(Double(1 - min(1, appear)) * 0.3))
        c.translateBy(x: -rect.midX, y: -rect.midY)
        drawPicture(c, animal, in: rect, poke: poke, highlight: nil, learn: true)
        if hasHat {
            // On discovery the hat hops 20 pt, tilts 15° and grows to 110 % within 500 ms; tapping it does it again.
            let th = time - max(shownAt + 0.3, hatAt)
            let up = calm ? 0 : ClassicArt.hop(th, height: 20, duration: 0.5)
            let tilt = calm ? 0 : ClassicArt.wiggle(th, degrees: 15, count: 1, duration: 0.5)
            let grow: CGFloat = up > 0 ? 1.1 : 1
            _ = ctx.art(ClassicArt.safariHat, at: CGPoint(x: hatPoint.x, y: hatPoint.y - up), size: 72 * grow * max(0.01, appear),
                        rotation: tilt, shadow: ClassicArt.soft)
        }

        ctx.bubbleText(animal.name.capitalized, at: CGPoint(x: width / 2, y: rect.maxY + 54), size: 54, color: palette.swatch(index).color,
                       scale: appear)
        let saysT = time - shownAt
        if saysT > 2.2 {
            let s = CGFloat(max(0, Anim.spring(saysT - 2.2, freq: 12, damping: 5)))
            ctx.bubbleText(animal.says, at: CGPoint(x: rect.maxX - 40, y: rect.minY + 10), size: 34, color: .yellow, rotation: 0.15, scale: s)
        }
        let pulse = 1 + 0.06 * CGFloat(sin(time * 4))
        ctx.fill(Paths.circle(nextButton, 42 * pulse), with: .color(Color(hue: 0.33, saturation: 0.7, brightness: 0.85)))
        ctx.stroke(Paths.circle(nextButton, 42 * pulse), with: .color(.white), lineWidth: 4)
        ctx.draw(Text("▶︎").font(.system(size: 34, weight: .black)).foregroundColor(.white), at: nextButton)
    }
}
